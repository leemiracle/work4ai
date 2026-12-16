<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · extra page TIM-VX Backend · fetched 2026-11-17 -->

# TIM-VX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/libraries/pthread.cmake](cmake/libraries/pthread.cmake)
- [doc/docs_en/source_compile/compile_visual_studio.md](doc/docs_en/source_compile/compile_visual_studio.md)
- [doc/docs_en/user_guides/visual_tool.md](doc/docs_en/user_guides/visual_tool.md)
- [doc/docs_zh/source_compile/compile_timvx.md](doc/docs_zh/source_compile/compile_timvx.md)
- [examples/tm_classification_timvx.c](examples/tm_classification_timvx.c)
- [examples/tm_hrnet.cpp](examples/tm_hrnet.cpp)
- [examples/tm_hrnet_timvx.cpp](examples/tm_hrnet_timvx.cpp)
- [examples/tm_landmark_timvx.cpp](examples/tm_landmark_timvx.cpp)
- [source/device/common/compiler_fp16.h](source/device/common/compiler_fp16.h)
- [source/device/cpu/op/depthtospace/depthtospace_ref.c](source/device/cpu/op/depthtospace/depthtospace_ref.c)
- [source/device/cpu/op/layernorm/layernorm_ref.c](source/device/cpu/op/layernorm/layernorm_ref.c)
- [source/device/tim-vx/CMakeLists.txt](source/device/tim-vx/CMakeLists.txt)
- [source/device/tim-vx/op/timvx_convolution.cc](source/device/tim-vx/op/timvx_convolution.cc)
- [source/device/tim-vx/op/timvx_deconv.cc](source/device/tim-vx/op/timvx_deconv.cc)
- [source/device/tim-vx/op/timvx_eltwise.cc](source/device/tim-vx/op/timvx_eltwise.cc)
- [source/device/tim-vx/op/timvx_gelu.cc](source/device/tim-vx/op/timvx_gelu.cc)
- [source/device/tim-vx/op/timvx_interp.cc](source/device/tim-vx/op/timvx_interp.cc)
- [source/device/tim-vx/op/timvx_layernorm.cc](source/device/tim-vx/op/timvx_layernorm.cc)
- [source/device/tim-vx/op/timvx_pooling.cc](source/device/tim-vx/op/timvx_pooling.cc)
- [source/device/tim-vx/op/timvx_resize.cc](source/device/tim-vx/op/timvx_resize.cc)
- [source/device/tim-vx/op/timvx_scale.cc](source/device/tim-vx/op/timvx_scale.cc)
- [source/device/tim-vx/op/timvx_split.cc](source/device/tim-vx/op/timvx_split.cc)
- [source/device/tim-vx/timvx_define.h.in](source/device/tim-vx/timvx_define.h.in)
- [source/device/tim-vx/timvx_dump.h](source/device/tim-vx/timvx_dump.h)
- [source/device/tim-vx/timvx_executor.cc](source/device/tim-vx/timvx_executor.cc)
- [source/device/tim-vx/timvx_executor.hpp](source/device/tim-vx/timvx_executor.hpp)
- [source/device/tim-vx/timvx_limit.hpp](source/device/tim-vx/timvx_limit.hpp)
- [source/device/vulkan/layer/innerproduct_vulkan.hpp](source/device/vulkan/layer/innerproduct_vulkan.hpp)
- [source/operator/op.h](source/operator/op.h)
- [source/operator/op_name.h](source/operator/op_name.h)
- [source/operator/prototype/layernorm.c](source/operator/prototype/layernorm.c)
- [source/operator/prototype/layernorm_param.h](source/operator/prototype/layernorm_param.h)
- [source/serializer/tmfile/op/tm2_layernorm.c](source/serializer/tmfile/op/tm2_layernorm.c)
- [source/serializer/tmfile/tm2_format.h](source/serializer/tmfile/tm2_format.h)
- [tools/align_tool/align_with_onnx.py](tools/align_tool/align_with_onnx.py)
- [tools/align_tool/mnist.onnx](tools/align_tool/mnist.onnx)
- [tools/align_tool/mnist.tmfile](tools/align_tool/mnist.tmfile)
- [tools/align_tool/readme.md](tools/align_tool/readme.md)
- [tools/align_tool/requirements.txt](tools/align_tool/requirements.txt)
- [tools/convert_tool/ncnn/ncnn2tengine.cpp](tools/convert_tool/ncnn/ncnn2tengine.cpp)

