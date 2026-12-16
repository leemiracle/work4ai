# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [mace/python/tools/mace_engine_factory.h.jinja2](mace/python/tools/mace_engine_factory.h.jinja2)
- [mace/python/tools/mace_engine_factory_codegen.py](mace/python/tools/mace_engine_factory_codegen.py)
- [tools/bazel_adb_run.py](tools/bazel_adb_run.py)
- [tools/common.py](tools/common.py)
- [tools/converter.py](tools/converter.py)
- [tools/device.py](tools/device.py)
- [tools/sh_commands.py](tools/sh_commands.py)

</details>



This document outlines the overall architecture of MACE (Mobile AI Compute Engine), a deep learning inference framework designed for mobile and embedded devices. It describes the high-level components, their relationships, and the execution flow through the system.

For information about specific supported platforms and hardware, see [Supported Platforms and Hardware](#1.2). For details on the model conversion process, see [Model Conversion Pipeline](#2).

## High-Level Architecture Overview

MACE is structured as a multi-layered system with clear separation of concerns between model conversion, execution, and hardware abstraction layers.

```mermaid
flowchart TD
    subgraph "Model Conversion Pipeline"
        converter["Model Converter"]
        transformer["Transformer"]
        framework_converters["Framework-Specific Converters"]
    end
    
    subgraph "Core Runtime"
        mace_engine["MaceEngine"]
        tensor["Tensor & Workspace"]
        operations["Operations Library"]
    end
    
    subgraph "Hardware Backends"
        runtime["Runtime System"]
        cpu["CPU Runtime"]
        opencl["OpenCL GPU Runtime"]
        hexagon["Hexagon DSP Runtime"]
        apu["APU Runtime"]
    end
    
    converter --> transformer
    transformer --> framework_converters
    
    converter --> mace_engine
    mace_engine --> tensor
    mace_engine --> operations
    mace_engine --> runtime
    
    runtime --> cpu
    runtime --> opencl
    runtime --> hexagon
    runtime --> apu
```

Sources: [tools/converter.py:39-77](). [.gitlab-ci.yml:1-240](). [tools/sh_commands.py:47-111]().

## Model Conversion Pipeline

The Model Conversion Pipeline transforms models from various frameworks (TensorFlow, Caffe, ONNX, PyTorch) into MACE's internal format. It consists of these key components:

```mermaid
flowchart LR
    input_model["Input Model\n(TF/Caffe/ONNX/PyTorch)"] --> converter["Converter"]
    converter --> framework_converter["Framework-Specific Converter"]
    framework_converter --> transformer["Transformer"]
    transformer --> model_output["MACE Model Format\n(File/Code)"]
```

* **Converter**: Entry point for conversion through `tools/converter.py`, handles command-line arguments and orchestrates the conversion process
* **Framework-Specific Converters**: Transform models from specific frameworks into MACE's internal format
* **Transformer**: Applies optimizations like operator fusion, constant folding, and quantization

The conversion process outputs either file-based or code-based model representations that can be loaded by the MACE runtime.

Sources: [tools/converter.py:166-775](). [tools/sh_commands.py:386-406]().

## Core Runtime Components

### MaceEngine

The `MaceEngine` is the central component that orchestrates model execution. It provides a high-level API for loading models and executing inference.

```mermaid
classDiagram
    class MaceEngine {
        -multi_net_def_
        -input_info_map_
        -output_info_map_
        -runtimes_
        -op_registry_
        +Init(multi_net_def, input_nodes, output_nodes, ...)
        +Run(inputs, outputs)
    }
    
    class MultiNetDef {
        -net_def_
        -input_info_
        -output_info_
    }
    
    class Runtime {
        +Init()
        +Allocate()
    }
    
    class Operation {
        +Run(context)
    }
    
    MaceEngine --> MultiNetDef : loads
    MaceEngine --> Runtime : initializes and manages
    MaceEngine --> Operation : executes
```

The `MaceEngine` initializes the required runtimes, registers operations, and sets up the execution environment. During inference, it manages input and output tensors, delegates operations to the appropriate backends, and ensures memory is properly allocated.

The engine can be created using the `CreateMaceEngineFromCode` function, which is generated by the MACE code generator and based on the `mace_engine_factory.h.jinja2` template.

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:52-186](). [mace/python/tools/mace_engine_factory_codegen.py:24-37]().

### Tensor and Workspace

Tensor is the core data structure for storing and manipulating tensors, while Workspace manages tensor allocation and memory.

```mermaid
classDiagram
    class Tensor {
        -shape_
        -buffer_
        -data_format_
        +Resize(shape)
        +data<T>()
        +mutable_data<T>()
        +Map()/UnMap()
    }
    
    class Workspace {
        -tensor_map_
        -tensor_buffer_
        +CreateTensor()
        +GetTensor()
        +LoadModelTensor()
    }
    
    Workspace o-- Tensor : contains and manages
```

* **Tensor**: Stores multidimensional data with methods for resizing, accessing data, and memory mapping operations
* **Workspace**: Manages tensor creation, lookup, and storage; optimizes memory usage by reusing buffers when possible

Sources: [tools/device.py:227-291](). [tools/sh_commands.py:430-437]().

### Runtime System

The Runtime System provides an abstraction layer between the MACE Engine and hardware backends, handling memory allocation and execution delegation.

```mermaid
flowchart TD
    subgraph "Runtime System"
        runtime_base["Runtime Base Class"]
        mem_mgmt["Memory Management"]
        thread_pool["Thread Pool"]
    end
    
    runtime_base --> mem_mgmt
    runtime_base --> thread_pool
    
    runtime_base -.- cpu_runtime["CPU Runtime"]
    runtime_base -.- gpu_runtime["GPU Runtime"]
    runtime_base -.- dsp_runtime["DSP Runtime"]
    runtime_base -.- apu_runtime["APU Runtime"]
```

The Runtime classes abstract hardware-specific operations, providing a unified interface for:
* Memory allocation optimized for specific hardware
* Thread management for CPU-based computation
* Device capabilities querying
* Kernel execution on accelerators

Sources: [tools/device.py:346-415](). [tools/sh_commands.py:200-225]().

## Hardware Backends

MACE supports multiple hardware backends through a modular architecture that allows efficient execution across various devices.

```mermaid
flowchart TD
    subgraph "Hardware Abstraction Layer"
        runtime["Runtime System"] --- device_type["Device Type Selection"]
    end
    
    device_type --- cpu["CPU Backend"]
    device_type --- gpu["GPU Backend"]
    device_type --- dsp["DSP Backend"]
    device_type --- apu["APU Backend"]
    
    subgraph "CPU Runtime"
        cpu --- neon["NEON Optimizations"]
        cpu --- thread_pool["Thread Pool"]
    end
    
    subgraph "GPU Runtime"
        gpu --- opencl["OpenCL"]
        opencl --- kernel_tuner["Kernel Tuner"]
        opencl --- cl_cache["OpenCL Cache"]
    end
    
    subgraph "DSP Runtime"
        dsp --- hexagon["Hexagon NN Library"]
    end
    
    subgraph "APU Runtime"
        apu --- neuron["Neuron Delegate"]
    end
```

Each backend implements specialized versions of operations optimized for the target hardware:

* **CPU Backend**: Uses ARM NEON instructions for vectorized computation and thread pools for parallel execution
* **GPU Backend**: Utilizes OpenCL for GPU acceleration with kernel tuning for optimal performance
* **DSP Backend**: Leverages Qualcomm Hexagon DSP through the Hexagon NN library
* **APU Backend**: Targets dedicated AI accelerators through platform-specific APIs

The device type selection is handled through runtime configuration, allowing the system to choose the appropriate backend based on availability and performance requirements.

Sources: [tools/device.py:139-182](). [tools/sh_commands.py:226-239]().

## Data Flow and Execution

The following diagram illustrates the data flow through the MACE system during model execution:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MaceEngine
    participant Workspace
    participant Runtime
    participant Operation
    participant HW as Hardware Backend
    
    App->>Engine: Create engine with model
    Engine->>Workspace: Initialize workspace
    Engine->>Runtime: Initialize appropriate runtimes
    
    App->>Engine: Run(inputs, outputs)
    Engine->>Workspace: Prepare input/output tensors
    
    loop For each operation in model
        Engine->>Operation: Run operation
        Operation->>Runtime: Request execution
        Runtime->>HW: Execute on target hardware
        HW-->>Runtime: Return results
        Runtime-->>Operation: Complete operation
        Operation-->>Engine: Return status
    end
    
    Engine->>Workspace: Finalize output tensors
    Engine-->>App: Return inference results
```

The execution flow includes these key steps:

1. **Engine Initialization**: The application creates a `MaceEngine` instance with a converted model
2. **Tensor Preparation**: Input tensors are populated with data and output tensors are allocated
3. **Operation Execution**: Each operation in the model graph is executed sequentially
4. **Hardware Delegation**: Operations are delegated to appropriate hardware backends
5. **Result Collection**: Output tensors are populated with inference results

This execution flow is optimized for minimal overhead and efficient memory usage, with options for tuning performance through various configuration parameters.

Sources: [tools/device.py:545-502](). [tools/bazel_adb_run.py:149-226]().

## Build and Deployment System

MACE provides flexible build and deployment options through both Bazel and CMake build systems.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        configs["Config YAML"]
        converter["Converter Tool"]
    end
    
    configs --> converter
    
    subgraph "Build Systems"
        bazel["Bazel Build"]
        cmake["CMake Build"]
    end
    
    converter --> bazel
    converter --> cmake
    
    subgraph "Build Options"
        target_platform["Target Platform\n(Android/iOS/Linux)"]
        target_abi["Target ABI\n(arm64-v8a/armeabi-v7a/host)"]
        runtime_options["Runtime Options\n(CPU/GPU/DSP/APU)"]
        optimizations["Optimizations\n(Quantization/BFloat16/FP16)"]
    end
    
    bazel --> target_platform
    bazel --> target_abi
    bazel --> runtime_options
    bazel --> optimizations
    
    cmake --> target_platform
    cmake --> target_abi
    cmake --> runtime_options
    cmake --> optimizations
    
    subgraph "Deployment Artifacts"
        static_lib["Static Library"]
        dynamic_lib["Dynamic Library"]
        model_data["Model Data Files"]
        compiled_model["Compiled Model Code"]
    end
    
    bazel --> static_lib
    bazel --> dynamic_lib
    bazel --> model_data
    bazel --> compiled_model
    
    cmake --> static_lib
    cmake --> dynamic_lib
    cmake --> model_data
```

The build system supports:

* Multiple target platforms and ABIs
* Configurable runtimes (CPU, GPU, DSP, APU)
* Optimization options (quantization, precision settings)
* Different model formats (file-based or code-embedded)

Both static and dynamic libraries can be produced, with models either embedded in code or loaded from external files, providing flexibility for different deployment scenarios.

Sources: [.gitlab-ci.yml:44-111](). [tools/sh_commands.py:274-371]().

## System Code Organization

The MACE codebase is organized into several key directories:

```mermaid
flowchart TD
    root["MACE"]
    
    root --> mace["mace/"]
    root --> tools["tools/"]
    root --> third_party["third_party/"]
    root --> examples["examples/"]
    
    mace --> core["core/ - Core data structures"]
    mace --> libmace["libmace/ - Library interface"]
    mace --> ops["ops/ - Operation implementations"]
    mace --> runtimes["runtimes/ - Hardware backends"]
    mace --> codegen["codegen/ - Generated code"]
    mace --> public["public/ - Public API headers"]
    
    tools --> converter["converter.py - Model conversion"]
    tools --> python_tools["python/ - Python utilities"]
    tools --> sh_commands["sh_commands.py - Shell utilities"]
    
    third_party --> deps["External dependencies"]
```

The system follows a modular design, with clear separation between:
- Core runtime and data structures
- Operation implementations
- Hardware-specific backends
- Model conversion tools
- Public API interfaces

This organization facilitates maintainability and allows contributors to focus on specific components without affecting the entire system.

Sources: [.gitignore:1-42](). [tools/common.py:1-561]().

## Integration with Applications

Applications can integrate MACE using the following pattern:

```mermaid
flowchart LR
    subgraph "Application"
        app_code["Application Code"]
        mace_api["MACE API"]
    end
    
    subgraph "MACE Library"
        engine_factory["Engine Factory"]
        mace_engine["MaceEngine"]
        runtime["Runtime System"]
    end
    
    app_code --> mace_api
    mace_api --> engine_factory
    engine_factory --> mace_engine
    mace_engine --> runtime
    
    subgraph "Model & Data"
        model_format["Model Format\n(File/Code)"]
        model_data["Model Data\n(File/Code)"]
    end
    
    engine_factory --> model_format
    mace_engine --> model_data
```

The typical integration workflow involves:

1. **Model Conversion**: Convert models using the MACE converter tool
2. **Engine Creation**: Create a `MaceEngine` instance using the factory function
3. **Input/Output Setup**: Prepare input tensors and allocate output tensors
4. **Model Execution**: Run inference on the prepared inputs
5. **Result Processing**: Process the output tensors to obtain inference results

The MACE API provides a clean interface for applications to utilize deep learning models without needing to understand the underlying details of model execution or hardware optimization.

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:15-189](). [tools/sh_commands.py:626-781]().

---

# Page: Supported Platforms and Hardware

# Supported Platforms and Hardware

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
- [mace/libmace/mace_version_script.lds](mace/libmace/mace_version_script.lds)
- [mace/ops/opencl/cl/space_to_depth.cl](mace/ops/opencl/cl/space_to_depth.cl)
- [mace/ops/opencl/image/space_to_depth.h](mace/ops/opencl/image/space_to_depth.h)
- [test/ccbenchmark/mace/ops/space_to_depth_benchmark.cc](test/ccbenchmark/mace/ops/space_to_depth_benchmark.cc)
- [test/ccunit/mace/ops/space_to_depth_test.cc](test/ccunit/mace/ops/space_to_depth_test.cc)

</details>



This page provides a technical overview of the operating systems, hardware backends, processor architectures, and data types supported by MACE (Mobile AI Compute Engine). Understanding these supported environments is essential for deploying machine learning models efficiently across different devices.

## Overview

MACE is designed for mobile and embedded heterogeneous computing, with optimizations for various computing platforms including CPUs, GPUs, DSPs, and dedicated AI accelerators. The framework supports multiple operating systems and hardware architectures to maximize compatibility with different devices.

## Supported Operating Systems

MACE can be deployed on the following operating systems:

| Operating System | Support Level | Notes |
|------------------|--------------|-------|
| Android | Full support | Primary target platform with all runtime options |
| iOS | Full support | CPU and GPU runtimes |
| Linux | Full support | Including embedded ARM Linux devices |
| Windows | Basic support | CPU runtime |

## Hardware Backends (Runtimes)

MACE supports multiple hardware backends, referred to as "runtimes" in the codebase:

| Runtime | Description | Platform Availability |
|---------|-------------|----------------------|
| CPU | General-purpose computing, optimized with NEON instructions for ARM processors | All platforms |
| GPU | OpenCL-based GPU acceleration | Android, iOS, Linux |
| DSP (Hexagon) | Qualcomm Hexagon DSP acceleration | Android (Qualcomm devices) |
| HTA | Hexagon Tensor Accelerator | Android (Qualcomm devices) |
| APU | AI Processing Unit | Android (selected SoCs) |

## Hardware Backend Architecture

```mermaid
graph TD
    subgraph "Runtime System"
        Runtime["Runtime Base Class"] --> CPURuntime["CPU Runtime"]
        Runtime --> OpenCLRuntime["OpenCL Runtime"]
        Runtime --> HexagonRuntime["Hexagon DSP Runtime"]
        Runtime --> ApuRuntime["APU Runtime"]
    end
    
    subgraph "CPU Implementation"
        CPURuntime --> CPUAllocator["CPU Allocator"]
        CPURuntime --> ThreadPool["Thread Pool"]
        CPURuntime --> NeonOps["NEON Optimized Ops"]
    end
    
    subgraph "GPU Implementation"
        OpenCLRuntime --> CLContext["OpenCL Context"]
        OpenCLRuntime --> CLCommandQueue["OpenCL Command Queue"]
        OpenCLRuntime --> CLKernels["OpenCL Kernels"]
        OpenCLRuntime --> CLTuner["OpenCL Tuner"]
    end
    
    subgraph "DSP Implementation"
        HexagonRuntime --> HexagonWrapper["Hexagon Wrapper"]
        HexagonWrapper --> HexagonLib["Hexagon NN Library"]
    end
    
    subgraph "APU Implementation"
        ApuRuntime --> ApuWrapper["APU Wrapper"]
        ApuWrapper --> NeuronDelegateKernel["Neuron Delegate Kernel"]
    end
```

Sources: [mace/libmace/engines/base_engine.h](), [mace/libmace/engines/base_engine.cc]()

## Supported Target ABIs

MACE supports the following Application Binary Interfaces (ABIs):

| ABI | Description | Platforms |
|-----|-------------|-----------|
| armeabi-v7a | 32-bit ARM | Android, Linux |
| arm64-v8a | 64-bit ARM | Android, iOS, Linux |
| arm_linux_gnueabihf | 32-bit ARM Linux with hardware floating-point | Linux |
| aarch64_linux_gnu | 64-bit ARM Linux | Linux |
| host | Host machine architecture (x86_64) | Linux, Windows, macOS (development) |

```mermaid
graph TD
    subgraph "Platforms"
        Android["Android"]
        iOS["iOS"]
        Linux["Linux"]
        Windows["Windows"]
    end
    
    subgraph "ABIs"
        ARMV7["armeabi-v7a"]
        ARM64["arm64-v8a"]
        ARMHF["arm_linux_gnueabihf"]
        AARCH64["aarch64_linux_gnu"]
        Host["host (x86_64)"]
    end
    
    Android --> ARMV7
    Android --> ARM64
    
    iOS --> ARM64
    
    Linux --> ARMHF
    Linux --> AARCH64
    Linux --> Host
    
    Windows --> Host
```

Sources: [docs/user_guide/basic_usage.rst:43-58](), [docs/user_guide/advanced_usage.rst:42-44](), [.travis.yml:10-23]()

## Supported SoCs

MACE works with a wide range of ARM-based SoCs, with particular optimizations for:

- Qualcomm Snapdragon processors (including Hexagon DSP support)
- MediaTek processors
- Pinecone processors
- Other ARM-based chips

For optimal performance, MACE supports tuning GPU kernels for specific SoCs, which can provide 1-10% performance improvement. The target SoC can be specified in the model deployment configuration.

Sources: [README.md:42-44](), [docs/user_guide/advanced_usage.rst:339-370]()

## Data Types and Precision

MACE supports multiple data types across different hardware backends:

| Data Type | Description | Supported Runtimes |
|-----------|-------------|-------------------|
| fp32_fp32 | 32-bit floating point storage and computation | CPU, GPU, DSP, HTA, APU |
| fp16_fp32 | 16-bit floating point storage, 32-bit computation | CPU, GPU, APU |
| bf16_fp32 | Brain floating point storage, 32-bit computation | CPU |
| fp16_fp16 | 16-bit floating point storage and computation | CPU (ARMv8.2+) |
| int8 | 8-bit quantized weights (with fp32 computation) | CPU, GPU |

The data type can be specified in the model deployment configuration with the `data_type` parameter. For weight quantization to int8, the `quantize_large_weights` parameter can be set.

```mermaid
graph TD
    subgraph "Data Type Options"
        FP32["fp32_fp32"]
        FP16["fp16_fp32"]
        BF16["bf16_fp32"]
        FP16_FP16["fp16_fp16"]
        INT8["quantized int8"]
    end
    
    subgraph "Tradeoffs"
        Size["Smaller Size"]
        Accuracy["Higher Accuracy"]
        Speed["Faster Computation"]
        Memory["Lower Memory Usage"]
    end
    
    FP32 --> Accuracy
    FP16 --> Size
    FP16 --> Speed
    BF16 --> Size
    BF16 --> Accuracy
    FP16_FP16 --> Speed
    FP16_FP16 --> Size
    INT8 --> Size
    INT8 --> Memory
```

Sources: [docs/user_guide/advanced_usage.rst:88-90](), [docs/user_guide/advanced_usage.rst:581-602]()

## Runtime-Specific Details and Configurations

### CPU Runtime
- Optimized with NEON instructions
- Supports multithreading via thread pool
- Available on all platforms
- Configure with `--num_threads` and `--cpu_affinity_policy`
- Supported data types: fp32_fp32, fp16_fp32, bf16_fp32, fp16_fp16 (ARMv8.2+)

### GPU (OpenCL) Runtime
- Based on OpenCL standard
- Requires OpenCL-compatible GPU
- Available on Android, iOS, and Linux
- May require fallback mechanism due to vendor-specific OpenCL implementations
- Supports OpenCL kernel tuning for specific SoCs
- Configure with `--gpu_perf_hint` and `--gpu_priority_hint`
- Supported data types: fp32_fp32, fp16_fp32

### DSP (Hexagon) Runtime
- Specific to Qualcomm Snapdragon processors with Hexagon DSP
- Requires the Hexagon NN library
- For Android devices, requires pushing library to device:
  ```sh
  adb push third_party/nnlib/v6x/libhexagon_nn_skel.so /system/vendor/lib/rfsa/adsp/
  ```

### APU Runtime
- For devices with dedicated AI Processing Unit
- Supported data types: fp32_fp32, fp16_fp32

### HTA Runtime
- For Hexagon Tensor Accelerator
- Specific to certain Qualcomm processors

Sources: [docs/user_guide/basic_usage.rst:244-263](), [docs/user_guide/advanced_usage.rst:339-429]()

## Configuration Example

The runtime and platform settings are specified in the model deployment YAML configuration:

```yaml
library_name: example_model
target_abis: [arm64-v8a]
target_socs: [sdm845]  # Optional, for GPU tuning
model_graph_format: file
model_data_format: file
models:
  mobilenet_v1:
    platform: tensorflow
    model_file_path: path/to/model
    subgraphs:
      - input_tensors:
          - input
        input_shapes:
          - 1,224,224,3
        output_tensors:
          - output
        output_shapes:
          - 1,1001
        runtime: gpu  # Options: cpu, gpu, dsp, hta, apu
        data_type: fp16_fp32  # Options vary by runtime
```

Sources: [docs/user_guide/advanced_usage.rst:24-102]()

## Performance Considerations

- **CPU**: Almost all mobile SoCs use ARM-based CPU architecture, providing good compatibility across devices.
- **GPU**: While most GPUs use the OpenCL standard, some SoCs don't fully comply or have low-level GPUs. Implement fallback strategies.
- **DSP**: Only Qualcomm DSP is supported, requiring the Hexagon NN library.
- **Memory Usage**: Use half precision (FP16) or quantization to reduce model size and memory footprint.
- **Optimization**: Platform and hardware-specific optimizations can significantly improve performance.

Sources: [docs/user_guide/basic_usage.rst:246-257](), [docs/user_guide/advanced_usage.rst:577-662]()

## Build System Support

MACE supports build configurations for all the platforms and hardware backends mentioned above. When building a standalone library with Bazel or CMake, you can specify the target platform and runtimes:

```bash
# For Bazel
bash tools/bazel_build_standalone_lib.sh -abi=arm64-v8a -runtimes=cpu,gpu

# For CMake
RUNTIME=GPU QUANTIZE=OFF bash tools/cmake/cmake-build-arm64-v8a.sh
```

Sources: [docs/user_guide/basic_usage.rst:42-59](), [docs/user_guide/basic_usage_cmake.rst:15-28]()

## Cross-Platform Architecture

MACE's architecture enables a unified API across all platforms while leveraging platform-specific hardware optimizations:

```mermaid
graph TD
    subgraph "Application Layer"
        API["MACE API"]
    end
    
    subgraph "Platform Abstraction Layer"
        Engine["MaceEngine"]
        Config["MaceEngineConfig"]
    end
    
    subgraph "Runtime Selection Layer"
        BaseEngine["BaseEngine"]
        RuntimeRegistry["Runtime Registry"]
    end
    
    subgraph "Hardware-Specific Runtimes"
        CPURuntime["CPU Runtime"]
        GPURuntime["GPU Runtime"]
        DSPRuntime["DSP Runtime"]
        HTARuntime["HTA Runtime"]
        APURuntime["APU Runtime"]
    end
    
    API --> Engine
    Engine --> BaseEngine
    Config --> BaseEngine
    BaseEngine --> RuntimeRegistry
    RuntimeRegistry --> CPURuntime
    RuntimeRegistry --> GPURuntime
    RuntimeRegistry --> DSPRuntime
    RuntimeRegistry --> HTARuntime
    RuntimeRegistry --> APURuntime
```

Sources: [mace/libmace/mace_engine.cc](), [mace/libmace/engines/base_engine.cc]()

This architecture enables MACE to support a wide range of platforms and hardware backends while providing a consistent API for application developers.

---

# Page: Model Conversion Pipeline

# Model Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [mace/ops/registry/ops_registry.cc](mace/ops/registry/ops_registry.cc)
- [tools/bazel_adb_run.py](tools/bazel_adb_run.py)
- [tools/common.py](tools/common.py)
- [tools/converter.py](tools/converter.py)
- [tools/device.py](tools/device.py)
- [tools/python/convert.py](tools/python/convert.py)
- [tools/python/quantize/quantize_util.py](tools/python/quantize/quantize_util.py)
- [tools/python/transform/base_converter.py](tools/python/transform/base_converter.py)
- [tools/python/transform/caffe_converter.py](tools/python/transform/caffe_converter.py)
- [tools/python/transform/megengine_converter.py](tools/python/transform/megengine_converter.py)
- [tools/python/transform/onnx_converter.py](tools/python/transform/onnx_converter.py)
- [tools/python/transform/pytorch_converter.py](tools/python/transform/pytorch_converter.py)
- [tools/python/transform/shape_inference.py](tools/python/transform/shape_inference.py)
- [tools/python/transform/tensorflow_converter.py](tools/python/transform/tensorflow_converter.py)
- [tools/python/transform/transformer.py](tools/python/transform/transformer.py)
- [tools/python/utils/config_parser.py](tools/python/utils/config_parser.py)
- [tools/python/validate.py](tools/python/validate.py)
- [tools/sh_commands.py](tools/sh_commands.py)
- [tools/validate.py](tools/validate.py)

</details>



This document describes MACE's model conversion pipeline, which transforms models from popular deep learning frameworks like TensorFlow, Caffe, ONNX, and PyTorch into MACE's internal representation. The pipeline includes model conversion, optimization, and validation to ensure the converted models run efficiently on mobile and embedded devices.

## Overview

The model conversion pipeline is an essential part of MACE's workflow, serving as the bridge between training frameworks and the MACE runtime engine. It processes input models through several stages including parsing configuration, converting model format, optimizing the converted model, and validating the result.

```mermaid
flowchart TD
    subgraph Input
        A["Original Model\n(TensorFlow/Caffe/ONNX/PyTorch)"]
        B["YAML Configuration"]
    end
    
    subgraph "Model Conversion Pipeline"
        C["converter.py"]
        D["Framework-specific Converter"]
        E["Transformer"]
        F["Validation"]
        
        C --> D
        D --> E
        E --> F
    end
    
    subgraph Output
        G["MACE Model (.pb)"]
        H["Model Parameters (.data)"]
        I["Embedded Code (optional)"]
    end
    
    A --> C
    B --> C
    F --> G
    F --> H
    F --> I
```

Sources: [tools/converter.py:1-807](tools/converter.py:1-807), [tools/python/transform/transformer.py:1-170](tools/python/transform/transformer.py:1-170)

## Key Components

### 1. Configuration Processing

The conversion process starts with parsing a YAML configuration file that specifies:
- Input model details (path, checksum, format)
- Input/output tensor specifications
- Target devices and optimizations
- Conversion options like quantization

```mermaid
classDiagram
    class YAMLConfig {
        +library_name: string
        +target_abis: list
        +target_socs: list
        +model_graph_format: string
        +model_data_format: string
        +models: dict
    }
    
    class ModelConfig {
        +platform: string
        +model_file_path: string
        +weight_file_path: string
        +model_sha256_checksum: string
        +subgraphs: dict
        +quantize: bool
        +winograd: int
    }
    
    class SubgraphConfig {
        +input_tensors: list
        +input_shapes: list
        +output_tensors: list
        +output_shapes: list
        +input_data_formats: list
        +output_data_formats: list
    }
    
    YAMLConfig --> ModelConfig: contains
    ModelConfig --> SubgraphConfig: contains
```

Sources: [tools/converter.py:440-779](tools/converter.py:440-779), [tools/python/utils/config_parser.py:1-170](tools/python/utils/config_parser.py:1-170)

### 2. Framework-Specific Converters

MACE provides specialized converters for different deep learning frameworks:

| Framework | Converter Implementation | Source File |
|-----------|--------------------------|-------------|
| TensorFlow | `TensorflowConverter` | tensorflow_converter.py |
| ONNX | `OnnxConverter` | onnx_converter.py |
| Caffe | `CaffeConverter` | caffe_converter.py |
| PyTorch | `PytorchConverter` | pytorch_converter.py |

Each converter is responsible for:
1. Loading the model from its native format
2. Extracting the model's graph structure, operations, and parameters
3. Converting to MACE's internal representation (NetDef protobuf)

Sources: [tools/python/transform/tensorflow_converter.py:158-231](tools/python/transform/tensorflow_converter.py:158-231), [tools/python/transform/onnx_converter.py:291-435](tools/python/transform/onnx_converter.py:291-435), [tools/python/transform/caffe_converter.py:94-125](tools/python/transform/caffe_converter.py:94-125), [tools/python/transform/pytorch_converter.py:67-76](tools/python/transform/pytorch_converter.py:67-76)

### 3. Transformer System

The Transformer is a key component that applies a series of optimizations and transformations to the converted model. It works by iteratively applying transformation rules until no further changes can be made.

```mermaid
flowchart TD
    subgraph "Transformer Pipeline"
        A["Input Model\n(MACE NetDef)"]
        B["Construct Op Graph"]
        C["Apply Transformer Rules"]
        D["Optimized Model"]
        
        A --> B
        B --> C
        C -->|Apply until no changes| C
        C --> D
    end
    
    subgraph "Transformer Rules"
        TR1["Remove Useless Ops"]
        TR2["Fold BatchNorm"]
        TR3["Transpose Filters"]
        TR4["Quantize Nodes"]
        TR5["..."]
    end
    
    C --> TR1
    C --> TR2
    C --> TR3
    C --> TR4
    C --> TR5
```

Major transformation rules include:
- Operator fusion (e.g., Conv + BatchNorm → Conv with adjusted weights)
- Layout transformations for different devices
- General graph optimizations (eliminate identity ops, fold reshapes)
- Quantization for reduced model size and faster inference
- Memory optimizations

Sources: [tools/python/transform/transformer.py:45-178](tools/python/transform/transformer.py:45-178), [tools/python/transform/base_converter.py:342-402](tools/python/transform/base_converter.py:342-402)

### 4. Model Output Formats

The model conversion pipeline can output models in different formats:

1. **File format**: 
   - Model structure stored in a `.pb` file (Protocol Buffer)
   - Model weights stored in a separate `.data` file

2. **Code format**:
   - Model structure and/or weights embedded directly in C++ code
   - Useful for compilation directly into the application binary

The selection between these formats is controlled by the configuration options `model_graph_format` and `model_data_format`.

Sources: [tools/converter.py:493-514](tools/converter.py:493-514), [tools/python/convert.py:98-114](tools/python/convert.py:98-114)

### 5. Validation System

The pipeline includes a validation mechanism to ensure the converted model produces results similar to the original model:

```mermaid
flowchart LR
    A["Generate Test Inputs"] --> B["Run Original Model"]
    A --> C["Run Converted Model"]
    B --> D["Original Output"]
    C --> E["MACE Output"]
    D --> F["Compare Outputs"]
    E --> F
    F --> G["Calculate Similarity"]
    G --> H{"Validation Passes?"}
    H -->|Yes| I["Conversion Success"]
    H -->|No| J["Conversion Failure"]
```

The validation system:
1. Generates random or predefined input data
2. Runs both the original and converted models with the same inputs
3. Compares the outputs using similarity metrics
4. Reports success if the similarity exceeds a threshold

Sources: [tools/validate.py:1-136](tools/validate.py:1-136), [tools/sh_commands.py:628-781](tools/sh_commands.py:628-781)

## Conversion Process Flow

The full conversion process can be broken down into these sequential steps:

```mermaid
flowchart TD
    A["Parse YAML Config"] --> B["Format Model Config"]
    B --> C["Download Model Files"]
    C --> D["Select Framework-specific Converter"]
    D --> E["Convert to MACE NetDef"]
    E --> F["Apply Transformations"]
    F --> G["Generate Output Files"]
    G --> H["Validate Conversion"]
    
    subgraph "Framework Conversion"
        D1["TensorFlow Converter"]
        D2["ONNX Converter"]
        D3["Caffe Converter"]
        D4["PyTorch Converter"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: [tools/converter.py:799-813](tools/converter.py:799-813), [tools/python/convert.py:70-115](tools/python/convert.py:70-115)

## Class Structure

The key classes in the model conversion pipeline and their relationships:

```mermaid
classDiagram
    class ConverterInterface {
        +run()
    }
    
    class Transformer {
        -_registered_transformers: dict
        -_model: NetDef
        -_op_converters: dict
        +run()
        -transform_fake_quantize()
        -remove_useless_op()
        -fold_batchnorm()
        -quantize_nodes()
        -...()
    }
    
    class TensorflowConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class OnnxConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class CaffeConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class PytorchConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    ConverterInterface <|-- Transformer
    ConverterInterface <|-- TensorflowConverter
    ConverterInterface <|-- OnnxConverter
    ConverterInterface <|-- CaffeConverter
    ConverterInterface <|-- PytorchConverter
```

Sources: [tools/python/transform/base_converter.py:404-491](tools/python/transform/base_converter.py:404-491), [tools/python/transform/transformer.py:45-147](tools/python/transform/transformer.py:45-147), [tools/python/transform/tensorflow_converter.py:158-278](tools/python/transform/tensorflow_converter.py:158-278), [tools/python/transform/onnx_converter.py:291-451](tools/python/transform/onnx_converter.py:291-451)

## Practical Usage

To run model conversion with the MACE converter, you typically use the `converter.py` script as follows:

1. Create a YAML configuration file defining your model and conversion parameters
2. Run the converter with the configuration:
   ```bash
   python tools/converter.py convert --config=<path_to_yaml_config>
   ```
3. Optionally run validation to ensure the converted model is correct:
   ```bash
   python tools/converter.py run --config=<path_to_yaml_config> --validate
   ```

Common conversion parameters include:
- `--target_abis`: Target ABIs (e.g., armeabi-v7a, arm64-v8a)
- `--model_graph_format`: Format of model structure output (file or code)
- `--model_data_format`: Format of model data output (file or code)
- `--target_socs`: Target system-on-chips for optimization

Sources: [tools/converter.py:1-40](tools/converter.py:1-40), [.gitlab-ci.yml:165-173](/.gitlab-ci.yml:165-173)

## Quantization in Model Conversion

MACE supports model quantization to reduce model size and improve inference speed:

1. **Quantization Types**:
   - Post-training quantization (default)
   - Quantize-aware training (with fake quantization ops in the source model)

2. **Quantization Process**:
   - Analyze tensor value ranges
   - Convert from floating-point to fixed-point representation
   - Apply scaling factors during inference

The quantization process is integrated into the transformer and can be enabled through the configuration.

Sources: [tools/python/quantize/quantize_util.py:25-102](tools/python/quantize/quantize_util.py:25-102), [tools/python/transform/transformer.py:104-105](tools/python/transform/transformer.py:104-105)

## Conclusion

The Model Conversion Pipeline is a critical component that enables MACE to support models from various deep learning frameworks. It provides a comprehensive set of transformations and optimizations to ensure the models run efficiently on mobile and embedded devices. Understanding this pipeline is essential for effectively deploying models to MACE's runtime system.

For more information about using the converted models at runtime, see the Core Runtime System section.

---

# Page: Transformer and Optimization

# Transformer and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/ops/registry/ops_registry.cc](mace/ops/registry/ops_registry.cc)
- [repository/git/git_configure.bzl](repository/git/git_configure.bzl)
- [repository/opencl-kernel/opencl_kernel_configure.bzl](repository/opencl-kernel/opencl_kernel_configure.bzl)
- [tools/python/convert.py](tools/python/convert.py)
- [tools/python/quantize/quantize_util.py](tools/python/quantize/quantize_util.py)
- [tools/python/transform/base_converter.py](tools/python/transform/base_converter.py)
- [tools/python/transform/caffe_converter.py](tools/python/transform/caffe_converter.py)
- [tools/python/transform/megengine_converter.py](tools/python/transform/megengine_converter.py)
- [tools/python/transform/onnx_converter.py](tools/python/transform/onnx_converter.py)
- [tools/python/transform/pytorch_converter.py](tools/python/transform/pytorch_converter.py)
- [tools/python/transform/shape_inference.py](tools/python/transform/shape_inference.py)
- [tools/python/transform/tensorflow_converter.py](tools/python/transform/tensorflow_converter.py)
- [tools/python/transform/transformer.py](tools/python/transform/transformer.py)
- [tools/python/utils/config_parser.py](tools/python/utils/config_parser.py)
- [tools/python/validate.py](tools/python/validate.py)
- [tools/validate.py](tools/validate.py)

</details>



## Purpose and Overview

The Transformer component in MACE (Mobile AI Compute Engine) is responsible for converting neural network models from their initial representation into an optimized form suitable for efficient execution on mobile and embedded devices. It applies a series of transformation rules that improve performance, reduce memory usage, and enable quantization while preserving model accuracy.

This document explains the architecture, process, and techniques used by the Transformer to optimize models for deployment. For information about creating engines from the optimized models, see [Creating Engine from Models](#2.2).

## Transformer Architecture

The Transformer acts as a critical component in MACE's model conversion pipeline, sitting between the initial model conversion (from frameworks like TensorFlow, Caffe, ONNX, etc.) and the final backend-specific optimization.

```mermaid
flowchart TD
    subgraph "Model Conversion Pipeline"
        A["Input Model (TF/Caffe/ONNX/PyTorch)"] --> B["Framework-Specific Converter"]
        B --> C["MACE Internal Representation"]
        C --> D["Transformer"]
        D --> E["Optimized Model"]
        E --> F["Backend-specific Conversion (CPU/GPU/DSP/APU)"]
        F --> G["Final Deployment Model"]
    end
    
    subgraph "Transformer Components"
        D --> D1["Graph Structure Optimization"]
        D --> D2["Operator Fusion"]
        D --> D3["Data Format Transformation"]
        D --> D4["Quantization"]
    end
