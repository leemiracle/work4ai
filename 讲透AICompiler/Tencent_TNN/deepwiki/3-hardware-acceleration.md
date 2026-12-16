<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 3 Hardware Acceleration · fetched 2026-11-17 -->

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CH.md](README_CH.md)
- [doc/benchmark_data.md](doc/benchmark_data.md)
- [doc/cn/development/architecture.md](doc/cn/development/architecture.md)
- [doc/cn/development/profiling.md](doc/cn/development/profiling.md)
- [doc/cn/faq.md](doc/cn/faq.md)
- [doc/cn/front_page.md](doc/cn/front_page.md)
- [doc/cn/get_started.md](doc/cn/get_started.md)
- [doc/cn/user/tech_solution.md](doc/cn/user/tech_solution.md)
- [doc/en/development/architecture_en.md](doc/en/development/architecture_en.md)
- [doc/en/development/profiling_en.md](doc/en/development/profiling_en.md)
- [doc/en/faq_en.md](doc/en/faq_en.md)
- [doc/en/front_page_en.md](doc/en/front_page_en.md)
- [doc/en/get_started_en.md](doc/en/get_started_en.md)
- [doc/en/user/tech_solution_en.md](doc/en/user/tech_solution_en.md)
- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu](source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.h](source/tnn/device/cuda/acc/cuda_conv_layer_acc.h)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h)
- [source/tnn/device/x86/acc/Float4.h](source/tnn/device/x86/acc/Float4.h)
- [source/tnn/device/x86/acc/Float8.h](source/tnn/device/x86/acc/Float8.h)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc](source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.h](source/tnn/device/x86/acc/compute/jit/conv_data_packing.h)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h)
- [source/tnn/device/x86/acc/compute/x86_compute.cc](source/tnn/device/x86/acc/compute/x86_compute.cc)
- [source/tnn/device/x86/acc/compute/x86_compute.h](source/tnn/device/x86/acc/compute/x86_compute.h)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc)
- [source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc](source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.cc](source/tnn/device/x86/acc/x86_pool_layer_acc.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.h](source/tnn/device/x86/acc/x86_pool_layer_acc.h)
- [source/tnn/device/x86/acc/x86_prelu_layer_acc.cc](source/tnn/device/x86/acc/x86_prelu_layer_acc.cc)
- [source/tnn/device/x86/x86_util.cc](source/tnn/device/x86/x86_util.cc)
- [source/tnn/device/x86/x86_util.h](source/tnn/device/x86/x86_util.h)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h)
- [source/tnn/network/tensorrt/tensorrt_blob_manager.cc](source/tnn/network/tensorrt/tensorrt_blob_manager.cc)
- [source/tnn/network/tensorrt/tensorrt_network.cc](source/tnn/network/tensorrt/tensorrt_network.cc)
- [source/tnn/network/tensorrt/tensorrt_network.h](source/tnn/network/tensorrt/tensorrt_network.h)
- [source/tnn/network/tensorrt/tensorrt_tensor.h](source/tnn/network/tensorrt/tensorrt_tensor.h)
- [source/tnn/network/tensorrt/utils.cc](source/tnn/network/tensorrt/utils.cc)
- [source/tnn/network/tensorrt/utils.h](source/tnn/network/tensorrt/utils.h)

</details>



This page describes the hardware acceleration capabilities within TNN, including the supported hardware architectures, implementation details, and optimization techniques. TNN offers a rich framework for accelerating neural network inference across diverse hardware platforms through specialized backends and computation optimizations.

## Overview

TNN provides multiple hardware acceleration options to ensure optimal performance across different platforms. The framework abstracts hardware-specific code, allowing developers to deploy the same model across various devices while taking advantage of hardware-specific optimizations.