</details>



## Introduction

The TIM-VX backend in Tengine provides hardware acceleration for neural network models on VeriSilicon's Vivante NPU hardware. This backend integrates [TIM-VX](https://github.com/VeriSilicon/TIM-VX) (Tensor Interface Module for OpenVX), which is VeriSilicon's OpenVX extension module for neural network operations.

The TIM-VX backend enables Tengine to efficiently run neural network models on various SoCs that contain Vivante NPUs, providing significant performance and power efficiency advantages compared to CPU-only execution.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:4-11](). [source/device/tim-vx/timvx_executor.hpp:25-161]()

## Supported Hardware Platforms

The TIM-VX backend supports various SoCs from different manufacturers, including:

| Manufacturer | Supported SoCs |
|--------------|----------------|
| Amlogic      | A311D, S905D3, C305X, C308X |
| Rockchip     | RV1109, RV1126 |
| NXP          | i.MX 8M Plus |
| JLQ          | JA308, JA310, JA312 |

Examples of development boards supporting these SoCs include Khadas VIM3 (A311D), Khadas VIM3L (S905D3), and EAIS-750E (A311D).

Sources: [doc/docs_zh/source_compile/compile_timvx.md:7-12](), [doc/docs_zh/source_compile/compile_timvx.md:569-573]()

## Architecture Overview

The TIM-VX backend serves as a bridge between Tengine's internal representation (IR) and VeriSilicon's TIM-VX library. It translates Tengine's graph representation into a format that can be executed on Vivante NPUs.

```mermaid
flowchart TD
    subgraph "Tengine Framework"
        A["Application Code"] --> B["Tengine API"]
        B --> C["Scheduler"]
        C --> D["Device Abstraction"]
        D --> E["TIM-VX Backend"]
    end
    
    subgraph "TIM-VX Library"
        E --> F["VXEngine"]
        F --> G["TIM-VX Context"]
        G --> H["TIM-VX Graph"]
        H --> I["TIM-VX Operations"]
    end
    
    subgraph "Hardware"
        I --> J["Vivante NPU"]
    end
    
    K["IR Graph"] --> E
    L["Quantized Model (.tmfile)"] --> K
```

The TIM-VX backend consists of several key components:

1. **VXEngine**: Central class that manages TIM-VX context, graph, operations, and execution
2. **TIM-VX Tensor Mapping**: Maps between Tengine tensors and TIM-VX tensors
3. **Operator Implementation**: Implementation of neural network operators using TIM-VX operations
4. **Execution Flow Management**: Handles preprocessing, building, execution, and cleanup

Sources: [source/device/tim-vx/timvx_executor.hpp:98-160](), [source/device/tim-vx/timvx_executor.cc:39-45]()

## TIM-VX Backend Components

### VXEngine Class

The `VXEngine` class is the core of the TIM-VX backend. It manages:

1. TIM-VX context and graph objects
2. Mapping between Tengine IR tensors and TIM-VX tensors
3. Building and executing the computational graph
4. Operator implementations

```mermaid
classDiagram
    class VXEngine {
        +context: std::shared_ptr<tim::vx::Context>
        +graph: std::shared_ptr<tim::vx::Graph>
        +ops: std::shared_ptr<tim::vx::Operation>
        +nbg_buffer: std::vector<char>
        -vx_tensor_map: dict_irt2vxt
        -vx_node_map: dict_irt2vxo
        +VXEngine()
        +VXTensorMap(graph, tensor_idx, spec_type)
        +Build(subgraph)
        +VXEnginePreRun(subgraph)
        +VXEngineRun(subgraph)
        +VXEnginePostRun()
        +AddXxxNode(node) methods
    }
```

Sources: [source/device/tim-vx/timvx_executor.hpp:98-161](), [source/device/tim-vx/timvx_executor.cc:39-45](), [source/device/tim-vx/timvx_executor.cc:242-381]()

### Tensor Mapping

The TIM-VX backend maps Tengine IR tensors to TIM-VX tensors through the `VXTensorMap` method. This mapping considers:

- Tensor data type (FP32, FP16, INT8, UINT8, INT32)
- Tensor dimensions
- Tensor quantization parameters
- Tensor attributes (INPUT, OUTPUT, CONSTANT, TRANSIENT)