```

The Transformer operates on a common internal representation of neural network models defined by the MACE protocol buffer format. This representation consists of operators, tensors, and their connections.

Sources: [tools/python/transform/transformer.py:44-151](tools/python/transform/transformer.py:44-151), [tools/python/convert.py:237-238](tools/python/convert.py:237-238)

## Transformation Process

The Transformer applies a series of transformation rules iteratively until no further changes can be made. Each rule is designed to optimize a specific aspect of the model. The transformation process follows a systematic approach:

```mermaid
sequenceDiagram
    participant Model as "Model Graph"
    participant Transformer
    participant Rules as "Transformation Rules"
    
    Transformer->>Model: Initialize
    loop For each rule in transformer_option
        Transformer->>Rules: Get rule
        Rules-->>Transformer: Return rule function
        loop Until no change
            Transformer->>Model: Construct ops and consumers map
            Transformer->>Model: Apply rule
            Model-->>Transformer: Return if changed
        end
    end
    Transformer->>Model: Return optimized model
```

The key steps in the process are:

1. **Rule Selection**: The Transformer iterates through a predefined list of transformation rules.
2. **Graph Analysis**: For each rule, the Transformer constructs a mapping of operations and their consumers.
3. **Rule Application**: The rule is applied to the graph, making changes where applicable.
4. **Iteration**: If the rule made changes, steps 2-3 are repeated until the rule can no longer make changes.
5. **Next Rule**: The Transformer moves to the next rule and repeats the process.

This iterative approach ensures that all possible optimizations are applied.

Sources: [tools/python/transform/transformer.py:170-178](tools/python/transform/transformer.py:170-178), [tools/python/transform/base_converter.py:661-745](tools/python/transform/base_converter.py:661-745)

## Registered Transformers

The Transformer's power comes from its extensive set of registered transformation functions. Each function implements a specific optimization technique.

```mermaid
classDiagram
    class Transformer {
        +_registered_transformers: dict
        +_ops: dict
        +_consumers: dict
        +_producer: dict
        +_quantize_activation_info: dict
        +run()
        +construct_ops_and_consumers()
        +remove_useless_op()
        +fold_batchnorm()
        +fold_activation()
        +transform_fake_quantize()
        +fold_conv_and_bn()
        +quantize_nodes()
        +transpose_data_format()
        ... (other transformation methods)
    }
    
    note for Transformer "Applies transformation rules to\noptimize neural networks"
```

The Transformer class maintains a dictionary of transformation rules mapped to their implementation functions:

| Rule Key | Purpose |
|----------|---------|
| REMOVE_USELESS_OP | Eliminates redundant operations like Identity and no-effect Reshape |
| FOLD_BATCHNORM | Merges BatchNorm parameters into preceding operations |
| FOLD_CONV_AND_BN | Folds BatchNorm into Conv2D operations |
| FOLD_ACTIVATION | Combines activation functions with preceding operations |
| TRANSPOSE_FILTERS | Rearranges filter weights to match target format |
| QUANTIZE_NODES | Applies quantization to operations |
| QUANTIZE_WEIGHTS | Quantizes weight tensors |
| TRANSFORM_MATMUL_TO_FC | Converts matrix multiplication to fully connected ops |
| UPDATE_DATA_FORMAT | Ensures consistent data format across operations |
| SORT_BY_EXECUTION | Orders operations for optimal execution |

Sources: [tools/python/transform/transformer.py:54-151](tools/python/transform/transformer.py:54-151), [tools/python/transform/base_converter.py:342-402](tools/python/transform/base_converter.py:342-402)

## Transformation Rules

Transformation rules can be categorized into several groups based on their optimization purpose.

### Graph Structure Optimization

These rules optimize the overall graph structure:

1. **Remove Useless Operations**: Eliminates Identity operations and redundant Reshape operations that don't change tensor shapes
   ```python
   # Example: Removing Identity op
   if op.type == 'Identity':
       print("Remove useless op: %s(%s)" % (op.name, op.type))
       self.safe_remove_node(op, self._producer.get(op.input[0], None))
   ```

2. **Transform Global Pooling**: Converts global pooling to normal pooling with kernel size matching the input dimensions

3. **Transform MatMul to FC**: Converts matrix multiplication operations to fully connected operations, which often have more optimized implementations

4. **Sort by Execution**: Reorders operations based on their execution dependencies to improve cache locality and memory usage

Sources: [tools/python/transform/transformer.py:414-447](tools/python/transform/transformer.py:414-447), [tools/python/transform/transformer.py:461-477](tools/python/transform/transformer.py:461-477)

### Operator Fusion

These rules combine multiple operations to reduce computational overhead:

1. **Fold BatchNorm**: Merges batch normalization parameters into the preceding operation
   ```python
   # Example: Folding batchnorm
   if consumer_op.type == MaceOp.BatchNorm.name:
       print("Fold batchnorm: %s(%s)" % (op.name, op.type))
       consumer_op.type = MaceOp.BatchNorm.name
       consumer_op.input[:] = [op.input[0], op.input[1], consumer_op.input[1]]
   ```

2. **Fold Conv and BN**: Folds batch normalization into convolution operations by adjusting convolution weights and biases

3. **Fold Activation**: Combines activation functions with preceding operations to eliminate separate activation computations

4. **Fold Squared Difference Mean**: Optimizes common pattern of computing mean squared difference

Sources: [tools/python/transform/transformer.py:479-508](tools/python/transform/transformer.py:479-508), [tools/python/transform/transformer.py:759-820](tools/python/transform/transformer.py:759-820), [tools/python/transform/transformer.py:510-542](tools/python/transform/transformer.py:510-542)

### Data Format Transformation

These rules handle data format conversions and optimizations:

1. **Transpose Filters**: Reorders filter weights to match the expected data format of the target hardware
   ```python
   # Example: Transpose filter from HWIO to OIHW
   if filter_format == DataFormat.HWIO:
       filter_tensor = np.reshape(filter_tensor, filter_shape)
       filter_tensor = np.transpose(filter_tensor, [3, 2, 0, 1])
   ```

2. **Update Data Format**: Ensures that operations have the correct data format information

3. **Transpose Data Format**: Converts between different data formats (NHWC/NCHW) based on target requirements

4. **Transpose Shape Tensor**: Handles tensors containing shape information when changing data formats

Sources: [tools/python/transform/base_converter.py:720-723](tools/python/transform/base_converter.py:720-723), [tools/python/transform/transformer.py:278-283](tools/python/transform/transformer.py:278-283)

### Quantization

These rules enable and optimize quantized execution:

1. **Transform Fake Quantize**: Processes fake quantization operations inserted during training

2. **Quantize Nodes**: Applies quantization to operations, converting from floating point to fixed point
   ```python
   # Example: Node quantization
   if tensor_name in self._quantize_activation_info:
       max_value = float(tensor_max)
       min_value = float(tensor_min)
       quantize_info = op.quantize_info.add()
       quantize_info.name = tensor_name
       quantize_info.scale = scale
       quantize_info.zero_point = zero
       quantize_info.minval = min_value
       quantize_info.maxval = max_value
   ```

3. **Quantize Weights**: Converts weights from floating point to fixed point to reduce memory usage and computation

4. **Add Quantize Tensor Range**: Records the range information required for proper quantization

Sources: [tools/python/transform/transformer.py:104-107](tools/python/transform/transformer.py:104-107), [tools/python/quantize/quantize_util.py:74-148](tools/python/quantize/quantize_util.py:74-148)

## Key Optimization Techniques

### BatchNorm Folding

BatchNorm folding is a critical optimization that combines batch normalization parameters into the weights and biases of preceding operations. For a convolution followed by batch normalization:

```mermaid
flowchart LR
    A["Conv2D\nW, B"] --> B["BatchNorm\nScale, Offset"]
    
    subgraph "After Folding"
    C["Conv2D\nW' = W * Scale\nB' = B * Scale + Offset"]
    end
    
    B -.- C
```

The transformation computes:
- New weights: W' = W * Scale
- New bias: B' = B * Scale + Offset

This eliminates the separate batch normalization computation during inference, reducing both computation and memory requirements.

Sources: [tools/python/transform/transformer.py:759-820](tools/python/transform/transformer.py:759-820)

### Activation Folding

Activation folding combines activation functions with preceding operations when possible:

```mermaid
flowchart LR
    A["Conv2D or FC"] --> B["ReLU, Sigmoid, etc."]
    
    subgraph "After Folding"
    C["Conv2D or FC with\nintegrated activation"]
    end
    
    B -.- C
```

This optimization eliminates separate activation computation passes and reduces memory transfers. The most common case is folding ReLU activation into convolution, fully connected, or elementwise operations.

Sources: [tools/python/transform/transformer.py:686-701](tools/python/transform/transformer.py:686-701)

### Transposition and Layout Optimization

MACE handles data format differences between various frameworks by optimizing tensor layouts for the target device:

```mermaid
flowchart LR
    A["Original Layout\n(NHWC/NCHW)"] --> B["Transpose\nOperations"]
    B --> C["Target Layout\n(For Device)"]
    
    subgraph "Layout Transformations"
    D["NHWC ↔ NCHW\nHWIO ↔ OIHW"]
    end
    
    C -.- D
```

The framework supports:
- Converting between NHWC (TensorFlow/Keras) and NCHW (MACE internal/Caffe/ONNX) formats
- Transposing filter weights to match expected hardware layouts
- Reshaping weights for better memory access patterns

Sources: [tools/python/transform/base_converter.py:209-223](tools/python/transform/base_converter.py:209-223), [tools/python/validate.py:145-167](tools/python/validate.py:145-167)

### Quantization Optimization

Quantization reduces precision requirements by converting floating-point operations to fixed-point or integer operations:

```mermaid
flowchart TD
    subgraph "Quantization Process"
        A["Float32 Tensors"] --> B["Calculate Range\n(min, max)"]
        B --> C["Compute Scale & Zero-point"]
        C --> D["Convert to INT8/UINT8"]
    end
    
    subgraph "Dequantization"
        D --> E["INT8/UINT8 Values"]
        E --> F["Float = Scale * (int - Zero)"]
        F --> G["Float32 Output"]
    end
```

MACE supports:
- Per-tensor or per-channel quantization
- Symmetric or asymmetric quantization
- Integration with operations like ReLU during quantization
- Special handling for large weight tensors

Sources: [tools/python/quantize/quantize_util.py:74-279](tools/python/quantize/quantize_util.py:74-279)

## Validation and Verification

To ensure that transformations maintain model accuracy, MACE validates outputs after transformation:

```mermaid
flowchart LR
    subgraph "Validation Process"
        A["Original\nModel"] --> B["Original\nOutput"]
        C["Transformed\nModel"] --> D["Transformed\nOutput"]
        B --> E["Compare\nOutputs"]
        D --> E
        E --> F["Compute Metrics\n- Similarity\n- SQNR\n- Pixel Accuracy"]
        F --> G{"Meet\nThreshold?"}
        G -->|Yes| H["PASS"]
        G -->|No| I["FAIL"]
    end
```

Key validation metrics include:
1. **Cosine Similarity**: Measures the cosine of the angle between original and transformed outputs
2. **SQNR (Signal-to-Quantization-Noise Ratio)**: Measures the ratio of signal power to quantization noise
3. **Pixel Accuracy**: For classification models, checks if the highest probability class remains the same

These metrics ensure that optimizations don't significantly alter the model's behavior.

Sources: [tools/python/validate.py:61-136](tools/python/validate.py:61-136)

## Conclusion

The MACE Transformer and optimization system serves as a critical component that automatically improves neural network model performance for mobile and embedded deployments. Through its comprehensive set of transformation rules and optimization techniques, it addresses key challenges such as:

1. Reducing computational complexity through operation fusion and graph simplification
2. Minimizing memory usage and transfers through layout optimization
3. Enabling efficient execution on resource-constrained devices through quantization

These optimizations allow complex deep learning models to run efficiently on mobile phones, IoT devices, and other embedded systems with limited computational resources.

Sources: [tools/python/transform/transformer.py](tools/python/transform/transformer.py), [tools/python/transform/base_converter.py](tools/python/transform/base_converter.py)

---

# Page: Creating Engine from Models

# Creating Engine from Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/libmace/mace_version_script.lds](mace/libmace/mace_version_script.lds)
- [mace/python/tools/mace_engine_factory.h.jinja2](mace/python/tools/mace_engine_factory.h.jinja2)
- [mace/python/tools/mace_engine_factory_codegen.py](mace/python/tools/mace_engine_factory_codegen.py)

</details>



This document explains how to create and initialize MaceEngine instances from converted models in MACE (Mobile AI Compute Engine). MaceEngine is the central runtime component that executes models on the target device. For information about the model conversion process itself, see [Model Conversion Pipeline](#2).

## Overview

After converting models from frameworks like TensorFlow, Caffe, or ONNX to MACE's internal format, you need to create a MaceEngine instance to run these models. MACE provides multiple ways to create engine instances based on how the model is stored and packaged.

```mermaid
flowchart LR
    subgraph "Models"
        A["Converted Model"]
        B["Model embedded in code"]
        C["Model in protobuf format"]
        A --> B
        A --> C
    end
    
    subgraph "Engine Creation"
        D["CreateMaceEngineFromCode()"]
        E["CreateMaceEngineFromProto()"]
        B --> D
        C --> E
    end
    
    D --> F["MaceEngine"]
    E --> F
    
    F --> G["Run()"]
```

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:52-186](). [mace/libmace/mace_version_script.lds:3-7]()

## MaceEngine Factory Methods

MACE provides two primary factory methods for creating engine instances:

1. **Creating engine from code**: Used when models are embedded in the application code
2. **Creating engine from protobuf**: Used when models are stored in protobuf files

### Creating Engine from Code

The `CreateMaceEngineFromCode` function creates a MaceEngine instance from a model embedded in code. This is typically used for models that are compiled into the application.

```mermaid
classDiagram
    class CreateMaceEngineFromCode {
        +MaceStatus CreateMaceEngineFromCode(model_name, model_weights_data, model_weights_data_size, input_nodes, output_nodes, config, engine, model_data_unused, tutor, fake_warmup)
    }
    
    class MaceEngine {
        +Init(multi_net_def, input_nodes, output_nodes, model_data, model_size, model_data_unused, tutor, fake_warmup)
        +Run(inputs, outputs)
    }
    
    class MultiNetDef {
        +NetDef nets
    }
    
    CreateMaceEngineFromCode --> MaceEngine : creates
    MaceEngine --> MultiNetDef : uses
```

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:138-186]()

The function takes the following parameters:

- `model_name`: Name of the model to use (must match a compiled model name)
- `model_weights_data`: Model weights data buffer
- `model_weights_data_size`: Size of the weights data buffer
- `input_nodes`: Names of the input nodes
- `output_nodes`: Names of the output nodes
- `config`: MaceEngine configuration
- `engine`: Output parameter for the created engine
- `model_data_unused`: Optional flag indicating if the model data is no longer needed
- `tutor`: Optional existing engine to share runtime resources with
- `fake_warmup`: Flag for skipping actual computation during warmup

There is also a deprecated version that uses a file path for model data instead of a data buffer.

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:72-114]()

### Internal Model Access Functions

For models embedded in code, MACE generates model-specific namespaces with access functions:

- `LoadModelData()`: Returns a pointer to the model data
- `GetModelSize()`: Returns the size of the model data
- `CreateMultiNet()`: Creates a MultiNetDef object containing the model graph
- `ModelName()`, `ModelChecksum()`, `ModelBuildTime()`, `ModelBuildOptions()`: Return model metadata

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:28-41]()

## Engine Initialization Process

When a MaceEngine is created, the following initialization steps occur:

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "MaceEngineFactory"
    participant Engine as "MaceEngine"
    participant MultiNet as "MultiNetDef"
    
    Client->>Factory: CreateMaceEngineFromCode(model_name, ...)
    Factory->>Factory: Look up model_name in model_name_map
    Factory->>MultiNet: CreateMultiNet()
    Factory->>Engine: new MaceEngine(config)
    
    alt embed_model_data is true
        Factory->>Factory: LoadModelData()
        Factory->>Factory: GetModelSize()
        Factory->>Engine: Init(multi_net_def, input_nodes, output_nodes, model_data, model_size, ...)
    else
        Factory->>Engine: Init(multi_net_def, input_nodes, output_nodes, model_weights_data, model_weights_data_size, ...)
    end
    
    Factory->>Client: Return engine
```

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:148-186]()

## Code Generation for Engine Factory

MACE uses code generation to create the engine factory code. The `mace_engine_factory_codegen.py` script generates the `mace_engine_factory.h` file from a Jinja2 template:

```mermaid
flowchart LR
    A["mace_engine_factory.h.jinja2"]
    B["Model Tags List"]
    C["embed_model_data Flag"]
    D["mace_engine_factory_codegen.py"]
    
    A --> D
    B --> D
    C --> D
    D --> E["mace_engine_factory.h"]
```

The generated code includes a map between model names and indices, which is used to select the correct model when creating an engine.

Sources: [mace/python/tools/mace_engine_factory_codegen.py:24-37]()

## Using the MaceEngine

After creating a MaceEngine instance, you can use it to run inference:

1. Create input tensors (MaceTensor objects)
2. Create output tensors
3. Call the engine's `Run()` method with the input and output tensors
4. Process the results from the output tensors

## Practical Example

Here's a simplified example of creating and using a MaceEngine from embedded code:

```cpp
// Configure the engine
MaceEngineConfig config;
config.SetCPUThreadPolicy(2, CPUAffinityPolicy::AFFINITY_BIG_ONLY);

// Input and output nodes
std::vector<std::string> input_names = {"input"};
std::vector<std::string> output_names = {"output"};

// Create the engine
std::shared_ptr<MaceEngine> engine;
MaceStatus status = CreateMaceEngineFromCode(
    "mobilenet_v1",     // model name
    nullptr,            // use embedded model data
    0,                  // model data size not needed
    input_names,        // input node names
    output_names,       // output node names
    config,             // engine config
    &engine             // output engine
);

// Check creation status
if (status != MaceStatus::MACE_SUCCESS) {
    // Handle error
}

// Use the engine for inference...
```

## Engine Sharing Between Models

MACE allows sharing runtime resources between multiple models using the `tutor` parameter. When a new engine is created with a tutor, it uses the tutor's runtime, reducing memory usage when running multiple models sequentially.

```mermaid
flowchart TB
    subgraph "Engine Creation"
        direction LR
        A["Model A"] --> B["MaceEngine A"]
        C["Model B"] --> D["CreateMaceEngineFromCode(tutor=Engine A)"]
        D --> E["MaceEngine B"]
    end
    
    subgraph "Runtime Resources"
        F["CPU Runtime"]
        G["GPU Runtime"]
        H["Memory Resources"]
    end
    
    B --> F
    B --> G
    B --> H
    E -.-> F
    E -.-> G
    E -.-> H
```

Sources: [mace/python/tools/mace_engine_factory.h.jinja2:65-69](), [mace/python/tools/mace_engine_factory.h.jinja2:130-134]()

## Symbol Exports

The MACE library exports symbols related to engine creation and management, including:

- `MaceEngine*`: All MaceEngine-related symbols
- `MaceEngineConfig*`: Configuration symbols
- `CreateMaceEngineFromProto*`: Function for creating engines from protobuf

Sources: [mace/libmace/mace_version_script.lds:3-7]()

## Conclusion

Creating a MaceEngine from models is a key step in deploying machine learning models with MACE. The engine is responsible for executing the model on the target hardware and provides a clean interface for applications to perform inference.

---

# Page: Core Runtime System

# Core Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/tensor.h](mace/core/tensor.h)
- [mace/core/workspace.cc](mace/core/workspace.cc)
- [mace/core/workspace.h](mace/core/workspace.h)
- [mace/utils/rwlock.h](mace/utils/rwlock.h)

</details>



The Core Runtime System is the central execution framework of MACE (Mobile AI Compute Engine). It provides the fundamental components for efficient model execution on various hardware platforms, including tensor management, memory allocation, and operation delegation.

This page focuses on the internal architecture of the runtime system. For information about hardware-specific backends, see [Hardware Backends](#5), and for operation implementations, see [Operations Library](#4).

## Core Components Architecture

The MACE Core Runtime System consists of several key components that work together to execute neural network models efficiently:

```mermaid
classDiagram
    class MaceEngine {
        +Run(inputs, outputs)
        +Init(net_def, inputs, outputs, config)
    }
    
    class Tensor {
        -shape_
        -buffer_
        -data_format_
        +Resize(shape)
        +data<T>()
        +mutable_data<T>()
        +Map()/UnMap()
    }
    
    class Workspace {
        -tensor_map_
        -tensor_buffer_
        +CreateTensor()
        +GetTensor()
        +LoadModelTensor()
    }
    
    class Runtime {
        +Init()
        +AllocateBufferForTensor()
    }
    
    class Operation {
        +Run(context)
    }
    
    MaceEngine --> Workspace : manages
    MaceEngine --> Runtime : utilizes
    MaceEngine --> Operation : executes
    Workspace o-- Tensor : contains
    Runtime --> Tensor : allocates memory for
    Operation --> Tensor : operates on
```

Sources: [mace/core/tensor.h:103-264](), [mace/core/workspace.h:32-88]()

The core components form a layered architecture:

1. **MaceEngine**: The central component that orchestrates the entire execution flow
2. **Workspace**: Manages tensors and their memory
3. **Tensor**: Represents data with shape, type, and memory buffer
4. **Runtime**: Abstracts hardware-specific memory allocation and execution
5. **Operation**: Implements specific neural network operations

## Tensor System

Tensor is the fundamental data structure in MACE, representing multi-dimensional arrays with specific data types.

```mermaid
classDiagram
    class Tensor {
        -shape_ : vector<index_t>
        -runtime_ : Runtime*
        -buffer_ : shared_ptr<Buffer>
        -unused_ : bool
        -name_ : string
        -is_weight_ : bool
        -scale_ : float
        -zero_point_ : int32_t
        -data_format_ : DataFormat
        +Resize(shape) : MaceStatus
        +data<T>() : const T*
        +mutable_data<T>() : T*
        +Map()/UnMap()
    }
    
    class Buffer {
        -mem_type_ : MemoryType
        -dtype_ : DataType
    }
    
    class MappingGuard {
        -tensor_ : const Tensor*
        +MappingGuard(tensor, wait_for_finish)
        +~MappingGuard()
    }
    
    Tensor *-- Buffer : contains
    MappingGuard --> Tensor : maps/unmaps
```

Sources: [mace/core/tensor.h:103-264]()

Key features of the Tensor system:

- **Multiple Data Types**: Supports various types including float, uint8_t, int32_t, and half precision
- **Memory Mapping**: Provides Map/UnMap mechanisms for hardware-specific memory access
- **Shape Management**: Efficient resizing and reshaping operations
- **Quantization Support**: Stores scale and zero_point for quantized operations
- **MappingGuard**: RAII pattern to ensure proper mapping/unmapping of tensors

The Tensor class implements methods for:

1. **Data Access**: Typed access through `data<T>()` and `mutable_data<T>()`
2. **Memory Management**: Allocation and reuse through `Resize()` and `ReuseTensorBuffer()`
3. **Hardware Interface**: Mapping between host and device memory

## Workspace Management

The Workspace manages all tensors used during model execution, providing a unified interface for tensor creation, access, and memory management.

```mermaid
flowchart TD
    subgraph "Workspace"
        TensorMap["tensor_map_<br>std::map<string, unique_ptr<Tensor>>"]
        TensorBuffer["tensor_buffer_<br>unique_ptr<Buffer>"]
        
        CreateTensor["CreateTensor()"] --> TensorMap
        GetTensor["GetTensor()"] --> TensorMap
        LoadModelTensor["LoadModelTensor()"] --> TensorMap
        LoadModelTensor --> TensorBuffer
    end
    
    NetDef["NetDef"] --> LoadModelTensor
    ModelData["model_data (weights)"] --> LoadModelTensor
    
    TensorMap --> InferenceProcess["Inference Process"]
```

Sources: [mace/core/workspace.h:32-88](), [mace/core/workspace.cc:47-307]()

The Workspace provides several key functions:

1. **Tensor Management**:
   - `CreateTensor()`: Creates a new tensor with specified properties
   - `GetTensor()`: Retrieves tensors by name
   - `HasTensor()`: Checks if a tensor exists

2. **Model Loading**:
   - `LoadModelTensor()`: Loads model weights into tensors
   - Handles different memory layouts and data types

3. **Memory Optimization**:
   - `RemoveUnusedBuffer()`: Releases memory for unused tensors
   - `RemoveAndReloadBuffer()`: Reloads tensors with optimized memory layout

## Memory Management

MACE implements an efficient memory management system to optimize performance across different hardware platforms.

```mermaid
flowchart TD
    subgraph "Memory Management Flow"
        CreateTensor["CreateTensor()"] --> AllocateBuffer["Runtime::AllocateBufferForTensor()"]
        AllocateBuffer --> MemoryTypes["Memory Types:<br>CPU/GPU/DSP/APU"]
        
        LoadModel["LoadModelTensor()"] --> SliceBuffer["MakeSliceBuffer()"]
        SliceBuffer --> |"diffused_buffer=false"| SharedMemory["Shared Memory<br>(Zero-copy for weights)"]
        SliceBuffer --> |"diffused_buffer=true"| CopyWeights["Copy Weights<br>to Individual Tensors"]
        
        ResizeTensor["Tensor::Resize()"] --> ReallocateIfNeeded["Reallocate Buffer<br>if Needed"]
    end
```

Sources: [mace/core/workspace.cc:102-202](), [mace/core/tensor.h:199-206]()

Key aspects of memory management:

1. **Buffer Types**:
   - **Private Buffer**: Independent memory for dynamic tensors
   - **Slice Buffer**: Shared memory for model weights (zero-copy when possible)

2. **Memory Optimization Strategies**:
   - **Buffer Reuse**: Tensors can share underlying buffers
   - **Diffused vs. Consolidated**: Model weights can be stored in one contiguous buffer or separate buffers
   - **Memory Mapping**: Efficient transfers between host and device memory

3. **Quantization Support**:
   - Support for both storage and computational quantization
   - Dequantization during model loading for CPU runtime

## Runtime System Architecture

The Runtime system provides a hardware abstraction layer that enables MACE to run efficiently on various platforms.

```mermaid
classDiagram
    class Runtime {
        +GetDeviceType() : DeviceType
        +AllocateBufferForTensor(tensor)
        +Init()
    }
    
    class CPURuntime {
        -thread_pool_
        +AllocateBufferForTensor(tensor)
    }
    
    class OpenCLRuntime {
        -cl_context_
        -cl_command_queue_
        +AllocateBufferForTensor(tensor)
    }
    
    class HexagonRuntime {
        -hexagon_controller_
        +AllocateBufferForTensor(tensor)
    }
    
    class APURuntime {
        -apu_controller_
        +AllocateBufferForTensor(tensor)
    }
    
    Runtime <|-- CPURuntime : implements
    Runtime <|-- OpenCLRuntime : implements
    Runtime <|-- HexagonRuntime : implements
    Runtime <|-- APURuntime : implements
```

Sources: [mace/core/tensor.h:26-28]()

The Runtime system is responsible for:

1. **Memory Allocation**: Device-specific memory allocation for tensors
2. **Data Transfer**: Moving data between host and device memory
3. **Device Initialization**: Setting up hardware-specific resources
4. **Memory Layout Management**: Handling different memory layouts required by hardware

## Execution Flow

The following diagram illustrates how data flows through the Core Runtime System during model execution:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MaceEngine
    participant Ws as Workspace
    participant Op as Operations
    participant RT as Runtime
    
    App->>Engine: Run(inputs, outputs)
    Engine->>Ws: GetTensor(input_name)
    App->>Ws: Copy input data to input tensors
    Engine->>Op: ExecuteOperation()
    Op->>Ws: GetInputTensors()
    Op->>Ws: GetOutputTensors()
    Op->>RT: Delegate execution
    RT-->>Op: Return results
    Engine->>Ws: GetTensor(output_name)
    Engine-->>App: Return output tensors
```

Sources: [mace/core/workspace.cc:47-85](), [mace/core/tensor.h:170-180]()

Key aspects of the execution flow:

1. **Input Preparation**: Input data is copied to input tensors
2. **Operation Execution**: Operations are executed in the order defined by the model
3. **Memory Mapping**: Tensors are mapped/unmapped as needed for specific hardware
4. **Output Retrieval**: Output data is retrieved from output tensors

## Thread Safety and Synchronization

MACE provides thread safety mechanisms to ensure correct operation in multi-threaded environments:

```mermaid
classDiagram
    class RWMutex {
        -counter_ : int
        -waiting_readers_ : int
        -waiting_writers_ : int
        -mutex_ : std::mutex
        -reader_cv_ : std::condition_variable
        -writer_cv_ : std::condition_variable
    }
    
    class ReadLock {
        -rw_mutex_ : RWMutex*
        +ReadLock(rw_mutex)
        +~ReadLock()
    }
    
    class WriteLock {
        -rw_mutex_ : RWMutex*
        +WriteLock(rw_mutex)
        +~WriteLock()
    }
    
    ReadLock --> RWMutex : uses
    WriteLock --> RWMutex : uses
```

Sources: [mace/utils/rwlock.h:27-97]()

The synchronization mechanisms include:

1. **Read-Write Mutex**: Allows multiple readers or a single writer
2. **RAII Locks**: ReadLock and WriteLock provide automatic lock acquisition and release
3. **Writer Priority**: Writers get priority over readers to prevent starvation
4. **MappingGuard**: Ensures proper synchronization for tensor memory mapping

## Summary

The Core Runtime System of MACE provides a flexible and efficient foundation for neural network execution across various hardware platforms. By abstracting hardware-specific details and providing optimized memory management, it enables efficient model execution on mobile and embedded devices.

| Component | Primary Responsibility |
|-----------|------------------------|
| MaceEngine | Orchestrates model execution |
| Tensor | Represents and manages data |
| Workspace | Provides tensor management |
| Runtime | Abstracts hardware-specific operations |
| Buffer | Manages memory for tensors |

For more information about tensor and memory management, see [Tensor and Workspace](#3.1). For details about parameter tuning in the runtime, see [Parameter Tuning and Optimization](#3.2).

---

# Page: Tensor and Workspace

# Tensor and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/tensor.h](mace/core/tensor.h)
- [mace/core/workspace.cc](mace/core/workspace.cc)
- [mace/core/workspace.h](mace/core/workspace.h)

</details>



This page documents the core data structures in MACE: the `Tensor` class and the `Workspace` class. These components form the foundation of MACE's memory management system, providing efficient mechanisms for handling, storing, and transferring data within the inference framework. For information about the operations that use these tensors, see [Operations Library](#4).

## Purpose and Scope

The `Tensor` class represents multi-dimensional arrays that hold the inputs, outputs, and intermediate results of neural network operations. It provides a unified interface for accessing data stored in different memory types (CPU, GPU, etc.) and with different data types (float, int, etc.).

The `Workspace` class serves as a container and manager for tensors within MACE. It handles tensor creation, lookup, and memory allocation throughout the model execution pipeline.

Together, these components enable efficient memory management and data flow control in MACE's runtime system.

Sources: [mace/core/tensor.h:103-264](), [mace/core/workspace.h:32-88]()

## Tensor Class

### Overview

The `Tensor` class encapsulates a multi-dimensional array with metadata about its shape, data type, and storage details. It abstracts away the complexities of memory management and provides a unified interface regardless of whether the data resides in CPU memory, GPU memory, or another specialized hardware accelerator's memory.

```mermaid
classDiagram
    class Tensor {
        -shape_: vector~index_t~
        -runtime_: Runtime*
        -shape_configured_: vector~index_t~
        -buffer_: shared_ptr~Buffer~
        -unused_: bool
        -name_: string
        -is_weight_: bool
        -scale_: float
        -zero_point_: int32_t
        -data_format_: DataFormat
        -content_type_: BufferContentType
        +Tensor(runtime, dtype, mem_type, shape)
        +name(): string
        +dtype(): DataType
        +shape(): vector~index_t~
        +size(): index_t
        +data<T>(): const T*
        +mutable_data<T>(): T*
        +Resize(shape): MaceStatus
        +Map()/UnMap()
    }

    class Buffer {
        -memory_type_: MemoryType
        -dtype_: DataType
        +data<T>(): const T*
        +mutable_data<T>(): T*
    }

    Tensor --> Buffer: contains
```

Sources: [mace/core/tensor.h:103-264]()

### Key Properties

Tensors in MACE have several important properties:

| Property | Description |
|----------|-------------|
| Shape | Dimensions of the tensor, e.g., [batch_size, height, width, channels] |
| Data Type | Numerical type of each element (float, int32, uint8, etc.) |
| Memory Type | Where the tensor data is stored (CPU, GPU, etc.) |
| Data Format | Layout of dimensions (NHWC, NCHW, etc.) |
| Name | Identifier for the tensor in the model graph |
| Buffer | Underlying storage for the tensor data |
| Scale & Zero Point | Parameters for quantized tensors |

Sources: [mace/core/tensor.h:246-261]()

### Memory Operations

Tensors in MACE provide two key operations for memory management:

1. **Resize**: Changes the shape of the tensor, potentially reallocating memory.
2. **Map/Unmap**: Provides access to data that might be in GPU or other non-CPU memory.

```mermaid
sequenceDiagram
    participant Operation as "Op"
    participant Tensor as "Tensor"
    participant Runtime as "Runtime"
    participant Buffer as "Buffer"
    
    Operation->>Tensor: "Resize(new_shape)"
    Tensor->>Runtime: "AllocateBufferForTensor()"
    Runtime-->>Tensor: "Success"
    
    Operation->>Tensor: "Map(wait_for_finish)"
    Tensor->>Buffer: "Map()"
    Buffer-->>Tensor: "Data accessible"
    Tensor-->>Operation: "Access granted"
    
    Operation->>Tensor: "data<T>()/mutable_data<T>()"
    Tensor->>Buffer: "data<T>()/mutable_data<T>()"
    Buffer-->>Tensor: "Pointer to data"
    Tensor-->>Operation: "Pointer to data"
    
    Operation->>Tensor: "UnMap()"
    Tensor->>Buffer: "UnMap()"
    Buffer-->>Tensor: "Data inaccessible"
```

The `MappingGuard` class provides RAII-style automatic mapping and unmapping of tensors:

```cpp
Tensor::MappingGuard guard(tensor);
// Access tensor data...
// Tensor is automatically unmapped when guard goes out of scope
```

Sources: [mace/core/tensor.h:221-232](), [mace/core/tensor.h:184-195]()

## Workspace Class

### Overview

The `Workspace` class manages a collection of tensors throughout the model execution pipeline. It serves as a centralized registry for tensors, handling their creation, lookup, and lifecycle management.

```mermaid
classDiagram
    class Workspace {
        -tensor_map_: map~string, unique_ptr~Tensor~~
        -tensor_buffer_: unique_ptr~Buffer~
        -diffused_buffer_: bool
        -op_delegator_registry_: OpDelegatorRegistry*
        -parent_flow_: BaseFlow*
        +CreateTensor(name, runtime, type): Tensor*
        +HasTensor(name): bool
        +GetTensor(name): Tensor*
        +AddTensor(name, tensor): MaceStatus
        +Tensors(): vector~string~
        +LoadModelTensor(net_def, runtime, model_data)
        +RemoveUnusedBuffer()
        +RemoveTensor(name)
    }
```

Sources: [mace/core/workspace.h:32-88]()

### Tensor Management

The `Workspace` manages tensors through a map that associates tensor names with tensor objects. Key operations include:

1. **CreateTensor**: Creates a new tensor with the specified name and properties
2. **GetTensor**: Retrieves a tensor by name
3. **HasTensor**: Checks if a tensor exists
4. **RemoveTensor**: Removes a tensor from the workspace

Sources: [mace/core/workspace.h:41-73]()

### Model Loading

One of the key responsibilities of the `Workspace` is loading model tensors from a model definition:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        A["LoadModelTensor()"] --> B["Process each tensor in net_def"]
        B --> C{"Is tensor data diffused?"}
        
        C -->|"Yes"| D["Create tensor with proper shape"]
        C -->|"No"| E["Create tensor with slice buffer"]
        
        D --> F["Copy tensor data from model_data"]
        E --> G["Allocate buffer from slice parent"]
        
        F --> H["Store tensor in tensor_map_"]
        G --> H
    end
```

The `LoadModelTensor` method processes each tensor defined in the model definition (`NetDef`), creates the corresponding `Tensor` objects, and loads their data from the provided model data buffer.

For quantized models, the `Workspace` also handles dequantization as needed.

Sources: [mace/core/workspace.cc:102-202]()

## Interaction Between Tensor and Workspace

The `Workspace` and `Tensor` classes work together to manage the memory used by a MACE model:

```mermaid
sequenceDiagram
    participant Engine as "MaceEngine"
    participant Workspace as "Workspace"
    participant Tensor as "Tensor"
    participant Runtime as "Runtime"
    
    Engine->>Workspace: "CreateTensor(name, runtime, dtype)"
    Workspace->>Tensor: "new Tensor(runtime, dtype, mem_type)"
    Tensor->>Runtime: "Initialize with runtime"
    Tensor-->>Workspace: "Tensor created"
    Workspace-->>Engine: "Tensor* pointer"
    
    Engine->>Workspace: "GetTensor(name)"
    Workspace-->>Engine: "Tensor* pointer"
    
    Engine->>Tensor: "Resize(new_shape)"
    Tensor->>Runtime: "AllocateBufferForTensor()"
    Runtime-->>Tensor: "Buffer allocated"
    
    Engine->>Workspace: "LoadModelTensor(net_def, runtime, model_data)"
    Workspace->>Runtime: "MakeSliceBuffer(net_def, model_data)"
    Runtime-->>Workspace: "Slice parent buffer"
    
    loop For each tensor in net_def
        Workspace->>Tensor: "new Tensor(runtime, dtype, shape)"
        Workspace->>Runtime: "AllocateBufferForTensor(tensor)"
        Runtime-->>Workspace: "Buffer allocated"
        Workspace->>Tensor: "CopyBytes(model_data + offset, data_size)"
    end
```

Sources: [mace/core/workspace.cc:55-92](), [mace/core/workspace.cc:102-202]()

## Memory Management Strategies

MACE implements several strategies for efficient memory management:

1. **Buffer Sharing**: Multiple tensors can share a buffer to reduce memory usage.
2. **Memory Type Selection**: Tensors can be allocated in different memory types (CPU, GPU, etc.) based on usage patterns.
3. **Unused Tensor Removal**: Tensors marked as unused can be removed to free memory.

```mermaid
flowchart LR
    subgraph "Memory Management"
        A["CreateTensor()"] --> B["Select Memory Type"]
        B --> C["Allocate Buffer"]
        C --> D["Use Tensor"]
        D --> E{"Tensor still needed?"}
        E -->|"No"| F["MarkUnused()"]
        F --> G["RemoveUnusedBuffer()"]
        E -->|"Yes"| H["Keep in tensor_map_"]
    end
```

Sources: [mace/core/workspace.cc:227-237](), [mace/core/tensor.h:197-198]()

## Common Usage Patterns

### Creating and Using Tensors

```cpp
// Create a tensor
Tensor* tensor = workspace->CreateTensor("tensor_name", runtime, DT_FLOAT);

// Resize the tensor to the desired shape
std::vector<index_t> shape = {batch_size, height, width, channels};
tensor->Resize(shape);

// Access the tensor data
{
  Tensor::MappingGuard guard(tensor);
  float* data = tensor->mutable_data<float>();
  // Modify data...
}
```

### Loading Model Tensors

```cpp
// Load model tensors from a model definition
workspace->LoadModelTensor(net_def, runtime, model_data, model_data_size);

// Access a model tensor
Tensor* weight_tensor = workspace->GetTensor("conv1_weights");
```

Sources: [mace/core/workspace.cc:102-202]()

## Implementation Details

### Tensor Implementation

The core of the `Tensor` class is its `Buffer` member, which manages the actual memory allocation. The `Tensor` class provides a high-level interface to this buffer, adding shape information, metadata, and convenience methods.

Key implementation details include:

1. The `shape_` vector stores the dimensions of the tensor.
2. The `buffer_` shared pointer manages the memory allocation.
3. The `data_format_` specifies how multi-dimensional data is laid out in memory.
4. Quantization parameters (`scale_`, `zero_point_`) support efficient integer computation.

Sources: [mace/core/tensor.h:246-261]()

### Workspace Implementation

The `Workspace` class maintains a map from tensor names to `Tensor` objects. It handles:

1. Creation and management of tensors through the `tensor_map_`.
2. Loading model tensors from model data.
3. Memory optimization by removing unused tensors.

Sources: [mace/core/workspace.h:80-85]()

## Conclusion

The `Tensor` and `Workspace` classes form the foundation of MACE's memory management system. The `Tensor` class provides a unified interface for accessing multi-dimensional data across different memory types and data formats, while the `Workspace` class manages the collection of tensors throughout the model execution pipeline. Together, they enable efficient memory usage and data flow in MACE's runtime system.

---

# Page: Parameter Tuning and Optimization

# Parameter Tuning and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/mace.bzl](mace/mace.bzl)
- [mace/utils/rwlock.h](mace/utils/rwlock.h)
- [mace/utils/tuner.h](mace/utils/tuner.h)

</details>



## Purpose and Scope

This document describes MACE's parameter tuning system, which automatically selects optimal parameters for specific hardware devices to achieve maximum performance. It covers the tuning framework architecture, usage patterns, and integration with various hardware backends. For information about model quantization techniques, see [Quantization](#7.1).

## Overview of the Tuning System

MACE incorporates an intelligent parameter tuning system that optimizes execution parameters for different operations, particularly for GPU kernels. Rather than using hard-coded parameters that might work well on some devices but poorly on others, the tuning system automatically evaluates multiple parameter combinations to find the optimal configuration for the specific device.

```mermaid
flowchart TD
    subgraph "Tuning Process"
        A["Generate Parameter Combinations"] --> B["Execute With Each Parameter Set"]
        B --> C["Measure Execution Time"]
        C --> D["Select Optimal Parameters"]
        D --> E["Store Parameters For Future Use"]
    end
    
    subgraph "Usage Process"
        F["Load Previously Tuned Parameters"] --> G["Execute With Optimal Parameters"]
    end
    
    E --> F
```

Sources: [mace/utils/tuner.h:207-262]()

## Architecture of the Tuning System

The parameter tuning system is centered around the `Tuner` class, which provides a framework for tuning various parameters and storing the results for future use. The system operates in two distinct modes: tuning mode and running mode.

```mermaid
classDiagram
    class Tuner {
        -param_table_: unordered_map~string, vector~param_type~~
        -path_: string
        -is_tuning_: bool
        +TuneOrRun(param_key, default_param, param_generator, func, timer)
        -Tune(param_generator, func, timer, opt_params)
        -Run(func, params, timer, num_runs, time_us, tuning_result)
        -WriteRunParameters()
        -ReadRunParamters()
    }
    
    class MaceEngine {
        +Init()
        +Run()
    }
    
    class OpenCLRuntime {
        -tuner_
        +GetTuner()
    }
    
    class Operation {
        +Run()
    }
    
    MaceEngine --> Operation: executes
    Operation --> OpenCLRuntime: uses
    OpenCLRuntime --> Tuner: uses for parameter tuning
```

Sources: [mace/utils/tuner.h:58-270]()

## The Tuner Class

The core of the parameter tuning system is the `Tuner` template class which provides functionality for tuning parameters and caching the results.

### Key Components:

1. **Parameter Table**: An unordered map that stores tuned parameters for different operations.
2. **Tuning Mode Flag**: Determined by the `MACE_TUNING` environment variable.
3. **Parameter File Path**: Specified by the `MACE_RUN_PARAMETER_PATH` environment variable.

### Important Methods:

#### TuneOrRun

The primary method used to either tune parameters (in tuning mode) or use previously tuned parameters (in running mode).

```
template <typename RetType>
RetType TuneOrRun(
    const std::string param_key,
    const std::vector<param_type> &default_param,
    const std::function<std::vector<std::vector<param_type>>()> &param_generator,
    const std::function<RetType(const std::vector<param_type> &, Timer *, std::vector<param_type> *)> &func,
    Timer *timer)
```

Parameters:
- `param_key`: A unique identifier for the parameter set
- `default_param`: Default parameters to use if no tuned parameters exist
- `param_generator`: Function that generates parameter combinations to try
- `func`: The function to execute with the parameters
- `timer`: Timer for measuring execution time

Sources: [mace/utils/tuner.h:91-120]()

## Tuning Modes and Process

The tuning system operates in two modes:

### Tuning Mode

When `MACE_TUNING=1` is set, the system will:
1. Generate multiple parameter combinations using the provided generator function
2. Execute the target function with each parameter set
3. Measure the execution time
4. Select the parameter set that results in the fastest execution
5. Store these optimal parameters for future use

### Running Mode (Default)

In this mode, the system will:
1. Look up previously tuned parameters for the current operation
2. If found, use these parameters
3. If not found, fall back to the default parameters

```mermaid
flowchart TD
    A["Start TuneOrRun"] --> B{"Is Tuning Mode?"}
    B -- "Yes" --> C["Generate Parameter Combinations"]
    C --> D["Execute With Each Parameter Set"]
    D --> E["Measure Execution Time"]
    E --> F["Select Optimal Parameters"]
    F --> G["Save Parameters"]
    G --> H["Return Result"]
    
    B -- "No" --> I{"Tuned Parameters Available?"}
    I -- "Yes" --> J["Load Tuned Parameters"]
    I -- "No" --> K["Use Default Parameters"]
    J --> L["Execute Function Once"]
    K --> L
    L --> H
```

Sources: [mace/utils/tuner.h:207-232](), [mace/utils/tuner.h:233-262]()

## Parameter Storage and Management

Tuned parameters are persisted to ensure they can be reused across multiple runs without requiring re-tuning.

### Storage Format

Parameters are stored using Protocol Buffers in a binary file format. The file includes:
- Key-value pairs for each parameter set
- CRC32 checksum for data integrity validation

### File Locations

- **Tuned Parameter File**: Set via constructor or environment
- **Runtime Parameter Path**: Set by `MACE_RUN_PARAMETER_PATH` environment variable

### Loading and Saving

- Parameters are loaded when a `Tuner` instance is created
- Parameters are saved to disk when the `Tuner` is destructed

Sources: [mace/utils/tuner.h:135-205]()

## OpenCL-Specific Optimizations

The tuning system includes special handling for OpenCL parameters, particularly for queue window size optimization.

### OpenCL Queue Window Size

The OpenCL queue window size determines how many kernels can be queued for execution without waiting. This parameter is controlled by:

- Environment variable: `MACE_OPENCL_QUEUE_WINDOW_SIZE`
- Retrieved through the `GetOpenclQueueWindowSize()` method

```
unsigned int GetOpenclQueueWindowSize() {
  unsigned int window_size = 0;
  if (!IsTuning() && param_table_.find(kOpenClWindowSize) != param_table_.end()) {
    window_size = param_table_[kOpenClWindowSize][0];
  }
  return window_size;
}
```

Sources: [mace/utils/tuner.h:40-56](), [mace/utils/tuner.h:122-129]()

## Thread Safety in Parameter Tuning

The tuning system needs to manage concurrent access to parameter data, especially in multi-threaded environments. MACE provides read-write locks for this purpose.

```mermaid
classDiagram
    class RWMutex {
        +counter_: int
        +waiting_readers_: int
        +waiting_writers_: int
        +mutex_: std::mutex
        +reader_cv_: std::condition_variable
        +writer_cv_: std::condition_variable
    }
    
    class ReadLock {
        -rw_mutex_: RWMutex*
        +ReadLock(RWMutex*)
        +~ReadLock()
    }
    
    class WriteLock {
        -rw_mutex_: RWMutex*
        +WriteLock(RWMutex*)
        +~WriteLock()
    }
    
    ReadLock --> RWMutex: operates on
    WriteLock --> RWMutex: operates on
```

When the tuner needs to access or modify parameters that might be accessed by multiple threads:
- Use `ReadLock` for read-only access to parameters
- Use `WriteLock` for modifying parameters

Sources: [mace/utils/rwlock.h:27-97]()

## Optimization Options and Build Configuration

MACE supports various optimization techniques that can be enabled during build time to further enhance performance.

| Optimization | Build Flag | Description |
|--------------|------------|-------------|
| Quantization | `quantize_enabled` | Reduces precision to improve performance and reduce model size |
| BFloat16 | `bfloat16_enabled` | Uses BFloat16 precision for faster computation |
| FP16 | `fp16_enabled` | Uses half-precision floating point |
| NEON | `neon_enabled` | Enables ARM NEON SIMD optimizations |

These optimizations can be combined with parameter tuning to achieve maximum performance on specific hardware.

Sources: [mace/mace.bzl:121-137]()

## Best Practices for Parameter Tuning

### When to Use Tuning

- During deployment to a new device type
- After significant updates to the MACE framework
- When optimizing for specific models or operations

### Tuning Process

1. Enable tuning mode: `export MACE_TUNING=1`
2. Set the parameter file path: `export MACE_RUN_PARAMETER_PATH=/path/to/params.bin`
3. Run your application with a representative workload
4. Disable tuning mode and use the saved parameters for production

### Common Pitfalls

- Tuning with unrepresentative data
- Not validating the speedup achieved through tuning
- Tuning in a constrained environment (thermal throttling, background processes)

## Integration with Model Execution

The parameter tuning system is tightly integrated with the model execution pipeline, particularly for hardware backends that benefit from tuning (like OpenCL).

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Engine as "MaceEngine"
    participant Op as "Operation"
    participant Runtime as "HW Runtime"
    participant Tuner as "Tuner"
    
    App->>Engine: Run(inputs, outputs)
    Engine->>Op: Run(context)
    Op->>Runtime: GetTuner()
    Runtime->>Tuner: TuneOrRun(param_key, default_param, generator, func)
    
    alt Tuning Mode
        Tuner->>Tuner: Generate parameters
        loop For each parameter set
            Tuner->>Op: Run with parameters
            Tuner->>Tuner: Measure time
        end
        Tuner->>Tuner: Save best parameters
    else Running Mode
        Tuner->>Tuner: Load tuned parameters
        Tuner->>Op: Run with tuned parameters
    end
    
    Tuner->>Runtime: Return result
    Runtime->>Op: Return result
    Op->>Engine: Return result
    Engine->>App: Return outputs
```

The diagram above shows how the tuning system is integrated into the execution flow. When an operation is executed, it may use the tuner to find optimal parameters for its implementation on the current hardware.

Sources: [mace/utils/tuner.h:91-120]()

---

# Page: Operations Library

# Operations Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/bfloat16.h](mace/core/bfloat16.h)
- [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h)
- [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)
- [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)
- [mace/ops/eltwise.cc](mace/ops/eltwise.cc)
- [mace/ops/eltwise.h](mace/ops/eltwise.h)
- [mace/ops/opencl/cl/eltwise.cl](mace/ops/opencl/cl/eltwise.cl)
- [mace/ops/opencl/image/eltwise.h](mace/ops/opencl/image/eltwise.h)
- [test/ccunit/mace/ops/eltwise_test.cc](test/ccunit/mace/ops/eltwise_test.cc)

</details>



The Operations Library in MACE (Mobile AI Compute Engine) provides the fundamental building blocks for neural network inference. It implements various mathematical operations required for deep learning model execution across different hardware backends (CPU, GPU, DSP, APU). This page covers the structure, types, and implementation details of operations supported in MACE.

For information about how these operations fit into the execution flow, see [Core Runtime System](#3).

## Overview of Operations Architecture

The Operations Library is organized around a central `Operation` base class that defines the interface for all operation implementations. Each specific operation type (such as convolution, pooling, or element-wise operations) inherits from this base class and implements hardware-specific versions.

```mermaid
classDiagram
    class Operation {
        +Run(OpContext* context): MaceStatus
        +GetOptionalArg<T>(name, default_value): T
        +GetRepeatedArgs<T>(name): vector<T>
    }
    
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
    }
    
    class EltwiseOp {
        -type_: EltwiseType
        -coeff_: vector<float>
        -scalar_input_: float
        -scalar_input_index_: int32_t
        +Run(OpContext* context): MaceStatus
    }
    
    class Conv2dOp {
        -activation_delegator_: unique_ptr<delegator::Activation>
        -bias_add_delegator_: unique_ptr<delegator::BiasAdd>
        -conv2d_delegator_: unique_ptr<delegator::Conv2d>
        +Run(OpContext* context): MaceStatus
    }
    
    Operation <|-- ConvPool2dOpBase
    Operation <|-- EltwiseOp
    ConvPool2dOpBase <|-- Conv2dOp
