<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 4 CPU Layer Implementations · fetched 2026-11-17 -->

# CPU Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)

</details>



This document describes the CPU-based neural network layer implementations in ncnn, including standard convolution, depthwise convolution, fully-connected (InnerProduct), and various other computational layers. These implementations form the primary execution path for neural network inference on CPU devices, utilizing architecture-specific SIMD optimizations for ARM NEON, x86 AVX/SSE, RISC-V RVV, and generic fallbacks.

For information about GPU layer implementations using Vulkan compute shaders, see [Vulkan Layer Implementations](#3.4). For details on runtime CPU feature detection and dispatch mechanisms, see [Runtime CPU Detection and Dispatch](#5.1). For architecture-specific SIMD optimization strategies, see sections [ARM NEON Optimizations](#5.2), [x86 SIMD Optimizations](#5.3), and [RISC-V and Other Architecture Backends](#5.5).

## Layer Implementation Architecture

CPU layers in ncnn follow a hierarchical design with platform-agnostic base classes and architecture-specific derived implementations. At build time, the system generates multiple layer registries for different optimization levels, and at runtime, CPU feature detection selects the optimal implementation.

### Layer Class Hierarchy

Title: CPU Layer Inheritance Structure
```mermaid
graph TB
    Layer["Layer<br/>(Abstract Base)<br/>src/layer.h"]
    
    subgraph "Generic Implementations"
        Convolution["Convolution<br/>src/layer/convolution.cpp"]
        ConvDepthWise["ConvolutionDepthWise<br/>src/layer/convolutiondepthwise.cpp"]
        InnerProduct["InnerProduct<br/>src/layer/innerproduct.cpp"]
        Deconvolution["Deconvolution<br/>src/layer/deconvolution.cpp"]
        DeconvDepthWise["DeconvolutionDepthWise<br/>src/layer/deconvolutiondepthwise.cpp"]
    end
    
    subgraph "ARM NEON Optimized"
        ConvARM["Convolution_arm<br/>src/layer/arm/convolution_arm.cpp"]
        ConvDepthWiseARM["ConvolutionDepthWise_arm<br/>src/layer/arm/convolutiondepthwise_arm.cpp"]
        InnerProductARM["InnerProduct_arm<br/>src/layer/arm/innerproduct_arm.cpp"]
        DeconvARM["Deconvolution_arm<br/>src/layer/arm/deconvolution_arm.cpp"]
        DeconvDepthWiseARM["DeconvolutionDepthWise_arm<br/>src/layer/arm/deconvolutiondepthwise_arm.cpp"]
    end
    
    subgraph "x86 SSE/AVX Optimized"
        ConvX86["Convolution_x86<br/>src/layer/x86/convolution_x86.cpp"]
        ConvDepthWiseX86["ConvolutionDepthWise_x86<br/>src/layer/x86/convolutiondepthwise_x86.cpp"]
        InnerProductX86["InnerProduct_x86<br/>src/layer/x86/innerproduct_x86.cpp"]
    end
    
    Layer --> Convolution
    Layer --> ConvDepthWise
    Layer --> InnerProduct
    Layer --> Deconvolution
    Layer --> DeconvDepthWise
    
    Convolution --> ConvARM
    Convolution --> ConvX86
    
    ConvDepthWise --> ConvDepthWiseARM
    ConvDepthWise --> ConvDepthWiseX86
    
    InnerProduct --> InnerProductARM
    InnerProduct --> InnerProductX86

    Deconvolution --> DeconvARM
    DeconvolutionDepthWise --> DeconvDepthWiseARM
```
Sources: [src/layer/arm/convolution_arm.h:11-12](), [src/layer/arm/convolutiondepthwise_arm.h:11-12](), [src/layer/arm/innerproduct_arm.h:11-12](), [src/layer/arm/deconvolution_arm.h:11-12](), [src/layer/arm/deconvolutiondepthwise_arm.h:11-12]()

### Layer Creation and Runtime Dispatch

The layer factory system selects the optimal implementation based on hardware capabilities detected at runtime. For example, `Convolution_arm` checks for ARMv8.2 FP16 support using `cpu_support_arm_asimdhp()`, while x86 implementations check for AVX-512 or AVX support.

Title: CPU Runtime Dispatch and Feature Detection
```mermaid
graph LR
    Net["Net::load_param"] --> CreateLayer["create_layer_cpu()"]
    
    subgraph "Dispatch Logic"
        FeatureDetect["cpu_support_xxx()"]
        Registry["Layer Registry"]
    end
    
    subgraph "Specialized Implementations"
        ARM_v82["ARMv8.2 FP16<br/>(ASIMDHP)"]
        x86_AVX512["x86 AVX-512<br/>(AVX512F/VNNI)"]
        Generic["Generic C++<br/>(Fallback)"]
    end
    
    CreateLayer --> FeatureDetect
    FeatureDetect --> Registry
    Registry --> ARM_v82
    Registry --> x86_AVX512
    Registry --> Generic
```
Sources: [src/layer/arm/convolution_arm.cpp:66-71](), [src/layer/x86/convolution_x86.cpp:66-68](), [src/layer/arm/convolutiondepthwise_arm.cpp:43-48](), [src/layer/arm/innerproduct_arm.cpp:21-26]()

### Common Layer Base Features

All layer implementations inherit common functionality from the `Layer` base class, supporting various memory layouts and precision modes:

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| `support_packing` | Enables SIMD element packing (pack4/pack8/pack16) | [src/layer/arm/convolution_arm.cpp:67]() |
| `support_fp16_storage` | Half-precision weight storage support | [src/layer/arm/convolution_arm.cpp:69]() |
| `support_bf16_storage` | BFloat16 weight storage support | [src/layer/arm/convolution_arm.cpp:74]() |
| `support_int8_storage` | INT8 quantized weights support | [src/layer/convolution.cpp:48-49]() |
| `activation` | Fused activation (ReLU, LeakyReLU, etc.) | [src/layer/arm/convolution_arm.cpp:77]() |
| `dynamic_weight` | Weights provided as input blobs at runtime | [src/layer/convolution.cpp:38-43]() |

Sources: [src/layer/arm/convolution_arm.cpp:64-80](), [src/layer/convolution.cpp:12-56](), [src/layer/convolutiondepthwise.cpp:12-44]()

## Convolution and Deconvolution Layers

Convolution layers implement 2D spatial convolution operations. ncnn provides multiple algorithm implementations optimized for different scenarios, including direct convolution, Winograd F(2,3)/F(4,3)/F(6,3), and im2col+GEMM. Deconvolution (transposed convolution) implementations involve weight flipping and stride-based upsampling.

For details, see [Convolution and Deconvolution Layers](#4.1).

### Algorithm Selection Logic
The `create_pipeline()` method selects the optimal algorithm based on kernel size, stride, and cache size. It often prefers Winograd for 3x3 stride-1 kernels and im2col+GEMM for larger kernels or specific channel counts to maximize cache efficiency.

Sources: [src/layer/arm/convolution_arm.cpp:118-225](), [src/layer/x86/convolution_x86.cpp:115-183](), [src/layer/arm/deconvolution_arm.cpp:39-128]()

## Depthwise Convolution Layers

Depthwise convolution applies a separate kernel to each input channel, significantly reducing computation. The implementation exploits channel-wise independence, using specialized assembly kernels for common sizes like 3x3 and 5x5.

For details, see [Depthwise Convolution Layers](#4.2).

### Group Convolution Support
Depthwise convolution is a special case of group convolution where `group == channels`. ncnn handles generic group convolutions by creating multiple internal convolution operations via `create_group_ops()`.

Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:169-232](), [src/layer/x86/convolutiondepthwise_x86.cpp:139-234](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:120-181]()

## InnerProduct and GEMM

InnerProduct layers implement fully-connected operations. These are optimized using high-performance GEMM (General Matrix Multiplication) kernels that support different element packing strategies (e.g., `out_elempack == 4`) to maximize SIMD throughput.

For details, see [InnerProduct and GEMM](#4.3).

### Matrix Multiplication Kernels
ncnn implements highly optimized GEMM kernels for various architectures. For ARM, it leverages NEON and AArch64-specific instructions like `vfmaq_laneq_f32` to perform 4x4 block accumulations.

Sources: [src/layer/arm/innerproduct_arm.cpp:186-243](), [src/layer/innerproduct.cpp:101-133]()

## Pooling, Normalization, and Activation Layers

These layers perform element-wise or spatial reduction operations. Activation functions are often fused into the preceding convolution or innerproduct kernels using `fused_activation.h` to eliminate redundant memory roundtrips.

For details, see [Pooling, Normalization, and Activation Layers](#4.4).

Sources: [src/layer/convolution.cpp:8-9](), [src/layer/innerproduct.cpp:8-9](), [src/layer/convolutiondepthwise.cpp:8-9]()

## Reshape, Crop, and Interpolation Layers

These layers manipulate tensor shapes and spatial dimensions. Reshape operations are often zero-copy if the memory layout is contiguous. Weight transformation for deconvolution is handled during `create_pipeline` to prepare the `weight_data_tm` buffer with transposed kernels.

For details, see [Reshape, Crop, and Interpolation Layers](#4.5).

Sources: [src/layer/arm/deconvolution_arm.cpp:131-175](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:60-75]()

## Image and Pixel Processing

ncnn provides specialized utilities for pixel-oriented operations like format conversion and resizing. The framework includes a dedicated `Mat` API for handling image data and converting between different color spaces (RGB, BGR, Gray, YUV420SP).

For details, see [Image and Pixel Processing](#4.6).

Sources: [src/layer/arm/convolution_arm.cpp:82-116](), [src/layer/x86/convolution_x86.cpp:79-113]()

## Precision Mode Support

CPU layers support multiple precision modes to balance performance and accuracy:

*   **FP32**: Standard single-precision floating point.
*   **FP16**: Half-precision floating point, supported on ARMv8.2+ (ASIMDHP) and newer x86 CPUs.
*   **BF16**: Brain Floating Point, supported via `NCNN_BF16` build option.
*   **INT8**: Quantized integer inference with per-channel scales and runtime quantization of weights.

### Precision Mode Dispatch

Title: Precision Mode Selection Flow
```mermaid
graph TB
    Forward["forward()"]
    
    subgraph "Precision Dispatch"
        IsInt8{"opt.use_int8_inference?"}
        IsFP16{"opt.use_fp16_storage?"}
        IsBF16{"opt.use_bf16_storage?"}
    end
    
    Forward --> IsInt8
    IsInt8 -->|Yes| forward_int8["forward_int8_arm() / forward_int8_x86()"]
    IsInt8 -->|No| IsFP16
    IsFP16 -->|Yes| forward_fp16["forward_fp16s()"]
    IsFP16 -->|No| IsBF16
    IsBF16 -->|Yes| forward_bf16["forward_bf16s()"]
    IsBF16 -->|No| forward_fp32["Standard FP32 Forward"]
```
Sources: [src/layer/arm/convolution_arm.cpp:126-145](), [src/layer/arm/innerproduct_arm.cpp:134-163](), [src/layer/innerproduct.cpp:86-91](), [src/layer/convolution.cpp:188-193]()

---