```mermaid
graph TD
    subgraph "TNN Hardware Acceleration Structure"
        App["Application"] --> TNNInterface["TNN API"]
        
        TNNInterface --> DeviceSelector["Device Selector"]
        
        DeviceSelector --> CPUAcc["CPU Acceleration"]
        DeviceSelector --> GPUAcc["GPU Acceleration"]
        DeviceSelector --> NPUAcc["NPU Acceleration"]
        
        CPUAcc --> ARMOpt["ARM NEON Optimizations"]
        CPUAcc --> X86Opt["X86 SIMD Optimizations"]
        
        GPUAcc --> OpenCLOpt["OpenCL (Mali/Adreno)"]
        GPUAcc --> MetalOpt["Metal (Apple GPU)"]
        GPUAcc --> CUDAOpt["CUDA (NVIDIA GPU)"]
        GPUAcc --> TensorRTOpt["TensorRT (NVIDIA GPU)"]
        
        NPUAcc --> HuaweiNPU["Huawei NPU"]
        NPUAcc --> AppleNPU["Apple Neural Engine"]
    end
```

Sources: [README.md:70-80](), [source/tnn/network/tensorrt/tensorrt_network.cc:76-145]()

## Supported Hardware Platforms

TNN supports a wide range of hardware acceleration platforms:

| Platform | Acceleration Mechanism | Supported Precision |
|----------|------------------------|---------------------|
| ARM CPU | NEON SIMD instructions | FP32, FP16, INT8 |
| X86 CPU | SSE/AVX SIMD instructions | FP32, INT8 |
| Mali GPU | OpenCL | FP32, FP16 |
| Adreno GPU | OpenCL | FP32, FP16 |
| Apple GPU | Metal | FP32, FP16 |
| NVIDIA GPU | CUDA/TensorRT | FP32, FP16, INT8 |
| Huawei NPU | Dedicated NPU API | - |
| Apple NPU | Core ML | - |

Sources: [README.md:52-81]()

## X86 SIMD Acceleration

For X86 platforms, TNN leverages SIMD (Single Instruction, Multiple Data) capabilities through optimized implementations:

```mermaid
graph TD
    subgraph "X86 SIMD Architecture"
        X86Compute["X86 Compute Functions"]
        
        X86Compute --> SIMD["SIMD Data Types"]
        X86Compute --> CoreOps["Core Operations"]
        
        SIMD --> Float4["Float4 (SSE - 128-bit)"]
        SIMD --> Float8["Float8 (AVX - 256-bit)"]
        
        CoreOps --> PoolingOps["Pooling Operations"]
        CoreOps --> MatrixOps["Matrix Operations"]
        CoreOps --> ConvOps["Convolution Operations"]
        CoreOps --> ElementwiseOps["Elementwise Operations"]
        
        PoolingOps --> MaxPool["X86_MAX_POOLING/X86MaxPooling"]
        PoolingOps --> AvgPool["X86_AVERAGE_POOLING/X86AvgPooling"]
        
        MatrixOps --> MatMul["X86_matrixMul"]
        MatrixOps --> Im2Col["X86_IM2COL/X86_COL2IM"]
        
        ConvOps --> Conv1x1["1x1 Convolution"]
        ConvOps --> ConvDepthwise["Depthwise Convolution"]
        ConvOps --> ConvCommon["General Convolution"]
        
        ElementwiseOps --> FMA["X86_FMA (Fused Multiply-Add)"]
        ElementwiseOps --> Reduce["X86_REDUCE_CALCULATE"]
    end
```

The Float4 and Float8 classes provide vector operations using SSE and AVX instructions respectively. These SIMD-optimized operations handle parallel computations on multiple data elements simultaneously.

### Key SIMD Optimizations:

- **Float4**: Implements 128-bit SIMD operations using SSE instructions
- **Float8**: Implements 256-bit SIMD operations using AVX instructions
- **Vectorized Operation Support**: Includes add, subtract, multiply, divide, max, min, and fused operations
- **Specialized Pool Operations**: Optimized implementations for max and average pooling

Sources: [source/tnn/device/x86/acc/Float4.h:80-307](), [source/tnn/device/x86/acc/Float8.h:30-232](), [source/tnn/device/x86/acc/compute/x86_compute.cc:31-355]()

## CUDA Acceleration

TNN leverages CUDA for NVIDIA GPU acceleration, providing optimized implementations of neural network operations:

```mermaid
graph TD
    subgraph "CUDA Acceleration Structure"
        CudaContext["CudaContext"]
        CudaDevice["CudaDevice"]
        
        CudaLayerAcc["CudaLayerAcc (Base Class)"]
        
        CudaLayerAcc --> CudaConvAcc["CudaConvLayerAcc"]
        CudaLayerAcc --> CudaPoolAcc["CudaPoolingLayerAcc"]
        CudaLayerAcc --> OtherCudaLayers["Other CUDA Layer Implementations"]
        
        CudaConvAcc --> cuDNN["cuDNN Convolution"]
        CudaPoolAcc --> PoolingKernels["CUDA Kernels"]
        CudaPoolAcc --> cuDNNPool["cuDNN Pooling"]
    end
```

CUDA acceleration in TNN uses both:
- Custom CUDA kernels for specific operations
- cuDNN library for highly optimized implementations of common deep learning operations

Sources: [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu:28-147](), [source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu:22-143]()

## TensorRT Integration

For maximum performance on NVIDIA GPUs, TNN integrates with TensorRT, which provides highly optimized implementations with graph-level optimizations:

```mermaid
flowchart TD
    subgraph "TensorRT Integration Flow"
        ModelConversion["Model Conversion"]
        --> TensorRTNetwork["TensorRTNetwork_"]
        --> SerializedModel["Serialized TensorRT Engine"]
        
        TensorRTNetwork --> BuilderConfig["TensorRT Builder Config"]
        TensorRTNetwork --> Layers["Network Layers"]
        
        BuilderConfig --> PrecisionMode["Precision Mode (FP32/FP16/INT8)"]
        BuilderConfig --> Workspace["Workspace Memory"]
        BuilderConfig --> Optimization["Optimization Profiles"]
        
        Layers --> StandardOps["Standard TensorRT Layers"]
        Layers --> PluginOps["Custom Plugin Layers"]
        
        StandardOps --> ConvLayer["Convolution"]
        StandardOps --> PoolLayer["Pooling"]
        StandardOps --> ElementwiseLayer["Elementwise Operations"]
        
        PluginOps --> TensorRTPluginLayerBuilder["TensorRTPluginLayerBuilder"]
        
        SerializedModel --> EngineCache["Engine Cache"]
        SerializedModel --> Context["TensorRT Execution Context"]
        Context --> Forward["Forward Execution"]
    end
```

### TensorRT Implementation Details:

- **TensorRTNetwork**: Implements the TNN network interface using TensorRT backend
- **Layer Builders**: Convert TNN layers to TensorRT layers
  - Standard layer builders for operations directly supported by TensorRT
  - Plugin layer builders for custom operations
- **Execution Context**: Manages memory and performs inference
- **Engine Serialization**: Caches optimized models to disk for faster loading
- **Precision Control**: Supports FP32, FP16, and INT8 precision
- **Dynamic Shapes**: Supports models with variable input dimensions

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:33-145](), [source/tnn/network/tensorrt/tensorrt_network.cc:207-475](), [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc:15-187]()

## Advanced Optimization Techniques

TNN employs several optimization techniques across hardware backends:

### 1. Low Precision Computation

TNN supports different precision modes to accelerate computation:

- **FP16 Mode**: Half-precision floating-point reduces memory bandwidth and storage requirements
- **INT8 Mode**: 8-bit integer quantization significantly improves performance with minimal accuracy loss
- **Mixed Precision**: Uses different precision for different parts of the network

