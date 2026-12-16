<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 7 Advanced Topics · fetched 2026-11-17 -->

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

