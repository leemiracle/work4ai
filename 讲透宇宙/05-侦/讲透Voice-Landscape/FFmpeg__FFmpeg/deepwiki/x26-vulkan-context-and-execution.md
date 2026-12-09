<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Vulkan Context and Execution · fetched 2026-12-09 -->

# Vulkan Context and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/vulkan_av1.c](libavcodec/vulkan_av1.c)
- [libavcodec/vulkan_decode.c](libavcodec/vulkan_decode.c)
- [libavcodec/vulkan_decode.h](libavcodec/vulkan_decode.h)
- [libavcodec/vulkan_encode.c](libavcodec/vulkan_encode.c)
- [libavcodec/vulkan_h264.c](libavcodec/vulkan_h264.c)
- [libavcodec/vulkan_hevc.c](libavcodec/vulkan_hevc.c)
- [libavcodec/vulkan_video.c](libavcodec/vulkan_video.c)
- [libavcodec/vulkan_video.h](libavcodec/vulkan_video.h)
- [libavcodec/vulkan_vp9.c](libavcodec/vulkan_vp9.c)
- [libavfilter/vf_blackdetect_vulkan.c](libavfilter/vf_blackdetect_vulkan.c)
- [libavfilter/vf_scdet_vulkan.c](libavfilter/vf_scdet_vulkan.c)
- [libavutil/hwcontext_vulkan.c](libavutil/hwcontext_vulkan.c)
- [libavutil/vulkan.c](libavutil/vulkan.c)
- [libavutil/vulkan.h](libavutil/vulkan.h)
- [libavutil/vulkan_functions.h](libavutil/vulkan_functions.h)
- [libavutil/vulkan_loader.h](libavutil/vulkan_loader.h)

</details>



This document describes FFmpeg's Vulkan context management infrastructure, including device initialization, queue family handling, frame contexts, command buffer execution, and resource lifecycle management. This foundational layer supports Vulkan-accelerated operations across encoding, decoding, and filtering.

For Vulkan video decoding operations, see [Vulkan Video Decoding (7.1.2)](). For Vulkan filters and compute operations, see [Vulkan Filters and Compute (7.1.4)]().

## Overview

FFmpeg's Vulkan infrastructure is organized into two main abstraction layers:

- **Hardware Context System** (public API):
  - Includes `AVVulkanDeviceContext` and `AVVulkanFramesContext` [libavutil/hwcontext_vulkan.c:146]().
  - Integrated with FFmpeg’s generic hardware acceleration framework (see [Hardware Context System (3.1.3)]()).
- **Internal Vulkan Context** (private implementation):
  - Implements `FFVulkanContext` [libavutil/hwcontext_vulkan.c:151](), execution pools (`FFVkExecPool`) [libavutil/vulkan.h:130](), command buffer management, and memory handling [libavutil/vulkan.h:94]().
  - Provides an optimized Vulkan interface including SPIR-V shader integration and resource lifecycle control.

These layers together provide a robust Vulkan environment for compute and video operations.

Sources: `libavutil/hwcontext_vulkan.c:137-211()`, `libavutil/vulkan.h:94-189()`

## Core Context Hierarchy

The Vulkan context system maintains a strict hierarchy bridging public types to internal structs and Vulkan API objects.

### Vulkan Context Hierarchy and Code Mapping
```mermaid
graph TB
    subgraph Public_API_Layer
        AVHWDeviceContext["AVHWDeviceContext"]
        AVVulkanDeviceContext["AVVulkanDeviceContext"]
        AVHWFramesContext["AVHWFramesContext"]
        AVVulkanFramesContext["AVVulkanFramesContext"]
    end
    
    subgraph Private_Implementation
        VulkanDevicePriv["VulkanDevicePriv"]
        FFVulkanContext["FFVulkanContext"]
        VulkanFramesPriv["VulkanFramesPriv"]
        FFVkExecPool["FFVkExecPool"]
        FFVkExecContext["FFVkExecContext"]
    end
    
    subgraph Vulkan_Objects
        VkInstance["VkInstance"]
        VkDevice["VkDevice"]
        VkQueue["VkQueue"]
        VkCommandPool["VkCommandPool"]
        VkCommandBuffer["VkCommandBuffer"]
    end
    
    AVHWDeviceContext --> AVVulkanDeviceContext
    AVVulkanDeviceContext --> VulkanDevicePriv
    AVVulkanDeviceContext --> FFVulkanContext
    VulkanDevicePriv --> VkInstance
    VulkanDevicePriv --> VkDevice
    
    AVHWFramesContext --> AVVulkanFramesContext
    AVVulkanFramesContext --> VulkanFramesPriv
    
    FFVkExecPool --> FFVkExecContext
    FFVkExecContext --> VkQueue
    FFVkExecContext --> VkCommandBuffer
    FFVkExecPool --> VkCommandPool
    
    FFVulkanContext --> VkDevice
    FFVulkanContext --> FFVkExecPool
```
Sources: `libavutil/hwcontext_vulkan.c:137-211()`, `libavutil/vulkan.h:94-189()`