```

Sources: [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc), [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)

## Operation Types

MACE supports a wide range of operation types essential for deep learning models:

```mermaid
graph TD
    subgraph "Operations Library"
        Element["Element-wise Operations"]
        Conv["Convolution Operations"]
        Pool["Pooling Operations"]
        Act["Activation Operations"]
        Norm["Normalization Operations"]
        Other["Other Operations"]
    end
    
    Element --> Sum["SUM"]
    Element --> Sub["SUB"]
    Element --> Prod["PROD"]
    Element --> Div["DIV"]
    Element --> Min["MIN"]
    Element --> Max["MAX"]
    Element --> Neg["NEG"]
    Element --> Abs["ABS"]
    Element --> SqrDiff["SQR_DIFF"]
    Element --> Pow["POW"]
    Element --> Equal["EQUAL"]
    Element --> NotEqual["NOT_EQUAL"]
    Element --> FloorDiv["FLOOR_DIV"]
    Element --> Clip["CLIP"]
    Element --> Sign["SIGN"]
    
    Conv --> Conv2d["Conv2D"]
    Conv --> DepthwiseConv2d["DepthwiseConv2D"]
    Conv --> Deconv2d["Deconv2D"]
    
    Pool --> MaxPool["Max Pooling"]
    Pool --> AvgPool["Average Pooling"]
```

Sources: [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h), [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)

## Runtime Specialization

Operations in MACE are specialized for different hardware backends using C++ templates with the `RuntimeType` parameter:

```mermaid
classDiagram
    class Operation {
        +Run(OpContext* context): MaceStatus
    }
    
    class EltwiseOp~D,T~ {
        +RuntimeType D
        +class T
        +Run(OpContext* context): MaceStatus
    }
    
    class Conv2dOp~D,T~ {
        +RuntimeType D
        +class T
        +Run(OpContext* context): MaceStatus
    }
    
    Operation <|-- EltwiseOp~D,T~
    Operation <|-- Conv2dOp~D,T~
    
    EltwiseOp~D,T~ --> EltwiseOpCPUFloat["EltwiseOp<RT_CPU, float>"]
    EltwiseOp~D,T~ --> EltwiseOpCPUUInt8["EltwiseOp<RT_CPU, uint8_t>"]
    EltwiseOp~D,T~ --> EltwiseOpGPU["EltwiseOp<RT_OPENCL, float>"]
    
    Conv2dOp~D,T~ --> Conv2dOpCPUFloat["Conv2dOp<RT_CPU, float>"]
    Conv2dOp~D,T~ --> Conv2dOpCPUUInt8["Conv2dOp<RT_CPU, uint8_t>"]
    Conv2dOp~D,T~ --> Conv2dOpGPU["Conv2dOp<RT_OPENCL, float>"]
```

Sources: [mace/ops/eltwise.cc:949-964](mace/ops/eltwise.cc:949-964), [mace/ops/conv_2d.cc:55-59](mace/ops/conv_2d.cc:55-59)

## Element-wise Operations

Element-wise operations in MACE are implemented in the `EltwiseOp` class and support a variety of mathematical functions that operate on tensors element by element.

### Element-wise Operation Types

The element-wise operation types are defined in the `EltwiseType` enumeration:

| Operation Type | Description |
|----------------|-------------|
| SUM            | Addition of two tensors |
| SUB            | Subtraction between tensors |
| PROD           | Element-wise multiplication |
| DIV            | Element-wise division |
| MIN            | Element-wise minimum |
| MAX            | Element-wise maximum |
| NEG            | Negation of a tensor |
| ABS            | Absolute value of a tensor |
| SQR_DIFF       | Squared difference between tensors |
| POW            | Element-wise power operation |
| EQUAL          | Element-wise equality comparison |
| FLOOR_DIV      | Floor division |
| CLIP           | Clipping values to a specified range |
| SIGN           | Returns the sign of each element |
| NOT_EQUAL      | Element-wise inequality comparison |

Sources: [mace/ops/common/eltwise_type.h:21-38](mace/ops/common/eltwise_type.h:21-38)

### Element-wise Operation Implementation

The `EltwiseOp` class handles various tensor operation scenarios:

```mermaid
graph TD
    subgraph "EltwiseOp Execution Path"
        Input0["Input Tensor 0"]
        Input1["Input Tensor 1 (or Scalar)"]
        CheckShape["Check Tensor Shapes"]
        
        Input0 --> CheckShape
        Input1 --> CheckShape
        
        CheckShape --> SameShape["Same Shape?"]
        
        SameShape -->|"Yes"| TensorEltwise["TensorEltwise()"]
        SameShape -->|"No"| CheckScalar["Is Scalar?"]
        
        CheckScalar -->|"Yes"| TensorScalarEltwise["TensorScalarEltwise()"]
        CheckScalar -->|"No"| CheckBroadcast["Simple Broadcast?"]
        
        CheckBroadcast -->|"Yes"| TensorBroadcastEltwise["TensorBroadcastEltwise()"]
        CheckBroadcast -->|"No"| TensorGeneralBroadcastEltwise["TensorGeneralBroadcastEltwise()"]
        
        TensorEltwise --> Output["Output Tensor"]
        TensorScalarEltwise --> Output
        TensorBroadcastEltwise --> Output
        TensorGeneralBroadcastEltwise --> Output
    end
```

Key implementation aspects:

1. **Shape handling**: The operation handles tensors of the same shape, scalar operations, and various broadcasting scenarios
2. **Multi-threading**: Uses thread pools for parallel execution on CPU
3. **Type-specific handling**: Special handling for logical operations (EQUAL, NOT_EQUAL)
4. **Coefficient support**: Optional coefficient parameters for operations like SUM
5. **OpenCL support**: GPU-accelerated implementations for OpenCL-enabled devices

Sources: [mace/ops/eltwise.cc:66-224](mace/ops/eltwise.cc:66-224), [mace/ops/eltwise.cc:226-415](mace/ops/eltwise.cc:226-415), [mace/ops/eltwise.cc:418-544](mace/ops/eltwise.cc:418-544)

## Convolution Operations

Convolution is one of the most compute-intensive operations in neural networks. MACE implements highly optimized convolution operations for various hardware backends.

### Convolution Base Class

The `ConvPool2dOpBase` class provides common functionality for convolution and pooling operations:

```mermaid
classDiagram
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
        +ConvPool2dOpBase(OpConstructContext* context)
    }
    
    class Conv2dOp {
        -activation_delegator_: unique_ptr<delegator::Activation>
        -bias_add_delegator_: unique_ptr<delegator::BiasAdd>
        -conv2d_delegator_: unique_ptr<delegator::Conv2d>
        +Run(OpContext* context): MaceStatus
    }
    
    ConvPool2dOpBase <|-- Conv2dOp
```

Sources: [mace/ops/conv_pool_2d_base.h:26-41](mace/ops/conv_pool_2d_base.h:26-41)

### Convolution Operation Specialization

The `Conv2dOp` implements convolution with multiple optimized variants based on filter size and stride:

```mermaid
graph TD
    Conv2dOp["Conv2dOp::Run()"]
    
    Conv2dOp --> CheckDelegator["Delegator exists?"]
    
    CheckDelegator -->|"No"| SelectDelegator["Select appropriate delegator"]
    SelectDelegator --> Filter["Check filter size, stride, dilation"]
    
    Filter -->|"1x1, s1, d1"| K1x1["K1x1 Delegator"]
    Filter -->|"3x3, s1, d1"| Check3x3["Large channels?"]
    Check3x3 -->|"Yes"| K3x3Winograd["K3x3Winograd Delegator"]
    Check3x3 -->|"No"| K3x3S1["K3x3S1 Delegator"]
    Filter -->|"3x3, s2, d1"| K3x3S2["K3x3S2 Delegator"]
    Filter -->|"5x5, s1, d1"| K5x5S1["K5x5S1 Delegator"]
    Filter -->|"7x7, s1, d1"| K7x7S1["K7x7S1 Delegator"]
    Filter -->|"7x7, s2, d1"| K7x7S2["K7x7S2 Delegator"]
    Filter -->|"7x7, s3, d1"| K7x7S3["K7x7S3 Delegator"]
    Filter -->|"1x7, s1, d1"| K1x7S1["K1x7S1 Delegator"]
    Filter -->|"7x1, s1, d1"| K7x1S1["K7x1S1 Delegator"]
    Filter -->|"1x15, s1, d1"| K1x15S1["K1x15S1 Delegator"]
    Filter -->|"15x1, s1, d1"| K15x1S1["K15x1S1 Delegator"]
    Filter -->|"Other"| DefaultConv["Default Delegator"]
    
    CheckDelegator -->|"Yes"| Compute["Compute Convolution"]
    K1x1 --> Compute
    K3x3Winograd --> Compute
    K3x3S1 --> Compute
    K3x3S2 --> Compute
    K5x5S1 --> Compute
    K7x7S1 --> Compute
    K7x7S2 --> Compute
    K7x7S3 --> Compute
    K1x7S1 --> Compute
    K7x1S1 --> Compute
    K1x15S1 --> Compute
    K15x1S1 --> Compute
    DefaultConv --> Compute
    
    Compute --> BiasAdd["Add bias (if present)"]
    BiasAdd --> Activation["Apply activation (if specified)"]
```

Sources: [mace/ops/conv_2d.cc:82-175](mace/ops/conv_2d.cc:82-175)

### Specialized Implementations

Key optimizations in convolution implementation:

1. **Kernel specialization**: Highly optimized implementations for common filter configurations
2. **Winograd algorithm**: Fast convolution for 3x3 filters with sufficient channels
3. **Delegation pattern**: Runtime selection of the most efficient implementation
4. **NEON acceleration**: Optimized assembly for ARM processors
5. **OpenCL support**: GPU-accelerated implementations
6. **Quantization**: Support for 8-bit quantized operations

Sources: [mace/ops/conv_2d.cc:91-169](mace/ops/conv_2d.cc:91-169)

## Data Type Support

The Operations Library supports multiple data types:

| Data Type | Description | Condition |
|-----------|-------------|-----------|
| `float`   | 32-bit floating point | Always supported |
| `uint8_t` | 8-bit quantized integer | When `MACE_ENABLE_QUANTIZE` is defined |
| `BFloat16` | Brain Floating Point (16-bit) | When `MACE_ENABLE_BFLOAT16` is defined |
| `half`    | 16-bit floating point | When supported by hardware |

The implementation includes template specializations for each data type to ensure optimal performance.

Sources: [mace/core/bfloat16.h](mace/core/bfloat16.h), [mace/ops/conv_2d.cc:529-536](mace/ops/conv_2d.cc:529-536)

## Operation Registration

All operations in MACE must be registered with the `OpRegistry` to make them available to the MaceEngine. The registration process associates operation names with their implementations for different runtimes and data types:

```mermaid
graph TD
    OpRegistry["OpRegistry"]
    
    RegisterConv2D["RegisterConv2D()"]
    RegisterEltwise["RegisterEltwise()"]
    
    RegisterConv2D --> OpRegistry
    RegisterEltwise --> OpRegistry
    
    OpRegistry --> RegCPUFloat["REGISTER_OP(Conv2D, RT_CPU, float)"]
    OpRegistry --> RegCPUBF16["REGISTER_BF16_OP(Conv2D, RT_CPU)"]
    OpRegistry --> RegCPUFP16["REGISTER_FP16_OP(Conv2D, RT_CPU)"]
    OpRegistry --> RegCPUUint8["REGISTER_OP(Conv2D, RT_CPU, uint8_t)"]
    OpRegistry --> RegGPU["REGISTER_GPU_OP(Conv2D)"]
```

Sources: [mace/ops/conv_2d.cc:528-550](mace/ops/conv_2d.cc:528-550)

## Operation Execution Flow

The general flow of operation execution in MACE:

```mermaid
sequenceDiagram
    participant ME as MaceEngine
    participant OP as Operation (EltwiseOp/Conv2dOp)
    participant Del as Delegators
    participant RT as Runtime (CPU/GPU)
    
    ME->>OP: Run(context)
    
    alt is EltwiseOp
        OP->>OP: Determine shape relationship
        OP->>OP: Select appropriate compute function
    else is Conv2dOp
        OP->>OP: Create/select appropriate delegator
        OP->>Del: Compute(context, inputs, output)
    end
    
    Del->>RT: Execute operation
    RT-->>Del: Return result
    Del-->>OP: Return result
    OP-->>ME: Return status
```

Sources: [mace/ops/eltwise.cc:965-996](mace/ops/eltwise.cc:965-996), [mace/ops/conv_2d.cc:82-175](mace/ops/conv_2d.cc:82-175)

## Summary

The Operations Library is a core component of MACE that provides:

1. A comprehensive set of neural network operations
2. Optimized implementations for different hardware backends (CPU, GPU, DSP, APU)
3. Support for multiple data types (float, uint8_t, BFloat16, half)
4. Specialized implementations for common operation patterns
5. A flexible architecture based on delegation and template specialization

These operations form the computational foundation for executing deep learning models efficiently on mobile and embedded devices.

Sources: [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc), [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h), [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h)

---

# Page: Convolution Operations

# Convolution Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)
- [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)

</details>



This document provides detailed information about the implementation and functionality of convolution operations in MACE (Mobile AI Compute Engine). Convolution is a fundamental operation in deep learning, particularly in Convolutional Neural Networks (CNNs), and serves as a key building block for many computer vision tasks.

## Overview of Convolution Operations

Convolution in neural networks is a mathematical operation that applies a filter/kernel to an input tensor, producing an output feature map. The operation involves sliding the filter over the input, performing element-wise multiplication and summation at each position.

```mermaid
flowchart LR
    subgraph "Convolution Operation"
        direction TB
        A["Input Tensor"] --> B["Apply Filter/Kernel"]
        C["Filter Parameters"] --> B
        B --> D["Output Feature Map"]
        E["Strides, Padding, Dilation"] --> B
    end
```

Sources: [mace/ops/conv_2d.cc:82-175](), [mace/ops/conv_pool_2d_base.h:26-41]()

## Convolution Architecture in MACE

In MACE, convolution operations are implemented through a hierarchical class structure, with specializations for different hardware backends and data types.

```mermaid
classDiagram
    class Operation {
        +Run(OpContext*): MaceStatus
    }
    
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
    }
    
    class Conv2dOp~RuntimeType, DataType~ {
        -activation_delegator_: unique_ptr<Activation>
        -bias_add_delegator_: unique_ptr<BiasAdd>
        -conv2d_delegator_: unique_ptr<Conv2d>
        +Run(OpContext*): MaceStatus
    }
    
    Operation <|-- ConvPool2dOpBase
    ConvPool2dOpBase <|-- Conv2dOp
    
    class "Conv2dOp<RT_CPU, float>" {
        +Run(OpContext*): MaceStatus
    }
    
    class "Conv2dOp<RT_CPU, uint8_t>" {
        +Run(OpContext*): MaceStatus
        -Im2col(): void
    }
    
    class "Conv2dOp<RT_OPENCL, float>" {
        +Run(OpContext*): MaceStatus
        -kernel_: unique_ptr<OpenCLConv2dKernel>
        -wino_block_size_: int
    }
    
    Conv2dOp <|-- "Conv2dOp<RT_CPU, float>"
    Conv2dOp <|-- "Conv2dOp<RT_CPU, uint8_t>"
    Conv2dOp <|-- "Conv2dOp<RT_OPENCL, float>"
