<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 3 GPU and Vulkan System · fetched 2026-11-19 -->

# GPU and Vulkan System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/vulkan-driver-loader.md](docs/developer-guide/vulkan-driver-loader.md)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/net.cpp](src/net.cpp)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/simplevk.cpp](src/simplevk.cpp)
- [src/simplevk.tbd](src/simplevk.tbd)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)

</details>



## Purpose and Scope

This document provides an overview of ncnn's Vulkan-based GPU acceleration system, which enables high-performance neural network inference on GPU compute devices. The system manages the Vulkan instance lifecycle, physical device enumeration, capability detection (`GpuInfo`), pipeline compilation, command buffer recording, and specialized GPU memory allocation. It provides a compute-focused abstraction layer that integrates with the core `Net` and `Extractor` runtime.

For details on CPU layer implementations, see [CPU Layer Implementations](#4). For information on how the GPU system integrates with the network execution pipeline, see [Core Runtime Architecture](#2). For Vulkan-specific layer implementations and compute shaders, see [Vulkan Layer Implementations](#3.4).

## System Architecture Overview

The GPU system consists of four major subsystems: instance/device management, command recording/execution, memory management, and layer implementations. These components work together to provide efficient GPU acceleration while maintaining compatibility with CPU execution paths via the `VkMat` and `Mat` data structures.

Title: GPU System Component Relationships
```mermaid
graph TB
    subgraph "Application Layer"
        Net["Net"]
        Extractor["Extractor"]
        Option["Option<br/>(use_vulkan_compute)"]
    end
    
    subgraph "Instance Management"
        CreateInstance["create_gpu_instance()"]
        GpuInstance["g_instance<br/>VkInstance"]
        GpuInfoArray["g_gpu_infos[]<br/>GpuInfo objects"]
        VulkanDevice["VulkanDevice"]
    end
    
    subgraph "Device Abstraction"
        GpuInfo["GpuInfo<br/>(capabilities, extensions)"]
        PhysicalDevice["VkPhysicalDevice"]
        LogicalDevice["VkDevice"]
        QueueManagement["Queue Management<br/>(compute/transfer)"]
    end
    
    subgraph "Command System"
        VkCompute["VkCompute<br/>(command recording)"]
        VkTransfer["VkTransfer<br/>(upload operations)"]
        CommandBuffer["VkCommandBuffer"]
        CommandFence["VkFence"]
    end
    
    subgraph "Pipeline System"
        Pipeline["Pipeline<br/>(compute pipeline)"]
        PipelineCache["PipelineCache<br/>(binary cache)"]
        ShaderModule["VkShaderModule<br/>(SPIR-V)"]
        DescriptorSets["VkDescriptorSet"]
    end
    
    subgraph "Memory System"
        VkAllocator["VkAllocator<br/>(base class)"]
        VkBlobAllocator["VkBlobAllocator<br/>(temporary buffers)"]
        VkWeightAllocator["VkWeightAllocator<br/>(persistent weights)"]
        VkStagingAllocator["VkStagingAllocator<br/>(CPU-GPU transfer)"]
    end
    
    subgraph "Data Structures"
        VkMat["VkMat<br/>(GPU buffer)"]
        VkImageMat["VkImageMat<br/>(GPU image)"]
        VkBufferMemory["VkBufferMemory"]
        VkImageMemory["VkImageMemory"]
    end
    
    Option --> CreateInstance
    CreateInstance --> GpuInstance
    GpuInstance --> GpuInfoArray
    GpuInstance --> GpuInfo
    
    Net --> VulkanDevice
    VulkanDevice --> GpuInfo
    VulkanDevice --> LogicalDevice
    VulkanDevice --> QueueManagement
    
    GpuInfo --> PhysicalDevice
    PhysicalDevice --> LogicalDevice
    
    Extractor --> VkCompute
    Extractor --> VkTransfer
    
    VkCompute --> CommandBuffer
    VkCompute --> Pipeline
    VkTransfer --> CommandBuffer
    
    Pipeline --> PipelineCache
    Pipeline --> ShaderModule
    Pipeline --> DescriptorSets
    
    VulkanDevice --> VkAllocator
    VkAllocator --> VkBlobAllocator
    VkAllocator --> VkWeightAllocator
    VkAllocator --> VkStagingAllocator
    
    VkBlobAllocator --> VkBufferMemory
    VkWeightAllocator --> VkBufferMemory
    VkStagingAllocator --> VkBufferMemory
    VkAllocator --> VkImageMemory
    
    VkMat --> VkBufferMemory
    VkImageMat --> VkImageMemory
    
    CommandBuffer --> CommandFence
```

**Sources:** [src/gpu.h:13-91](), [src/command.h:22-111](), [src/allocator.h:208-398](), [src/pipeline.h:35-80](), [src/net.cpp:76-83]()

## Core Components

### Instance and Device Management

The GPU system maintains a global Vulkan instance and enumerates available physical devices. Applications interact with devices through the `VulkanDevice` class, which wraps a `VkDevice` and provides device-specific capabilities and resource pools.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Global Instance | `g_instance` | Singleton `__ncnn_vulkan_instance_holder` managing `VkInstance` [src/gpu.cpp:78](). |
| GPU Info | `GpuInfo` | Stores hardware limits, supported extensions, and memory properties [src/gpu.h:186-414](). |
| Device Wrapper | `VulkanDevice` | Logical device context for a specific `VkPhysicalDevice` [src/gpu.h:423-549](). |
| Registry | `layer_shader_registry` | Static mapping of layer types to compiled SPIR-V shader data [src/gpu.cpp:99-101](). |

**Key Lifecycle Functions:**
- `create_gpu_instance()`: Initializes the Vulkan instance, enables validation layers if configured, and probes physical devices [src/gpu.h:21]().
- `get_gpu_instance()`: Provides access to the initialized `VkInstance` [src/gpu.h:25]().
- `destroy_gpu_instance()`: Ensures all devices are idle before destroying the instance [src/gpu.h:30]().

For details, see [Vulkan Instance and Device Management](#3.1).

**Sources:** [src/gpu.cpp:34-89](), [src/gpu.h:21-30](), [src/gpu.h:423-549]()

### Command Recording and Pipeline Execution

The command system abstracts Vulkan command buffer management into `VkCompute` and `VkTransfer` classes. These handle the complexities of memory barriers, descriptor set binding, and asynchronous execution.

Title: VkCompute Command Flow
```mermaid
graph LR
    subgraph "VkCompute Workflow"
        VkComputeInit["VkCompute(vkdev)"]
        RecordUpload["record_upload(Mat, VkMat)"]
        RecordPipeline["record_pipeline(Pipeline, bindings)"]
        RecordDownload["record_download(VkMat, Mat)"]
        SubmitWait["submit_and_wait()"]
        Reset["reset()"]
    end
    
    subgraph "Internal State (VkComputePrivate)"
        CommandPool["VkCommandPool"]
        CommandBuffer["VkCommandBuffer"]
        DelayedRecords["delayed_records[]"]
        StagingBuffers["upload/download staging"]
        Fence["VkFence"]
    end
    
    subgraph "VkTransfer Workflow"
        VkTransferInit["VkTransfer(vkdev)"]
        TransferUpload["record_upload(Mat, VkMat)"]
        TransferSubmit["submit_and_wait()"]
    end
    
    VkComputeInit --> CommandPool
    CommandPool --> CommandBuffer
    
    RecordUpload --> StagingBuffers
    RecordUpload --> DelayedRecords
    RecordPipeline --> DelayedRecords
    RecordDownload --> StagingBuffers
    
    DelayedRecords --> SubmitWait
    CommandBuffer --> SubmitWait
    SubmitWait --> Fence
    
    Fence --> Reset
    
    VkTransferInit --> TransferUpload
    TransferUpload --> TransferSubmit
```

**Key Features:**
- **Pipeline Caching**: The `Pipeline` class interacts with `PipelineCache` to avoid redundant `VkPipeline` creation [src/pipeline.cpp:224-227]().
- **Delayed Recording**: Operations are queued in `delayed_records` to optimize barrier placement and batching [src/command.cpp:181]().
- **Workgroup Optimization**: `set_optimal_local_size_xyz` automatically calculates optimal dispatch dimensions based on device limits [src/pipeline.cpp:70-103]().

For details, see [Command Recording and Pipeline Execution](#3.2).

**Sources:** [src/command.h:22-88](), [src/command.h:91-111](), [src/command.cpp:13-189](), [src/pipeline.cpp:65-112]()

### GPU Memory and Data Transfer

Memory management is handled by specialized `VkAllocator` implementations. Data is represented as `VkMat` (Buffer-backed) or `VkImageMat` (Image-backed).

| Allocator Type | Purpose |
|----------------|---------|
| `VkBlobAllocator` | Manages temporary buffers for layer inputs/outputs with a recycling pool [src/allocator.h:350-366](). |
| `VkWeightAllocator` | Allocates persistent memory for model weights, often optimized for device-local storage [src/allocator.h:368-382](). |
| `VkStagingAllocator` | Provides host-visible memory for CPU-GPU data transfers [src/allocator.h:384-398](). |

**Data Transfer Logic:**
- `record_upload`: Transfers data from a CPU `Mat` to a GPU `VkMat` using staging buffers [src/command.h:29]().
- `record_download`: Retrieves results from GPU memory back to CPU [src/command.h:31]().

For details, see [GPU Memory and Data Transfer](#3.3).

**Sources:** [src/allocator.h:267-398](), [src/mat.h:464-863](), [src/command.h:29-48]()

### Vulkan Layer Implementations

Vulkan-accelerated layers extend the base `Layer` class and implement specialized logic for the GPU. These layers leverage GLSL shaders and hardware-specific features.

- **Winograd & Cooperative Matrix**: Convolution layers use `use_winograd_convolution` and `use_cooperative_matrix` options in `Option` to select high-performance kernels [src/option.cpp:30-62]().
- **Layout Conversion**: The system automatically handles layout transitions between CPU and GPU formats within the `NetPrivate::forward_layer` logic [src/net.cpp:192-220]().
- **Shader Specialization**: Layers use `vk_specialization_type` to inject runtime constants (like local sizes or channel counts) into SPIR-V modules [src/pipeline.cpp:229-236]().

For details, see [Vulkan Layer Implementations](#3.4).

**Sources:** [src/net.cpp:192-220](), [src/option.cpp:30-62](), [src/pipeline.cpp:229-236](), [src/layer.h:102-121]()

## Summary

The ncnn GPU system provides a comprehensive Vulkan abstraction that balances performance and portability. Key architectural pillars include:

1.  **Global Instance Management**: Centralized `VkInstance` and `GpuInfo` management [src/gpu.cpp:78]().
2.  **Asynchronous Command Pipeline**: Efficient command recording via `VkCompute` [src/command.cpp:181]().
3.  **Specialized Allocators**: Targeted memory management for blobs, weights, and staging [src/allocator.h:350-398]().
4.  **Hardware-Specific Tuning**: Support for subgroups and cooperative matrices [src/gpu.h:141-142]().

For detailed information on specific subsystems, see:
- [Vulkan Instance and Device Management](#3.1)
- [Command Recording and Pipeline Execution](#3.2)
- [GPU Memory and Data Transfer](#3.3)
- [Vulkan Layer Implementations](#3.4)

**Sources:** [src/gpu.cpp:1-130](), [src/command.cpp:13-189](), [src/allocator.cpp:1-209](), [src/pipeline.cpp:18-48]()

---