## Device Context Structures

### VulkanDevicePriv

The private device context extends the public `AVVulkanDeviceContext` with additional internal state. This includes handles to the Vulkan library, device properties, enabled features, and synchronization primitives for queue families [libavutil/hwcontext_vulkan.c:142-193()].

| Field             | Type                      | Description                                     |
|-------------------|---------------------------|-------------------------------------------------|
| `p`               | `AVVulkanDeviceContext`   | Public device context                           |
| `libvulkan`       | `void*`                   | Dynamically loaded Vulkan library handle        |
| `vkctx`           | `FFVulkanContext`         | Internal Vulkan context                         |
| `compute_qf`      | `AVVulkanDeviceQueueFamily*` | Pointer to compute queue family              |
| `transfer_qf`     | `AVVulkanDeviceQueueFamily*` | Pointer to transfer queue family             |
| `props`           | `VkPhysicalDeviceProperties2` | Physical device properties                    |
| `mprops`          | `VkPhysicalDeviceMemoryProperties` | Memory properties                        |
| `feats`           | `VulkanDeviceFeatures`    | Enabled Vulkan features on device               |
| `qf_mutex`        | `pthread_mutex_t**`       | Mutexes protecting access to queue families     |
| `nb_tot_qfs`      | `uint32_t`                | Number of total queue families                  |
| `img_qfs`         | `uint32_t[64]`            | Indices of queue families for images            |
| `nb_img_qfs`      | `uint32_t`                | Number of image queue families                  |
| `debug_ctx`       | `VkDebugUtilsMessengerEXT`| Debug callback handle                           |

Sources: `libavutil/hwcontext_vulkan.c:137-185()`

### FFVulkanContext

`FFVulkanContext` is the internal Vulkan device context that provides core Vulkan API dispatching (`FFVulkanFunctions`), device properties, and queue family management [libavutil/vulkan.c:130-172()].

Sources: `libavutil/vulkan.c:130-172()`, `libavutil/vulkan.h:312-364()`

## Queue Family Management

The Vulkan context queries the physical device to discover available queue families and their capabilities (`VkQueueFamilyProperties2`), supporting specialized queues for graphics, compute, transfer, and video operations [libavutil/vulkan.c:130-147()].

### Queue Family Discovery and Mapping
```mermaid
graph TB
    subgraph Discovery_Logic
        GetQueueFamilies["vkGetPhysicalDeviceQueueFamilyProperties2"]
        QueueProps["VkQueueFamilyProperties2"]
    end
    
    subgraph Queue_Capabilities
        Graphics["VK_QUEUE_GRAPHICS_BIT"]
        Compute["VK_QUEUE_COMPUTE_BIT"]
        Transfer["VK_QUEUE_TRANSFER_BIT"]
        VideoDecode["VK_QUEUE_VIDEO_DECODE_BIT_KHR"]
        VideoEncode["VK_QUEUE_VIDEO_ENCODE_BIT_KHR"]
    end
    
    subgraph FFmpeg_Internal_State
        compute_qf["AVVulkanDeviceQueueFamily* compute_qf"]
        transfer_qf["AVVulkanDeviceQueueFamily* transfer_qf"]
        qfs_arr["FFVulkanContext.qfs[]"]
    end
    
    GetQueueFamilies --> QueueProps
    QueueProps --> Graphics
    QueueProps --> Compute
    QueueProps --> Transfer
    QueueProps --> VideoDecode
    QueueProps --> VideoEncode
    
    Compute --> compute_qf
    Transfer --> transfer_qf
    Graphics --> qfs_arr
```
Sources: `libavutil/vulkan.c:130-147()`, `libavutil/hwcontext_vulkan.c:147-148()`

## Execution Context and Command Buffers

### FFVkExecPool and FFVkExecContext

`FFVkExecPool` manages a pool of execution contexts (`FFVkExecContext`), each encapsulating command buffers, Vulkan queues, timeline semaphores (`VkSemaphore`), and resource dependencies [libavutil/vulkan.h:128-189()].

| Field             | Type                | Description                                  |
|-------------------|---------------------|----------------------------------------------|
| `idx`             | `uint32_t`          | Index within the pool                        |
| `queue`           | `VkQueue`           | Vulkan queue used for submission             |
| `buf`             | `VkCommandBuffer`   | Command buffer for recording commands        |
| `sem`             | `VkSemaphore`       | Timeline semaphore signaling execution state |
| `sem_value`       | `uint64_t`          | Semaphore value indicating busy state        |
| `lock`            | `pthread_mutex_t`   | Mutex protecting dependency data             |
| `buf_deps`        | `AVBufferRef*[]`    | Buffer resource dependencies                 |
| `frame_deps`      | `AVFrame*[]`        | Frame dependencies                           |
| `sem_wait`        | `VkSemaphoreSubmitInfo[]` | Semaphores to wait on before submission |