```

Sources: [mace/ops/conv_2d.cc:55-526](), [mace/ops/conv_pool_2d_base.h:26-41]()

## CPU Implementation

The CPU implementation of convolution employs a delegator pattern where different specialized kernels are selected based on the filter dimensions and stride values. This approach allows for optimized performance across various convolution configurations.

```mermaid
flowchart TD
    A["Conv2dOp<RT_CPU, float>::Run()"] --> B["Select Appropriate Delegator"]
    B -->|"1x1 filter, stride 1"| C["Conv2d K1x1 Delegator"]
    B -->|"3x3 filter, stride 1"| D["Conv2d K3x3S1 Delegator"]
    B -->|"3x3 filter, stride 1, channels >= 8"| E["Conv2d K3x3Winograd Delegator"]
    B -->|"3x3 filter, stride 2"| F["Conv2d K3x3S2 Delegator"]
    B -->|"5x5 filter, stride 1"| G["Conv2d K5x5S1 Delegator"]
    B -->|"7x7 filter, stride 1/2/3"| H["Conv2d K7x7S* Delegator"]
    B -->|"1x7 or 7x1 filter, stride 1"| I["Conv2d K*x*S1 Delegator"]
    B -->|"other configurations"| J["Generic Conv2d Delegator"]
    
    C --> K["Compute Convolution"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Add Bias"]
    L --> M["Apply Activation"]
```

Sources: [mace/ops/conv_2d.cc:82-175](), [mace/ops/conv_2d.cc:88-169]()

### Key Optimizations in CPU Implementation

The CPU implementation includes several optimizations to enhance performance:

1. **Specialized Kernels**: MACE provides specialized implementations for common filter sizes and strides, like 1x1, 3x3, 5x5, and 7x7 filters with various strides.

2. **Winograd Algorithm**: For 3x3 filters with stride 1 and sufficient input/output channels (≥8), MACE uses the Winograd algorithm, which reduces the number of multiplications needed.

3. **NEON Acceleration**: On ARM architectures, NEON SIMD instructions are utilized for faster computation.

4. **Multi-threading**: Operations are parallelized across multiple CPU cores using thread pools.

## Quantized Implementation

MACE supports quantized convolution for uint8_t data type, which reduces memory usage and computational requirements at the cost of slight precision loss.

```mermaid
flowchart TD
    A["Conv2dOp<RT_CPU, uint8_t>::Run()"] --> B["Calculate Output Size"]
    B --> C["Check for Im2col requirement"]
    C -->|"Yes"| D["Perform Im2col transformation"]
    C -->|"No"| E["Use direct computation"]
    D --> F["Setup gemmlowp matrices"]
    E --> F
    F --> G["Configure output pipeline with quantization parameters"]
    G --> H["Execute gemmlowp GEMM with output pipeline"]
```

Sources: [mace/ops/conv_2d.cc:189-423]()

The quantized implementation includes:

1. **Im2col Transformation**: For filters larger than 1x1 or strides greater than 1, the input is transformed using im2col to enable efficient matrix multiplication.

2. **Gemmlowp Integration**: MACE uses the Gemmlowp library for efficient low-precision matrix multiplication.

3. **Quantization Parameters**: Scaling factors and zero points are carefully tracked to maintain numerical accuracy.

## OpenCL GPU Implementation

For GPU acceleration, MACE provides an OpenCL-based implementation that can operate on both image and buffer memory types.

```mermaid
flowchart TD
    A["Conv2dOp<RT_OPENCL, float>::Run()"] --> B["Transform filter to appropriate format"]
    B -->|"Check for Winograd"| C["Apply Winograd transformation if applicable"]
    B --> D["Kernel execution"]
    D --> E["Apply activation function"]
```

Sources: [mace/ops/conv_2d.cc:426-526]()

The OpenCL implementation features:

1. **Memory Format Optimization**: Filters are transformed to formats optimized for GPU computation.

2. **Winograd Support**: When beneficial, the Winograd algorithm is applied to reduce computational complexity.

3. **Image vs. Buffer**: MACE supports both OpenCL image and buffer memory types, allowing flexibility based on device capabilities.

## Computational Flow of Convolution

The general computational flow of convolution operations in MACE is illustrated below:

```mermaid
flowchart LR
    A["Input Tensor"] --> B["Memory Layout\nTransformation (if needed)"]
    B --> C["Apply Convolution"]
    D["Filter/Kernel"] --> E["Filter Transformation\n(e.g., Winograd)"]
    E --> C
    F["Bias Values"] --> G["Add Bias"]
    C --> G
    G --> H["Apply Activation\n(ReLU, Sigmoid, etc.)"]
    H --> I["Output Tensor"]
```

Sources: [mace/ops/conv_2d.cc:82-175](), [mace/ops/conv_2d.cc:492-501]()

## Key Parameters for Convolution Operations

The following parameters control the behavior of convolution operations:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| strides | Step size when sliding the filter over input | Must be specified |
| padding_type | Type of padding (SAME, VALID) | SAME |
| paddings | Explicit padding values for each dimension | Empty (uses padding_type) |
| dilations | Space between filter elements | [1, 1] |
| activation | Activation function applied after convolution | "NOOP" (none) |
| max_limit | Upper bound for ReLU activation | 0.0f |
| activation_coefficient | Coefficient for parametric activations | 0.0f |
| wino_block_size | Block size for Winograd algorithm (GPU only) | 0 (disabled) |

Sources: [mace/ops/conv_pool_2d_base.h:28-34](), [mace/ops/conv_2d.cc:62-76](), [mace/ops/conv_2d.cc:432-438]()

## Integration with MACE Framework

Convolution operations are registered with the MACE operation registry to enable their use in models:

```cpp
void RegisterConv2D(OpRegistry *op_registry) {
  MACE_REGISTER_OP(op_registry, "Conv2D", Conv2dOp, RuntimeType::RT_CPU, float);
  MACE_REGISTER_BF16_OP(op_registry, "Conv2D", Conv2dOp, RuntimeType::RT_CPU);
  MACE_REGISTER_FP16_OP(op_registry, "Conv2D", Conv2dOp, RuntimeType::RT_CPU);
  
  // Optional quantization support
  #ifdef MACE_ENABLE_QUANTIZE
  MACE_REGISTER_OP(op_registry, "Conv2D", Conv2dOp, RuntimeType::RT_CPU, uint8_t);
  #endif
  
  // GPU support
  MACE_REGISTER_GPU_OP(op_registry, "Conv2D", Conv2dOp);
  
  // OpenCL condition registration
  #ifdef MACE_ENABLE_OPENCL
  MACE_REGISTER_OP_CONDITION(...);
  #endif
}
```

Sources: [mace/ops/conv_2d.cc:528-550]()

## Performance Considerations

When using convolution operations in MACE, consider the following for optimal performance:

1. **Filter Size Selection**: When possible, use common filter sizes (1x1, 3x3) that have specialized implementations.

2. **Channel Counts**: For 3x3 filters with stride 1, ensure input and output channels are at least 8 to enable Winograd optimizations.

3. **Memory Layout**: For GPU operations, the choice between image and buffer formats can impact performance.

4. **Quantization**: For memory-constrained devices, quantized convolution can provide significant benefits.

5. **Padding Strategy**: The choice of padding strategy (SAME vs. VALID) can affect performance and output dimensions.

For more information about other operation types, see [Operations Library](#4).

---

# Page: Pooling Operations

# Pooling Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/ops/pooling.cc](mace/ops/pooling.cc)

</details>



This document describes the Pooling Operations implemented in MACE (Mobile AI Compute Engine). Pooling is a key operation in neural networks that reduces spatial dimensions while preserving important features. MACE implements efficient pooling operations optimized for mobile and embedded devices across different hardware backends.

## Pooling Types

MACE supports two primary types of pooling operations:

1. **Max Pooling**: Selects the maximum value within the kernel window
2. **Average Pooling**: Computes the average of all values within the kernel window

```mermaid
flowchart LR
    subgraph "Input"
        I["Input Tensor<br>Shape: N×C×H×W"]
    end
    
    subgraph "Pooling Operations"
        direction TB
        P1["Max Pooling"] -->|"Max(window)"| O1
        P2["Avg Pooling"] -->|"Average(window)"| O2
    end
    
    subgraph "Output"
        O1["Output Tensor<br>Reduced Dimensions"]
        O2["Output Tensor<br>Reduced Dimensions"]
    end
    
    I --> P1
    I --> P2
```

Sources: [mace/ops/pooling.cc:100-122]()

## Pooling Parameters

Pooling operations in MACE are configured with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `kernels_` | Size of the pooling window (height, width) |
| `strides_` | Step size for sliding the window (height, width) |
| `paddings_` | Padding values for input tensor borders |
| `dilations_` | Spacing between kernel elements |
| `pooling_type_` | Type of pooling (MAX or AVG) |
| `round_type_` | Method for rounding calculations (CEIL is default) |

The pooling operation computes the output dimensions based on input dimensions, kernel size, stride, and padding values.

Sources: [mace/ops/pooling.cc:40-58]()

## Architecture

The pooling operations in MACE are implemented through a class hierarchy that supports different runtime backends and data types.

```mermaid
classDiagram
    class ConvPool2dOpBase {
        #strides_
        #dilations_
        #paddings_
        #padding_type_
    }
    
    class PoolingOpBase {
        #kernels_
        #pooling_type_
        #round_type_
    }
    
    class "PoolingOp<CPU, float>" {
        +Run(context)
        -MaxPooling()
        -AvgPooling()
        -MaxPoolingPad()
        -AvgPoolingPad()
    }
    
    class "PoolingOp<CPU, T>" {
        +Run(context)
        -MaxPooling()
        -AvgPooling()
    }
    
    class "PoolingOp<CPU, uint8_t>" {
        +Run(context)
        -MaxPooling()
        -AvgPooling()
    }
    
    class "PoolingOp<OpenCL, float>" {
        +Run(context)
        -kernel_
    }
    
    ConvPool2dOpBase <|-- PoolingOpBase
    PoolingOpBase <|-- "PoolingOp<CPU, float>"
    PoolingOpBase <|-- "PoolingOp<CPU, T>"
    PoolingOpBase <|-- "PoolingOp<CPU, uint8_t>"
    PoolingOpBase <|-- "PoolingOp<OpenCL, float>"
```

Sources: [mace/ops/pooling.cc:40-58](), [mace/ops/pooling.cc:60-897]()

## Implementation Details

### Base Implementation

The `PoolingOpBase` class inherits from `ConvPool2dOpBase` and defines common parameters and functionality for all pooling operations. It sets up the operation parameters from the constructor context.

Key pooling-specific parameters initialized:
- `kernels_`: Size of pooling window
- `pooling_type_`: Type of pooling (MAX or AVG)
- `round_type_`: Rounding method for output dimension calculation

Sources: [mace/ops/pooling.cc:40-58]()

### CPU Implementation

MACE provides specialized CPU implementations for different data types. The CPU implementation follows this general workflow:

1. Calculate output shape based on input shape and pooling parameters
2. Allocate memory for output tensor
3. Apply max or average pooling based on the pooling type
4. Handle padding correctly at borders
5. Use multi-threading for performance

```mermaid
flowchart TD
    I["Input Tensor"] --> C["Calculate Output Dimensions"]
    C --> R["Resize Output Tensor"]
    R --> PT{"Pooling Type?"}
    PT -->|"MAX"| MP["MaxPooling"]
    PT -->|"AVG"| AP["AvgPooling"]
    MP --> O["Output Tensor"]
    AP --> O
    
    subgraph "MaxPooling/AvgPooling Algorithm"
        P1["Parallelize across Batch and Channels"]
        P2["Process normal regions"]
        P3["Handle padded regions"]
    end
```

The CPU implementation includes optimizations for handling different regions of the output:
- Specialized case for global pooling (when output size is 1×1)
- Separate handling for padded regions
- Regular processing for non-padded regions

Sources: [mace/ops/pooling.cc:63-244](), [mace/ops/pooling.cc:246-636]()

### NEON Acceleration

For ARM-based devices, MACE uses NEON SIMD instructions to accelerate pooling computations:

- For max pooling, vector maximum operations are used to find maximum values
- For average pooling, vector addition is used to accumulate values
- Vector operations process multiple data elements in parallel

This optimization is automatically applied when the `MACE_ENABLE_NEON` flag is defined.

Sources: [mace/ops/pooling.cc:394-416](), [mace/ops/pooling.cc:538-547]()

### Quantized Implementation

MACE supports quantized pooling operations for reduced memory and computation requirements. Key aspects of the quantized implementation:

1. Works with `uint8_t` data type
2. Maintains the same zero point and scale as input
3. Uses NEON optimizations for vector operations on quantized values
4. Currently does not support dilations > 1

```mermaid
flowchart LR
    I["uint8_t Input"] --> MP["Max/Avg Pooling"]
    MP --> O["uint8_t Output<br>(Same scale/zero-point)"]
    
    subgraph "Quantized Optimizations"
        Q1["NEON Vector Operations<br>uint8x16_t/uint8x8_t"]
        Q2["Block Processing"]
    end
```

Sources: [mace/ops/pooling.cc:638-872]()

### OpenCL GPU Implementation

For GPU acceleration, MACE provides OpenCL implementations supporting two memory types:
- Image-based memory format
- Buffer-based memory format

The OpenCL implementation delegates the actual computation to specialized kernel classes:
- `opencl::image::PoolingKernel` for image-based memory
- `opencl::buffer::PoolingKernel` for buffer-based memory

Sources: [mace/ops/pooling.cc:874-898]()

## Algorithm Details

### Max Pooling Algorithm

For each output position:
1. Initialize output to the lowest possible value
2. For each element in the kernel window:
   - Check if the input position is valid (not out of bounds)
   - If valid, update output with max(output, input_value)

For padded regions, a specialized function handles the boundary conditions.

Sources: [mace/ops/pooling.cc:127-182](), [mace/ops/pooling.cc:311-333](), [mace/ops/pooling.cc:361-503]()

### Average Pooling Algorithm

For each output position:
1. Initialize sum to zero and block size counter to zero
2. For each element in the kernel window:
   - Check if the input position is valid (not out of bounds)
   - If valid, add the input value to sum and increment block size
3. Output = sum / block size

For padded regions, a specialized function calculates the average, counting only valid input positions.

Sources: [mace/ops/pooling.cc:184-243](), [mace/ops/pooling.cc:335-359](), [mace/ops/pooling.cc:505-635]()

## Thread Parallelization

MACE uses thread pool-based parallelization to accelerate pooling operations:

- For CPU implementations, computation is parallelized across batch and channel dimensions using `thread_pool.Compute2D()`
- For quantized implementations, parallelization is done across batch, height, and width using `thread_pool.Compute3D()`

This enables efficient utilization of multi-core processors on mobile devices.

Sources: [mace/ops/pooling.cc:150-181](), [mace/ops/pooling.cc:206-243](), [mace/ops/pooling.cc:383-501]()

## Registration

Pooling operations are registered with MACE's operation registry to support different runtime types and data types:

- CPU runtime with float, BF16, and FP16 data types
- CPU runtime with uint8_t for quantized operations
- GPU runtime with OpenCL support

Sources: [mace/ops/pooling.cc:900-913]()

## Practical Example

When processing a convolutional neural network with pooling layers, the following steps are performed:

1. Input tensor with shape [N, C, H, W] is passed to the pooling operation
2. Pooling parameters (kernel size, stride, etc.) are configured
3. Output shape is calculated based on these parameters
4. Appropriate implementation is selected based on runtime and data type
5. Pooling is executed, producing output tensor with reduced spatial dimensions

This process is a key part of feature extraction and dimensionality reduction in deep neural networks.

Sources: [mace/ops/pooling.cc:63-125](), [mace/ops/pooling.cc:246-308]()

---

# Page: Element-wise Operations

# Element-wise Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/bfloat16.h](mace/core/bfloat16.h)
- [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h)
- [mace/ops/eltwise.cc](mace/ops/eltwise.cc)
- [mace/ops/eltwise.h](mace/ops/eltwise.h)
- [mace/ops/opencl/cl/eltwise.cl](mace/ops/opencl/cl/eltwise.cl)
- [mace/ops/opencl/image/eltwise.h](mace/ops/opencl/image/eltwise.h)
- [test/ccunit/mace/ops/eltwise_test.cc](test/ccunit/mace/ops/eltwise_test.cc)

</details>



This page documents the element-wise operations in MACE (Mobile AI Compute Engine). Element-wise operations perform mathematical operations on tensors where each element in the output is computed from the corresponding element(s) in the input tensor(s).

## Overview

Element-wise operations are fundamental building blocks in neural networks, used in various layers like activation functions, residual connections, and tensor manipulations. MACE provides optimized implementations for different hardware backends, including CPU and GPU (via OpenCL).

```mermaid
flowchart TD
    subgraph "Element-wise Operations"
        input["Input Tensor(s)"] --> op["EltwiseOp<D, T>"]
        op --> output["Output Tensor"]
        
        parameters["Operation Parameters:
        - EltwiseType
        - Coefficients (optional)
        - Scalar input (optional)"] --> op
    end
    
    subgraph "Implementation Paths"
        op --> is_broadcast{"Broadcasting\nNeeded?"}
        
        is_broadcast -->|"Yes"| broadcast["TensorBroadcastEltwise/\nTensorGeneralBroadcastEltwise"]
        is_broadcast -->|"No"| is_scalar{"Scalar\nOperation?"}
        
        is_scalar -->|"Yes"| scalar["TensorScalarEltwise"]
        is_scalar -->|"No"| tensor["TensorEltwise"]
        
        broadcast --> compute
        scalar --> compute
        tensor --> compute
        
        compute["Multi-threaded Computation\nvia Thread Pool"] --> result["Result"]
    end
```

Sources: [mace/ops/eltwise.cc:949-964](), [mace/ops/eltwise.cc:417-544](), [mace/ops/eltwise.cc:547-678]()

## Supported Operation Types

MACE supports a wide range of element-wise operations, defined in the `EltwiseType` enum:

| Operation | Description | Mathematical Operation |
|-----------|-------------|------------------------|
| SUM | Element-wise addition | A + B |
| SUB | Element-wise subtraction | A - B |
| PROD | Element-wise multiplication | A * B |
| DIV | Element-wise division | A / B |
| FLOOR_DIV | Floor division | floor(A / B) |
| MIN | Element-wise minimum | min(A, B) |
| MAX | Element-wise maximum | max(A, B) |
| NEG | Negation | -A |
| ABS | Absolute value | \|A\| |
| SQR_DIFF | Squared difference | (A - B)² |
| POW | Power operation | A^B |
| EQUAL | Equality check | A == B |
| NOT_EQUAL | Inequality check | A != B |
| CLIP | Clip values to a range | max(min, min(max, A)) |
| SIGN | Sign of the value | sign(A) |

Sources: [mace/ops/common/eltwise_type.h:21-38]()

## Implementation Architecture

The element-wise operations implementation is structured to efficiently handle different input scenarios and hardware backends.

```mermaid
classDiagram
    class EltwiseOp {
        +Run(context)
        -type_: EltwiseType
        -coeff_: vector<float>
        -scalar_input_: float
        -scalar_input_index_: int32_t
    }
    
    class TensorEltwise {
        +Process same-shape tensors
    }
    
    class TensorScalarEltwise {
        +Process tensor with scalar
    }
    
    class TensorBroadcastEltwise {
        +Process tensors with broadcasting
    }
    
    class TensorGeneralBroadcastEltwise {
        +General broadcasting for different shapes
    }
    
    class EltwiseKernel {
        +Compute() for OpenCL
    }
    
    Operation <|-- EltwiseOp
    EltwiseOp --> TensorEltwise: uses
    EltwiseOp --> TensorScalarEltwise: uses
    EltwiseOp --> TensorBroadcastEltwise: uses
    EltwiseOp --> TensorGeneralBroadcastEltwise: uses
    EltwiseOp ..> EltwiseKernel: for GPU execution
```

Sources: [mace/ops/eltwise.cc:949-964](), [mace/ops/opencl/image/eltwise.h:35-59]()

### Key Components

1. **EltwiseOp**: Main operator class that handles element-wise operations
   - Determines operation type, coefficients, and scalar inputs
   - Selects appropriate tensor processing function based on input shapes

2. **Processing Functions**:
   - `TensorEltwise`: For tensors of the same shape
   - `TensorScalarEltwise`: For operations between a tensor and a scalar
   - `TensorBroadcastEltwise`: For broadcasting operations
   - `TensorGeneralBroadcastEltwise`: For general broadcasting between tensors with different shapes
   - `TensorEltwisePerChannel`: For per-channel operations

3. **OpenCL Implementation** (for GPU acceleration):
   - `EltwiseKernel`: OpenCL implementation for GPU
   - Specialized kernels for different element-wise operations

Sources: [mace/ops/eltwise.cc:426-544](), [mace/ops/eltwise.cc:547-678](), [mace/ops/eltwise.cc:680-946](), [mace/ops/eltwise.cc:67-223]()

## Broadcasting Support

Element-wise operations support broadcasting, which allows operations between tensors of different shapes. The broadcasting rules follow standard deep learning conventions.

```mermaid
flowchart LR
    subgraph "Broadcasting Example"
        direction TB
        tensor1["Tensor A\nShape: [1, 3, 2, 3]"] --> op
        tensor2["Tensor B\nShape: [1, 1, 1, 3]"] --> op
        
        op["Element-wise Operation\n(e.g., SUM)"] --> result["Result Tensor\nShape: [1, 3, 2, 3]"]
        
        subgraph "Processing"
            direction TB
            input1[["A[0,0,0,0]  A[0,0,0,1]  A[0,0,0,2]"]] --> res1
            input2[["B[0,0,0,0]  B[0,0,0,1]  B[0,0,0,2]"]] --> res1
            res1[["A[0,0,0,0]+B[0,0,0,0]  A[0,0,0,1]+B[0,0,0,1]  A[0,0,0,2]+B[0,0,0,2]"]]
            
            input3[["A[0,0,1,0]  A[0,0,1,1]  A[0,0,1,2]"]] --> res2
            input4[["B[0,0,0,0]  B[0,0,0,1]  B[0,0,0,2]"]] --> res2
            res2[["A[0,0,1,0]+B[0,0,0,0]  A[0,0,1,1]+B[0,0,0,1]  A[0,0,1,2]+B[0,0,0,2]"]]
        end
    end
```

Sources: [mace/ops/eltwise.cc:67-223](), [mace/ops/eltwise.cc:226-415]()

The implementation includes two key functions:
- `GetIndex`: Calculates linear index based on multi-dimensional indices
- `IncreaseIndex`: Increments multi-dimensional indices for iterating over tensors

MACE automatically selects the most efficient broadcasting implementation based on the input tensor shapes.

## Hardware-Specific Implementations

### CPU Implementation

The CPU implementation leverages multi-threading through MACE's thread pool to parallelize computations across CPU cores.

```mermaid
flowchart TD
    start["Element-wise Operation"] --> thread_pool["Thread Pool"]
    thread_pool --> parallel["Parallel Processing"]
    
    parallel --> t1["Thread 1\nProcess part of tensor"]
    parallel --> t2["Thread 2\nProcess part of tensor"]
    parallel --> t3["Thread 3\nProcess part of tensor"]
    parallel --> tn["Thread n\nProcess part of tensor"]
    
    t1 --> join["Join Results"]
    t2 --> join
    t3 --> join
    tn --> join
    
    join --> output["Output Tensor"]
```

Sources: [mace/ops/eltwise.cc:427-543]()

Key optimization techniques:
- Data partitioning for multi-threaded processing
- Specialized implementations for different operation types
- Optimized memory access patterns

### OpenCL (GPU) Implementation

For GPU acceleration, MACE uses OpenCL kernels defined in `eltwise.cl`:

```mermaid
flowchart TD
    input["Input Tensor(s)"] --> input_img["OpenCL Image Buffers"]
    input_img --> kernel["eltwise Kernel"]
    
    kernel_args["Kernel Arguments:
    - EltwiseType
    - Input Images
    - Coefficients (if needed)
    - Dimensions"] --> kernel
    
    kernel --> execute["Execute on GPU"]
    execute --> output_img["OpenCL Image Buffer"]
    output_img --> output["Output Tensor"]
```

Sources: [mace/ops/opencl/image/eltwise.h:35-60](), [mace/ops/opencl/cl/eltwise.cl:3-116]()

The OpenCL implementation includes optimizations for:
- Different tensor layouts
- Scalar inputs vs. tensor inputs
- Broadcasting scenarios

## Usage Example

The `EltwiseOp` can be instantiated and used as follows:

1. Create an operator through `OpDefBuilder`
2. Specify the inputs and outputs
3. Set the operation type and optional parameters
4. Run the operation

Example from test cases:

```cpp
// Create an element-wise addition operation
OpDefBuilder("Eltwise", "EltwiseTest")
    .Input("Input0")
    .Input("Input1")
    .AddIntArg("type", static_cast<int>(ops::EltwiseType::SUM))
    .AddFloatsArg("coeff", {0.5, 0.5}) // Optional coefficients
    .Output("Output")
    .Finalize(net.NewOperatorDef());

// Run the operation
net.RunOp();
```

Sources: [test/ccunit/mace/ops/eltwise_test.cc:476-482]()

## Special Cases and Optimizations

### Coefficients for SUM Operation

The SUM operation supports optional coefficients to perform weighted addition:
```
output = input0 * coeff[0] + input1 * coeff[1]
```

Sources: [mace/ops/eltwise.cc:92-103](), [mace/ops/eltwise.cc:436-444]()

### Scalar Input Optimization

When one of the inputs is a scalar, MACE uses a more efficient implementation:

```cpp
// For scalar operations like: tensor + scalar
TensorScalarEltwise<T, DstType>(context, type, input0, scalar_input_,
                              coeff_, output->size(), swapped, output_data);
```

Sources: [mace/ops/eltwise.cc:547-678]()

### Quantization Support

MACE supports quantized element-wise operations for improved performance on devices with limited computational resources. This is implemented through specialized delegators when the `MACE_ENABLE_QUANTIZE` flag is enabled.

Sources: [mace/ops/eltwise.cc:15-17]()

## Conclusion

The element-wise operations in MACE provide essential functionality for neural network computations. The implementation is optimized for various hardware backends (CPU, GPU) and supports a wide range of operations with broadcasting capabilities for flexible tensor manipulation.

For other operations in MACE, see [Operations Library](#4).

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/how_to_debug.rst](docs/development/how_to_debug.rst)
- [docs/installation/env_requirement.rst](docs/installation/env_requirement.rst)
- [docs/installation/manual_setup.rst](docs/installation/manual_setup.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/user_guide/advanced_usage.rst](docs/user_guide/advanced_usage.rst)
- [docs/user_guide/advanced_usage_cmake.rst](docs/user_guide/advanced_usage_cmake.rst)
- [docs/user_guide/basic_usage.rst](docs/user_guide/basic_usage.rst)
- [docs/user_guide/basic_usage_cmake.rst](docs/user_guide/basic_usage_cmake.rst)
- [docs/user_guide/benchmark.rst](docs/user_guide/benchmark.rst)
- [docs/zh/installation/env_requirement.rst](docs/zh/installation/env_requirement.rst)
- [docs/zh/user_guide/basic_usage.rst](docs/zh/user_guide/basic_usage.rst)
- [include/mace/public/mace.h](include/mace/public/mace.h)
- [include/mace/utils/mace_engine_config.h](include/mace/utils/mace_engine_config.h)
- [mace/flows/apu/apu_ref_flow.cc](mace/flows/apu/apu_ref_flow.cc)
- [mace/libmace/engines/base_engine.cc](mace/libmace/engines/base_engine.cc)
- [mace/libmace/engines/base_engine.h](mace/libmace/engines/base_engine.h)
- [mace/libmace/mace_engine.cc](mace/libmace/mace_engine.cc)
- [mace/libmace/mace_engine_config.cc](mace/libmace/mace_engine_config.cc)
- [mace/runtimes/apu/apu_runtime.cc](mace/runtimes/apu/apu_runtime.cc)
- [mace/runtimes/apu/apu_runtime.h](mace/runtimes/apu/apu_runtime.h)
- [mace/runtimes/apu/v4/apu_wrapper.cc](mace/runtimes/apu/v4/apu_wrapper.cc)
- [mace/runtimes/apu/v4/apu_wrapper.h](mace/runtimes/apu/v4/apu_wrapper.h)
- [mace/runtimes/apu/v4/neuron_delegate_builder.h](mace/runtimes/apu/v4/neuron_delegate_builder.h)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc](mace/runtimes/apu/v4/neuron_delegate_kernel.cc)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h](mace/runtimes/apu/v4/neuron_delegate_kernel.h)
- [mace/runtimes/apu/v4/neuron_implementation.cc](mace/runtimes/apu/v4/neuron_implementation.cc)
- [mace/tools/mace_run.cc](mace/tools/mace_run.cc)

</details>



This page provides an overview of the hardware backends supported by MACE (Mobile AI Compute Engine). Hardware backends are the runtime environments that execute neural network operations on different computing devices. MACE's architecture is designed to allow models to run efficiently across various hardware platforms including CPUs, GPUs, DSPs, and specialized AI accelerators.

## Hardware Backend Architecture

MACE supports multiple hardware backends to provide flexibility for deployment across diverse mobile and embedded platforms. Each backend is optimized for specific hardware and provides a unified interface to the MACE engine.

```mermaid
graph TD
    subgraph "MACE Hardware Backends"
        RT[Runtime Base Class] --> CPU[CPU Runtime]
        RT --> GPU[OpenCL GPU Runtime]
        RT --> DSP[Hexagon DSP Runtime]
        RT --> APU[APU Runtime]
        RT --> HTA[HTA Runtime]
        
        CPU --> NEON["NEON Optimizations"]
        CPU --> THREAD["Thread Pool"]
        
        GPU --> CL_KERNELS["OpenCL Kernels"]
        GPU --> CL_TUNER["OpenCL Tuner"]
        GPU --> CL_CACHE["OpenCL Cache"]
        
        DSP --> HEX_WRAPPER["Hexagon Wrapper"]
        DSP --> HEX_LIB["Hexagon NN Library"]
        
        APU --> APU_WRAPPER["APU Wrapper"]
        APU --> NEURON["Neuron Delegate Kernel"]
    end
    
    MaceEngine --> RT
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [include/mace/public/mace.h:48-58](), [mace/runtimes/apu/v4/neuron_delegate_kernel.h](), [mace/runtimes/apu/v4/apu_wrapper.h]()

## Supported Hardware Backends

MACE supports the following hardware backends:

| Backend | Enum Value | Description |
|---------|------------|-------------|
| CPU     | RT_CPU     | CPU execution with multi-threading and NEON optimizations (on ARM) |
| GPU     | RT_OPENCL  | GPU acceleration via OpenCL |
| DSP     | RT_HEXAGON | Qualcomm Hexagon DSP execution |
| HTA     | RT_HTA     | Heterogeneous Turbo Acceleration |
| APU     | RT_APU     | AI Processing Unit (e.g., MediaTek APU) |
| HTP     | RT_HTP     | Hexagon Tensor Processor |

Sources: [include/mace/public/mace.h:48-58](), [mace/tools/mace_run.cc:302-311]()

## Backend Selection and Configuration

Hardware backends can be selected through configuration options in the model deployment file or programmatically in code:

### YAML Configuration Example

```yaml
models:
  mobilenet_v1:
    platform: tensorflow
    model_file_path: /path/to/model
    subgraphs:
      - input_tensors:
          - input
        input_shapes:
          - 1,224,224,3
        output_tensors:
          - MobilenetV1/Predictions/Reshape_1
        output_shapes:
          - 1,1001
    runtime: gpu  # Select hardware backend: cpu, gpu, dsp, hta, apu
```

Source: [docs/user_guide/basic_usage.rst:36-52](), [docs/user_guide/advanced_usage.rst:85-88]()

### Programmatic Configuration

```cpp
// Initialize engine with specific device type
DeviceType device_type = DeviceType::GPU;  // or CPU, HEXAGON, APU, etc.

// Configure device-specific parameters
MaceEngineConfig config;

// Configure engine with runtime type
config.SetRuntimeType(static_cast<RuntimeType>(device_type));
```

Source: [docs/user_guide/basic_usage.rst:307-315](), [mace/libmace/mace_engine_config.cc:194-205]()

## Hardware Backend Initialization Flow

The following diagram illustrates the initialization flow for hardware backends:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MaceEngine
    participant Context as RuntimeContext
    participant Runtime as Hardware Runtime
    participant Backend as Hardware Backend

    App->>Engine: CreateMaceEngine(config)
    Engine->>Context: Initialize
    Engine->>Runtime: Init(config)
    Runtime->>Runtime: CreateAllocator()
    Runtime->>Backend: Init Platform-specific Resources
    Backend-->>Runtime: Return Status
    Runtime-->>Engine: Return Status
    Engine-->>App: Return Engine Instance
```

Sources: [mace/libmace/engines/base_engine.cc:39-52](), [mace/runtimes/apu/apu_runtime.cc:38-50]()

## Hardware Backend Details

### 1. CPU Runtime

The CPU runtime is the most portable backend and works on virtually all devices. It uses multi-threading and SIMD instructions when available.

Key features:
- Thread pool for parallel execution
- CPU affinity control for big.LITTLE architectures
- NEON optimizations on ARM platforms
- Support for quantized operations

Configuration options:
- Number of threads
- CPU affinity policy (big cores only, little cores only, etc.)

```cpp
// Example configuration
config.SetCPUThreadPolicy(
    4,  // Number of threads
    CPUAffinityPolicy::AFFINITY_BIG_ONLY  // Use only big cores
);
```

Sources: [include/mace/public/mace.h:104-124](), [mace/libmace/mace_engine_config.cc:128-134]()

### 2. OpenCL GPU Runtime

The GPU runtime utilizes OpenCL to accelerate computation on mobile GPUs. It includes features for performance optimization:

Key features:
- OpenCL kernel compilation and caching
- Kernel parameter tuning for specific SoCs
- Support for FP16 computation for compatible GPUs
- Automatic fallback to CPU for unsupported operations

Configuration options:
- Performance hints (low, normal, high)
- Priority hints (low, normal, high)
- OpenCL binary paths for pre-compiled kernels
- OpenCL parameter paths for tuned parameters

```cpp
// Example configuration
std::shared_ptr<OpenclContext> opencl_context;
opencl_context = GPUContextBuilder()
    .SetStoragePath("/path/to/storage")
    .SetOpenCLBinaryPaths({"/path/to/opencl/binary"})
    .SetOpenCLParameterPath("/path/to/parameter/file")
    .Finalize();
config.SetGPUContext(opencl_context);
config.SetGPUHints(
    GPUPerfHint::PERF_NORMAL,
    GPUPriorityHint::PRIORITY_LOW
);
```

Sources: [include/mace/public/mace.h:272-369](), [docs/user_guide/advanced_usage.rst:338-362]()

### 3. Hexagon DSP Runtime

The Hexagon DSP runtime targets Qualcomm's Hexagon DSP, which is specialized for machine learning workloads:

Key features:
- Offloads computation to Hexagon DSP
- Supports quantized operations
- Power management features

Configuration options:
- Power settings (corner type, DCVS enable, latency)
- Performance type

```cpp
// Example configuration
config.SetHexagonPower(
    HEXAGON_NN_CORNER_TURBO,  // Performance corner
    true,                     // Enable DCVS
    100                       // Sleep latency in microseconds
);
```

Sources: [include/mace/public/mace.h:132-154](), [mace/libmace/mace_engine_config.cc:144-156]()

### 4. APU Runtime

The APU runtime targets AI accelerators like MediaTek's APU:

Key features:
- Integration with platform-specific Neuron APIs
- Support for model caching
- Performance tuning options

Configuration options:
- Boost hint (0-100)
- Preference hint (low power, fast single answer, sustained speed)
- Cache policy (none, store, load, load or store)

```cpp
// Example configuration
config.SetAcceleratorCache(
    APU_CACHE_LOAD_OR_STORE,        // Cache policy
    "/path/to/binary/file",         // Binary cache file
    "/path/to/storage/file"         // Storage cache file
);
config.SetAPUHints(
    100,                                             // Boost hint (0-100)
    APUPreferenceHint::NEURON_PREFER_FAST_SINGLE_ANSWER  // Preference hint
);
```

Sources: [include/mace/public/mace.h:170-175](), [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:65-121]()

## APU Backend Internal Architecture

The APU backend demonstrates how MACE integrates with specialized hardware accelerators:

```mermaid
classDiagram
    class ApuRuntime {
        -apu_wrapper_
        -apu_cache_policy_
        +Init(engine_config)
        +GetApuWrapper()
        +GetCachePolicy()
        +GetPreferenceHint()
        +GetBoostHint()
    }
    
    class ApuWrapper {
        -frontend
        -runtime_
        +Init(net_def, model_data)
        +Run(input_tensors, output_tensors)
        +Uninit()
    }
    
    class NeuronDelegateKernel {
        -neuronapi_
        -nn_model_
        -nn_compilation_
        +Init(net_def, model_data, file_name)
        +BuildGraph(net_def, model_data)
        +CompileModel(net_def, model_data)
        +Eval(input_tensors, output_tensors)
    }
    
    class ApuRefFlow {
        +Init(net_def, model_data)
        +Run(input_tensors, output_tensors)
    }
    
    ApuRuntime --> ApuWrapper : owns
    ApuWrapper --> NeuronDelegateKernel : owns as frontend
    ApuRefFlow --> ApuRuntime : uses
```

Sources: [mace/runtimes/apu/apu_runtime.h:33-56](), [mace/runtimes/apu/v4/apu_wrapper.h:34-55](), [mace/runtimes/apu/v4/neuron_delegate_kernel.h:89-149](), [mace/flows/apu/apu_ref_flow.cc:24-80]()

## Hardware Backend Support Matrix

The table below shows the features and optimizations supported by each hardware backend:

| Feature | CPU | GPU (OpenCL) | Hexagon DSP | APU | HTA |
|---------|-----|--------------|-------------|-----|-----|
| FP32 operations | ✅ | ✅ | ✅ | ✅ | ✅ |
| FP16 operations | ✅ | ✅ | ✅ | ✅ | ✅ |
| Quantized operations | ✅ | ✅ | ✅ | ✅ | ✅ |
| Model caching | - | ✅ | - | ✅ | - |
| Performance tuning | ✅ | ✅ | ✅ | ✅ | ✅ |
| Dynamic shapes | ✅ | ✅ | - | - | - |
| Per-op fallback | ✅ | ✅ | ✅ | ✅ | ✅ |

Sources: [docs/user_guide/advanced_usage.rst:524-542](), [include/mace/public/mace.h:212-223]()

## Performance Considerations

When selecting a hardware backend, consider these factors:

1. **Model Characteristics**: 
   - Convolutional-heavy models generally perform well on GPU and DSP
   - Small models with many control operations may perform better on CPU

2. **Hardware Availability**:
   - Not all devices have all hardware backends (e.g., Hexagon DSP is only on Qualcomm SoCs)
   - Check device compatibility before deploying

3. **Power Efficiency**:
   - DSP and APU backends are typically more power-efficient for ML workloads
   - GPU can have high power consumption for sustained workloads

4. **Latency Requirements**:
   - CPU has predictable latency but may be slower
   - Specialized hardware (DSP, APU) typically offers lower latency for supported operations

5. **Fallback Strategy**:
   - Implement a fallback strategy to CPU when specialized hardware is unavailable

Sources: [docs/user_guide/advanced_usage.rst:526-574](), [docs/introduction.rst:1-66]()

## Example: Running a Model on Different Backends

Here's how to configure MACE to run on different hardware backends:

```cpp
// Common initialization code
std::vector<std::string> input_names = {"input"};
std::vector<std::string> output_names = {"output"};
std::shared_ptr<mace::MaceEngine> engine;
MaceStatus status;
MaceEngineConfig config;

// CPU Backend
config.SetRuntimeType(RuntimeType::RT_CPU);
config.SetCPUThreadPolicy(4, CPUAffinityPolicy::AFFINITY_BIG_ONLY);

// GPU Backend
config.SetRuntimeType(RuntimeType::RT_OPENCL);
auto opencl_context = GPUContextBuilder()
    .SetStoragePath("/path/to/storage")
    .Finalize();
config.SetGPUContext(opencl_context);
config.SetGPUHints(GPUPerfHint::PERF_NORMAL, GPUPriorityHint::PRIORITY_LOW);

// APU Backend
config.SetRuntimeType(RuntimeType::RT_APU);
config.SetAPUHints(100, APUPreferenceHint::NEURON_PREFER_FAST_SINGLE_ANSWER);
config.SetAcceleratorCache(APU_CACHE_LOAD_OR_STORE, 
                          "/path/to/binary", 
                          "/path/to/storage");

// Create engine with the configured backend
status = CreateMaceEngineFromProto(model_graph_data,
                                  model_graph_data_size,
                                  model_weights_data,
                                  model_weights_data_size,
                                  input_names,
                                  output_names,
                                  config,
                                  &engine);
```

Sources: [docs/user_guide/basic_usage.rst:299-345](), [docs/user_guide/advanced_usage.rst:314-333]()

## Related Wiki Pages

For more detailed information on specific backends, please refer to:
- [CPU Runtime](#5.1)
- [OpenCL GPU Runtime](#5.2)
- [Hexagon DSP Runtime](#5.3)
- [APU Runtime](#5.4)

---

# Page: CPU Runtime

# CPU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mace/public/mace.h](include/mace/public/mace.h)
- [include/mace/utils/mace_engine_config.h](include/mace/utils/mace_engine_config.h)
- [mace/core/tensor.h](mace/core/tensor.h)
- [mace/core/workspace.cc](mace/core/workspace.cc)
- [mace/core/workspace.h](mace/core/workspace.h)
- [mace/flows/apu/apu_ref_flow.cc](mace/flows/apu/apu_ref_flow.cc)
- [mace/libmace/mace_engine_config.cc](mace/libmace/mace_engine_config.cc)
- [mace/runtimes/apu/apu_runtime.cc](mace/runtimes/apu/apu_runtime.cc)
- [mace/runtimes/apu/apu_runtime.h](mace/runtimes/apu/apu_runtime.h)
- [mace/runtimes/apu/v4/apu_wrapper.cc](mace/runtimes/apu/v4/apu_wrapper.cc)
- [mace/runtimes/apu/v4/apu_wrapper.h](mace/runtimes/apu/v4/apu_wrapper.h)
- [mace/runtimes/apu/v4/neuron_delegate_builder.h](mace/runtimes/apu/v4/neuron_delegate_builder.h)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc](mace/runtimes/apu/v4/neuron_delegate_kernel.cc)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h](mace/runtimes/apu/v4/neuron_delegate_kernel.h)
- [mace/runtimes/apu/v4/neuron_implementation.cc](mace/runtimes/apu/v4/neuron_implementation.cc)
- [mace/tools/mace_run.cc](mace/tools/mace_run.cc)

</details>



The CPU Runtime is the fundamental execution backend for MACE (Mobile AI Compute Engine), responsible for running deep learning operations on the CPU. It provides optimized implementation of neural network operations, efficient memory management, and parallelization strategies for multi-core CPUs.

## Purpose and Scope

This document covers the architecture and key components of the CPU Runtime, including memory management, thread management, and optimization features. For information about other hardware backends like GPU, see [OpenCL GPU Runtime](#5.2), or for DSP see [Hexagon DSP Runtime](#5.3).

## CPU Runtime Architecture

```mermaid
graph TD
    subgraph "MACE Engine"
        Engine["MaceEngine"]
        Ops["Operations"]
    end
    
    subgraph "Runtime System"
        Engine --> RuntimeInterface["Runtime Base Class"] 
        RuntimeInterface --> CPURuntime["CPU Runtime"]
        Ops --> CPUOps["CPU Operation Implementations"]
    end
    
    subgraph "CPU Components"
        CPURuntime --> ThreadPool["Thread Pool"]
        CPURuntime --> CPUAlloc["CPU Allocator"]
        CPURuntime --> MemManager["Memory Manager"]
        CPUOps --> NEON["NEON Optimized Kernels"]
        CPUOps --> FallbackImpl["Fallback Implementations"]
    end
    
    subgraph "Memory Management"
        MemManager --> TensorBuffer["Tensor Buffers"]
        CPUAlloc --> MemoryPool["Memory Pool"]
    end
    
    subgraph "Thread Management" 
        ThreadPool --> AffinityPolicy["CPU Affinity Policy"]
        ThreadPool --> WorkerThreads["Worker Threads"]
    end
```

The CPU Runtime serves as the default backend for MACE and is always available regardless of platform. It connects to the MaceEngine through the Runtime interface, managing memory allocation, thread scheduling, and operation execution.

Sources: mace/core/runtime/runtime.h, mace/core/tensor.h, mace/core/workspace.h

## Memory Management

The CPU Runtime manages memory through a specialized allocator that handles tensor data storage. Tensors are the primary data structure in MACE, representing multidimensional arrays used for inputs, outputs, and intermediate results.

### Tensor Memory Management

```mermaid
sequenceDiagram
    participant Engine as MaceEngine
    participant Runtime as CPURuntime
    participant Workspace
    participant Tensor
    participant Buffer
    
    Engine->>Workspace: CreateTensor(name, runtime, dtype)
    Workspace->>Tensor: new Tensor(runtime, dtype)
    Tensor->>Tensor: Create Buffer
    Engine->>Runtime: AllocateBufferForTensor(tensor)
    Runtime->>Buffer: Allocate memory
    Tensor->>Buffer: Map() to access data
    Note over Tensor,Buffer: User code works with mapped data
    Tensor->>Buffer: UnMap() after use
```

The CPU Runtime allocates memory for tensors when they are created or resized. The Tensor class provides a `Map()/UnMap()` mechanism for accessing the underlying data, ensuring proper memory handling.

Sources: mace/core/tensor.h:221-233, mace/core/workspace.cc:58-70

### Memory Types and Buffer Management

CPU Runtime primarily works with `CPU_BUFFER` memory type, which is simple contiguous memory buffers in RAM. Each tensor has an associated buffer, which is managed by the CPU Runtime's allocator.

Key features of CPU Runtime's memory management:
- Zero-copy data access when possible
- Memory padding for alignment optimization
- Supports reuse of tensor buffers to minimize allocations

Sources: mace/core/tensor.h:167-195, mace/core/workspace.cc:126-177

## Thread Management

The CPU Runtime leverages multiple cores through a thread pool implementation. Thread management is configurable through CPU affinity policies.

### CPU Affinity Policies

```mermaid
graph TD
    subgraph "CPU Affinity Policies"
        NONE["AFFINITY_NONE<br>Use all available cores"]
        BIG["AFFINITY_BIG_ONLY<br>Use only big cores"]
        LITTLE["AFFINITY_LITTLE_ONLY<br>Use only little cores"]
        HIGH_PERF["AFFINITY_HIGH_PERFORMANCE<br>Use highest frequency cores"]
        POWER_SAVE["AFFINITY_POWER_SAVE<br>Use lowest frequency cores"]
    end
    
    Config["MaceEngineConfig"] --> |"SetCPUThreadPolicy()"| NONE
    Config --> |"SetCPUThreadPolicy()"| BIG
    Config --> |"SetCPUThreadPolicy()"| LITTLE
    Config --> |"SetCPUThreadPolicy()"| HIGH_PERF
    Config --> |"SetCPUThreadPolicy()"| POWER_SAVE
    
    NONE --> ThreadPool["Thread Pool"]
    BIG --> ThreadPool
    LITTLE --> ThreadPool
    HIGH_PERF --> ThreadPool
    POWER_SAVE --> ThreadPool
    
    ThreadPool --> Execution["Parallel Execution"]
```

The CPU Runtime's thread management can be configured through the `MaceEngineConfig`:

```cpp
MaceStatus SetCPUThreadPolicy(int num_threads_hint, CPUAffinityPolicy policy);
```

The policy options allow for balancing between performance and power consumption, particularly valuable on heterogeneous architectures with big.LITTLE core configurations.

Sources: mace/public/mace.h:103-124, mace/tools/mace_run.cc:174-175, mace/libmace/mace_engine_config.cc:128-134

## CPU Runtime Initialization and Configuration

CPU Runtime initialization happens when a `MaceEngine` is created with CPU as the target runtime. The configuration process involves:

### Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_threads` | Number of worker threads | Number of cores |
| `cpu_affinity_policy` | Thread binding strategy | `AFFINITY_NONE` |

Example configuration:

```cpp
MaceEngineConfig config;
config.SetCPUThreadPolicy(4, CPUAffinityPolicy::AFFINITY_BIG_ONLY);
```

This configuration would use 4 threads bound to big cores only, which would provide maximum performance for compute-intensive models.

Sources: mace/tools/mace_run.cc:168-175, mace/libmace/mace_engine_config.cc:25-40

## CPU Runtime Execution Flow

### Operation Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MaceEngine
    participant Runtime as CPURuntime
    participant OpRegistry as OperationRegistry
    participant Op as Operation
    participant ThreadPool
    
    App->>Engine: Run(inputs, outputs)
    Engine->>Runtime: Execute operations
    Runtime->>OpRegistry: GetOperation(op_type)
    OpRegistry-->>Runtime: Return operation implementation
    Runtime->>Op: Run(context)
    
    alt Multi-threaded operation
        Op->>ThreadPool: Compute with multiple threads
        ThreadPool-->>Op: Return results
    else Single-threaded operation
        Op->>Op: Execute directly
    end
    
    Op-->>Runtime: Operation complete
    Runtime-->>Engine: Execution finished
    Engine-->>App: Return outputs
```

During execution, the CPU Runtime:
1. Receives inputs as tensors from the MaceEngine
2. Maps these tensors to access the underlying data
3. Finds the appropriate CPU implementation for each operation
4. Schedules operations on the thread pool for parallel execution when possible
5. Manages intermediate tensors and memory
6. Produces output tensors with results

Sources: mace/tools/mace_run.cc:411-426, mace/core/workspace.cc:78-85

## CPU Optimizations

The CPU Runtime implements various optimizations to maximize performance:

1. **NEON SIMD Instructions**: On ARM platforms, the CPU Runtime uses NEON SIMD (Single Instruction Multiple Data) instructions for vectorized computation.

2. **Memory Alignment**: Tensor data can be padded to ensure proper alignment for optimal CPU cache performance.

3. **Quantization Support**: CPU Runtime supports various quantization formats (uint8, int16, etc.) to accelerate inference with minimal precision loss.

4. **Thread Pool Efficiency**: Workloads are balanced across threads to maximize utilization of available cores.

5. **Operation Fusion**: Where possible, multiple operations are fused to reduce memory transfers.

Sources: mace/core/tensor.h:32-37, mace/tools/mace_run.cc:214-246

## Tensor Data Management

The CPU Runtime interacts with tensors through their buffers. Tensor data can exist in multiple formats, which the CPU Runtime must handle appropriately:

```mermaid
graph LR
    subgraph "Tensor Data Types"
        FLOAT["DT_FLOAT"]
        HALF["DT_HALF"]
        BFLOAT16["DT_BFLOAT16"]
        INT8["DT_INT8"]
        UINT8["DT_UINT8"]
        INT32["DT_INT32"]
    end
    
    subgraph "CPU Runtime Handlers"
        FLOAT_HANDLER["Native float handlers"]
        QUANT_HANDLER["Quantized handlers"]
        HALF_HANDLER["Half precision handlers"]
    end
    
    FLOAT --> FLOAT_HANDLER
    HALF --> HALF_HANDLER
    BFLOAT16 --> HALF_HANDLER
    INT8 --> QUANT_HANDLER
    UINT8 --> QUANT_HANDLER
    INT32 --> FLOAT_HANDLER
```

For each data type, the CPU Runtime provides specialized implementations to handle operations efficiently. Type conversion happens when necessary (e.g., when working with quantized models).

Sources: mace/core/tensor.h:78-101, mace/core/workspace.cc:157-169

## Integration with MACE Framework

### Runtime Selection

CPU Runtime is selected when:
1. It's explicitly specified in the configuration
2. The target operation is not supported by other hardware backends
3. As a fallback when other runtimes fail

The `MaceEngine` automatically routes operations to the appropriate runtime based on operation support and configuration.

Sources: mace/tools/mace_run.cc:302-316, mace/public/mace.h:48-58

## Conclusion

The CPU Runtime provides the fundamental execution capability for MACE, offering a balance of performance, compatibility, and power efficiency. While other hardware backends like GPU or DSP may offer higher performance for specific operations, the CPU Runtime ensures that all operations can be executed on any device, making it an essential component of the MACE framework.

---

# Page: OpenCL GPU Runtime

# OpenCL GPU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/utils/rwlock.h](mace/utils/rwlock.h)
- [repository/git/git_configure.bzl](repository/git/git_configure.bzl)
- [repository/opencl-kernel/opencl_kernel_configure.bzl](repository/opencl-kernel/opencl_kernel_configure.bzl)

</details>



The OpenCL GPU Runtime is MACE's hardware backend for executing neural network operations on GPU devices through OpenCL. This component enables MACE to leverage GPU acceleration on mobile and embedded devices, providing significant performance improvements for compute-intensive operations while maintaining power efficiency.

For information about other hardware backends like CPU, DSP, or APU, see [Hardware Backends](#5).

## 1. Architecture Overview

The OpenCL GPU Runtime is designed as a specialized implementation of MACE's Runtime interface, providing GPU acceleration through the OpenCL framework.

### OpenCL Runtime Architecture

```mermaid
classDiagram
    class "Runtime" {
        +Init()
        +AllocateBufferForTensor()
        +MapBuffer()
        +UnMapBuffer()
    }
    
    class "OpenCLRuntime" {
        -command_queue_
        -context_
        -devices_
        -program_map_
        -built_program_key_map_
        -kernel_map_
        -tuner_
        -kwg_size_
        -rw_lock_
        +Init()
        +AllocateBufferForTensor()
        +BuildProgram()
        +GetKernel()
        +CreateCommandQueue()
        +GetCommandQueue()
        +GetContext()
        +GetDeviceMaxWorkGroupSize()
        +GetTuner()
        +GetDeviceType()
    }
    
    class "OpenCLBufferAllocator" {
        +New(size)
        +Allocate(size)
        +MapBuffer()
        +UnmapBuffer()
        +GetMemoryType()
    }
    
    class "CLCommandQueue" {
        -cl_command_queue
        +EnqueueNDRangeKernel()
        +EnqueueReadBuffer()
        +EnqueueWriteBuffer()
        +Finish()
    }
    
    class "CLContext" {
        -cl_context
        -cl_device_id
        +CreateBuffer()
        +CreateSubBuffer()
        +GetDeviceInfo()
    }
    
    class "OpenCLKernel" {
        -cl_kernel
        +SetArgument()
        +SetLocalArg()
    }
    
    class "OpenCLTuner" {
        -param_table_
        +TuneGemmKernel()
        +TuneConv2dKernel()
        +TuneLocalWorkSize()
        +GetTuningResult()
        +StoreToFile()
        +LoadFromFile()
    }
    
    Runtime <|-- "OpenCLRuntime"
    "OpenCLRuntime" --> "OpenCLBufferAllocator" : uses
    "OpenCLRuntime" --> "CLCommandQueue" : manages
    "OpenCLRuntime" --> "CLContext" : manages
    "OpenCLRuntime" --> "OpenCLKernel" : manages
    "OpenCLRuntime" --> "OpenCLTuner" : uses
```

Sources: Context from diagrams in the problem statement and inference from the code structure

## 2. Key Components

### 2.1 OpenCL Context and Command Queue

The OpenCL runtime initializes and manages the OpenCL context and command queue, which are fundamental to OpenCL operations:

- **OpenCL Context**: Manages the environment for OpenCL execution and memory objects
- **Command Queue**: Schedules commands for execution on the GPU device

The OpenCL runtime provides methods to get access to these components:
- `GetCommandQueue()`: Returns the command queue for execution
- `GetContext()`: Returns the OpenCL context for creating buffers

### 2.2 OpenCL Kernel Management

The OpenCL runtime manages a collection of kernels for various operations. These kernels are compiled from source code and cached for efficient reuse.

```mermaid
flowchart TB
    subgraph "OpenCL Kernel Management"
        A["Kernel Source Files"] --> B["BuildProgram()"]
        B --> C["Compiled Program"]
        C --> D["GetKernel()"]
        D --> E["OpenCL Kernel"]
        E --> F["EnqueueNDRangeKernel()"]
        
        G["program_map_"] -.-> B
        H["kernel_map_"] -.-> D
    end
```

Sources: Inferred from system architecture and [repository/opencl-kernel/opencl_kernel_configure.bzl:26-70]()

### 2.3 Thread Safety with Read-Write Locks

The OpenCL runtime uses read-write locks to ensure thread safety when accessing shared resources:

```mermaid
flowchart TD
    subgraph "Thread Safety Model"
        A["Multiple Threads"] --> B["RWMutex"]
        B --> C["ReadLock for Kernel Execution"]
        B --> D["WriteLock for Kernel Compilation"]
    end
```

Sources: [mace/utils/rwlock.h:27-97]()

## 3. OpenCL Kernel Library

MACE provides an extensive library of optimized OpenCL kernels for neural network operations. These kernels are stored as source code and compiled at runtime with device-specific optimizations.

### 3.1 Available Kernels

The following table shows some of the key OpenCL kernels available in MACE:

| Category | Kernels |
|----------|---------|
| Convolution | conv_2d.cl, conv_2d_1x1.cl, conv_2d_3x3.cl, depthwise_conv2d.cl |
| Pooling | pooling.cl, pooling_buffer.cl |
| Element-wise | eltwise.cl, activation.cl |
| Memory Transformation | buffer_to_image.cl, buffer_transform.cl |
| Matrix Operations | matmul.cl, fully_connected.cl |
| Normalization | batch_norm.cl, instance_norm.cl, mvnorm.cl |
| Reshaping | transpose.cl, concat.cl, split.cl |
| Resizing | resize_bilinear.cl, resize_nearest_neighbor.cl, resize_bicubic.cl |

Sources: [repository/opencl-kernel/opencl_kernel_configure.bzl:27-70]()

### 3.2 Kernel Encryption

For security and intellectual property protection, MACE provides a mechanism to encrypt OpenCL kernels:

```mermaid
flowchart LR
    subgraph "Kernel Encryption Process"
        A["OpenCL Kernel Sources"] --> B["encrypt_opencl_codegen.py"]
        B --> C["Encrypted Kernel Code"]
        C --> D["Compiled into MACE Library"]
    end
```

Sources: [repository/opencl-kernel/opencl_kernel_configure.bzl:72-79]()

## 4. Memory Management

### 4.1 Buffer Allocation

The OpenCL runtime handles the allocation of GPU memory for tensors through its buffer allocator:

```mermaid
flowchart TD
    subgraph "Buffer Allocation Process"
        A["Tensor"] --> B["AllocateBufferForTensor()"]
        B --> C["OpenCLBufferAllocator"]
        C --> D["cl_mem Buffer"]
        D --> E["GPU Memory"]
    end
```

### 4.2 Memory Layout Transformation

MACE supports both buffer-based and image-based memory layouts in OpenCL:

- **Buffer-based**: Linear memory layout, compatible with CPU tensors
- **Image-based**: 2D texture memory with hardware-accelerated access patterns

Special kernels handle the transformation between these formats:
- `buffer_to_image.cl`: Converts buffer data to OpenCL image format
- `buffer_transform.cl`: Performs various transformations on buffer data

## 5. Execution Flow

The typical flow for executing an operation using the OpenCL runtime:

```mermaid
sequenceDiagram
    participant Op as "Operation"
    participant Runtime as "OpenCLRuntime"
    participant Queue as "Command Queue"
    participant Kernel as "OpenCL Kernel"
    participant GPU as "GPU Device"
    
    Op->>Runtime: GetKernel(kernel_name)
    Runtime->>Kernel: Compile if needed
    Runtime->>Op: Return kernel
    Op->>Kernel: SetArguments(input, output, params)
    Op->>Runtime: GetCommandQueue()
    Runtime->>Op: Return command queue
    Op->>Queue: EnqueueNDRangeKernel(kernel, global_size, local_size)
    Queue->>GPU: Execute kernel
    Op->>Queue: Finish() (if sync required)
```

## 6. Performance Optimization

### 6.1 Kernel Tuning

The OpenCL runtime includes a tuning system to optimize kernel execution parameters:

```mermaid
flowchart TD
    subgraph "Kernel Parameter Tuning"
        A["OpenCLTuner"] --> B["TuneXXXKernel()"]
        B --> C["Run with Different Parameters"]
        C --> D["Measure Performance"]
        D --> E["Store Best Parameters"]
        E --> F["param_table_"]
        F --> G["Future Kernel Executions"]
    end
```

Key tunable parameters include:
- Workgroup sizes
- Local memory usage
- Specialized kernel implementations for specific input sizes
- Unrolling factors

### 6.2 Operation-Specific Optimizations

Different operations have specialized optimizations:

1. **Convolution**:
   - 1x1 convolutions use a specialized matrix multiplication approach
   - 3x3 convolutions use techniques like Winograd transform
   - Depthwise convolutions have dedicated kernels

2. **Element-wise operations**:
   - Fused with activation functions
   - Vectorized implementations

3. **Memory layout optimizations**:
   - Image-based storage for certain operations
   - Buffer-based for others, depending on access patterns

## 7. Integration with MACE

The OpenCL GPU Runtime integrates with the broader MACE framework as follows:

```mermaid
flowchart TB
    subgraph "MACE Framework"
        A["MaceEngine"] --> B["Graph Execution"]
        B --> C["Operation Dispatch"]
        C --> D["GPU Operations"]
        D --> E["OpenCLRuntime"]
        E --> F["OpenCL Kernels"]
        F --> G["GPU Hardware"]
    end
```

The OpenCL runtime is used when:
1. The `device_type` is set to GPU in the engine configuration
2. The operation has an OpenCL implementation
3. The target device supports OpenCL

## 8. Usage Considerations

### 8.1 Performance Tradeoffs

- **Memory Allocation**: GPU memory allocation can be expensive, so the runtime tries to reuse memory when possible
- **Host-Device Transfer**: Data transfer between CPU and GPU is minimized
- **Synchronization**: Operations are generally asynchronous, with explicit synchronization points

### 8.2 OpenCL Version Support

The OpenCL runtime is designed to be compatible with OpenCL 1.2, which is widely supported on mobile GPUs from various vendors.

---

# Page: Hexagon DSP Runtime

# Hexagon DSP Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/proto/mace.proto](mace/proto/mace.proto)
- [mace/python/tools/operator.jinja2](mace/python/tools/operator.jinja2)
- [mace/runtimes/hexagon/dsp/hexagon_dsp_wrapper.cc](mace/runtimes/hexagon/dsp/hexagon_dsp_wrapper.cc)
- [third_party/nnlib/arm64-v8a/libhexagon_controller.so](third_party/nnlib/arm64-v8a/libhexagon_controller.so)
- [third_party/nnlib/armeabi-v7a/libhexagon_controller.so](third_party/nnlib/armeabi-v7a/libhexagon_controller.so)
- [third_party/nnlib/hexagon_nn.h](third_party/nnlib/hexagon_nn.h)
- [third_party/nnlib/ops.h](third_party/nnlib/ops.h)
- [third_party/nnlib/v60/libhexagon_nn_skel.so](third_party/nnlib/v60/libhexagon_nn_skel.so)
- [third_party/nnlib/v65/libhexagon_nn_skel.so](third_party/nnlib/v65/libhexagon_nn_skel.so)
- [third_party/nnlib/v66/libhexagon_nn_skel.so](third_party/nnlib/v66/libhexagon_nn_skel.so)
- [tools/python/micro_converter.py](tools/python/micro_converter.py)
- [tools/python/template/operator.jinja2](tools/python/template/operator.jinja2)
- [tools/python/transform/hexagon_converter.py](tools/python/transform/hexagon_converter.py)

</details>



## Purpose and Scope

The Hexagon DSP Runtime is a specialized hardware backend in MACE (Mobile AI Compute Engine) that enables neural network execution on Qualcomm's Hexagon Digital Signal Processor (DSP). This backend is specifically designed for Qualcomm Snapdragon mobile processors, providing optimized performance for quantized neural networks by leveraging the DSP's vector capabilities.

This document covers the architecture, conversion pipeline, and operation of the Hexagon DSP backend. For information about other hardware backends such as CPU or GPU, see [CPU Runtime](#5.1) and [OpenCL GPU Runtime](#5.2).

## Architecture Overview

The Hexagon DSP Runtime integrates with MACE through a conversion process that transforms the internal model representation into a format compatible with Qualcomm's Hexagon Neural Network (NN) library. The runtime communicates with the DSP through a hardware abstraction layer, providing memory management and execution coordination.

```mermaid
flowchart TB
    subgraph "MACE System"
        MaceMod["MACE Model"]
        
        subgraph "Hexagon DSP Runtime"
            HexConv["HexagonConverter"]
            HexRt["HexagonRuntime"]
            HexCont["Hexagon Controller"]
        end
        
        subgraph "Hardware"
            DSP["Hexagon DSP"]
        end
        
        MaceMod --> HexConv
        HexConv --> HexRt
        HexRt <--> HexCont
        HexCont <--> DSP
    end
    
    class MaceMod,HexConv,HexRt,HexCont,DSP white
```

**Hexagon DSP Runtime Components:**

1. **HexagonConverter**: Transforms MACE's model representation to Hexagon NN format with proper quantization
2. **HexagonRuntime**: Manages memory allocation, tensor operations, and coordinates execution
3. **Hexagon Controller**: Interface layer to the DSP hardware through the Hexagon NN library

Sources: [tools/python/transform/hexagon_converter.py:132-202](), [third_party/nnlib/hexagon_nn.h:74-104]()

## Conversion Pipeline

The conversion process takes a MACE model and transforms it for execution on the Hexagon DSP. This includes converting operations, managing quantization, and setting up proper memory layouts.

```mermaid
flowchart LR
    subgraph "Model Conversion"
        A["MACE Model"] --> B["HexagonConverter"]
        B --> C["Node Conversion"]
        C --> D["Quantization"]
        D --> E["Operation Mapping"]
        E --> F["Hexagon NN Model"]
    end
    
    subgraph "Memory Layout"
        G["Input Tensors"]
        H["Constant Tensors"]
        I["Weight Tensors"]
        J["Output Tensors"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    class A,B,C,D,E,F,G,H,I,J white
```

### Operation Conversion

The `HexagonConverter` class maps MACE operations to their Hexagon equivalents using operator-specific conversion methods. It handles the differences in operation parameters, input/output specifications, and data formats.

```mermaid
classDiagram
    class HexagonConverter {
        +run()
        -convert_ops()
        -pre_convert()
        -post_convert()
        -convert_activation()
        -convert_conv2d()
        -convert_pooling()
        -convert_elementwise()
        -add_min_max_const_node()
    }
    
    class OperatorDef {
        +name: string
        +type: string
        +input: string[]
        +output: string[]
        +quantize_info: QuantizeActivationInfo[]
    }
    
    HexagonConverter --> OperatorDef: transforms
```

The conversion process includes several key steps:

1. **Pre-conversion setup**: Prepares tensors and adds port information for proper addressing
2. **Operation-specific conversion**: Each MACE operation is converted to its Hexagon equivalent
3. **Quantization handling**: Manages quantization parameters for optimal inference
4. **Post-conversion finalization**: Adds output shapes, data types, and other metadata

Sources: [tools/python/transform/hexagon_converter.py:497-528](), [tools/python/transform/hexagon_converter.py:132-144]()

### Supported Operations

The Hexagon DSP backend supports a subset of neural network operations, with a focus on common operations used in mobile inference.

| MACE Operation Type | Hexagon Operation Type | Support Notes |
|---------------------|------------------------|---------------|
| Convolution2D | Supernode_8x8p32to8 | 8-bit quantized convolution |
| DepthwiseConv2d | DepthwiseSupernode_8x8p32to8 | 8-bit quantized depthwise convolution |
| Pooling | QuantizedMaxPool_8, QuantizedAvgPool_8 | Max and average pooling |
| Activation | QuantizedRelu_8, QuantizedTanh_8, etc. | Various activation functions |
| Eltwise | QuantizedAdd_8p8to8, QuantizedMul_8x8to8, etc. | Element-wise operations |
| FullyConnected | SuperFC_8x8p32to8 | Fully connected layers |
| Reshape | QuantizedReshape | Tensor reshaping |
| Concat | QuantizedConcat_8 | Tensor concatenation |
| Softmax | QuantizedSoftmax_8 | Softmax activation |

Sources: [tools/python/transform/hexagon_converter.py:44-85](), [third_party/nnlib/ops.h:102-193]()

## Runtime Execution

The execution process involves preparing input data, transferring it to the DSP, running computation, and retrieving results.

```mermaid
sequenceDiagram
    participant App as "MACE Application"
    participant MEngine as "MaceEngine"
    participant HexRT as "HexagonRuntime"
    participant HexNN as "Hexagon NN Library"
    participant DSP as "Hexagon DSP"
    
    App->>MEngine: Run(inputs, outputs)
    MEngine->>HexRT: Execute()
    HexRT->>HexRT: PrepareInputData()
    HexRT->>HexNN: hexagon_nn_execute()
    HexNN->>DSP: Process on DSP
    DSP-->>HexNN: Return results
    HexNN-->>HexRT: Results
    HexRT->>HexRT: ProcessOutputData()
    HexRT-->>MEngine: Return outputs
    MEngine-->>App: Return results
```

### Memory Management

The Hexagon DSP Runtime manages memory transfers between the CPU and DSP, handling the following aspects:

1. **Input Preparation**: Quantizes floating-point input data to 8-bit format
2. **Weight Management**: Pre-quantized weights are loaded into DSP memory
3. **Output Processing**: Dequantizes results back to floating-point if needed
4. **Memory Optimization**: Minimizes data transfers between CPU and DSP

Sources: [tools/python/transform/hexagon_converter.py:348-423](), [third_party/nnlib/hexagon_nn.h:128-137]()

## Quantization Approach

The Hexagon DSP primarily operates on quantized values for efficiency. The conversion pipeline handles quantization in a systematic way:

```mermaid
flowchart TB
    A["Float Tensors"] --> B["QuantizeINPUT_f_to_8"]
    B --> C["Quantized Operations"]
    C --> D["DequantizeOUTPUT_8tof"]
    D --> E["Float Results"]
    
    class A,B,C,D,E white
```

1. **Input Quantization**: Floating-point inputs are quantized using the `QuantizeINPUT_f_to_8` operation
2. **Quantized Processing**: All operations run on quantized data (typically 8-bit)
3. **Output Dequantization**: Results are dequantized using the `DequantizeOUTPUT_8tof` operation

The quantization parameters (scale and zero point) are stored in the model and used during runtime.

Sources: [tools/python/transform/hexagon_converter.py:275-303](), [tools/python/transform/hexagon_converter.py:348-370]()

## API and Integration

The Hexagon DSP Runtime is integrated with the rest of MACE through specific API points:

```mermaid
classDiagram
    class MaceEngine {
        +Run(inputs, outputs)
    }
    
    class Runtime {
        <<abstract>>
        +Init()
        +Allocate()
        +Execute()
    }
    
    class HexagonRuntime {
        +Init()
        +Allocate()
        +Execute()
        -hexagon_controller_
    }
    
    class HexagonController {
        +Init()
        +ExecuteGraph()
        +Finalize()
    }
    
    MaceEngine --> Runtime: uses
    Runtime <|-- HexagonRuntime: implements
    HexagonRuntime --> HexagonController: uses
```

### Key API Functions

The Hexagon DSP Runtime exposes several key functions through the Hexagon NN library:

| Function | Description |
|----------|-------------|
| `hexagon_nn_init` | Initialize the Hexagon NN library |
| `hexagon_nn_append_node` | Add a node to the computational graph |
| `hexagon_nn_append_const_node` | Add a constant node (e.g., weights) |
| `hexagon_nn_prepare` | Prepare the graph for execution |
| `hexagon_nn_execute` | Execute the graph with given inputs |
| `hexagon_nn_teardown` | Clean up resources |

Sources: [third_party/nnlib/hexagon_nn.h:257-278](), [third_party/nnlib/hexagon_nn.h:279-296]()

## Limitations and Considerations

When working with the Hexagon DSP Runtime, consider the following limitations:

1. **Operation Support**: Not all MACE operations are supported on Hexagon DSP
2. **Quantization Required**: The Hexagon DSP primarily works with quantized models
3. **Platform Dependency**: Only available on devices with Qualcomm Snapdragon processors
4. **Memory Constraints**: DSP has limited memory compared to CPU/GPU

Sources: [tools/python/transform/hexagon_converter.py:44-85](), [tools/python/transform/hexagon_converter.py:498-502]()

## Conclusion

The Hexagon DSP Runtime provides specialized acceleration for neural network inference on Qualcomm Snapdragon devices. Through automatic conversion, quantization, and execution management, MACE enables developers to leverage the power-efficient DSP without manually handling the complexities of DSP programming.

---

# Page: APU Runtime

# APU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mace/public/mace.h](include/mace/public/mace.h)
- [include/mace/utils/mace_engine_config.h](include/mace/utils/mace_engine_config.h)
- [mace/flows/apu/apu_ref_flow.cc](mace/flows/apu/apu_ref_flow.cc)
- [mace/libmace/mace_engine_config.cc](mace/libmace/mace_engine_config.cc)
- [mace/runtimes/apu/apu_runtime.cc](mace/runtimes/apu/apu_runtime.cc)
- [mace/runtimes/apu/apu_runtime.h](mace/runtimes/apu/apu_runtime.h)
- [mace/runtimes/apu/v4/apu_wrapper.cc](mace/runtimes/apu/v4/apu_wrapper.cc)
- [mace/runtimes/apu/v4/apu_wrapper.h](mace/runtimes/apu/v4/apu_wrapper.h)
- [mace/runtimes/apu/v4/neuron_delegate_builder.h](mace/runtimes/apu/v4/neuron_delegate_builder.h)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc](mace/runtimes/apu/v4/neuron_delegate_kernel.cc)
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h](mace/runtimes/apu/v4/neuron_delegate_kernel.h)
- [mace/runtimes/apu/v4/neuron_implementation.cc](mace/runtimes/apu/v4/neuron_implementation.cc)
- [mace/tools/mace_run.cc](mace/tools/mace_run.cc)

</details>



The APU Runtime is the hardware backend for running MACE (Mobile AI Compute Engine) models on AI Processing Units (APUs). It provides an interface for executing deep learning models on MediaTek APU hardware accelerators, which are designed specifically for neural network computation.

For information about other hardware backends, see [Hardware Backends](#5), [CPU Runtime](#5.1), [OpenCL GPU Runtime](#5.2), and [Hexagon DSP Runtime](#5.3).

## Overview of APU Runtime

The APU Runtime system provides a bridge between the MACE framework and MediaTek's Neuron API, which is the native API for interacting with APU hardware. This runtime enables model execution on APU with various performance optimization options, including caching compiled models for faster initialization and tuning execution parameters for performance or power efficiency.

```mermaid
flowchart TB
    subgraph "MACE Engine"
        MaceEngine["MaceEngine"]
        CommonFp32Flow["CommonFp32Flow"]
        ApuRefFlow["ApuRefFlow"]
    end
    
    subgraph "APU Runtime System"
        ApuRuntime["ApuRuntime"]
        ApuWrapper["ApuWrapper"]
        NeuronDelegateKernel["NeuronDelegateKernel"]
    end
    
    subgraph "Neuron API"
        NeuronApi["NeuronApi"]
        NeuronModel["NeuronModel"]
        NeuronCompilation["NeuronCompilation"]
        NeuronExecution["NeuronExecution"]
    end
    
    subgraph "Hardware"
        APU["MediaTek APU"]
    end
    
    MaceEngine --> CommonFp32Flow
    CommonFp32Flow --> ApuRefFlow
    ApuRefFlow --> ApuRuntime
    ApuRuntime --> ApuWrapper
    ApuWrapper --> NeuronDelegateKernel
    NeuronDelegateKernel --> NeuronApi
    NeuronApi --> NeuronModel
    NeuronApi --> NeuronCompilation
    NeuronApi --> NeuronExecution
    NeuronApi --> APU
```

Sources: 
- [mace/runtimes/apu/apu_runtime.h:15-71]()
- [mace/runtimes/apu/v4/apu_wrapper.h:15-62]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h:15-156]()

## APU Runtime Architecture

The APU Runtime is composed of several key components that work together to enable model execution on MediaTek APU hardware:

1. **ApuRuntime** - The main runtime class that implements the Runtime interface and manages APU resources
2. **ApuWrapper** - Wrapper class providing a simplified interface to the Neuron API implementation
3. **NeuronDelegateKernel** - Core delegate implementation handling model compilation and execution
4. **Neuron API** - MediaTek's API for APU hardware communication (loaded dynamically from system libraries)

```mermaid
classDiagram
    class Runtime {
        +Init(engineConfig, memType)
        +GetRuntimeType()
        +GetMemoryManager(memType)
    }
    
    class ApuRuntime {
        -apu_wrapper_
        -apu_cache_policy_
        -apu_binary_file_
        -apu_storage_file_
        -apu_boost_hint_
        -apu_preference_hint_
        +Init(engineConfig, memType)
        +GetRuntimeType()
        +GetApuWrapper()
        +GetCachePolicy()
        +GetPreferenceHint()
        +GetBoostHint()
        +GetCacheStorePath()
        +GetCacheLoadPath()
    }
    
    class ApuWrapper {
        -neuron_
        -frontend
        -runtime_
        -initialised_
        +Init(netDef, modelData, preferenceHint, fileName, load, store)
        +Run(inputTensors, outputTensors, boostHint)
        +Uninit()
    }
    
    class NeuronDelegateKernel {
        -neuronapi_
        -nn_model_
        -nn_compilation_
        -input_infos_
        -output_infos_
        -nn_input_memory_
        -nn_output_memory_
        +Init(netDef, modelData, fileName, preferenceHint, load, store)
        +Eval(inputTensors, outputTensors, boostHint)
        -SetInputAndOutput()
        -AddOpsAndTensors()
        -BuildGraph()
        -CompileModel()
        -PrepareInputTensors()
        -PrepareOutputTensors()
        -TransposeOutputTensors()
    }
    
    Runtime <|-- ApuRuntime
    ApuRuntime o-- ApuWrapper
    ApuWrapper o-- NeuronDelegateKernel
```

Sources:
- [mace/runtimes/apu/apu_runtime.h:33-68]()
- [mace/runtimes/apu/v4/apu_wrapper.h:34-56]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h:89-150]()

## APU Runtime Configuration

The APU Runtime can be configured through `MaceEngineConfig`, which provides several methods for controlling APU execution behavior. The main configuration parameters include:

1. **APU Boost Hint** - Controls the APU frequency (0-100, from lowest to highest)
2. **APU Preference Hint** - Sets the execution preference mode:
   - `NEURON_PREFER_LOW_POWER`: Prioritize power efficiency
   - `NEURON_PREFER_FAST_SINGLE_ANSWER`: Prioritize single inference speed
   - `NEURON_PREFER_SUSTAINED_SPEED`: Prioritize sustained performance
3. **Accelerator Cache Policy** - Controls model caching behavior:
   - `ACCELERATOR_CACHE_NONE`: No caching
   - `ACCELERATOR_CACHE_STORE`: Compile and store the model
   - `ACCELERATOR_CACHE_LOAD`: Load a pre-compiled model
   - `APU_CACHE_LOAD_OR_STORE`: Try loading first; if outdated or absent, compile and store

```mermaid
flowchart LR
    subgraph "APU Configuration"
        Config["MaceEngineConfig"]
        SetAPUHints["SetAPUHints(boost_hint, preference_hint)"]
        SetAcceleratorCache["SetAcceleratorCache(policy, binary_file, storage_file)"]
    end
    
    subgraph "APU Preference Options"
        PREFER_LOW_POWER["NEURON_PREFER_LOW_POWER"]
        PREFER_FAST["NEURON_PREFER_FAST_SINGLE_ANSWER"]
        PREFER_SUSTAINED["NEURON_PREFER_SUSTAINED_SPEED"]
    end
    
    subgraph "Cache Policy Options"
        CACHE_NONE["ACCELERATOR_CACHE_NONE"]
        CACHE_STORE["ACCELERATOR_CACHE_STORE"]
        CACHE_LOAD["ACCELERATOR_CACHE_LOAD"]
        CACHE_LOAD_OR_STORE["APU_CACHE_LOAD_OR_STORE"]
    end
    
    Config --> SetAPUHints
    Config --> SetAcceleratorCache
    SetAPUHints --> PREFER_LOW_POWER
    SetAPUHints --> PREFER_FAST
    SetAPUHints --> PREFER_SUSTAINED
    SetAcceleratorCache --> CACHE_NONE
    SetAcceleratorCache --> CACHE_STORE
    SetAcceleratorCache --> CACHE_LOAD
    SetAcceleratorCache --> CACHE_LOAD_OR_STORE
```

Example of configuring APU Runtime using `MaceEngineConfig`:

```cpp
MaceEngineConfig config;

// Set APU hints for performance
config.SetAPUHints(
    100,  // boost_hint: maximum frequency
    NEURON_PREFER_FAST_SINGLE_ANSWER  // preference_hint: optimize for speed
);

// Configure model caching for faster initialization
config.SetAcceleratorCache(
    APU_CACHE_LOAD_OR_STORE,  // policy: try loading, store if needed
    "/path/to/model.cache",   // binary_file: cache file to load from
    "/path/to/model.cache"    // storage_file: cache file to store to
);
```

Sources:
- [include/mace/public/mace.h:171-175]()
- [include/mace/public/mace.h:163-168]()
- [include/mace/public/mace.h:474-495]()
- [mace/libmace/mace_engine_config.cc:240-251]()
- [mace/tools/mace_run.cc:176-181]()

## Model Compilation and Caching

The APU Runtime supports compiling models for the APU hardware and caching the compiled models to improve initialization time for subsequent runs. This compilation process translates the MACE model format to Neuron API format and optimizes it for the APU hardware.

### Compilation Process

The compilation process involves:

1. Creating a Neuron model representation
2. Building the graph by adding operations and tensors
3. Setting input and output tensors
4. Compiling the model with the specified performance preferences
5. Optionally storing the compiled model to disk for future use

```mermaid
flowchart TB
    Start["Initialize APU Runtime"] --> CheckCache["Check Cache Policy"]
    CheckCache -- "LOAD or LOAD_OR_STORE" --> TryLoad["Try Loading Compiled Model"]
    TryLoad -- "Success" --> Ready["Ready for Execution"]
    TryLoad -- "Outdated or Missing" --> Compile["Compile Model"]
    CheckCache -- "NONE or STORE" --> Compile
    Compile --> BuildGraph["Build Computation Graph"]
    BuildGraph --> AddTensors["Add Operations and Tensors"]
    AddTensors --> FinishModel["Finish Model"]
    FinishModel --> CompileModel["Compile Model"]
    CompileModel --> Ready
    CompileModel -- "STORE or LOAD_OR_STORE" --> StoreCache["Store Compiled Model"]
    StoreCache --> Ready
```

Sources:
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:66-121]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:142-202]()
- [mace/flows/apu/apu_ref_flow.cc:27-67]()

### Cache Management

The APU Runtime supports four caching policies for compiled models:

1. **ACCELERATOR_CACHE_NONE**: No caching is performed
2. **ACCELERATOR_CACHE_STORE**: The model is compiled and stored to the specified path
3. **ACCELERATOR_CACHE_LOAD**: The runtime attempts to load a pre-compiled model
4. **APU_CACHE_LOAD_OR_STORE**: Try loading first; if the model is outdated or not found, compile and store

The cache implementation uses Neuron API's functions for serializing and deserializing compiled network to/from binary files:

- `NeuronCompilation_getCompiledNetworkSize`: Get the size of the compiled network
- `NeuronCompilation_storeCompiledNetwork`: Store the compiled network to a buffer
- `NeuronModel_restoreFromCompiledNetwork`: Restore a model from the compiled network

Sources:
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:66-114]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:175-197]()
- [mace/flows/apu/apu_ref_flow.cc:42-65]()

## Model Execution Process

The model execution process in APU Runtime consists of several stages:

1. **Preparing Input Tensors**: Converting and transferring input data to the APU
2. **Running the Model**: Executing the compiled model on the APU hardware
3. **Processing Output Tensors**: Retrieving and converting output data from the APU

```mermaid
sequenceDiagram
    participant MaceEngine
    participant ApuRefFlow
    participant ApuRuntime
    participant ApuWrapper
    participant NeuronDelegateKernel
    participant APU as "APU Hardware"

    MaceEngine->>ApuRefFlow: Run(inputs, outputs)
    ApuRefFlow->>ApuRuntime: GetApuWrapper()
    ApuRuntime->>ApuRefFlow: ApuWrapper instance
    ApuRefFlow->>ApuRuntime: GetBoostHint()
    ApuRuntime->>ApuRefFlow: boost_hint
    ApuRefFlow->>ApuWrapper: Run(inputs, outputs, boost_hint)
    ApuWrapper->>NeuronDelegateKernel: Eval(inputs, outputs, boost_hint)
    
    NeuronDelegateKernel->>NeuronDelegateKernel: PrepareInputTensors()
    Note over NeuronDelegateKernel: Handle data conversion & quantization
    
    NeuronDelegateKernel->>NeuronDelegateKernel: PrepareOutputTensors()
    Note over NeuronDelegateKernel: Allocate output buffers
    
    NeuronDelegateKernel->>APU: NeuronExecution_setBoostHint
    NeuronDelegateKernel->>APU: NeuronExecution_compute
    
    NeuronDelegateKernel->>NeuronDelegateKernel: TransposeOutputTensors()
    Note over NeuronDelegateKernel: Convert outputs back to MACE format
    
    NeuronDelegateKernel->>ApuWrapper: Return result
    ApuWrapper->>ApuRefFlow: Return result
    ApuRefFlow->>MaceEngine: Return result
```

Sources:
- [mace/flows/apu/apu_ref_flow.cc:70-80]()
- [mace/runtimes/apu/v4/apu_wrapper.cc:58-72]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:397-426]()

### Input/Output Tensor Handling

The APU Runtime supports handling input and output tensors with different data types, including:

1. **Tensor Data Types**:
   - `DT_FLOAT`: 32-bit floating point
   - `DT_INT16`: 16-bit integer (quantized)
   - `DT_UINT8`: 8-bit unsigned integer (quantized)

2. **Memory Management**:
   - Shared memory for inputs and outputs
   - Support for file descriptor memory for efficient data transfer

3. **Data Conversion**:
   - Quantization: Converting from floating-point to fixed-point (for INT16/UINT8)
   - Dequantization: Converting from fixed-point back to floating-point

```mermaid
flowchart TB
    subgraph "Input Processing"
        InputTensor["MACE Input Tensor (float)"]
        CheckDataType["Check Data Type"]
        QuantizeFloat["Quantize Float to INT16/UINT8"]
        PrepareMemory["Prepare APU Memory"]
        CheckMemFD["Check Memory File Descriptor"]
        UseFD["Use File Descriptor Memory"]
        UseCopy["Copy Data to APU Memory"]
    end
    
    subgraph "Output Processing"
        APUOutput["APU Output (INT16/UINT8)"]
        CheckOutDataType["Check Output Data Type"]
        DequantizeOutput["Dequantize to Float"]
        CopyToTensor["Copy to MACE Tensor"]
    end
    
    InputTensor --> CheckDataType
    CheckDataType -- "Same type" --> PrepareMemory
    CheckDataType -- "Need conversion" --> QuantizeFloat
    QuantizeFloat --> PrepareMemory
    PrepareMemory --> CheckMemFD
    CheckMemFD -- "FD available" --> UseFD
    CheckMemFD -- "No FD" --> UseCopy
    
    APUOutput --> CheckOutDataType
    CheckOutDataType -- "Same type" --> CopyToTensor
    CheckOutDataType -- "Need conversion" --> DequantizeOutput
    DequantizeOutput --> CopyToTensor
```

Sources:
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:204-293]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:295-327]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:329-394]()

## Quantization Support

The APU Runtime includes support for quantized operations, which can significantly improve inference performance on APU hardware. Quantization in APU Runtime is handled through the following mechanisms:

1. **Quantization Parameters**:
   - Scale: Scaling factor for converting between floating-point and fixed-point
   - Zero Point: Offset value for unsigned integer quantization

2. **Quantization Utilities**:
   - `QuantizeUtil<float, uint8_t>`: Quantization utility for UINT8 data type
   - `QuantizeUtil<float, int16_t>`: Quantization utility for INT16 data type

3. **Operations**:
   - `QuantizeWithScaleAndZeropoint`: Converts float to quantized values
   - `Dequantize`: Converts quantized values back to float

The quantization parameters (scale and zero point) are stored in the model and used during runtime for both input and output tensor conversion.

Sources:
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:226-251]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.cc:347-392]()
- [mace/runtimes/apu/v4/neuron_delegate_kernel.h:142-143]()

## Integration with MACE Framework

The APU Runtime is integrated into the MACE framework through the following components:

1. **ApuRefFlow**: Flow implementation for APU execution
2. **Runtime Registry**: Registration mechanism for APU Runtime

```mermaid
flowchart TB
    subgraph "MACE Framework"
        BaseEngine["BaseEngine"]
        BaseFlow["BaseFlow"]
        Runtime["Runtime (Interface)"]
    end
    
    subgraph "APU Components"
        ApuRuntime["ApuRuntime"]
        ApuRefFlow["ApuRefFlow"]
    end
    
    subgraph "Registration"
        RegisterApuRuntime["RegisterApuRuntime()"]
        RegisterApuRefFlow["RegisterApuRefFlow()"]
        RuntimeRegistry["RuntimeRegistry"]
        FlowRegistry["FlowRegistry"]
    end
    
    BaseEngine --> BaseFlow
    BaseFlow --> Runtime
    Runtime <|-- ApuRuntime
    BaseFlow <|-- ApuRefFlow
    RegisterApuRuntime --> RuntimeRegistry
    RegisterApuRefFlow --> FlowRegistry
    RuntimeRegistry -- "Register(RT_APU, RT_SUB_REF, ApuRuntime)" --> ApuRuntime
    FlowRegistry -- "Register(RT_APU, FW_SUB_REF, ApuRefFlow)" --> ApuRefFlow
```

The registration process enables the MACE engine to discover and use the APU Runtime when configured to use APU as a target device.

Sources:
- [mace/runtimes/apu/apu_runtime.cc:102-105]()
- [mace/flows/apu/apu_ref_flow.cc:205-208]()

## Command-Line Options for APU

When using MACE with APU Runtime through the command-line tool `mace_run`, the following options are available:

| Option | Description | Default |
|--------|-------------|---------|
| `--apu_boost_hint` | APU frequency boost value (0-100) | 100 |
| `--apu_preference_hint` | APU execution preference (0: Low Power, 1: Fast Single Answer, 2: Sustained Speed) | 1 |
| `--accelerator_cache_policy` | Cache policy (0: None, 1: Store, 2: Load, 3: Load or Store) | 0 |
| `--accelerator_binary_file` | Path to load the cached model from | "" |
| `--accelerator_storage_file` | Path to store the cached model to | "" |

Example command:

```bash
./mace_run --model=model.pb \
           --input_node=input \
           --output_node=output \
           --apu_boost_hint=100 \
           --apu_preference_hint=1 \
           --accelerator_cache_policy=3 \
           --accelerator_binary_file=/path/to/cache.bin \
           --accelerator_storage_file=/path/to/cache.bin
```

Sources:
- [mace/tools/mace_run.cc:176-181]()
- [mace/tools/mace_run.cc:184-167]()
- [mace/tools/mace_run.cc:736-738]()

## Limitations and Considerations

When using the APU Runtime, consider the following limitations and best practices:

1. **Device Compatibility**: APU Runtime is specifically designed for MediaTek APU hardware; it will not work on devices without compatible hardware.

2. **Hardware Access**: The runtime requires access to the Neuron API libraries (`libneuronusdk_adapter.mtk.so`, `libneuron_adapter_mgvi.so`, or `libneuron_adapter.so`), which must be available on the target device.

3. **Performance Tuning**: Use the boost hint and preference hint settings to balance performance and power consumption based on your application's needs.

4. **Cache Management**: For optimal startup performance, use the caching functionality to avoid recompiling models on each launch.

5. **Data Types**: Be aware of the data type limitations and conversions when using quantized models.

Sources:
- [mace/runtimes/apu/v4/neuron_implementation.cc:71-82]()
- [include/mace/public/mace.h:474-495]()

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [docker/gitlab-runner/Dockerfile](docker/gitlab-runner/Dockerfile)
- [docker/mace-dev-lite/Dockerfile](docker/mace-dev-lite/Dockerfile)
- [docker/mace-dev/Dockerfile](docker/mace-dev/Dockerfile)
- [docker/update_images.sh](docker/update_images.sh)
- [docs/installation/using_docker.rst](docs/installation/using_docker.rst)
- [tools/aarch64_compiler/CROSSTOOL](tools/aarch64_compiler/CROSSTOOL)
- [tools/arm_compiler/CROSSTOOL](tools/arm_compiler/CROSSTOOL)
- [tools/bazel.rc](tools/bazel.rc)

</details>



This document describes the build system and deployment options for MACE (Mobile AI Compute Engine). It covers Bazel and CMake build systems, cross-compilation for different target platforms, Docker-based development environments, and deployment strategies.

## Build System Overview

MACE supports two build systems: Bazel (primary) and CMake (alternative). These build systems handle the compilation of the MACE library and its dependencies for various target platforms, including Android, iOS, and Linux-based systems.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        bazel["Bazel Build"]
        cmake["CMake Build"]
    end
    
    subgraph "Build Configuration"
        workspace["WORKSPACE File"]
        bazelrc["tools/bazel.rc"]
        crosstool["CROSSTOOL Files"]
        cmakelist["CMakeLists.txt"]
    end
    
    subgraph "Target Platforms"
        host["Host (Development Machine)"]
        android["Android (ARM/ARM64)"]
        ios["iOS"]
        arm_linux["ARM Linux"]
    end
    
    subgraph "Build Output"
        lib["MACE Library"]
        model_code["Model Code"]
        model_data["Model Data"]
    end
    
    bazel --> workspace
    bazel --> bazelrc
    cmake --> cmakelist
    
    workspace --> crosstool
    bazelrc --> android
    bazelrc --> ios
    bazelrc --> arm_linux
    bazelrc --> host
    
    android --> lib
    ios --> lib
    arm_linux --> lib
    host --> lib
    
    lib --> model_code
    lib --> model_data
```

Sources: [WORKSPACE](), [tools/bazel.rc]()

## Bazel Build System

Bazel is the primary build system for MACE. It provides consistent and reproducible builds across different platforms and configurations.

### Workspace Configuration

The WORKSPACE file defines external dependencies and tools required for building MACE:

- Protocol buffers library
- Google Test for unit testing
- OpenCL headers for GPU support
- Various third-party libraries (Eigen, gemmlowp, half)
- Cross-compilers for ARM and AArch64 Linux
- Android NDK for Android platform builds

### Build Configurations

MACE provides various build configurations through Bazel's config system, defined in [tools/bazel.rc]():

| Configuration | Purpose | Key Options |
|---------------|---------|-------------|
| `android` | Android platform build | Cross-compilation with Android NDK |
| `linux` | Linux host or target build | Native Linux build options |
| `darwin` | macOS host build | macOS-specific compiler flags |
| `ios` | iOS platform build | iOS SDK and compiler flags |
| `arm_linux_gnueabihf` | ARM Linux build | Cross-compilation for 32-bit ARM |
| `aarch64_linux_gnu` | AArch64 Linux build | Cross-compilation for 64-bit ARM |
| `optimization` | Production optimization | Strips symbols, removes debug info |
| `debug` | Debug build | Enables debugging symbols |

### Basic Bazel Build Commands

```bash
# Build MACE for Android
bazel build --config android //path/to/target

# Build MACE for Linux ARM
bazel build --config arm_linux_gnueabihf //path/to/target

# Build optimized release version
bazel build --config optimization //path/to/target

# Build with debug symbols
bazel build --config debug //path/to/target
```

Sources: [tools/bazel.rc:15-160](), [WORKSPACE:1-163]()

## Cross-Compilation Support

MACE supports cross-compilation for various target platforms including Android, iOS, and ARM Linux.

### Android Cross-Compilation

Android builds use the Android NDK, which is specified in the WORKSPACE file:

```mermaid
flowchart LR
    subgraph "Android Build Process"
        bazel["Bazel with --config android"]
        ndk["Android NDK"]
        toolchain["Android Toolchain"]
        target["Target Library"]
    end
    
    bazel --> ndk
    ndk --> toolchain
    toolchain --> target
```

Android builds target API level 21 (Android 5.0) by default, which can be changed in the WORKSPACE file.

Sources: [WORKSPACE:135-140](), [tools/bazel.rc:15-27]()

### ARM Linux Cross-Compilation

For ARM Linux targets, MACE uses the Linaro GCC toolchain:

```mermaid
flowchart TD
    subgraph "ARM Cross-Compilation"
        bazel["Bazel with --config arm_linux_gnueabihf"]
        crosstool["ARM CROSSTOOL Definition"]
        gcc["Linaro GCC Compiler"]
        
        aarch64["Bazel with --config aarch64_linux_gnu"]
        aarch64_crosstool["AArch64 CROSSTOOL Definition"]
        gcc64["Linaro GCC 64-bit Compiler"]
    end
    
    bazel --> crosstool
    crosstool --> gcc
    
    aarch64 --> aarch64_crosstool
    aarch64_crosstool --> gcc64
```

The ARM and AArch64 toolchains are defined in separate CROSSTOOL configuration files and are referenced in the build configurations.

Sources: [tools/arm_compiler/CROSSTOOL](), [tools/aarch64_compiler/CROSSTOOL](), [WORKSPACE:143-162]()

## Docker Development Environment

MACE provides Docker images to simplify development environment setup. These images come with all required dependencies pre-installed.

### Available Docker Images

1. **Lite Edition**: Basic development environment with essential tools
2. **Full Edition**: Comprehensive environment with multiple NDK versions and development tools
3. **GitLab Runner**: Used for CI/CD pipelines

```mermaid
flowchart TD
    subgraph "Docker Images"
        lite["mace-dev-lite"]
        full["mace-dev"]
        runner["gitlab-runner"]
    end
    
    subgraph "Base Components"
        ubuntu["Ubuntu 16.04"]
        bazel["Bazel 0.16.0"]
        ndk["Android NDK"]
        python["Python with TF/PyTorch"]
    end
    
    subgraph "Additional Components"
        compilers["Cross Compilers"]
        multi_ndk["Multiple NDK Versions"]
        tools["Development Tools"]
    end
    
    ubuntu --> lite
    bazel --> lite
    ndk --> lite
    python --> lite
    
    lite --> full
    compilers --> full
    multi_ndk --> full
    tools --> full
    
    full --> runner
```

Sources: [docker/mace-dev-lite/Dockerfile](), [docker/mace-dev/Dockerfile](), [docker/gitlab-runner/Dockerfile]()

### Using Docker for Development

To use the Docker development environment:

1. Pull the image: `docker pull registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite`
2. Create and run a container:
   ```bash
   docker run -it --privileged -d --name mace-dev \
              -v /dev/bus/usb:/dev/bus/usb --net=host \
              -v /local/path:/container/path \
              registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite
   ```
3. Execute an interactive shell: `docker exec -it mace-dev /bin/bash`

Sources: [docs/installation/using_docker.rst:5-53]()

## Build Optimization Options

MACE provides various optimization options for production builds:

| Optimization | Description | Configuration Flag |
|--------------|-------------|-------------------|
| Symbol Stripping | Reduces binary size by removing symbols | `--config optimization` |
| Function/Data Sections | Enables more efficient dead code elimination | `--config optimization` |
| Symbol Hiding | Hides internal symbols for smaller binaries | `--config symbol_hidden` |
| RTTI Disabling | Disables runtime type information | `--config optimization` |
| Exception Disabling | Disables exception handling | `--config optimization` |

These optimization flags can be combined with platform-specific configurations.

Sources: [tools/bazel.rc:78-100]()

## Build Configuration Matrix

MACE supports multiple combinations of platforms, runtimes, and optimization options:

```mermaid
flowchart TD
    subgraph "Target Platforms"
        android["Android ARM/ARM64"]
        ios["iOS"]
        linux_arm["Linux ARM/ARM64"]
        host["Host (x86/x64)"]
    end
    
    subgraph "Runtime Options"
        cpu["CPU"]
        opencl["OpenCL"]
        hexagon["Hexagon DSP"]
        apu["APU"]
    end
    
    subgraph "Optimization Options"
        quant["Quantization"]
        bf16["BFloat16/FP16"]
        opt["Code Optimization"]
    end
    
    subgraph "Build Output"
        lib["MACE Library"]
        data["Model Data"]
        code["Model Code"]
    end
    
    android --> cpu
    android --> opencl
    android --> hexagon
    android --> apu
    ios --> cpu
    ios --> opencl
    linux_arm --> cpu
    linux_arm --> opencl
    host --> cpu
    host --> opencl
    
    cpu --> quant
    opencl --> quant
    hexagon --> quant
    
    quant --> lib
    bf16 --> lib
    opt --> lib
    
    lib --> data
    lib --> code
```

Sources: [tools/bazel.rc:15-160]()

## Sanitizer Configurations

For development and debugging, MACE provides various sanitizer configurations to catch runtime issues:

| Sanitizer | Purpose | Flag |
|-----------|---------|------|
| Address Sanitizer (ASAN) | Memory errors | `--config asan` |
| Thread Sanitizer (TSAN) | Thread safety issues | `--config tsan` |
| Memory Sanitizer (MSAN) | Uninitialized reads | `--config msan` |
| Undefined Behavior (UBSAN) | Undefined behavior | `--config ubsan` |

Sources: [tools/bazel.rc:106-141]()

## Deployment Strategies

After building MACE, there are several ways to deploy it:

1. **Static Library**: Include MACE as a static library in your application
2. **Dynamic Library**: Link against MACE as a shared library
3. **Embedded Model**: Deploy with model weights and parameters embedded in code
4. **External Model**: Load model data from external files

The deployment choice depends on your specific application requirements, platform constraints, and security considerations.

## Summary

MACE provides a flexible build system to support various platforms, hardware backends, and deployment strategies. The Bazel build system is the primary tool for building MACE, with CMake available as an alternative. Docker-based development environments simplify the setup process by providing pre-configured environments with all necessary dependencies.

For platform-specific optimizations and detailed usage instructions, refer to the specific documentation for each target platform:
- For Android-specific details, see [Supported Platforms and Hardware](#1.2)
- For hardware backend specifics, see [Hardware Backends](#5)

---

# Page: Bazel Build Configuration

# Bazel Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [mace/libmace/mace_version_script.lds](mace/libmace/mace_version_script.lds)
- [tools/aarch64_compiler/CROSSTOOL](tools/aarch64_compiler/CROSSTOOL)
- [tools/arm_compiler/CROSSTOOL](tools/arm_compiler/CROSSTOOL)
- [tools/bazel.rc](tools/bazel.rc)

</details>



## Purpose

This document details MACE's Bazel build system configuration, covering build options, cross-compilation toolchains, platform-specific configurations, and optimization flags. For information about the alternative CMake build system, see [CMake Build System](#6.3).

## Overview

MACE uses Bazel as its primary build system to support cross-compilation for multiple platforms and hardware backends. Bazel provides hermetic, reproducible builds with clear dependency management, which is critical for a deep learning framework that targets diverse mobile and embedded platforms.

```mermaid
flowchart TD
    subgraph "Bazel Build System"
        A["WORKSPACE File"] --> B["External Dependencies"]
        C["bazel.rc File"] --> D["Build Configurations"]
        D --> E["Platform Configs"]
        D --> F["Optimization Configs"]
        D --> G["Debugging Configs"]
    end
    
    subgraph "Toolchains"
        H["Android NDK"] 
        I["ARM Linux GCC"]
        J["AArch64 Linux GCC"]
        K["Hexagon DSP"]
    end
    
    subgraph "Build Targets"
        L["MACE Library"]
        M["Tests"]
        N["Examples"]
    end
    
    A --> H
    A --> I
    A --> J
    A --> K
    E --> H
    E --> I
    E --> J
    E --> K
    F --> L
    G --> M
    D --> L
    D --> M
    D --> N
```

Sources: [WORKSPACE:1-163](), [tools/bazel.rc:1-160]()

## External Dependencies

The WORKSPACE file defines all external dependencies required by MACE. These include:

| Dependency | Purpose | Source in WORKSPACE |
|------------|---------|---------------------|
| protobuf | For serializing model definitions | Lines 14-22 |
| gtest | For unit testing | Lines 24-33 |
| opencl_headers | OpenCL GPU acceleration | Lines 35-44 |
| eigen | Linear algebra operations | Lines 67-77 |
| gemmlowp | Low-precision GEMM operations | Lines 79-86 |
| Android NDK | Android compilation toolchain | Lines 136-140 |
| gcc_linaro | ARM/AArch64 Linux compilation | Lines 143-163 |

### Repository Configuration

MACE uses custom repository rules to generate version information and encrypt OpenCL kernel code:

```mermaid
flowchart LR
    A["git_version_repository"]
    B["encrypt_opencl_kernel_repository"]
    C["http_archive / new_http_archive"]
    
    A --> D["local_version_config"]
    B --> E["local_opencl_kernel_encrypt"]
    C --> F["External Dependencies"]
    
    subgraph "Repository Rules"
        A
        B
        C
    end
    
    subgraph "Repository Targets"
        D
        E
        F
    end
```

Sources: [WORKSPACE:4-9]()

## Build Configurations

MACE's build configurations are defined in the `tools/bazel.rc` file, which sets up various build options for different platforms and optimization levels.

### Platform Configurations

MACE supports building for multiple platforms:

| Platform | Configuration Flag | Key Compiler/Linker Settings |
|----------|-------------------|--------------------------|
| Android | `--config android` | Cross-compilation with NDK, pie linking |
| Linux | `--config linux` | Native Linux build |
| Darwin/macOS | `--config darwin` | macOS-specific flags |
| iOS | `--config ios` | iOS ARM64 architecture |
| ARM Linux | `--config arm_linux_gnueabihf` | ARM cross-compilation with hard float |
| AArch64 Linux | `--config aarch64_linux_gnu` | AArch64 cross-compilation |
| Hexagon DSP | `--config hexagon_qualcomm` | Qualcomm Hexagon DSP targeting |

```mermaid
flowchart TD
    A["Bazel Build Command"] --> B{"Platform Selection"}
    B -- "--config android" --> C["Android Build"]
    B -- "--config linux" --> D["Linux Build"]
    B -- "--config darwin" --> E["macOS Build"]
    B -- "--config ios" --> F["iOS Build"]
    B -- "--config arm_linux_gnueabihf" --> G["ARM Linux Build"]
    B -- "--config aarch64_linux_gnu" --> H["AArch64 Linux Build"]
    B -- "--config hexagon_qualcomm" --> I["Hexagon DSP Build"]
    
    C --> J["libmace.so for Android"]
    D --> K["libmace.so for Linux"]
    E --> L["libmace.dylib for macOS"]
    F --> M["libmace.a for iOS"]
    G --> N["libmace.so for ARM Linux"]
    H --> O["libmace.so for AArch64 Linux"]
    I --> P["libmace DSP Library"]
```

Sources: [tools/bazel.rc:15-160]()

### Optimization Configurations

MACE provides various optimization configurations:

| Configuration | Flag | Purpose |
|---------------|------|---------|
| Standard Optimization | `--config optimization` | Common optimizations for all platforms except Darwin |
| Darwin Optimization | `--config optimization_darwin` | Optimizations specific to macOS/iOS |
| Symbol Hiding | `--config symbol_hidden` | Hides internal symbols for smaller binaries |
| Debugging | `--config debug` | Builds with debug symbols |

```mermaid
flowchart TD
    A["Optimization Configurations"] --> B["--config optimization"]
    A --> C["--config optimization_darwin"]
    A --> D["--config symbol_hidden"]
    A --> E["--config debug"]
    
    B --> F["Strip Symbols"]
    B --> G["Function/Data Sections"]
    B --> H["GC Sections"]
    B --> I["No RTTI"]
    B --> J["No Exceptions"]
    
    C --> K["Function/Data Sections"]
    C --> L["Dead Strip"]
    C --> M["No RTTI"]
    C --> N["No Exceptions"]
    
    D --> O["Hidden Visibility"]
    D --> P["Hidden Inline Visibility"]
    
    E --> Q["Debug Symbols"]
    E --> R["Export Dynamic Symbols"]
```

Sources: [tools/bazel.rc:78-105]()

### Sanitizer Configurations

For development and debugging, MACE provides several sanitizer configurations:

| Sanitizer | Flag | Purpose |
|-----------|------|---------|
| Address Sanitizer | `--config asan` | Detects memory errors |
| Thread Sanitizer | `--config tsan` | Detects data races |
| Memory Sanitizer | `--config msan` | Detects uninitialized reads |
| Undefined Behavior Sanitizer | `--config ubsan` | Detects undefined behavior |

Sources: [tools/bazel.rc:106-141]()

## Cross-Compilation Toolchains

MACE uses Linaro GCC toolchains for cross-compiling to ARM and AArch64 Linux platforms.

### ARM Linux Toolchain

The ARM Linux toolchain is configured in `tools/arm_compiler/CROSSTOOL` and used when building with `--config arm_linux_gnueabihf`.

Key components:
- Toolchain: GCC Linaro 7.3.1 for ARM Linux with hard float (gnueabihf)
- Target CPU: armhf
- Build Tools: ar, ld, gcc, gcov, nm, objcopy, objdump, strip

Sources: [tools/arm_compiler/CROSSTOOL:1-142]()

### AArch64 Linux Toolchain

The AArch64 Linux toolchain is configured in `tools/aarch64_compiler/CROSSTOOL` and used when building with `--config aarch64_linux_gnu`.

Key components:
- Toolchain: GCC Linaro 7.3.1 for AArch64 Linux
- Target CPU: aarch64
- Build Tools: ar, ld, gcc, gcov, nm, objcopy, objdump, strip

Sources: [tools/aarch64_compiler/CROSSTOOL:1-143]()

## Symbol Visibility

MACE uses a version script to control which symbols are exported from the shared library:

```mermaid
flowchart LR
    A["MACE Library"] --> B["Version Script"]
    B --> C["Public API"]
    B --> D["Internal Symbols"]
    
    C --> E["MaceEngine"]
    C --> F["MaceTensor"]
    C --> G["MaceEngineConfig"]
    C --> H["GPUContextBuilder"]
    C --> I["Version & Capability Functions"]
    
    D --> J["Hidden Implementation Details"]
```

The version script ensures only the necessary API symbols are exported, maintaining a clean interface and reducing binary size.

Sources: [mace/libmace/mace_version_script.lds:1-30]()

## Common Build Commands

Here are some example build commands for common scenarios:

### Building for Android

```bash
bazel build --config android --config optimization //mace/libmace:libmace
```

### Building for Linux ARM

```bash
bazel build --config arm_linux_gnueabihf --config optimization //mace/libmace:libmace
```

### Building with Debug Information

```bash
bazel build --config linux --config debug //mace/libmace:libmace
```

### Building Tests

```bash
bazel build --config linux //mace/ops:ops_test
```

### Building with Address Sanitizer

```bash
bazel build --config linux --config asan //mace/libmace:libmace
```

## Build System Architecture

The following diagram shows how the build system components interact to produce the final artifacts:

```mermaid
flowchart TD
    A["Bazel Command"] --> B["WORKSPACE Configuration"]
    A --> C["Build Configuration"]
    
    B --> D["External Dependencies"]
    C --> E["Platform Configuration"]
    C --> F["Optimization Flags"]
    
    D --> G["Third-party Libraries"]
    E --> H["Toolchain Selection"]
    F --> I["Compiler & Linker Flags"]
    
    G --> J["MACE Core Components"]
    H --> J
    I --> J
    
    J --> K["Hardware-specific Code"]
    J --> L["Common Code"]
    
    K --> M["Final Library"]
    L --> M
    
    subgraph "Build Process"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
    end
```

Sources: [WORKSPACE:1-163](), [tools/bazel.rc:1-160]()

## Best Practices

When using MACE's Bazel build system, consider these best practices:

1. Always specify a platform configuration (`--config android`, `--config linux`, etc.)
2. For release builds, include the appropriate optimization configuration
3. For debugging, use `--config debug` and consider sanitizers for specific issues
4. When building for ARM platforms, ensure the correct toolchain is installed
5. Use common configurations when possible rather than individual flags
6. Consider symbol visibility for libraries that will be linked into applications

By following these guidelines, you can effectively use MACE's Bazel build system to create optimized builds for various target platforms.

---

# Page: Docker Development Environment

# Docker Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/gitlab-runner/Dockerfile](docker/gitlab-runner/Dockerfile)
- [docker/mace-dev-lite/Dockerfile](docker/mace-dev-lite/Dockerfile)
- [docker/mace-dev/Dockerfile](docker/mace-dev/Dockerfile)
- [docker/update_images.sh](docker/update_images.sh)
- [docs/installation/using_docker.rst](docs/installation/using_docker.rst)

</details>



This document explains how to use Docker containers for developing, building, and testing MACE (Mobile AI Compute Engine). Docker provides a consistent and reproducible environment with all necessary dependencies pre-installed, eliminating compatibility issues across different development machines. For information about non-Docker build environments, see [Bazel Build Configuration](#6.1) and [CMake Build System](#6.3).

## Available Docker Images

MACE provides two Docker images for development:

1. **Lite Edition**: A lightweight image with essential dependencies for basic MACE development
2. **Full Edition**: A comprehensive image with multiple NDK versions and additional development tools

## Docker Image Structure

```mermaid
graph TD
    ubuntu["Ubuntu 16.04"] --> mace_dev_lite["mace-dev-lite"]
    mace_dev_lite --> mace_dev["mace-dev"]
    mace_dev --> gitlab_runner["gitlab-runner"]
    
    mace_dev_lite --- components1["Python 3.6.3<br>Bazel 0.16.0<br>Android NDK r19c<br>TensorFlow 1.8.0"]
    mace_dev --- components2["Python 2.7.12<br>Multiple NDKs<br>Linaro Toolchains<br>Extra Dev Tools"]
    gitlab_runner --- components3["GitLab CI Runner"]
```

Sources: [docker/mace-dev-lite/Dockerfile](), [docker/mace-dev/Dockerfile](), [docker/gitlab-runner/Dockerfile]()

## Getting Started

### Obtaining Docker Images

You can either pull pre-built images from the Docker registry (recommended) or build them yourself from the Dockerfiles.

#### Pulling Pre-built Images

```bash
# Pull lite edition
docker pull registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite

# Pull full edition
docker pull registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev
```

#### Building Images Locally

```bash
# Build lite edition
docker build -t registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite ./docker/mace-dev-lite

# Build full edition
docker build -t registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev ./docker/mace-dev
```

Sources: [docs/installation/using_docker.rst:14-30]()

### Creating and Using a Container

Create a container with volume mounting for your local MACE source code:

```bash
# Create a container named 'mace-dev'
docker run -it --privileged -d --name mace-dev \
           -v /dev/bus/usb:/dev/bus/usb --net=host \
           -v /path/to/local/mace:/container/mace \
           -v /usr/bin/docker:/usr/bin/docker \
           -v /var/run/docker.sock:/var/run/docker.sock \
           registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite

# Execute an interactive bash shell on the container
docker exec -it mace-dev /bin/bash
```

Sources: [docs/installation/using_docker.rst:42-52]()

## Development Workflow

```mermaid
graph LR
    source["Local MACE Source"] --> container["Docker Container"]
    container --> bazel_build["Bazel Build"]
    container --> cmake_build["CMake Build"]
    bazel_build --> test["Run Tests"]
    bazel_build --> convert["Convert Model"]
    cmake_build --> deploy["Deploy Library"]
    convert --> model["MACE Model"]
    deploy --> target["Target Device"]
    model --> target
```

Sources: [docs/installation/using_docker.rst]()

## Docker Image Components

### Lite Edition Components (`mace-dev-lite`)

The lite edition Docker image is based on Ubuntu 16.04 and includes:

| Component | Details | Source |
|-----------|---------|--------|
| **Base OS** | Ubuntu 16.04 | [docker/mace-dev-lite/Dockerfile:1]() |
| **Python** | 3.6.3 (via pyenv) | [docker/mace-dev-lite/Dockerfile:53-54]() |
| **Build Tools** | Bazel 0.16.0, CMake | [docker/mace-dev-lite/Dockerfile:76-83]() |
| **Android SDK** | API level 26, Build tools 26.0.2 | [docker/mace-dev-lite/Dockerfile:86-98]() |
| **Android NDK** | r19c | [docker/mace-dev-lite/Dockerfile:102-108]() |
| **Deep Learning Frameworks** | TensorFlow 1.8.0, PyTorch 1.1.0, ONNX 1.5.0 | [docker/mace-dev-lite/Dockerfile:128-140]() |
| **Code Quality Tools** | pycodestyle, cpplint | [docker/mace-dev-lite/Dockerfile:123-143]() |

### Full Edition Additional Components (`mace-dev`)

The full edition includes everything in the lite edition, plus:

| Component | Details | Source |
|-----------|---------|--------|
| **Multiple Android NDK Versions** | r15c, r16b, r17b, r18b, r19c | [docker/mace-dev/Dockerfile:40-61]() |
| **Cross-Compilation Toolchains** | Linaro GCC 7.3.1 for ARM and AArch64 | [docker/mace-dev/Dockerfile:64-73]() |
| **Protocol Buffers** | protoc 3.6.1 | [docker/mace-dev/Dockerfile:76-86]() |
| **Python Environment** | Python 2.7.12 (default) | [docker/mace-dev/Dockerfile:88-89]() |
| **Development Utilities** | telnet, net-tools, ping, screen, htop | [docker/mace-dev/Dockerfile:5-10]() |
| **Documentation Tools** | sphinx, sphinx-autobuild | [docker/mace-dev/Dockerfile:14-18]() |
| **Build Acceleration** | ccache | [docker/mace-dev/Dockerfile:118-119]() |
| **Upgraded CMake** | 3.11.3 | [docker/mace-dev/Dockerfile:33-36]() |

Sources: [docker/mace-dev-lite/Dockerfile](), [docker/mace-dev/Dockerfile]()

## Docker Container Detailed Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        base["Ubuntu 16.04"] --- build["Build System"]
        base --- android["Android Development"]
        base --- dl["Deep Learning Frameworks"]
        base --- tools["Development Tools"]
        
        build --- bazel["Bazel 0.16.0"]
        build --- cmake["CMake"]
        
        android --- sdk["Android SDK API 26"]
        android --- ndk["Android NDK r19c"]
        android --- ndk_others["Additional NDKs (full edition)"]
        
        dl --- tf["TensorFlow 1.8.0"]
        dl --- pytorch["PyTorch 1.1.0"]
        dl --- onnx["ONNX 1.5.0"]
        
        tools --- python["Python Environment"]
        tools --- utils["Network Utilities"]
        tools --- compilers["GCC Linaro Toolchains<br>(full edition)"]
    end
    
    subgraph "Host Machine"
        source_code["Local MACE Source"] --- docker_engine["Docker Engine"]
        docker_engine --- volume["Mounted Volume"]
    end
    
    volume --> base
```

Sources: [docker/mace-dev-lite/Dockerfile](), [docker/mace-dev/Dockerfile]()

## Use Cases for Different Images

### Lite Edition (`mace-dev-lite`)

The lite edition is recommended for:
- Basic MACE development and testing
- Model conversion and deployment to Android devices with NDK r19c
- Smaller download size and faster setup

### Full Edition (`mace-dev`)

The full edition is better suited for:
- Advanced development requiring multiple NDK versions
- Cross-compilation for various ARM platforms
- Development requiring Python 2.7 compatibility
- Documentation generation

### GitLab Runner Image (`gitlab-runner`)

This image is specifically designed for running GitLab CI jobs for MACE and is rarely needed for regular development.

Sources: [docker/gitlab-runner/Dockerfile]()

## Advanced Topics

### Updating Docker Images

MACE maintainers can update the Docker images using the provided script:

```bash
cd docker/
./update_images.sh
```

This script builds all three Docker images and pushes them to the Alibaba Cloud Docker Registry.

Sources: [docker/update_images.sh](), [docs/installation/using_docker.rst:58-64]()

### Recommended Mount Points

When creating a Docker container, it's recommended to mount:

1. `/dev/bus/usb` for direct USB access to Android devices
2. Your local MACE source code directory
3. Docker socket if Docker-in-Docker functionality is needed

### Environment Variables

Important environment variables set in the Docker images include:

| Variable | Value | Purpose |
|----------|-------|---------|
| `ANDROID_NDK_VERSION` | r19c | Specifies the default NDK version |
| `ANDROID_NDK_HOME` | /opt/android-ndk-r19c | Path to the default NDK |
| `ANDROID_HOME` | /opt/sdk | Path to the Android SDK |
| `LINARO_ARM_LINUX_GNUEABIHF` | /opt/gcc-linaro-7.3.1-... | Path to ARM Linux GCC (full edition) |
| `LINARO_AARCH64_LINUX_GNU` | /opt/gcc-linaro-7.3.1-... | Path to AArch64 Linux GCC (full edition) |

Sources: [docker/mace-dev-lite/Dockerfile:86-108](), [docker/mace-dev/Dockerfile:81-86]()

## Integration with MACE Build System

The Docker environment is fully compatible with both MACE build systems:

1. **Bazel Build System**: The primary build system used in MACE development
2. **CMake Build System**: An alternative build system

For more information on these build systems, see [Bazel Build Configuration](#6.1) and [CMake Build System](#6.3).

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/conf.py](docs/conf.py)
- [docs/development/adding_a_new_op.md](docs/development/adding_a_new_op.md)
- [docs/development/contributing.md](docs/development/contributing.md)
- [docs/development/how_to_run_tests.md](docs/development/how_to_run_tests.md)
- [docs/development/memory_layout.rst](docs/development/memory_layout.rst)
- [docs/faq.md](docs/faq.md)
- [docs/index.rst](docs/index.rst)
- [docs/user_guide/quantization_usage.rst](docs/user_guide/quantization_usage.rst)
- [mace/BUILD.bazel](mace/BUILD.bazel)
- [mace/libmace/BUILD.bazel](mace/libmace/BUILD.bazel)
- [tools/cmake/cmake-build-aarch64-linux-gnu.sh](tools/cmake/cmake-build-aarch64-linux-gnu.sh)
- [tools/cmake/cmake-build-arm-linux-gnueabihf.sh](tools/cmake/cmake-build-arm-linux-gnueabihf.sh)
- [tools/cmake/cmake-build-arm64-v8a.sh](tools/cmake/cmake-build-arm64-v8a.sh)
- [tools/cmake/cmake-build-armeabi-v7a.sh](tools/cmake/cmake-build-armeabi-v7a.sh)
- [tools/cmake/cmake-build-host.sh](tools/cmake/cmake-build-host.sh)
- [tools/python/apu_utils.py](tools/python/apu_utils.py)
- [tools/python/gen_opencl.py](tools/python/gen_opencl.py)
- [tools/python/py_proto/__init__.py](tools/python/py_proto/__init__.py)
- [tools/python/run_model.py](tools/python/run_model.py)
- [tools/python/run_target.py](tools/python/run_target.py)
- [tools/python/utils/device.py](tools/python/utils/device.py)

</details>



This page documents the CMake build system for MACE (Mobile AI Compute Engine), which provides an alternative to the Bazel build system. The CMake build system enables building MACE libraries and executables for various target platforms including Android, ARM Linux, and host platforms, with support for different hardware backends such as CPU, GPU, DSP, and APU.

For information about the Bazel build system, see [Bazel Build Configuration](#6.1).

## Build System Overview

MACE's CMake build system consists of a main CMakeLists.txt configuration file and several helper scripts to simplify building for different platforms. The system allows configuring various options such as hardware backends, optimization features, and build targets.

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMakeLists["CMakeLists.txt"]
        BuildScripts["Build Scripts<br>cmake-build-*.sh"]
        CMakeOptions["Build Options"]
    end
    
    subgraph "Build Process"
        Configure["Configure<br>cmake .."]
        Build["Build<br>make"]
        Install["Install<br>make install"]
    end
    
    subgraph "Helper Tools"
        RunModel["run_model.py"]
        RunTarget["run_target.py"]
    end
    
    CMakeLists --> CMakeOptions
    BuildScripts --> Configure
    CMakeOptions --> Configure
    Configure --> Build
    Build --> Install
    
    RunModel --> BuildScripts
    RunTarget --> BuildScripts
```

Sources: [CMakeLists.txt:1-174](), [tools/cmake/cmake-build-arm64-v8a.sh:1-87](), [tools/python/run_model.py:1-154]()

## Main Build Options

The CMake build system provides various options for configuring the build. The following table lists the main options defined in the main `CMakeLists.txt` file:

| Option | Description | Default |
|--------|-------------|---------|
| MACE_ENABLE_CPU | Enable CPU runtime | OFF |
| MACE_ENABLE_NEON | Enable ARM NEON optimization | OFF |
| MACE_ENABLE_QUANTIZE | Enable quantization support | OFF |
| MACE_ENABLE_OPENCL | Enable OpenCL GPU support | OFF |
| MACE_ENABLE_HEXAGON_DSP | Enable Hexagon DSP support | OFF |
| MACE_ENABLE_HEXAGON_HTA | Enable Hexagon HTA support | OFF |
| MACE_ENABLE_MTK_APU | Enable MediaTek APU support | OFF |
| MACE_ENABLE_BFLOAT16 | Enable bfloat16 data type support | OFF |
| MACE_ENABLE_FP16 | Enable fp16 data type support (requires ARMv8.2) | OFF |
| MACE_ENABLE_TESTS | Build C++ unit tests | OFF |
| MACE_ENABLE_BENCHMARKS | Build C++ micro benchmarks | OFF |
| MACE_ENABLE_OPT_SIZE | Optimize binary size | ON |
| MACE_ENABLE_OBFUSCATE | Enable code obfuscation | ON |
| MACE_ENABLE_CCACHE | Use ccache for faster builds | ON |
| MACE_ENABLE_CODE_MODE | Use code mode instead of file mode | OFF |

Sources: [CMakeLists.txt:6-21]()

## Build Scripts for Different Target Platforms

MACE provides shell scripts to simplify building for different target platforms. These scripts set the appropriate CMake options based on the target platform and desired runtime.

```mermaid
flowchart LR
    subgraph "Target Platform Scripts"
        ARM64["cmake-build-arm64-v8a.sh<br>Android ARM64"]
        ARMV7["cmake-build-armeabi-v7a.sh<br>Android ARMv7"]
        Host["cmake-build-host.sh<br>Development Host"]
        ARMLinux32["cmake-build-arm-linux-gnueabihf.sh<br>ARM Linux 32-bit"]
        ARMLinux64["cmake-build-aarch64-linux-gnu.sh<br>ARM Linux 64-bit"]
    end
    
    subgraph "Runtime Options"
        CPU["CPU Runtime"]
        GPU["GPU (OpenCL)"]
        DSP["Hexagon DSP"]
        HTA["Hexagon HTA"]
        APU["MediaTek APU"]
    end
    
    ARM64 --> CPU
    ARM64 --> GPU
    ARM64 --> DSP
    ARM64 --> HTA
    ARM64 --> APU
    
    ARMV7 --> CPU
    ARMV7 --> GPU
    ARMV7 --> DSP
    ARMV7 --> HTA
    
    Host --> CPU
    
    ARMLinux32 --> CPU
    ARMLinux32 --> GPU
    
    ARMLinux64 --> CPU
    ARMLinux64 --> GPU
```

Sources: [tools/cmake/cmake-build-arm64-v8a.sh:1-87](), [tools/cmake/cmake-build-armeabi-v7a.sh:1-74](), [tools/cmake/cmake-build-host.sh:1-34](), [tools/cmake/cmake-build-arm-linux-gnueabihf.sh:1-54](), [tools/cmake/cmake-build-aarch64-linux-gnu.sh:1-54]()

## Building MACE with CMake

### Basic Build Process

The basic process for building MACE with CMake involves the following steps:

1. Set up environment variables (optional)
2. Run the appropriate build script for your target platform
3. Find the built libraries and binaries in the build directory

Example: Building for Android ARM64 with CPU runtime:

```bash
RUNTIME=CPU QUANTIZE=ON BUILD_DIR=build/arm64-v8a bash tools/cmake/cmake-build-arm64-v8a.sh
```

The built libraries and binaries will be located in `build/arm64-v8a/install/`.

Sources: [tools/cmake/cmake-build-arm64-v8a.sh:1-87]()

### Environment Variables

The build scripts recognize the following environment variables:

| Variable | Description | Possible Values |
|----------|-------------|----------------|
| BUILD_DIR | Output directory for the build | Any path (default: build/cmake-build/[platform]) |
| RUNTIME | Target runtime | CPU, GPU, HEXAGON, HTA, APU |
| RUNMODE | Model deployment mode | code (embedding model in code) |
| QUANTIZE | Enable quantization | ON |
| BFLOAT16 | Enable bfloat16 support | ON |

Sources: [tools/cmake/cmake-build-arm64-v8a.sh:6-36]()

### Output Directory Structure

After building, the output directory will have the following structure:

```
BUILD_DIR/
├── CMakeCache.txt
├── CMakeFiles/
├── Makefile
├── install/
│   ├── bin/
│   │   ├── mace_run        # Model execution binary
│   │   ├── mace_cc_test    # Unit tests binary
│   │   └── mace_cc_benchmark # Benchmark binary
│   ├── include/           # Public header files
│   │   └── mace/
│   └── lib/               # Static and shared libraries
│       ├── libmace.a      # Static library
│       ├── libmace.so     # Shared library
│       └── libc++_shared.so # C++ runtime library (Android)
└── ...
```

Sources: [tools/cmake/cmake-build-arm64-v8a.sh:9-10]()

## Building and Running Models

MACE provides a Python script, `run_model.py`, to build and run models with the CMake build system. This script can build MACE with the specified options, convert models, and run them on the specified devices.

```mermaid
flowchart TD
    RunModel["run_model.py"]
    
    subgraph "Build Options"
        TargetABI["--target_abi"]
        Runtime["--runtime"]
        GenModel["--gencode_model"]
        GenParam["--gencode_param"]
    end
    
    subgraph "Run Options"
        Config["--config"]
        ModelName["--model_name"]
        Validate["--validate"]
        Benchmark["--benchmark"]
        Tune["--tune"]
    end
    
    RunModel --> TargetABI
    RunModel --> Runtime
    RunModel --> GenModel
    RunModel --> GenParam
    
    RunModel --> Config
    RunModel --> ModelName
    RunModel --> Validate
    RunModel --> Benchmark
    RunModel --> Tune
    
    RunModel --> BuildEngine["build_engine()"]
    RunModel --> RunModels["run_models()"]
    
    BuildEngine --> CMakeBuild["cmake-build-*.sh"]
    RunModels --> DeviceExec["Execute on Device"]
```

Example: Building and running a model with validation:

```bash
python tools/python/run_model.py \
    --config ../mace-models/mobilenet-v1/mobilenet-v1.yml \
    --target_abi=arm64-v8a \
    --runtime=cpu \
    --build \
    --validate
```

Sources: [tools/python/run_model.py:38-51](), [tools/python/run_model.py:57-114]()

## Building and Running Tests

You can use the `run_target.py` script to build and run tests with the CMake build system:

```bash
python tools/python/run_target.py \
    --build \
    --target_abi=armeabi-v7a \
    --target_socs=all \
    --target_name=mace_cc_test \
    --gtest_filter=Conv2dOpTest*
```

This will build and run the unit tests that match the specified filter.

Sources: [tools/python/run_target.py:16-22](), [docs/development/how_to_run_tests.md:34-40]()

## Building and Running Benchmarks

Similarly, you can build and run benchmarks:

```bash
python tools/python/run_target.py \
    --build \
    --target_abi=armeabi-v7a \
    --target_socs=all \
    --target_name=mace_cc_benchmark \
    --filter=MACE_BM_CONV_2D_.*_GPU
```

This will build and run the benchmarks that match the specified filter.

Sources: [docs/development/how_to_run_tests.md:76-82]()

## Relationship with Bazel Build System

MACE supports both CMake and Bazel build systems. The CMake build system is an alternative to the Bazel build system and provides similar functionality. The following diagram shows the relationship between these two build systems:

```mermaid
flowchart TD
    subgraph "Model Conversion & Deployment"
        Config["Model YAML Config"]
        
        Config --> BazelConverter["Bazel: tools/converter.py"]
        Config --> CMakeConverter["CMake: tools/python/convert.py"]
        
        BazelConverter --> BazelModel["Bazel-built MACE Model"]
        CMakeConverter --> CMakeModel["CMake-built MACE Model"]
    end
    
    subgraph "Library Building"
        BazelBuild["Bazel Build"]
        CMakeBuild["CMake Build"]
        
        BazelBuild --> BazelLib["libmace.a/libmace.so<br>(Bazel)"]
        CMakeBuild --> CMakeLib["libmace.a/libmace.so<br>(CMake)"]
    end
    
    subgraph "Runtime Execution"
        BazelModel --> MaceEngine["MaceEngine"]
        CMakeModel --> MaceEngine
        
        BazelLib --> MaceEngine
        CMakeLib --> MaceEngine
    end
```

The main differences between the two build systems are:

1. **Command syntax**: Bazel uses its own command syntax, while CMake uses standard CMake commands.
2. **Configuration**: Bazel uses WORKSPACE and BUILD files, while CMake uses CMakeLists.txt.
3. **Cross-compilation**: CMake provides dedicated scripts for cross-compilation, while Bazel uses crosstool configuration.
4. **Helper scripts**: Both systems provide helper scripts, but the scripts are different.

Both build systems can build the same MACE features and support the same target platforms and runtimes.

Sources: [mace/libmace/BUILD.bazel:1-266]()

## Advanced Topics

### APU Support

For MediaTek APU support, additional steps are required to copy the appropriate shared libraries to the device:

```bash
# Build with APU support
RUNTIME=APU bash tools/cmake/cmake-build-arm64-v8a.sh

# Run a model on APU
python tools/python/run_model.py \
    --config ../mace-models/mobilenet-v1/mobilenet-v1.yml \
    --target_abi=arm64-v8a \
    --runtime=apu \
    --build
```

The build system automatically detects the APU version and copies the necessary libraries.

Sources: [tools/cmake/cmake-build-arm64-v8a.sh:30-41](), [tools/cmake/cmake-build-arm64-v8a.sh:83-87](), [tools/python/apu_utils.py:24-41]()

### Quantization Support

MACE supports quantization to reduce model size and improve performance. To build with quantization support:

```bash
QUANTIZE=ON bash tools/cmake/cmake-build-arm64-v8a.sh
```

You can also use the `run_model.py` script with the `--quantize_stat` option to perform post-training quantization:

```bash
python tools/python/run_model.py \
    --config ../mace-models/inception-v3/inception-v3.yml \
    --quantize_stat \
    --build
```

Sources: [docs/user_guide/quantization_usage.rst:42-48](), [docs/user_guide/quantization_usage.rst:50-72]()

### Cross-Compilation for ARM Linux

For ARM Linux targets, you need to set the `LINARO_ARM_LINUX_GNUEABIHF` or `LINARO_AARCH64_LINUX_GNU` environment variable to point to the cross-compilation toolchain:

```bash
export LINARO_AARCH64_LINUX_GNU=/path/to/aarch64-linux-gnu-gcc
RUNTIME=CPU bash tools/cmake/cmake-build-aarch64-linux-gnu.sh
```

Sources: [tools/cmake/cmake-build-aarch64-linux-gnu.sh:38-40](), [tools/cmake/cmake-build-arm-linux-gnueabihf.sh:38-40]()

### Python Modules and Proto Generation

The CMake build system can also generate Python proto files needed for model conversion:

```bash
# Generate Python proto files
bash tools/cmake/cmake-generate-proto-py-host.sh
```

This is automatically done when needed by the Python scripts.

Sources: [tools/python/py_proto/__init__.py:36-38]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/development/how_to_debug.rst](docs/development/how_to_debug.rst)
- [docs/development/how_to_run_tests.md](docs/development/how_to_run_tests.md)
- [docs/installation/env_requirement.rst](docs/installation/env_requirement.rst)
- [docs/installation/manual_setup.rst](docs/installation/manual_setup.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/user_guide/advanced_usage.rst](docs/user_guide/advanced_usage.rst)
- [docs/user_guide/advanced_usage_cmake.rst](docs/user_guide/advanced_usage_cmake.rst)
- [docs/user_guide/basic_usage.rst](docs/user_guide/basic_usage.rst)
- [docs/user_guide/basic_usage_cmake.rst](docs/user_guide/basic_usage_cmake.rst)
- [docs/user_guide/benchmark.rst](docs/user_guide/benchmark.rst)
- [docs/user_guide/quantization_usage.rst](docs/user_guide/quantization_usage.rst)
- [docs/zh/installation/env_requirement.rst](docs/zh/installation/env_requirement.rst)
- [docs/zh/user_guide/basic_usage.rst](docs/zh/user_guide/basic_usage.rst)
- [mace/BUILD.bazel](mace/BUILD.bazel)
- [mace/libmace/BUILD.bazel](mace/libmace/BUILD.bazel)
- [mace/libmace/engines/base_engine.cc](mace/libmace/engines/base_engine.cc)
- [mace/libmace/engines/base_engine.h](mace/libmace/engines/base_engine.h)
- [mace/libmace/mace_engine.cc](mace/libmace/mace_engine.cc)
- [tools/cmake/cmake-build-aarch64-linux-gnu.sh](tools/cmake/cmake-build-aarch64-linux-gnu.sh)
- [tools/cmake/cmake-build-arm-linux-gnueabihf.sh](tools/cmake/cmake-build-arm-linux-gnueabihf.sh)
- [tools/cmake/cmake-build-arm64-v8a.sh](tools/cmake/cmake-build-arm64-v8a.sh)
- [tools/cmake/cmake-build-armeabi-v7a.sh](tools/cmake/cmake-build-armeabi-v7a.sh)
- [tools/cmake/cmake-build-host.sh](tools/cmake/cmake-build-host.sh)
- [tools/python/apu_utils.py](tools/python/apu_utils.py)
- [tools/python/gen_opencl.py](tools/python/gen_opencl.py)
- [tools/python/py_proto/__init__.py](tools/python/py_proto/__init__.py)
- [tools/python/run_model.py](tools/python/run_model.py)
- [tools/python/run_target.py](tools/python/run_target.py)
- [tools/python/utils/device.py](tools/python/utils/device.py)

</details>



This page covers advanced usage scenarios for MACE (Mobile AI Compute Engine) that go beyond basic model deployment. It provides detailed information on optimizing models for specific use cases, protecting model intellectual property, reducing resource usage, tuning performance, and other advanced techniques.

For basic usage information, please refer to the [Basic Usage](#2.2) page. For information about hardware backends, see the [Hardware Backends](#5) page.

## Model Protection and Security

MACE provides several ways to protect your model's intellectual property during deployment.

### Converting Models to C++ Code

One effective way to protect your model is to convert it to C++ code that can be compiled with your application, preventing easy extraction of the model structure and weights.

```mermaid
flowchart LR
    A["Original Model\n(.pb, .caffemodel)"] --> B["MACE Converter"]
    B --> C["model_graph_format: code"]
    B --> D["model_data_format: code"]
    C --> E["Compiled C++ Header\n(model structure)"]
    D --> F["Compiled C++ Code\n(model weights)"]
    E --> G["Static Library (.a)"]
    F --> G
    G --> H["Application Binary"]
```

To convert a model to C++ code, modify your YAML configuration file to use code formats:

```yaml
model_graph_format: code
model_data_format: code
```

Then run the converter:

```bash
# For Bazel users
python tools/converter.py convert --config=/path/to/model_deployment.yml

# For CMake users
python tools/python/encrypt.py --config=/path/to/model.yml --gencode_model --gencode_param
```

This generates model code in `mace/codegen/models` and creates a helper function `CreateMaceEngineFromCode` in `mace/codegen/engine/mace_engine_factory.h` that lets you create an engine with built-in models.

When building your application, include these files and use the following code to load your model:

```cpp
// Create Engine from compiled code
create_engine_status = CreateMaceEngineFromCode(
    model_name.c_str(),
    model_data_ptr, // nullptr if model_data_format is code
    model_data_size, // 0 if model_data_format is code
    input_names,
    output_names,
    device_type,
    &engine);
```

Sources: [docs/user_guide/advanced_usage.rst:178-222](). [docs/user_guide/advanced_usage_cmake.rst:156-223]().

### Model Obfuscation

You can also obfuscate your model by setting the `obfuscate` option in your model configuration to 1. This will obscure operator names and make reverse engineering more difficult.

```yaml
obfuscate: 1
```

Sources: [docs/user_guide/advanced_usage.rst:99-100](). [docs/user_guide/advanced_usage_cmake.rst:159-172]().

### Model Transformation After Conversion

MACE allows post-conversion transformations (like compression or encryption) to be applied to model files after initial conversion. The model loading process is split into two stages, enabling custom transformations between loading the file and creating the engine.

```mermaid
flowchart LR
    subgraph "Conversion Phase"
        A["Original Model"] --> B["MACE Converter"]
        B --> C["model_graph.pb"]
        B --> D["model_data.data"]
    end
    
    subgraph "Transformation Phase (User-defined)"
        C --> E["Custom Transformer"]
        D --> E
        E --> F["Transformed Model Graph"]
        E --> G["Transformed Model Data"]
    end
    
    subgraph "Loading Phase"
        F --> H["ReadOnlyMemoryRegion"]
        G --> I["ReadOnlyMemoryRegion"]
        H --> J["CreateMaceEngineFromProto()"]
        I --> J
        J --> K["MaceEngine"]
    end
```

The implementation flow:

1. Load model files into memory buffers
2. Apply custom transformations (decompression, decryption, etc.)
3. Create the MACE engine from the transformed buffers

Example code:

```cpp
// Load model graph from file system
std::unique_ptr<mace::port::ReadOnlyMemoryRegion> model_graph_data =
    make_unique<mace::port::ReadOnlyBufferMemoryRegion>();
auto fs = GetFileSystem();
status = fs->NewReadOnlyMemoryRegionFromFile(FLAGS_model_file.c_str(),
                                            &model_graph_data);

// Load model data from file system
std::unique_ptr<mace::port::ReadOnlyMemoryRegion> model_weights_data =
    make_unique<mace::port::ReadOnlyBufferMemoryRegion>();
status = fs->NewReadOnlyMemoryRegionFromFile(FLAGS_model_data_file.c_str(),
                                            &model_weights_data);

// Apply transformations here
std::vector<unsigned char> transformed_model_graph_data;
std::vector<unsigned char> transformed_model_weights_data;
// Add your custom transformation code here
// ...

// Create the MACE engine from the model buffer
std::shared_ptr<mace::MaceEngine> engine;
MaceStatus create_engine_status;
create_engine_status =
    CreateMaceEngineFromProto(transformed_model_graph_data.data(),
                             transformed_model_graph_data.size(),
                             transformed_model_weights_data.data(),
                             transformed_model_weights_data.size(),
                             input_names,
                             output_names,
                             config,
                             &engine);
```

Sources: [docs/user_guide/advanced_usage.rst:274-337](). [docs/user_guide/advanced_usage_cmake.rst:224-286]().

## Hardware-Specific Optimization

### GPU Kernel Tuning

MACE provides an automated tuning mechanism for OpenCL kernels to achieve optimal performance on specific SoCs. By tuning, you can achieve 1-10% performance improvement on target hardware.

```mermaid
flowchart TD
    A["Model + Configuration"] --> B["MACE Converter"]
    B --> C["Initial Model"]
    C --> D["Run with --tune flag"]
    D --> E["Hardware-Specific\nTuned Parameter Files"]
    E --> F["Optimized Model"]
    
    subgraph "Generated Files Example"
        G["mobilenet_v1_tuned_opencl_parameter.MIX2S.sdm845.bin"]
    end
    
    E --- G
```

To tune for a specific device:

1. Specify target SoCs in your model deployment file:
   ```yaml
   target_socs: [sdm845]
   ```

2. Run the model with tuning enabled:
   ```bash
   # For Bazel users
   python tools/converter.py run --config=/path/to/model_deployment.yml --tune
   
   # For CMake users
   python tools/python/run_model.py --config=/path/to/model.yml --tune
   ```

3. Use the generated tuned parameters in your application:
   ```cpp
   // Setup GPU context with tuned parameters
   const std::string storage_path ="path/to/storage";
   opencl_context = GPUContextBuilder()
       .SetStoragePath(storage_path)
       .SetOpenCLBinaryPaths(path/to/opencl_binary_paths)
       .SetOpenCLParameterPath(path/to/opencl_parameter_file)
       .Finalize();
   config.SetGPUContext(opencl_context);
   ```

For multiple models, you can merge tuned parameters:
```bash
python tools/python/gen_opencl.py
```

This will generate unified parameter files in `build/opencl/`.

Sources: [docs/user_guide/advanced_usage.rst:338-427](). [docs/user_guide/advanced_usage_cmake.rst:287-354]().

## Memory Optimization

### Releasing Intermediate Memory

If your application has long intervals between inferences, you can release MACE's intermediate memory temporarily and rebuild it before the next inference. This trades time for reduced memory usage.

```cpp
// Release intermediate memory after inference
MaceEngine::ReleaseIntermediateBuffer();

// Next inference will automatically rebuild the intermediate memory
```

Sources: [docs/user_guide/advanced_usage.rst:605-618]().

### Sharing Intermediate Memory Among Engines

When using multiple MACE engines in one process that won't run concurrently, you can share intermediate memory to significantly reduce total memory usage.

```mermaid
flowchart TD
    A["Create Engine A"] --> B["Initialize Engine A"]
    B --> C["Create Engine B\nwith Engine A as tutor"]
    C --> D["Create Engine C\nwith Engine A as tutor"]
    
    subgraph "Memory Management"
        E["Engine A memory"] --- F["Engine B memory\n(shared with A)"]
        E --- G["Engine C memory\n(shared with A)"]
    end
```

Implementation:

```cpp
std::shared_ptr<mace::MaceEngine> A;
// Initialize engine A
create_engine_status = CreateMaceEngineFromProto(
    model_graph_proto, model_graph_proto_size,
    model_weights_data, model_weights_data_size,
    input_names, output_names, device_type, &A);

// Create engine B with A as tutor
std::shared_ptr<mace::MaceEngine> B;
create_engine_status = CreateMaceEngineFromProto(
    model_graph_proto, model_graph_proto_size,
    model_weights_data, model_weights_data_size,
    input_names, output_names, device_type, &B,
    nullptr, A.get());
```

Note: The tutor engine must be initialized before passing it to another engine.

Sources: [docs/user_guide/advanced_usage.rst:619-663]().

## Model Size Reduction

MACE provides several techniques to reduce the size of deployed models.

```mermaid
flowchart LR
    A["Original Model\n(FP32)"] --> B["Storage Type Options"]
    B --> C["Half Precision\n(FP16, 50% size)"]
    B --> D["BFloat16\n(50% size)"]
    B --> E["Weight Quantization\n(8-bit, 25% size)"]
    
    C --> F["Final Model"]
    D --> F
    E --> F
```

### Half-Precision and BFloat16 Storage

By default, MACE stores weights in half-precision (FP16) format, reducing model size by 50% with negligible accuracy loss. For models sensitive to accuracy, you can change the storage type to full precision (FP32).

In the deployment file, set the `data_type` parameter:
- `fp16_fp32` (default): Weights stored in half-precision, inference in full precision
- `fp32_fp32`: Both weights and inference in full precision
- `bf16_fp32`: Weights stored in bfloat16, inference in full precision (CPU only)
- `fp16_fp16`: Both weights and inference in half-precision (ARM v8.2+ only)

For GPU, `fp16_fp32` means inputs and outputs use half-precision while kernel execution uses full precision.

Sources: [docs/user_guide/advanced_usage.rst:577-596](). [docs/user_guide/advanced_usage_cmake.rst:429-450]().

### 8-bit Weight Quantization

Convolutional and fully connected layer weights can be quantized to 8-bit to reduce size to 25% of the original, typically with only 1-3% accuracy loss.

Set `quantize_large_weights` to 1 in your deployment file to enable 8-bit weight storage with inference still in float.

Sources: [docs/user_guide/advanced_usage.rst:598-603](). [docs/user_guide/advanced_usage_cmake.rst:452-458]().

## Quantization

MACE supports two quantization approaches:

```mermaid
flowchart LR
    subgraph "Quantization-Aware Training (Recommended)"
        A["Pre-trained\nFloat Model"] --> B["Insert Simulated\nQuantization Ops"]
        B --> C["Fine-tune\nModel"]
        C --> D["Set 'quantize: 1'\nin YAML"]
        D --> E["MACE\nQuantized Model"]
    end
    
    subgraph "Post-Training Quantization"
        F["Pre-trained\nFloat Model"] --> G["Convert to\nHost Model"]
        G --> H["Run with Sample\nInputs to Collect\nActivation Ranges"]
        H --> I["Calculate Overall\nActivation Ranges"]
        I --> J["Set 'quantize: 1' and\n'quantize_range_file'\nin YAML"]
        J --> K["MACE\nQuantized Model"]
    end
```

### Quantization-Aware Training

This method requires fine-tuning a model with simulated quantization operations and generally provides better accuracy.

1. Fine-tune your model with simulated quantization (refer to [TensorFlow quantization-aware training](https://github.com/tensorflow/tensorflow/tree/r1.15/tensorflow/contrib/quantize))
2. Add the following to your MACE model configuration:
   ```yaml
   input_ranges: [-1.0, 1.0]  # The input data range
   quantize: 1
   ```

Sources: [docs/user_guide/quantization_usage.rst:1-30]().

### Post-Training Quantization

For models where fine-tuning isn't possible, MACE supports post-training quantization by calculating tensor ranges statistically.

1. Convert your model for running on the CPU host:
   ```bash
   python tools/python/convert.py --config=/path/to/model.yml --quantize_stat
   ```

2. Generate input data samples that represent your expected inputs:
   ```bash
   python tools/image/image_to_tensor.py --input /path/to/inputs --output_dir /path/to/tensors
   ```

3. Run the model with sample inputs to collect activation ranges:
   ```bash
   python tools/python/run_model.py --config=/path/to/model.yml --quantize_stat --input_dir /path/to/tensors > range_log
   ```

4. Calculate overall ranges:
   ```bash
   python tools/python/quantize/quantize_stat.py --log_file range_log > overall_range
   ```

5. Convert the quantized model:
   - Set `quantize: 1` in your model configuration
   - Add `quantize_range_file: /path/to/overall_range`

You can also mix both approaches for models where some layers aren't supported by quantization-aware training.

Sources: [docs/user_guide/quantization_usage.rst:31-96]().

### Supported Devices for Quantized Models

MACE supports running quantized models on:

1. **ARM CPU** - Set `runtime: cpu` in your configuration
   - Leverages Armv8.2+ dot product instructions when available

2. **Hexagon DSP** - Set `runtime: dsp`
   - Requires Qualcomm devices with HVX support
   - For secure boot disabled devices, you must sign the device
   - Push `third_party/nnlib/v6x/libhexagon_nn_skel.so` to `/system/vendor/lib/rfsa/adsp/`

3. **MediaTek APU** - Set `runtime: apu`
   - Requires a MediaTek SoC with APU support
   - Push appropriate `third_party/apu/mtxxxx/libapu-platform.so` to `/vendor/lib64/`

Sources: [docs/user_guide/quantization_usage.rst:98-146]().

## Custom Op Development

MACE allows developing custom operations to extend its functionality. This requires implementing the operation and registering it with the framework.

To minimize library size, you can remove unused operations from `mace/ops/registry/ops_registry.cc` and `mace/ops/registry/op_delegators_registry.cc`:

```cpp
// In mace/ops/registry/registry.cc
void RegisterAllOps(OpRegistry *registry) {
  // Just leave the ops used in your models
  ...
  ops::RegisterMyCustomOp(registry);
  ...
}

// In mace/ops/registry/op_delegators_registry.cc
void RegisterAllOpDelegators(OpDelegatorRegistry *registry) {
  // Just leave the delegators used in your ops
  ...
  ops::RegisterMyCustomDelegator(registry);
  ...
}
```

Sources: [docs/user_guide/advanced_usage_cmake.rst:370-427]().

## Running on Embedded Devices

MACE supports deployment to ARM Linux devices beyond Android, through SSH connections.

```mermaid
flowchart TD
    A["Model + Configuration"] --> B["SSH Key Setup"]
    A --> C["Device Configuration File"]
    B --> D["Run Command"]
    C --> D
    D --> E["Deploy and Execute\non Embedded Device"]
```

### Setup Steps

1. Configure login without password:
   ```bash
   cat ~/.ssh/id_rsa.pub | ssh -q {user}@{ip} "cat >> ~/.ssh/authorized_keys"
   ```

2. Create a device configuration YAML file:
   ```yaml
   devices:
     - name: nanopi-neo
       address: 192.168.1.10
       username: root
       target_abis:
         - armeabi-v7a
       target_socs:
         - rk3399
   ```

3. Run your model:
   ```bash
   python tools/python/run_model.py --config=/path/to/model.yml --device_yml=/path/to/devices.yml
   ```

Sources: [docs/user_guide/advanced_usage.rst:127-177](). [docs/user_guide/advanced_usage_cmake.rst:105-154]().

## Debugging and Performance Optimization

### Debugging Strategies

MACE provides several debugging mechanisms to help with model issues:

1. **Validation**: Test model correctness by comparing outputs with original framework:
   ```bash
   python tools/python/run_model.py --config=/path/to/model.yml --validate
   ```

2. **Layer-by-layer validation** (TensorFlow only):
   ```bash
   python tools/python/run_model.py --config=/path/to/model.yml --validate --layers
   ```

3. **Debug symbols**: For crashes, build with debug symbols:
   ```bash
   # CMake: Set -DCMAKE_BUILD_TYPE=Debug in cmake files
   # Bazel:
   python tools/converter.py run --config=/path/to/model.yml --debug_mode
   ```

4. **Logging**: Use VLOG to control debug verbosity:
   ```bash
   # Set environment variable
   export MACE_CPP_MIN_VLOG_LEVEL=2
   
   # Or use run command option
   python tools/python/run_model.py --config=/path/to/model.yml --vlog_level=2
   ```

Sources: [docs/development/how_to_debug.rst:1-137]().

### Benchmarking

MACE provides benchmarking tools for both operators and models:

1. **Operator benchmarking**:
   ```bash
   python tools/python/run_target.py --target_abi=armeabi-v7a --target_name=mace_cc_benchmark --filter=.*BM_CONV.*
   ```

2. **Model benchmarking**:
   ```bash
   python tools/python/run_model.py --config=/path/to/model.yml --benchmark
   ```

The benchmark output includes detailed timing information for each operator, sorted by run order or computation time, along with metrics like GMACPS (Giga MAC operations per second).

Sources: [docs/user_guide/benchmark.rst:1-123]().

## Build System Options

### CMake Build Options

MACE supports various build options to customize the library for your needs:

```mermaid
flowchart TD
    A["MACE Build Options"] --> B["Target Platform Options"]
    A --> C["Runtime Options"]
    A --> D["Data Type Options"]
    A --> E["Optimization Options"]
    
    B --> B1["Android (armeabi-v7a, arm64-v8a)"]
    B --> B2["Linux (arm-linux-gnueabihf, aarch64-linux-gnu)"]
    B --> B3["Host (x86_64)"]
    
    C --> C1["CPU"]
    C --> C2["GPU (OpenCL)"]
    C --> C3["DSP (Hexagon)"]
    C --> C4["HTA (Hexagon Tensor Accelerator)"]
    C --> C5["APU (MediaTek AI Processing Unit)"]
    
    D --> D1["FP32"]
    D --> D2["FP16"]
    D --> D3["BFloat16"]
    D --> D4["INT8 (Quantized)"]
    
    E --> E1["Binary Size Optimization"]
    E --> E2["Code Obfuscation"]
    E --> E3["NEON Acceleration"]
```

Key build options include:

- `MACE_ENABLE_CPU`: Enable CPU support (ON/OFF)
- `MACE_ENABLE_NEON`: Enable ARM NEON instruction support (ON/OFF)
- `MACE_ENABLE_QUANTIZE`: Enable INT8 quantization support (ON/OFF)
- `MACE_ENABLE_OPENCL`: Enable OpenCL GPU support (ON/OFF)
- `MACE_ENABLE_HEXAGON_DSP`: Enable Hexagon DSP support (ON/OFF)
- `MACE_ENABLE_HEXAGON_HTA`: Enable Hexagon HTA support (ON/OFF)
- `MACE_ENABLE_MTK_APU`: Enable MediaTek APU support (ON/OFF)
- `MACE_ENABLE_BFLOAT16`: Enable BFloat16 support (ON/OFF)
- `MACE_ENABLE_FP16`: Enable FP16 support (requires ARMv8.2+) (ON/OFF)
- `MACE_ENABLE_OPT_SIZE`: Optimize binary size (ON/OFF)
- `MACE_ENABLE_OBFUSCATE`: Enable code obfuscation (ON/OFF)
- `MACE_ENABLE_CODE_MODE`: Enable model code generation (ON/OFF)

Build command examples:

```bash
# Build for Android ARM64 with GPU support
RUNTIME=GPU QUANTIZE=OFF bash tools/cmake/cmake-build-arm64-v8a.sh

# Build for ARM Linux with CPU support
RUNTIME=CPU QUANTIZE=ON bash tools/cmake/cmake-build-arm-linux-gnueabihf.sh

# Build for host with CPU support
bash tools/cmake/cmake-build-host.sh
```

Sources: [CMakeLists.txt:1-174](). [tools/cmake/cmake-build-arm64-v8a.sh:1-88](). [tools/cmake/cmake-build-armeabi-v7a.sh:1-74](). [tools/cmake/cmake-build-arm-linux-gnueabihf.sh:1-54](). [tools/cmake/cmake-build-aarch64-linux-gnu.sh:1-54](). [tools/cmake/cmake-build-host.sh:1-34]().

### Bazel Build Options

For Bazel users, similar options are available through configuration flags:

- `--define neon=true`: Enable ARM NEON instructions
- `--define opencl=true`: Enable OpenCL GPU support
- `--define quantize=true`: Enable INT8 quantization
- `--define hexagon=true`: Enable Hexagon DSP support
- `--define hta=true`: Enable Hexagon HTA support
- `--define apu=true`: Enable MediaTek APU support
- `--define bfloat16=true`: Enable BFloat16 support
- `--define fp16=true`: Enable FP16 support (ARMv8.2+)

Example to build a standalone library:

```bash
bash tools/bazel_build_standalone_lib.sh -abi=arm64-v8a -runtimes=cpu,gpu -quantize
```

Sources: [mace/BUILD.bazel:1-232](). [mace/libmace/BUILD.bazel:1-266]().

## Multi-Runtime Deployment

MACE supports deploying models to run on multiple hardware backends with the same application. Each backend has its advantages:

- **CPU**: Most widely compatible, available on all devices
- **GPU**: Higher performance for convolutional workloads
- **DSP/HTA**: Specialized high-performance, low-power processing on Qualcomm devices
- **APU**: MediaTek AI accelerator for efficient inference

```mermaid
flowchart TD
    A["Application"] --> B["MaceEngine"]
    B --> C["Runtime Selection"]
    C --> D["CPU Runtime"]
    C --> E["GPU Runtime"]
    C --> F["DSP Runtime"]
    C --> G["APU Runtime"]
    
    H["Device Capabilities"] --> C
    I["Model Characteristics"] --> C
    J["Performance Requirements"] --> C
    
    D --> K["Final Inference Result"]
    E --> K
    F --> K
    G --> K
```

When deploying to multiple runtimes, consider implementing a fallback strategy in case a specific runtime isn't supported or fails:

```cpp
DeviceType device_type = DeviceType::GPU;
std::shared_ptr<mace::MaceEngine> engine;
MaceStatus create_engine_status;

// Try GPU first
create_engine_status = CreateMaceEngineFromProto(
    model_graph_proto, model_graph_proto_size,
    model_weights_data, model_weights_data_size,
    input_names, output_names, device_type, &engine);

// Fall back to CPU if GPU fails
if (create_engine_status != MaceStatus::MACE_SUCCESS) {
    device_type = DeviceType::CPU;
    create_engine_status = CreateMaceEngineFromProto(
        model_graph_proto, model_graph_proto_size,
        model_weights_data, model_weights_data_size,
        input_names, output_names, device_type, &engine);
}
```

For runtime-specific configurations:

1. **CPU**: Set thread count and affinity policy:
   ```cpp
   config.SetCPUThreadPolicy(thread_count, 
       static_cast<CPUAffinityPolicy>(affinity_policy));
   ```

2. **GPU**: Set OpenCL tuning parameters and performance hints:
   ```cpp
   config.SetGPUContext(opencl_context);
   config.SetGPUHints(
       static_cast<GPUPerfHint>(GPUPerfHint::PERF_NORMAL),
       static_cast<GPUPriorityHint>(GPUPriorityHint::PRIORITY_LOW));
   ```

3. **Hexagon DSP**: For SM8150+ SoCs, signature-free operation is possible:
   ```cpp
   SetHexagonToUnsignedPD();  // Call before creating engine
   ```

Sources: [docs/user_guide/basic_usage.rst:243-270](). [docs/user_guide/quantization_usage.rst:98-146]().

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/development/how_to_run_tests.md](docs/development/how_to_run_tests.md)
- [docs/user_guide/quantization_usage.rst](docs/user_guide/quantization_usage.rst)
- [mace/BUILD.bazel](mace/BUILD.bazel)
- [mace/libmace/BUILD.bazel](mace/libmace/BUILD.bazel)
- [tools/cmake/cmake-build-aarch64-linux-gnu.sh](tools/cmake/cmake-build-aarch64-linux-gnu.sh)
- [tools/cmake/cmake-build-arm-linux-gnueabihf.sh](tools/cmake/cmake-build-arm-linux-gnueabihf.sh)
- [tools/cmake/cmake-build-arm64-v8a.sh](tools/cmake/cmake-build-arm64-v8a.sh)
- [tools/cmake/cmake-build-armeabi-v7a.sh](tools/cmake/cmake-build-armeabi-v7a.sh)
- [tools/cmake/cmake-build-host.sh](tools/cmake/cmake-build-host.sh)
- [tools/python/apu_utils.py](tools/python/apu_utils.py)
- [tools/python/gen_opencl.py](tools/python/gen_opencl.py)
- [tools/python/py_proto/__init__.py](tools/python/py_proto/__init__.py)
- [tools/python/run_model.py](tools/python/run_model.py)
- [tools/python/run_target.py](tools/python/run_target.py)
- [tools/python/utils/device.py](tools/python/utils/device.py)

</details>



Quantization in MACE (Mobile AI Compute Engine) is a technique for model compression and inference optimization that reduces the precision of weights and activations from floating-point to fixed-point, typically 8-bit integers. This document describes MACE's quantization mechanisms, implementation details, and usage guidelines for achieving optimal performance on resource-constrained devices.

## Overview of Quantization in MACE

MACE supports quantization to improve model performance on edge devices by reducing memory bandwidth, storage requirements, and taking advantage of specialized hardware accelerators that offer high-performance integer operations.

```mermaid
flowchart LR
    subgraph "Input Model"
        fp32["FP32 Model<br>(TF/Caffe/ONNX)"]
    end
    
    subgraph "Quantization Approaches"
        qat["Quantization-Aware<br>Training"]
        ptq["Post-Training<br>Quantization"]
        mix["Mixed<br>Approach"]
    end
    
    subgraph "Quantized Model"
        int8["INT8 Quantized<br>Model"]
    end
    
    subgraph "Target Hardware"
        cpu["ARM CPU"]
        dsp["Hexagon DSP"]
        apu["MediaTek APU"]
    end
    
    fp32 --> qat
    fp32 --> ptq
    fp32 --> mix
    
    qat --> int8
    ptq --> int8
    mix --> int8
    
    int8 --> cpu
    int8 --> dsp
    int8 --> apu
```

Sources: [docs/user_guide/quantization_usage.rst:4-13](), [docs/user_guide/quantization_usage.rst:100-103]()

## Quantization Mechanisms

MACE provides two primary quantization mechanisms and a hybrid approach that combines their strengths:

### Quantization-Aware Training (Recommended)

This approach involves inserting simulated quantization operations into a pre-trained floating-point model, then fine-tuning the model to compensate for quantization errors. This typically produces better accuracy, especially for lightweight models like MobileNet.

**Implementation and Usage:**
1. Add simulated quantization operations to your model during training
2. Fine-tune the model to learn parameters that work well with quantization
3. Configure MACE with the appropriate quantization parameters

For TensorFlow models, refer to [TensorFlow's quantization-aware training](https://github.com/tensorflow/tensorflow/tree/r1.15/tensorflow/contrib/quantize).

**Configuration requirements:**
- Set `input_ranges` in the model YAML file to specify the input value ranges
- Set `quantize: 1` in the model YAML file

Sources: [docs/user_guide/quantization_usage.rst:6-29]()

### Post-Training Quantization

This approach applies quantization to a pre-trained floating-point model without retraining, by statistically analyzing activation ranges from sample inputs. It's easier to implement but may result in lower accuracy.

**Workflow:**

```mermaid
flowchart TD
    A["Original FP32 Model"] --> B["Convert for CPU Host<br>(Without Obfuscation)"]
    B --> C["Generate Sample Inputs"]
    C --> D["Run Model with Sample Inputs<br>to Log Tensor Ranges"]
    D --> E["Calculate Overall Range<br>for Each Layer"]
    E --> F["Convert to<br>Quantized Model"]
    
    subgraph "Key Settings"
        G["target_abis: host<br>runtime: cpu<br>obfuscate: 0"]
        H["quantize: 1<br>quantize_range_file: path/to/overall_range"]
    end
    
    B -.-> G
    F -.-> H
```

**Implementation Steps:**
1. Convert the original model to run on CPU host without obfuscation
2. Generate representative sample inputs
3. Run the model with the sample inputs and log tensor ranges
4. Calculate overall range for each activation layer
5. Convert the model with quantization enabled, using the calculated ranges

Sources: [docs/user_guide/quantization_usage.rst:31-86]()

### Mixed Approach

When quantization-aware training models have layers with missing tensor ranges, post-training quantization can be used to calculate these missing ranges.

**Implementation:**
1. Start with a quantization-aware trained model
2. Apply the post-training quantization process to calculate any missing ranges
3. MACE will automatically use the tensor ranges from the quantization-aware training model when available, and fall back to post-training calculated ranges when necessary

Sources: [docs/user_guide/quantization_usage.rst:88-96]()

## System Architecture for Quantization

Quantization is integrated into MACE's model conversion pipeline and runtime system:

```mermaid
classDiagram
    class ModelConverter {
        +ConvertModel()
        +ApplyTransformer()
    }
    
    class Transformer {
        +ApplyQuantizationTransform()
        +CalculateTensorRanges()
    }
    
    class QuantizationParams {
        +scale
        +zero_point
        +min_value
        +max_value
    }
    
    class QuantizeOp {
        +Run()
        +Quantize()
    }
    
    class DequantizeOp {
        +Run()
        +Dequantize()
    }
    
    class Operation {
        +Run()
    }
    
    class QuantizedOperation {
        +Run()
    }
    
    Operation <|-- QuantizeOp
    Operation <|-- DequantizeOp
    Operation <|-- QuantizedOperation
    
    ModelConverter --> Transformer: uses
    Transformer --> QuantizationParams: generates
    QuantizeOp --> QuantizationParams: uses
    DequantizeOp --> QuantizationParams: uses
    QuantizedOperation --> QuantizationParams: uses
```

Quantization in MACE involves:
1. Model conversion with quantization flags enabled
2. Transformation of the model graph to include quantization operations
3. Runtime support for quantized operations

Sources: [tools/python/run_model.py:160-206](), [mace/libmace/BUILD.bazel:60-62]()

## Enabling Quantization

To enable quantization in MACE, you need to configure it at both build time and run time:

### Build Configuration

For CMake builds:
```
-DMACE_ENABLE_QUANTIZE=ON
```

For Bazel builds:
```
--define quantize=true
```

These flags enable the following:
- Adds the `-DMACE_ENABLE_QUANTIZE` compile definition
- Includes the necessary quantized operation implementations
- Enables GEMMLOWP and other optimized integer computation libraries

Sources: [CMakeLists.txt:77-81](), [mace/libmace/BUILD.bazel:60-62](), [tools/cmake/cmake-build-arm64-v8a.sh:48-51]()

### Runtime Configuration

In your model YAML configuration:
```yaml
models:
  mobilenet_v1:
    platform: tensorflow
    model_file_path: https://cnbj1.fds.api.xiaomi.com/mace/miai-models/mobilenet-v1/mobilenet-v1-1.0.pb
    model_sha256_checksum: 71b10f540ece33c49a6f87c5e5f7360175a9f655360f3376ea3114b21a786574
    subgraphs:
      - input_tensors:
          - input
        input_shapes:
          - 1,224,224,3
        input_ranges:
          - -1.0,1.0
        output_tensors:
          - MobilenetV1/Predictions/Reshape_1
        output_shapes:
          - 1,1001
        quantize: 1  # Enable quantization
```

For post-training quantization, you also need to specify:
```yaml
quantize_range_file: /path/to/overall_range
```

Sources: [docs/user_guide/quantization_usage.rst:25-86]()

## Running Quantized Models

MACE supports running quantized models on the following hardware:

| Hardware | Description | Configuration |
|----------|-------------|--------------|
| ARM CPU | Available on all devices | Set `runtime: cpu` in YAML config |
| Qualcomm Hexagon DSP | Specialized AI acceleration on Qualcomm SoCs | Set `runtime: dsp` in YAML config |
| MediaTek APU | AI accelerator on MediaTek SoCs | Set `runtime: apu` in YAML config |

### ARM CPU

ARM CPU is the most widely available backend and supports optimized integer operations, including:
- NEON-accelerated integer matrix multiplication
- ARM v8.2 dotproduct instructions (when available)
- Multi-threaded execution

Sources: [docs/user_guide/quantization_usage.rst:100-109]()

### Hexagon DSP

For running on Hexagon DSP:
1. Verify your device has a compatible Qualcomm SoC with HVX support
2. Check if secure boot is disabled (required for older devices)
3. Configure MACE to use the DSP runtime
4. Ensure the necessary DSP libraries are available on the device

Sources: [docs/user_guide/quantization_usage.rst:110-136]()

### MediaTek APU

For running on MediaTek APU:
1. Verify your device has a compatible MediaTek SoC with APU support
2. Use the arm64-v8a ABI (APU only supports 64-bit)
3. Configure MACE to use the APU runtime
4. Ensure the necessary APU libraries are available on the device

Sources: [docs/user_guide/quantization_usage.rst:138-145](), [tools/python/apu_utils.py:24-41]()

## Implementation Technical Details

The quantization implementation in MACE includes several key components:

### Quantization Parameter Calculation

```mermaid
flowchart LR
    subgraph "Tensor Range Analysis"
        input["Input Tensors"] --> inference["Model Inference<br>with Sample Inputs"]
        inference --> logging["Log Tensor Ranges<br>(MACE_LOG_TENSOR_RANGE=1)"]
        logging --> stats["Statistical Analysis<br>(quantize_stat.py)"]
        stats --> params["Quantization Parameters<br>(scale & zero_point)"]
    end
    
    subgraph "Quantization Formula"
        real["Real Value (float)"] --> quant["quant = (real / scale) + zero_point"]
        quant --> clamp["Clamp(quant, 0, 255)"]
        clamp --> int8["INT8 Value"]
        
        dequant["Real Value = (int8 - zero_point) * scale"]
        int8 --> dequant
    end
```

The quantization process maps floating-point values to 8-bit integers using calculated scale and zero-point parameters:

```
quantized = round(floating_point / scale) + zero_point
floating_point = (quantized - zero_point) * scale
```

Sources: [tools/python/run_model.py:206-207](), [docs/user_guide/quantization_usage.rst:63-82]()

### Integration with Model Building Pipeline

Quantization is integrated into the MACE model conversion and execution pipeline:

```mermaid
flowchart TD
    subgraph "Model Conversion"
        A["Input Model<br>(TF/Caffe/ONNX)"] --> B["MACE Converter"]
        B --> C["Apply Quantization<br>Transformation"]
        C --> D["MACE Model Format"]
    end
    
    subgraph "Model Execution"
        D --> E["MaceEngine"]
        E --> F["Quantized Operations"]
        F --> G["Hardware Acceleration<br>(CPU/DSP/APU)"]
    end
    
    subgraph "Build System"
        H["CMake/Bazel Build Config<br>MACE_ENABLE_QUANTIZE=ON"] --> I["Compile Quantized Kernels"]
        I --> F
    end
```

The quantization process adds special nodes to the model graph:
- Quantize nodes at the input
- Dequantize nodes at the output
- Internal operations optimized to work with quantized data

Sources: [tools/python/run_model.py:160-282](), [mace/libmace/BUILD.bazel:60-62](), [CMakeLists.txt:77-81]()

## Practical Usage Examples

### Quantization-Aware Training Example

1. Train and fine-tune your model with TensorFlow's quantization awareness

2. Configure your MACE model YAML:
```yaml
models:
  mobilenet_v1:
    # Model details...
    subgraphs:
      - input_tensors:
          - input
        input_shapes:
          - 1,224,224,3
        input_ranges:
          - -1.0,1.0  # Input ranges are required
        output_tensors:
          - output
        output_shapes:
          - 1,1001
        quantize: 1   # Enable quantization
```

3. Build MACE with quantization enabled:
```bash
python tools/python/convert.py --config mobilenet-v1.yml
```

Sources: [docs/user_guide/quantization_usage.rst:21-29]()

### Post-Training Quantization Example

1. Convert model for CPU host:
```bash
python tools/python/convert.py --config mobilenet-v1.yml --quantize_stat
```

2. Generate input tensors:
```bash
python tools/image/image_to_tensor.py --input /path/to/images --output_dir /path/to/tensors --image_shape=224,224,3
rename 's/^/input/' /path/to/tensors/*
```

3. Run model and log tensor ranges:
```bash
python tools/python/run_model.py --config mobilenet-v1.yml --quantize_stat --input_dir /path/to/tensors --output_dir='' --target_abi=host --build > range_log
```

4. Calculate overall range:
```bash
python tools/python/quantize/quantize_stat.py --log_file range_log > overall_range
```

5. Convert quantized model:
```yaml
models:
  mobilenet_v1:
    # Model details...
    subgraphs:
      - # Subgraph details...
        quantize: 1
        quantize_range_file: /path/to/overall_range
```

Sources: [docs/user_guide/quantization_usage.rst:37-86]()

## Performance Considerations

- Quantization typically achieves 2-4x speedup on CPU and even higher on specialized hardware
- Lightweight models like MobileNet benefit more from quantization-aware training
- Post-training quantization is faster to implement but may have lower accuracy
- The mixed approach offers a good balance for models with partially missing tensor ranges
- Model accuracy should always be validated after quantization

Sources: [docs/user_guide/quantization_usage.rst:21-24](), [docs/user_guide/quantization_usage.rst:31-35]()

## Debugging Quantized Models

To debug quantized models, MACE provides several tools:

1. Comparing reference outputs with quantized outputs:
```bash
python tools/python/run_model.py --config model.yml --validate
```

2. Logging tensor values during execution:
```bash
python tools/python/run_model.py --config model.yml --vlog_level=2 --envs="MACE_CPP_MIN_VLOG_LEVEL=2"
```

3. Running quantized operations in benchmark mode:
```bash
python tools/python/run_target.py --target_abi=arm64-v8a --target_socs=all --target_name=mace_cc_benchmark --filter=MACE_BM_CONV_2D.*
```

Sources: [tools/python/run_model.py:249-281](), [docs/development/how_to_run_tests.md:50-89]()

## Conclusion

Quantization in MACE offers significant performance benefits for edge device deployment, particularly when targeting specialized hardware like Hexagon DSP or MediaTek APU. By carefully selecting between quantization-aware training, post-training quantization, or a mixed approach, developers can optimize the balance between model accuracy and performance for their specific use cases.

---

# Page: Model Adaptation and Transformation

# Model Adaptation and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/net_def_adapter.cc](mace/core/net_def_adapter.cc)
- [mace/core/net_def_adapter.h](mace/core/net_def_adapter.h)
- [mace/ops/opencl/cl/pad.cl](mace/ops/opencl/cl/pad.cl)
- [mace/ops/opencl/image/pad.h](mace/ops/opencl/image/pad.h)
- [mace/ops/pad.cc](mace/ops/pad.cc)
- [mace/ops/reverse.cc](mace/ops/reverse.cc)
- [mace/ops/transpose.cc](mace/ops/transpose.cc)
- [test/ccunit/mace/ops/transpose_test.cc](test/ccunit/mace/ops/transpose_test.cc)
- [tools/python/run_micro.py](tools/python/run_micro.py)

</details>



This document explains how MACE handles model adaptation and transformation, which are crucial processes for efficient execution of neural network models across different hardware backends. It covers the components responsible for converting models between different data formats, memory types, and hardware-specific representations.

For information about the overall model conversion pipeline, see [Model Conversion Pipeline](#2).

## Purpose and Model Adaptation

When deploying deep learning models on mobile or embedded devices, the original model format may not be optimized for the target hardware. MACE's model adaptation system transforms models to ensure optimal performance on the target hardware while preserving functional correctness.

The primary responsibilities of the model adaptation system are:

1. **Device adaptation**: Select the best hardware backend for each operation
2. **Data format adaptation**: Transform between different tensor layouts (NHWC/NCHW)
3. **Memory type adaptation**: Convert between different memory representations
4. **Data type adaptation**: Support operations with different precision requirements

Sources: [mace/core/net_def_adapter.h:52-68]()

## Model Adaptation Process

The model adaptation process occurs after the initial model conversion from frameworks like TensorFlow or ONNX, but before runtime execution:

```mermaid
flowchart LR
    subgraph "Model Conversion"
        A["External Model\n(TF/ONNX/PyTorch)"] --> B["Framework-Specific\nConverter"]
        B --> C["NetDef\n(Proto Format)"]
    end

    subgraph "Model Adaptation"
        C --> D["NetDefAdapter"]
        D --> |"Device Adaptation"| E["Select Best Device\nfor Each Op"]
        E --> |"Data Type Adaptation"| F["Adjust Data Types\nfor Target Device"]
        F --> |"Data Format Adaptation"| G["Insert Transpose Ops\nNHWC ↔ NCHW"]
        G --> |"Memory Type Adaptation"| H["Insert Buffer Transform Ops\nCPU ↔ GPU"]
        H --> I["Adapted NetDef"]
    end

    subgraph "Runtime Execution"
        I --> J["MaceEngine"]
        J --> K["Runtime Execution"]
    end
```

Sources: [mace/core/net_def_adapter.cc:163-179]()

## Key Adaptation Components

The `NetDefAdapter` class is the central component that handles all adaptation processes:

```mermaid
classDiagram
    class NetDefAdapter {
        -OpRegistry* op_registry_
        -Workspace* ws_
        -NetOptimizer net_optimizer_
        +AdaptNetDef(net_def, target_runtime, cpu_runtime, target_net_def)
        -AdaptDevice(context, target_runtime, cpu_runtime, output_map, net_def, op_def)
        -AdaptDataType(context, op_def)
        -AdaptDataFormat(context, op_def, is_quantized_model, output_map, tensor_shape_map, transformed_set, op_output_df, target_net_def)
        -AdaptMemoryType(context, op_def, output_map, tensor_shape_map, transformed_set, op_output_mem_types, target_net_def)
    }

    class InternalOutputInfo {
        +MemoryType mem_type
        +DataType dtype
        +DataFormat data_format
        +vector<index_t> shape
        +int op_idx
        +vector<int> consumer_op_indices
    }

    NetDefAdapter -- InternalOutputInfo : uses
```

Sources: [mace/core/net_def_adapter.h:52-145](), [mace/core/net_def_adapter.cc:159-161]()

## Data Format Adaptation

MACE supports two primary data formats for 4D tensors:

| Data Format | Dimension Order | Typically Used For |
|-------------|----------------|-------------------|
| NCHW | Batch, Channels, Height, Width | CPU with floating-point (non-quantized) |
| NHWC | Batch, Height, Width, Channels | GPU, CPU with quantized data, DSP |

When an operation requires a different data format than what its input tensor has, the adapter inserts a `Transpose` operation to convert between formats:

```mermaid
flowchart LR
    subgraph "Data Format Adaptation"
        A["Check Input Tensor\nData Format"] --> B{"Matches\nRequired Format?"}
        B -->|"Yes"| C["Continue to\nNext Input"]
        B -->|"No"| D["Determine Transpose\nDimensions"]
        D --> E["Insert Transpose Op\nBefore Current Op"]
        E --> F["Update Input Reference\nto Transposed Tensor"]
        F --> C
    end
```

For example, converting from NHWC to NCHW uses transpose dimensions `[0, 3, 1, 2]`, while NCHW to NHWC uses `[0, 2, 3, 1]`.

Sources: [mace/core/net_def_adapter.cc:438-496](), [mace/core/net_def_adapter.cc:628-678]()

## Filter Format Adaptation

Different frameworks use different filter formats for convolutional operations. MACE adapts these formats to its internal representation:

```mermaid
flowchart LR
    subgraph "TensorFlow Filter Formats"
        TF_Conv["Conv2D: HWIO"] --> TF_Adapt["HWIO → OIHW"]
        TF_Deconv["Deconv2D: HWOI"] --> TF_Deconv_Adapt["HWOI → OIHW"]
        TF_Depthwise["DepthwiseConv2d: HWIM"] --> TF_Depthwise_Adapt["HWIM → MIHW"]
    end

    subgraph "ONNX/PyTorch Filter Formats"
        ONNX_Conv["Conv2D: OIHW"] --> ONNX_Adapt["OIHW → OIHW"]
        ONNX_Deconv["Deconv2D: IOHW"] --> ONNX_Deconv_Adapt["IOHW → OIHW"]
        ONNX_Depthwise["DepthwiseConv2d: O1HW"] --> ONNX_Depthwise_Adapt["O1HW → MIHW"]
    end
```

The filter format adaptation is handled automatically by `NetDefAdapter` based on the source framework and target runtime.

Sources: [mace/core/net_def_adapter.cc:31-101]()

## Memory Type Adaptation

MACE supports multiple memory representations for tensors:

| Memory Type | Description | Used For |
|-------------|-------------|----------|
| CPU_BUFFER | Tensor data stored in CPU memory | CPU operations |
| GPU_BUFFER | Linear buffer in GPU memory | Some GPU operations |
| GPU_IMAGE | OpenCL image format | GPU operations optimized for images |

When an operation needs a different memory type than what its input tensor has, the adapter inserts a transform operation:

```mermaid
flowchart TD
    A["Input Tensor"] --> B{"Memory Type\nMatch?"}
    B -->|"Yes"| C["Use Tensor\nDirectly"]
    B -->|"No"| D["Insert Memory\nTransform Op"]
    D --> E["Update Input Reference\nto Transformed Tensor"]
    
    subgraph "Memory Transforms"
        F["CPU_BUFFER ↔ GPU_BUFFER"]
        G["GPU_BUFFER ↔ GPU_IMAGE"]
        H["CPU_BUFFER ↔ GPU_IMAGE"]
    end
```

For GPU operations, especially with OpenCL, the memory type adaptation is critical for performance.

Sources: [mace/core/net_def_adapter.cc:524-626](), [mace/core/net_def_adapter.cc:819-861]()

## Transpose Operation

The `Transpose` operation is a fundamental building block for data format adaptation:

```mermaid
classDiagram
    class TransposeOp~RuntimeType_D_class_T~ {
        -vector<int> dims_
        +Run(context)
        +Forward(context)
    }
    
    class Operation {
        +Run(context)
        +Forward(context)
    }
    
    Operation <|-- TransposeOp
```

The transpose operation reshapes tensor data according to specified dimension orders. For example:
- To convert NHWC to NCHW: dims = [0, 3, 1, 2]
- To convert NCHW to NHWC: dims = [0, 2, 3, 1]

Sources: [mace/ops/transpose.cc:34-75]()

## Other Transformation Operations

In addition to `Transpose`, MACE includes other operations that may be used during model adaptation:

1. **Pad**: Adds padding to tensors, supporting constant, reflect, and symmetric padding modes
2. **Reverse**: Reverses tensor data along specified dimensions

These operations enable more complex transformations needed for certain models or frameworks.

Sources: [mace/ops/pad.cc:56-319](), [mace/ops/reverse.cc:21-84]()

## Example Adaptation Flow

Here's an example showing how a convolutional model is adapted from ONNX format to run on a GPU:

```mermaid
flowchart TD
    A["ONNX Model\n(NCHW Format)"] --> B["Convert to MACE NetDef"]
    B --> C["NetDefAdapter"]
    
    subgraph "Adaptation Process"
        C --> D["Select GPU Runtime\nfor Conv Ops"]
        D --> E["Keep FP32 Data Type\n(or Convert to FP16)"]
        E --> F["Transform Inputs\nNCHW → NHWC"]
        F --> G["Transform Filter\nOIHW → Custom Format"]
        G --> H["Convert Memory\nCPU_BUFFER → GPU_IMAGE"]
    end
    
    H --> I["Optimized Model\nfor GPU Execution"]
```

The actual transformations inserted depend on the specific operations, target hardware, and runtime constraints.

Sources: [mace/core/net_def_adapter.cc:163-379]()

## Key Considerations for Model Adaptation

When adapting models in MACE, there are several important considerations:

1. **Data Format Conventions**:
   - For CPU operations with floating-point data: NCHW format is preferred
   - For GPU, quantized models, and DSP: NHWC format is preferred
   - Inputs with `DataFormat::AUTO` are determined at runtime

2. **Quantized Models**:
   - Always use NHWC format regardless of the runtime

3. **Memory Type Selection**:
   - CPU operations use CPU_BUFFER
   - GPU operations may use GPU_BUFFER or GPU_IMAGE depending on the operation

4. **Filter Transformations**:
   - Filter transformations depend on both the source framework and the target runtime

Sources: [mace/core/net_def_adapter.h:38-51](), [mace/core/net_def_adapter.cc:103-117]()

## Debug Information

The `NetDefAdapter` includes comprehensive debug logging capabilities. When troubleshooting, enable higher logging verbosity to see details about each transformation applied during adaptation.

The adapted model can be visualized with detailed operation information including:
- Runtime type (CPU/GPU)
- Data type (float/half/etc.)
- Data format (NHWC/NCHW)
- Memory type (CPU_BUFFER/GPU_BUFFER/GPU_IMAGE)
- Input and output tensors

Sources: [mace/core/net_def_adapter.cc:736-818]()

---

# Page: Custom Op Development

# Custom Op Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/development/adding_a_new_op.md](docs/development/adding_a_new_op.md)
- [docs/development/contributing.md](docs/development/contributing.md)
- [docs/development/memory_layout.rst](docs/development/memory_layout.rst)
- [docs/faq.md](docs/faq.md)
- [docs/index.rst](docs/index.rst)
- [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)
- [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)

</details>



This document provides a comprehensive guide for developing custom operations (ops) in MACE (Mobile AI Compute Engine). Custom ops allow you to extend MACE's capabilities with operations that aren't already included in the core library.

## Overview of Operations in MACE

In MACE, operations are the fundamental computational units of neural networks, serving as the building blocks for model execution. Each operation implements a specific mathematical function such as convolution, pooling, or activation.

```mermaid
classDiagram
    class Operation {
        +Run(OpContext *context): MaceStatus
        +Init(OpInitContext *context): MaceStatus
        #operator_def_: OperatorDef*
        #Workspace(): Workspace*
        #Input(idx): Tensor*
        #Output(idx): Tensor*
    }
    
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
    }
    
    class Conv2dOp {
        -activation_delegator_: unique_ptr<Activation>
        -bias_add_delegator_: unique_ptr<BiasAdd>
        -conv2d_delegator_: unique_ptr<Conv2d>
        +Run(OpContext *context): MaceStatus
    }
    
    class CustomOp {
        +CustomOp(OpConstructContext* context)
        +Run(OpContext *context): MaceStatus
    }
    
    Operation <|-- ConvPool2dOpBase
    ConvPool2dOpBase <|-- Conv2dOp
    Operation <|-- CustomOp
    
    class OpRegistry {
        +Register(OpRegistryBase *registry)
        +CreateOperation(OpConstructContext *context): Operation*
    }
    
    OpRegistry --> Operation: creates
```

Sources: [mace/ops/conv_pool_2d_base.h:26-41](), [mace/ops/conv_2d.cc:55-186]()

## Custom Operation Development Process

The following diagram illustrates the process of developing and registering a custom operation in MACE:

```mermaid
flowchart TD
    A["Define Custom Op Class<br>(mace/ops/my_custom_op.cc)"] --> B["Implement CPU Kernel<br>(ARM NEON optimizations)"]
    A --> C["Implement GPU Kernel<br>(OpenCL)"]
    
    C --> C1["Define OpenCL API<br>(mace/ops/opencl/my_custom_op.h)"]
    C1 --> C2["Implement Image Kernel<br>(mace/ops/opencl/image/my_custom_op.cc)"]
    C1 --> C3["Implement Buffer Kernel<br>(mace/ops/opencl/buffer/my_custom_op.cc)"]
    C2 --> C4["Write OpenCL Kernel<br>(mace/ops/opencl/cl/my_custom_op.cl)"]
    C3 --> C4
    
    B --> D["Register Operation<br>(mace/ops/ops_register.cc)"]
    C4 --> D
    
    D --> E["Add Unit Tests<br>(mace/ops/my_custom_op_test.cc)"]
    E --> F["Add Benchmarks<br>(mace/ops/my_custom_op_benchmark.cc)"]
    F --> G["Document Operation"]
```

Sources: [docs/development/adding_a_new_op.md:8-95]()

## Step-by-Step Implementation Guide

### 1. Implement the Operation Class

Create a new source file for your operation (e.g., `mace/ops/my_custom_op.cc`). Your operation class should be templated on runtime type and data type to support multiple backends and data formats:

```cpp
template <RuntimeType D, class T>
class MyCustomOp;

template <>
class MyCustomOp<RuntimeType::RT_CPU, float> : public Operation {
 public:
  explicit MyCustomOp(OpConstructContext *context)
    : Operation(context) {
    // Initialize parameters
  }

  MaceStatus Run(OpContext *context) override {
    // Get input and output tensors
    const Tensor *input = this->Input(INPUT);
    Tensor *output = this->Output(OUTPUT);
    
    // Implement computation
    
    return MaceStatus::MACE_SUCCESS;
  }

 private:
  // Define input/output tags for clarity
  MACE_OP_INPUT_TAGS(INPUT);
  MACE_OP_OUTPUT_TAGS(OUTPUT);
};
```

Sources: [mace/ops/conv_2d.cc:58-186](), [docs/development/adding_a_new_op.md:12-41]()

### 2. Implement Runtime-Specific Kernels

For better performance, implement optimized kernels for different hardware backends:

#### CPU Implementation

For ARM CPU, consider implementing NEON-optimized kernels in a separate file:
- Place implementation in `mace/ops/arm/my_custom_op.cc`
- Use `#if defined(MACE_ENABLE_NEON)` for NEON-specific code

#### GPU Implementation (OpenCL)

To support GPU acceleration:
1. Define API in `mace/ops/opencl/my_custom_op.h`
2. Implement Image-based kernel in `mace/ops/opencl/image/my_custom_op.cc`
3. Implement Buffer-based kernel in `mace/ops/opencl/buffer/my_custom_op.cc`
4. Add OpenCL kernel file in `mace/ops/opencl/cl/my_custom_op.cl`
5. Register the kernel file in `mace/repository/opencl-kernel/opencl_kernel_configure.bzl`

Example GPU implementation pattern:

```cpp
#ifdef MACE_ENABLE_OPENCL
template<>
class MyCustomOp<RuntimeType::RT_OPENCL, float> : public Operation {
 public:
  explicit MyCustomOp(OpConstructContext *context)
      : Operation(context) {
    MemoryType mem_type;
    if (context->GetOpMemoryType() == MemoryType::GPU_IMAGE) {
      mem_type = MemoryType::GPU_IMAGE;
      kernel_ = make_unique<opencl::image::MyCustomKernel>();
    } else {
      mem_type = MemoryType::GPU_BUFFER;
      kernel_ = make_unique<opencl::buffer::MyCustomKernel>();
    }
    // Transform input tensors if needed
  }

  MaceStatus Run(OpContext *context) override {
    const Tensor *input = this->Input(INPUT);
    Tensor *output = this->Output(OUTPUT);
    return kernel_->Compute(context, input, output);
  }

 private:
  std::unique_ptr<OpenCLMyCustomKernel> kernel_;
  MACE_OP_INPUT_TAGS(INPUT);
  MACE_OP_OUTPUT_TAGS(OUTPUT);
};
#endif  // MACE_ENABLE_OPENCL
```

Sources: [mace/ops/conv_2d.cc:426-526](), [docs/development/adding_a_new_op.md:13-19]()

### 3. Register Your Operation

Register your operation by adding a registration function and calling it in the `OpRegistry` constructor:

```cpp
void RegisterMyCustomOp(OpRegistry *op_registry) {
  MACE_REGISTER_OP(op_registry, "MyCustomOp", MyCustomOp,
                   RuntimeType::RT_CPU, float);
  MACE_REGISTER_BF16_OP(op_registry, "MyCustomOp", MyCustomOp, RuntimeType::RT_CPU);
  MACE_REGISTER_FP16_OP(op_registry, "MyCustomOp", MyCustomOp, RuntimeType::RT_CPU);
  
  // Register GPU implementation if available
  MACE_REGISTER_GPU_OP(op_registry, "MyCustomOp", MyCustomOp);
}
```

Then add your registration function in `mace/ops/ops_register.cc`:

```cpp
extern void RegisterMyCustomOp(OpRegistry *op_registry);

// In OpRegistry constructor:
ops::RegisterMyCustomOp(this);
```

Sources: [mace/ops/conv_2d.cc:528-550](), [docs/development/adding_a_new_op.md:54-85]()

### 4. Add Testing and Benchmarking

Create comprehensive tests and benchmarks for your operation:

- Unit tests in `mace/ops/my_custom_op_test.cc`
- Performance benchmarks in `mace/ops/my_custom_op_benchmark.cc`

These are essential for verifying correctness and measuring performance across different platforms and input configurations.

Sources: [docs/development/adding_a_new_op.md:86-94]()

## Execution Flow

The diagram below illustrates how custom operations are executed within the MACE framework:

```mermaid
sequenceDiagram
    participant App
    participant MaceEngine
    participant OpRegistry
    participant CustomOp
    participant Hardware_Runtime
    
    App->>MaceEngine: Run(inputs, outputs)
    MaceEngine->>OpRegistry: CreateOperation(op_def)
    OpRegistry-->>MaceEngine: CustomOp instance
    MaceEngine->>CustomOp: Run(context)
    CustomOp->>Hardware_Runtime: Execute on CPU/GPU/DSP
    Hardware_Runtime-->>CustomOp: Execution result
    CustomOp-->>MaceEngine: MaceStatus
    MaceEngine-->>App: Results
```

Sources: [mace/ops/conv_2d.cc:82-175]()

## Memory Layout Considerations

When implementing custom operations, you must account for different memory layouts:

| Runtime | Tensor Type | Memory Layout |
|---------|-------------|---------------|
| CPU     | Input/Output | NCHW |
| CPU     | Convolution Filter | OIHW |
| CPU     | Depthwise Convolution Filter | MIHW |
| GPU     | Input/Output | NHWC (stored in 2D RGBA images) |
| GPU     | Convolution Filter | Special format (stored in 2D RGBA images) |

For GPU runtime, tensors are stored in OpenCL 2D images with CL_RGBA channel order, requiring careful mapping between logical tensor indices and physical memory.

Sources: [docs/development/memory_layout.rst:1-140]()

## Example: Analysis of Conv2D Operation

Let's examine the Conv2D implementation to understand a complete operation in MACE:

```mermaid
classDiagram
    class Conv2dOp {
        -activation_delegator_
        -bias_add_delegator_
        -conv2d_delegator_
        +Run(context)
    }
    
    class delegator_Conv2d {
        +Compute(context, input, filter, output)
    }
    
    class delegator_BiasAdd {
        +Compute(context, output, bias, output)
    }
    
    class delegator_Activation {
        +Compute(context, output, output)
    }
    
    Conv2dOp --> delegator_Conv2d: uses
    Conv2dOp --> delegator_BiasAdd: uses
    Conv2dOp --> delegator_Activation: uses
```

The Conv2D operation:
1. Inherits from `ConvPool2dOpBase` which provides common convolution parameters
2. Uses a delegator pattern with three specialized components:
   - `conv2d_delegator_`: Performs the core convolution computation
   - `bias_add_delegator_`: Adds bias to the convolution result
   - `activation_delegator_`: Applies activation function (if specified)
3. Selects the optimal kernel implementation based on filter shape, stride, etc.
4. Supports specialized implementations for different data types (float, uint8_t)
5. Has different implementations for different runtimes (CPU, OpenCL)

Sources: [mace/ops/conv_2d.cc:58-176](), [mace/ops/conv_2d.cc:189-423](), [mace/ops/conv_2d.cc:426-526]()

## Best Practices

1. **Delegate computation to specialized classes** for better code organization and reuse
2. **Support multiple data types** (float, BFloat16, FP16, quantized types)
3. **Optimize for target hardware** using platform-specific optimizations (NEON, OpenCL)
4. **Consider memory access patterns** to maximize cache efficiency
5. **Handle edge cases properly** (different tensor shapes, zero-size tensors)
6. **Thoroughly test and benchmark** across different platforms and inputs
7. **Follow the existing pattern** for consistency with the codebase

## Conclusion

Developing custom operations for MACE requires understanding the operation architecture, implementing runtime-specific optimizations, and following the registration process. By following this guide and studying existing operations, you should be able to successfully implement, test, and optimize your custom operations for MACE.

Sources: [docs/development/adding_a_new_op.md:1-103](), [docs/development/contributing.md:1-55]()