Sources: [source/device/tim-vx/timvx_executor.cc:46-240]()

### Operator Support

The TIM-VX backend supports a wide range of neural network operators. The supported operators include:

| Category | Operators |
|----------|-----------|
| Convolution | Convolution, Deconvolution, DepthwiseConvolution |
| Pooling | MaxPool, AvgPool |
| Activations | ReLU, ReLU6, Sigmoid, Tanh, PReLU, ELU, HardSwish |
| Normalization | BatchNorm, InstanceNorm, LayerNorm, L2Normalization |
| Element-wise | Add, Subtract, Multiply, Sum |
| Tensor Operations | Concat, Split, Reshape, Resize, Transpose, Slice |
| Others | Softmax, FullyConnected, GELU, Crop, Interp, Pad |

Sources: [source/device/tim-vx/timvx_limit.hpp:31-137](), [source/device/tim-vx/timvx_executor.cc:242-381]()

## Execution Flow

The TIM-VX backend follows a specific execution flow to run neural networks on Vivante NPUs. This flow consists of four main stages:

```mermaid
sequenceDiagram
    participant App as Application
    participant Tengine as Tengine Core
    participant TIM-VX as TIM-VX Backend
    participant NPU as Vivante NPU
    
    App->>Tengine: Load model (.tmfile)
    App->>Tengine: Set options (UINT8 mode)
    App->>Tengine: Create graph
    Tengine->>TIM-VX: Prerun graph
    
    TIM-VX->>TIM-VX: Map Tengine tensors to TIM-VX tensors
    TIM-VX->>TIM-VX: Build computational graph
    
    alt Model Cache Enabled
        TIM-VX->>TIM-VX: Check for cached model
        alt Cache Found
            TIM-VX->>TIM-VX: Load cached model
        else No Cache
            TIM-VX->>TIM-VX: Compile model
            TIM-VX->>TIM-VX: Save compiled model to cache
        end
    else Model Cache Disabled
        TIM-VX->>TIM-VX: Compile model
    end
    
    App->>Tengine: Run inference
    Tengine->>TIM-VX: Execute graph
    
    TIM-VX->>TIM-VX: Copy input data to NPU
    TIM-VX->>NPU: Run execution
    NPU->>TIM-VX: Return results
    TIM-VX->>TIM-VX: Copy output data to CPU
    
    TIM-VX->>Tengine: Return results
    Tengine->>App: Return results
    
    App->>Tengine: Release graph
    Tengine->>TIM-VX: Postrun cleanup
```

### 1. Preprocessing (VXEnginePreRun)

This stage prepares the model for execution:
- Maps Tengine IR tensors to TIM-VX tensors
- Handles input and output tensor setup
- Configures tensor attributes and quantization parameters

Sources: [source/device/tim-vx/timvx_executor.cc:384-609]()

### 2. Building (Build)

The build stage constructs the computational graph:
- Creates TIM-VX operations for each Tengine IR node
- Connects operations through tensors
- Sets operation parameters

Sources: [source/device/tim-vx/timvx_executor.cc:242-381]()

### 3. Execution (VXEngineRun)

The execution stage runs the model on the NPU:
- Copies input data from CPU to NPU
- Executes the compiled graph
- Copies output data from NPU to CPU

Sources: [source/device/tim-vx/timvx_executor.cc:611-694]()

### 4. Post-processing (VXEnginePostRun)

This stage handles cleanup after execution.

Sources: [source/device/tim-vx/timvx_executor.cc:696-700]()

## Model Caching

The TIM-VX backend supports model caching to improve inference performance for subsequent runs. When enabled, the compiled model is saved to a cache file and loaded directly on subsequent runs, skipping the compilation step.

To enable model caching, set the `TENGINE_ENABLE_MODEL_CACHE` CMake option to `ON` during build.

```
cmake -DTENGINE_ENABLE_TIM_VX=ON -DTENGINE_ENABLE_MODEL_CACHE=ON ..
```

Sources: [source/device/tim-vx/CMakeLists.txt:32-35](), [source/device/tim-vx/timvx_executor.cc:388-596]()

## Quantization Requirement

The TIM-VX backend works optimally with quantized models (UINT8). To use the TIM-VX backend, models should be quantized from FP32 to UINT8 using Tengine's quantization tools.

Example code showing UINT8 mode configuration:

```c
struct options opt;
opt.num_thread = num_thread;
opt.cluster = TENGINE_CLUSTER_ALL;
opt.precision = TENGINE_MODE_UINT8;  // Set UINT8 precision mode
opt.affinity = 0;
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:396-406](), [examples/tm_classification_timvx.c]()

## Operator Implementation Example: Convolution

The TIM-VX backend implements each operator by mapping Tengine's operator parameters to TIM-VX operation parameters. For example, the convolution operator is implemented as follows:

1. Extract parameters from Tengine IR node
2. Configure padding type based on padding parameters
3. Create appropriate TIM-VX operation (Conv2d or GroupedConv2d)
4. Set operation parameters (kernel size, stride, dilation, padding)
5. Handle activation fusion if needed
6. Bind input and output tensors

Sources: [source/device/tim-vx/op/timvx_convolution.cc:34-219]()

## Building with TIM-VX Backend

To build Tengine with TIM-VX backend support, follow these steps:

1. Clone TIM-VX repository and checkout the supported version
   ```bash
   git clone https://github.com/VeriSilicon/TIM-VX.git
   cd TIM-VX
   git checkout 68b5acb
   ```

2. Clone Tengine repository
   ```bash
   git clone https://github.com/OAID/Tengine.git tengine-lite
   cd tengine-lite
   ```

3. Copy TIM-VX source to Tengine
   ```bash
   cp -rf ../TIM-VX/include ./source/device/tim-vx/
   cp -rf ../TIM-VX/src ./source/device/tim-vx/
   ```

4. Prepare 3rdparty dependencies (platform specific)

5. Build Tengine with TIM-VX support
   ```bash
   mkdir build && cd build
   cmake -DTENGINE_ENABLE_TIM_VX=ON ..
   make -j$(nproc) && make install
   ```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:26-67](), [doc/docs_zh/source_compile/compile_timvx.md:198-231]()

## TIM-VX Example Usage

Here's an example of running a classification model with the TIM-VX backend:

```c
int main(int argc, char* argv[])
{
    // Set runtime options
    struct options opt;
    opt.num_thread = num_thread;
    opt.cluster = TENGINE_CLUSTER_ALL;
    opt.precision = TENGINE_MODE_UINT8;  // Use UINT8 precision for TIM-VX
    opt.affinity = 0;

    // Initialize tengine
    init_tengine();

    // Create graph and load model
    graph_t graph = create_graph(NULL, "tengine", model_file);
    
    // Set runtime options
    if (set_graph_options(graph, opt) < 0)
    {
        fprintf(stderr, "Set options failed\n");
        return -1;
    }

    // Prerun graph
    if (prerun_graph(graph) < 0)
    {
        fprintf(stderr, "Prerun graph failed\n");
        return -1;
    }

    // Prepare input data...

    // Run graph
    if (run_graph(graph, 1) < 0)
    {
        fprintf(stderr, "Run graph failed\n");
        return -1;
    }

    // Process results...

    // Clean up
    release_graph_tensor(input_tensor);
    release_graph_tensor(output_tensor);
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();

    return 0;
}
```

Sources: [examples/tm_classification_timvx.c]()

## Troubleshooting and FAQs

### Common Issues

1. **NPU Driver Version Mismatch**: Ensure that the installed NPU driver version meets the minimum requirements (Linux: 6.4.3.p0.286725, Android: 6.4.3.279124+1).

2. **Library Not Found**: Ensure that the TIM-VX dependency libraries (libCLC.so, libGAL.so, libOpenVX.so, etc.) are properly installed and accessible.

3. **Model Compatibility**: The TIM-VX backend works optimally with UINT8 quantized models. Ensure your model is properly quantized.

4. **Android App Execution**: For Android APK execution, ensure NPU user-mode drivers are properly allowed in `/vendor/etc/public.libraries.txt`.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:436-578]()

## Conclusion

The TIM-VX backend provides an efficient way to execute neural network models on VeriSilicon Vivante NPUs. By integrating with TIM-VX, Tengine enables high-performance inference on a variety of SoCs from manufacturers like Amlogic, Rockchip, NXP, and JLQ. The backend supports a wide range of operators and provides features like model caching to optimize performance.

To get the best performance with the TIM-VX backend, it's recommended to:
1. Use quantized models (UINT8)
2. Enable model caching for repeated inference
3. Ensure compatibility with supported NPU hardware

---