### Execution Context State Machine
```mermaid
stateDiagram-v2
    [*] --> Idle: ff_vk_exec_pool_init
    Idle --> Recording: ff_vk_exec_start
    Recording --> Recording: Add dependencies
    Recording --> Submitted: ff_vk_exec_submit
    Submitted --> Executing: GPU Processing
    Executing --> Idle: ff_vk_exec_wait
    Idle --> [*]: ff_vk_exec_pool_free
```
Sources: `libavutil/vulkan.h:128-189()`

## Frame Context and Image Management

### AVVulkanFramesContext and VulkanFramesPriv

`AVVulkanFramesContext` defines the public Vulkan frames context, specifying formats, usage flags, and tiling modes (`VK_IMAGE_TILING_OPTIMAL` or `VK_IMAGE_TILING_LINEAR`) [libavutil/hwcontext_vulkan.c:195-219()].

The private frames context (`VulkanFramesPriv`) manages execution pools (`compute_exec`, `upload_exec`, `download_exec`) for image conversions, uploads, and downloads [libavutil/hwcontext_vulkan.c:195-219()].

Sources: `libavutil/hwcontext_vulkan.c:187-219()`

## Buffer Management

### FFVkBuffer Structure

The `FFVkBuffer` structure wraps Vulkan buffer objects (`VkBuffer`) and associated device memory (`VkDeviceMemory`), tracking mapped CPU memory addresses and virtual offsets [libavutil/vulkan.h:94-112()].

| Field                | Type               | Description                                        |
|----------------------|--------------------|----------------------------------------------------|
| `buf`                | `VkBuffer`         | Vulkan buffer handle                               |
| `mem`                | `VkDeviceMemory`   | Allocated device memory backing the buffer         |
| `flags`              | `VkMemoryPropertyFlagBits` | Memory property flags                          |
| `size`               | `size_t`           | Buffer size in bytes                               |
| `address`            | `VkDeviceAddress`  | Device address for buffer device addressing        |
| `mapped_mem`         | `uint8_t*`         | Pointer to CPU-mapped memory if host visible       |
| `host_ref`           | `AVBufferRef*`     | Reference to host memory buffer                    |

Sources: `libavutil/vulkan.h:94-112()`

## Shader and SPIR-V Integration

FFmpeg integrates Vulkan compute and graphics shaders by managing SPIR-V binaries, descriptor sets, push constants, and specialization constants (`SPEC_LIST_CREATE`, `SPEC_LIST_ADD`) [libavutil/vulkan.h:43-71()]. Shaders are compiled or linked into `VkPipeline` objects for compute execution in filters and codecs.

Sources: `libavutil/vulkan.h:43-71()`

## Dynamic Function Loading

Vulkan functions are dynamically loaded via `fn_list` in `FFVulkanFunctions` using `vkGetInstanceProcAddr` and `vkGetDeviceProcAddr` across three initialization stages (pre-instance, post-instance, post-device) [libavutil/vulkan_functions.h:81-227(), libavutil/vulkan_loader.h:130-147()]. Enabled extensions are tracked via a bitmask (`FFVulkanExtensions`) [libavutil/vulkan_functions.h:28-80()].

### Vulkan Function Loading Pipeline
```mermaid
graph TB
    subgraph Loader_Entry_Points
        GetProcAddr["vkGetInstanceProcAddr\nvkGetDeviceProcAddr"]
    end
    
    subgraph ff_vk_load_functions_Logic
        LoadLoop["Iterate FN_LIST"]
        CheckMask["Check FFVulkanExtensions mask"]
        StoreFn["Store function pointer in FFVulkanFunctions"]
    end
    
    GetProcAddr --> LoadLoop
    LoadLoop --> CheckMask
    CheckMask --> StoreFn
```
Sources: `libavutil/vulkan_loader.h:127-147()`, `libavutil/vulkan_functions.h:81-227()`

## Synchronization and Memory Management

Resource lifetimes are managed via explicit dependency tracking (`buf_deps`, `refstruct_deps`, `obj_deps`, `frame_deps`) in `FFVkExecContext` [libavutil/vulkan.h:159-178()]. Timeline semaphores guarantee strict ordering across queue submissions, and `ff_vk_ret2str` maps `VkResult` codes to string representations for error handling [libavutil/vulkan.c:42-92()].

Sources: `libavutil/vulkan.c:42-92()`, `libavutil/vulkan.h:128-189()`

---