```mermaid
graph TD
    subgraph "INT8 Quantization Flow in TensorRT Backend"
        Input["Input Data (FP32)"]
        --> InputQuant["Input Quantization Layer"]
        --> INT8Operations["INT8 Accelerated Operations"]
        --> OutputDequant["Output Dequantization Layer"]
        --> Output["Output Data (FP32)"]
        
        ScaleValues["Quantization Scale Values"]
        --> InputQuant
        ScaleValues --> OutputDequant
    end
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:400-573](), [README.md:60-65]()

### 2. Memory Optimization

TNN optimizes memory usage to minimize footprint:

- **Memory Pool**: Reuses memory between non-dependent operations
- **Cross-Model Memory**: Allows multiple models to share memory
- **Shared Memory Mode**: Different sharing strategies for different scenarios

```mermaid
graph TD
    subgraph "Memory Management"
        BlobManager["TensorRTBlobManager"]
        --> MemoryMode["Memory Sharing Mode"]
        
        MemoryMode --> DefaultMode["DEFAULT_SHARE_MEMORY_MODE"]
        MemoryMode --> ShareOneThread["SHARE_MEMORY_MODE_SHARE_ONE_THREAD"]
        MemoryMode --> ShareFromExternal["SHARE_MEMORY_MODE_SET_FROM_EXTERNAL"]
        
        BlobManager --> MemoryAllocation["Memory Allocation"]
        BlobManager --> ContextMemory["TensorRT Context Memory"]
    end
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:464-494](), [README.md:66-69]()

### 3. Operation Fusion

TNN can combine multiple small operations into a single optimized operation, reducing memory access and kernel launch overhead.

### 4. Convolution Algorithm Selection

Different convolution algorithms are selected based on kernel size, input size, and hardware characteristics:

- **Winograd**: For small filter sizes
- **Direct Convolution**: For certain filter shapes
- **GEMM-based**: For others

Sources: [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc:15-72](), [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc:15-61](), [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc:15-50]()

## Execution Flow with Hardware Acceleration

The following diagram shows how a model is executed with hardware acceleration:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TNN as "TNN Framework"
    participant Device as "Hardware Device"
    participant BlobMgr as "Blob Manager"
    participant Accel as "Hardware Accelerator"
    
    App->>TNN: Create Instance
    App->>TNN: Init(NetworkConfig, ModelConfig)
    TNN->>Device: Select Device (CPU/GPU/NPU)
    TNN->>BlobMgr: Initialize Memory
    App->>TNN: SetInputMat(input_data)
    TNN->>BlobMgr: Convert Mat to Blob
    App->>TNN: Forward()
    TNN->>Accel: Execute Layer Operations
    Accel->>BlobMgr: Read/Write Intermediate Results
    TNN->>App: GetOutputMat()
    TNN->>BlobMgr: Convert Blob to Mat
    App->>TNN: Deinit()
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-206](), [source/tnn/network/tensorrt/tensorrt_network.cc:208-236]()

## Choosing a Hardware Acceleration Backend

To specify the hardware acceleration backend, configure the `NetworkConfig` during initialization:

```cpp
NetworkConfig config;

// For CPU (ARM/X86)
config.device_type = DEVICE_ARM; // or DEVICE_X86

// For GPU (OpenCL/Metal)
config.device_type = DEVICE_OPENCL; // or DEVICE_METAL

// For TensorRT
config.device_type = DEVICE_CUDA;
config.network_type = NETWORK_TYPE_TENSORRT;
```

For TensorRT, additional configuration options are available:

```cpp
// Enable FP16 mode
config.precision = PRECISION_LOW;

// Memory sharing modes
config.share_memory_mode = SHARE_MEMORY_MODE_DEFAULT;
// OR
config.share_memory_mode = SHARE_MEMORY_MODE_SHARE_ONE_THREAD;
// OR
config.share_memory_mode = SHARE_MEMORY_MODE_SET_FROM_EXTERNAL;
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-126]()

## Performance Considerations

When using hardware acceleration in TNN, consider these performance tips:

1. **Model Caching**: TensorRT models can be cached to speed up subsequent loading
2. **Batch Size**: Larger batch sizes generally improve throughput on GPUs
3. **Precision Selection**: Lower precision (FP16/INT8) can significantly improve performance
4. **Memory Management**: Proper memory sharing can reduce memory usage
5. **Input Shapes**: Fixed input shapes allow for better optimization than dynamic shapes

## Common Issues

- **CUDA Version Compatibility**: Ensure CUDA drivers are compatible with TNN requirements
- **Memory Limitations**: Large models may require adjustments to memory configuration
- **First-Run Latency**: Some backends (like TensorRT) have higher first-run latency for optimization

Sources: [doc/en/faq_en.md:18-24](), [doc/cn/faq.md:18-22]()

---

