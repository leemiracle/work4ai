<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 5 Hardware Backends · fetched 2026-11-17 -->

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

