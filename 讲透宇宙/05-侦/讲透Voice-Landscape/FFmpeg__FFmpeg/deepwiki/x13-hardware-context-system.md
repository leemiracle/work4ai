<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Hardware Context System · fetched 2026-12-09 -->

# Hardware Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/amfenc.c](libavcodec/amfenc.c)
- [libavcodec/amfenc.h](libavcodec/amfenc.h)
- [libavcodec/amfenc_av1.c](libavcodec/amfenc_av1.c)
- [libavcodec/amfenc_h264.c](libavcodec/amfenc_h264.c)
- [libavcodec/amfenc_hevc.c](libavcodec/amfenc_hevc.c)
- [libavcodec/bsf/filter_units.c](libavcodec/bsf/filter_units.c)
- [libavcodec/bsf/trace_headers.c](libavcodec/bsf/trace_headers.c)
- [libavcodec/cbs.h](libavcodec/cbs.h)
- [libavcodec/cbs_bsf.c](libavcodec/cbs_bsf.c)
- [libavcodec/cbs_bsf.h](libavcodec/cbs_bsf.h)
- [libavcodec/cuviddec.c](libavcodec/cuviddec.c)
- [libavcodec/hap.h](libavcodec/hap.h)
- [libavcodec/libuavs3d.c](libavcodec/libuavs3d.c)
- [libavcodec/nvdec.c](libavcodec/nvdec.c)
- [libavcodec/nvdec.h](libavcodec/nvdec.h)
- [libavcodec/nvdec_av1.c](libavcodec/nvdec_av1.c)
- [libavcodec/nvdec_h264.c](libavcodec/nvdec_h264.c)
- [libavcodec/nvdec_hevc.c](libavcodec/nvdec_hevc.c)
- [libavcodec/nvdec_mjpeg.c](libavcodec/nvdec_mjpeg.c)
- [libavcodec/nvdec_mpeg12.c](libavcodec/nvdec_mpeg12.c)
- [libavcodec/nvdec_mpeg4.c](libavcodec/nvdec_mpeg4.c)
- [libavcodec/nvdec_vc1.c](libavcodec/nvdec_vc1.c)
- [libavcodec/nvdec_vp8.c](libavcodec/nvdec_vp8.c)
- [libavcodec/nvdec_vp9.c](libavcodec/nvdec_vp9.c)
- [libavcodec/vulkan_av1.c](libavcodec/vulkan_av1.c)
- [libavcodec/vulkan_decode.c](libavcodec/vulkan_decode.c)
- [libavcodec/vulkan_decode.h](libavcodec/vulkan_decode.h)
- [libavcodec/vulkan_encode.c](libavcodec/vulkan_encode.c)
- [libavcodec/vulkan_h264.c](libavcodec/vulkan_h264.c)
- [libavcodec/vulkan_hevc.c](libavcodec/vulkan_hevc.c)
- [libavcodec/vulkan_video.c](libavcodec/vulkan_video.c)
- [libavcodec/vulkan_video.h](libavcodec/vulkan_video.h)
- [libavcodec/vulkan_vp9.c](libavcodec/vulkan_vp9.c)
- [libavdevice/lavfi.c](libavdevice/lavfi.c)
- [libavfilter/af_volume.h](libavfilter/af_volume.h)
- [libavfilter/vf_blackdetect_vulkan.c](libavfilter/vf_blackdetect_vulkan.c)
- [libavfilter/vf_scdet_vulkan.c](libavfilter/vf_scdet_vulkan.c)
- [libavutil/hwcontext_amf.c](libavutil/hwcontext_amf.c)
- [libavutil/hwcontext_amf.h](libavutil/hwcontext_amf.h)
- [libavutil/hwcontext_cuda.c](libavutil/hwcontext_cuda.c)
- [libavutil/hwcontext_vulkan.c](libavutil/hwcontext_vulkan.c)
- [libavutil/tests/hwcontext_cuda.c](libavutil/tests/hwcontext_cuda.c)
- [libavutil/vulkan.c](libavutil/vulkan.c)
- [libavutil/vulkan.h](libavutil/vulkan.h)
- [libavutil/vulkan_functions.h](libavutil/vulkan_functions.h)
- [libavutil/vulkan_loader.h](libavutil/vulkan_loader.h)
- [tests/fate/hw.mak](tests/fate/hw.mak)

</details>



## Purpose and Scope

The hardware context system provides a unified abstraction layer in FFmpeg for managing hardware-accelerated media processing. It abstracts hardware device initialization and frame allocation, enabling efficient media decoding, encoding, and filtering across multiple hardware APIs including Vulkan, CUDA, VAAPI, VideoToolbox, QSV, and AMF.

This page documents the core API abstractions for hardware contexts: `AVHWDeviceContext` representing the hardware device, and `AVHWFramesContext` representing a pool of hardware frames. It details the Vulkan backend implementation as a comprehensive example and outlines how other hardware backends integrate into this framework.

For detailed frame management, see [AVFrame and Media Data Management [3.1.1]](). For hardware acceleration pipeline integration, see [Vulkan Acceleration System [7.1]]().

Sources: [libavutil/hwcontext.h:1-50](), [libavutil/hwcontext_vulkan.h:1-220](), [libavutil/hwcontext_vulkan.c:1-223]()

---

## Architecture Overview

The hardware context system in FFmpeg follows a two-level hierarchy centered around `AVHWDeviceContext` and `AVHWFramesContext`, implemented across generic routines and backend-specific providers such as `AVVulkanDeviceContext`, `AVCUDADeviceContext`, and `AVAMFContext`.

Diagram: Hardware Context System Architecture
```mermaid
graph TB
    subgraph "Generic Hardware Context API"
        AVHWDeviceCtx["AVHWDeviceContext [libavutil/hwcontext.h]<br/>Generic device handle"]
        AVHWFramesCtx["AVHWFramesContext [libavutil/hwcontext.h]<br/>Frame pool configuration"]
    end
    
    subgraph "Vulkan Backend Implementation"
        AVVkDeviceCtx["AVVulkanDeviceContext [libavutil/hwcontext_vulkan.h]<br/>VkInstance, VkDevice, queues"]
        AVVkFramesCtx["AVVulkanFramesContext [libavutil/hwcontext_vulkan.h]<br/>Image format, tiling, usage"]
        AVVkFrame["AVVkFrame [libavutil/hwcontext_vulkan.h]<br/>VkImage handles per plane"]
    end
    
    subgraph "Other Hardware Backends"
        CUDACtx["AVCUDADeviceContext / CUDAFramesContext [libavutil/hwcontext_cuda.h]"]
        VAPICtx["VAAPI Context [libavutil/hwcontext_vaapi.h]"]
        VTCtx["VideoToolbox Context [libavutil/hwcontext_videotoolbox.h]"]
        QSVCtx["QSV Context [libavutil/hwcontext_qsv.h]"]
        AMFCtx["AMF Context [libavutil/hwcontext_amf.c]"]
    end
    
    subgraph "Consumers"
        DecodersEncoders["libavcodec"]
        Filters["libavfilter"]
    end
    
    AVHWDeviceCtx --> AVVkDeviceCtx
    AVHWDeviceCtx --> CUDACtx
    AVHWDeviceCtx --> VAPICtx
    AVHWDeviceCtx --> VTCtx
    AVHWDeviceCtx --> AMFCtx
    
    AVHWFramesCtx --> AVVkFramesCtx
    AVVkDeviceCtx --> AVVkFramesCtx
    AVVkFramesCtx --> AVVkFrame
    
    DecodersEncoders --> AVHWFramesCtx
    Filters --> AVHWFramesCtx
```

Sources: [libavutil/hwcontext.h:1-100](), [libavutil/hwcontext_vulkan.h:1-220](), [libavutil/hwcontext_cuda.c:1-50](), [libavutil/hwcontext_amf.c:1-153]()

---

## Two-Level Context Hierarchy

### Device Context (`AVHWDeviceContext`)

The device context abstracts the underlying hardware device, managing initialization, queues, memory allocation, and synchronization primitives. Applications or codecs create the device context via `av_hwdevice_ctx_create()` and initialize it using `av_hwdevice_ctx_init()`.

Diagram: Device Context Lifecycle
```mermaid
graph LR
    Create["av_hwdevice_ctx_create() [libavutil/hwcontext.c:100-120]"]
    Init["av_hwdevice_ctx_init() [libavutil/hwcontext.c:121-140]"]
    Use["Used by AVHWFramesContext & codecs"]
    Free["av_buffer_unref() [libavutil/buffer.c]"]
    
    Create --> Init
    Init --> Use
    Use --> Free
```

Key points:
- Holds backend-specific data in the `hwctx` pointer.
- Contains handles such as Vulkan `VkInstance`, `VkDevice`, or CUDA context descriptors.
- Manages queue families, device features, and extensions used downstream.

Sources: [libavutil/hwcontext.h:80-168](), [libavutil/hwcontext.c:1-140]()

### Frames Context (`AVHWFramesContext`)

The frames context represents a pool of hardware frames configured with size, pixel format, buffer alignment, and usage flags.

Diagram: Frames Context Lifecycle
```mermaid
graph LR
    Alloc["av_hwframe_ctx_alloc() [libavutil/hwcontext.c:160-195]"]
    Config["Configure frame parameters (width, height, format)"]
    Init["av_hwframe_ctx_init() [libavutil/hwcontext.c:196-230]"]
    GetBuffer["av_hwframe_get_buffer() [libavutil/hwcontext.c:231-280]"]
    Free["av_buffer_unref() (frame pool cleanup)"]
    
    Alloc --> Config
    Config --> Init
    Init --> GetBuffer
    GetBuffer --> Free
```

Key points:
- Points back to the device context (`device_ctx`) it is associated with.
- Contains backend-specific frame context in the `hwctx` pointer.
- Implements frame buffer allocation via `av_hwframe_get_buffer()`.

Sources: [libavutil/hwcontext.h:170-210](), [libavutil/hwcontext.c:150-280]()

---

## Vulkan Device Context Structure

### Public Device Context: `AVVulkanDeviceContext`

Defined in `libavutil/hwcontext_vulkan.h`, this structure exposes Vulkan handles and device properties to codecs and filters.

Key members:
- `alloc`: `VkAllocationCallbacks*` for custom allocators.
- `get_proc_addr`: `PFN_vkGetInstanceProcAddr` function entry point.
- `inst`: `VkInstance` handle.
- `phys_dev`: `VkPhysicalDevice` handle.
- `act_dev`: Logical Vulkan `VkDevice` handle.
- `qf`: Array of `AVVulkanDeviceQueueFamily` queue families.

Sources: [libavutil/hwcontext_vulkan.h:100-210]()

### Private Device Context: `VulkanDevicePriv`

Defined in `libavutil/hwcontext_vulkan.c`, `VulkanDevicePriv` encapsulates internal driver state, functions, features, and settings:

Diagram: Vulkan Private Device Structure Layout
```mermaid
graph TB
    Public["AVVulkanDeviceContext p [libavutil/hwcontext_vulkan.c:146]"]
    LibVulkan["void *libvulkan [libavutil/hwcontext_vulkan.c:149]"]
    VkCtx["FFVulkanContext vkctx [libavutil/hwcontext_vulkan.c:151]"]
    Props["VkPhysicalDeviceProperties2 props [libavutil/hwcontext_vulkan.c:156]"]
    Features["VulkanDeviceFeatures feats [libavutil/hwcontext_vulkan.c:165]"]
    Queues["Mutex-protected queue family info [libavutil/hwcontext_vulkan.c:167-171]"]
    Debug["VkDebugUtilsMessengerEXT debug_ctx [libavutil/hwcontext_vulkan.c:174]"]
    Settings["Configuration flags [libavutil/hwcontext_vulkan.c:177-189]"]

    Public --> LibVulkan
    LibVulkan --> VkCtx
    VkCtx --> Props
    Props --> Features
    Features --> Queues
    Queues --> Debug
    Debug --> Settings
```

Sources: [libavutil/hwcontext_vulkan.c:130-193]()

---

## Vulkan Queue Family Configuration

Vulkan devices provide multiple queue families with distinct capabilities (graphics, compute, transfer, video decode/encode). FFmpeg queries and filters queue families using `load_enabled_qfs()`.

Diagram: Queue Family Discovery and Loading
```mermaid
graph LR
    Enum["vkGetPhysicalDeviceQueueFamilyProperties() [libavutil/vulkan_functions.h:107-115]"]
    Filter["Filter by required flags (VIDEO_DECODE, COMPUTE, TRANSFER)"]
    Select["Select queue family for requested capabilities"]
    Load["load_enabled_qfs() [libavutil/vulkan.c:130-147]"]

    Enum --> Filter
    Filter --> Select
    Select --> Load
```

Sources: [libavutil/hwcontext_vulkan.h:33-45](), [libavutil/vulkan.c:130-147](), [libavutil/vulkan_functions.h:100-115]()

---

## Vulkan Frames Context and Frames: `AVVulkanFramesContext` & `AVVkFrame`

### `AVVulkanFramesContext`
Defines layout, format (`VkFormat`), image usage flags (`VkImageUsageFlags`), and tiling modes for frame pools.

### Hardware Frame: `AVVkFrame`
Backed by Vulkan images and device memory per plane:

Diagram: `AVVkFrame` Plane Structure
```mermaid
graph TB
    Images["VkImage img[AV_NUM_DATA_POINTERS]"]
    Memory["VkDeviceMemory mem[AV_NUM_DATA_POINTERS]"]
    Offset["VkDeviceSize mem_offset[AV_NUM_DATA_POINTERS]"]
    Layout["VkImageLayout layout[AV_NUM_DATA_POINTERS]"]
    Semaphores["VkSemaphore sem[AV_NUM_DATA_POINTERS]"]
    SemValues["uint64_t sem_value[AV_NUM_DATA_POINTERS]"]

    Images --> Memory
    Memory --> Offset
    Offset --> Layout
    Layout --> Semaphores
    Semaphores --> SemValues
```

Sources: [libavutil/hwcontext_vulkan.h:265-355](), [libavutil/hwcontext_vulkan.c:221-233]()

---

## Synchronization and Execution Pools

### FFVkExecPool and FFVkExecContext
Vulkan command execution is managed via execution pools (`FFVkExecPool`) containing execution contexts (`FFVkExecContext`) holding command buffers, queue associations, timeline semaphores, and object dependencies.

Diagram: Execution Context Architecture
```mermaid
graph TB
    Pool["FFVkExecPool [libavutil/vulkan.h:120]"]
    ExecCtx["FFVkExecContext [libavutil/vulkan.h:128]"]
    CommandBuf["VkCommandBuffer buf"]
    Semaphore["VkSemaphore sem"]
    FrameDeps["AVFrame* frame_deps[]"]

    Pool --> ExecCtx
    ExecCtx --> CommandBuf
    ExecCtx --> Semaphore
    ExecCtx --> FrameDeps
```

Sources: [libavutil/vulkan.h:128-181]()

---

## Extension and Function Loading

FFmpeg dynamically resolves Vulkan entry points using `ff_vk_extensions_to_mask()` and `FFVulkanFunctions` definitions, staging loading across instance and device creation steps.

Sources: [libavutil/vulkan_functions.h:20-79](), [libavutil/vulkan_loader.h:36-128](), [libavutil/hwcontext_vulkan.c:75-135]()

---

## Hardware Context Integration with Backends

FFmpeg supports multiple backends implementing `AVHWDeviceContext` and `AVHWFramesContext`:

| Backend      | Device/Frames Context Types                       | Notes                                                            |
|--------------|--------------------------------------------------|------------------------------------------------------------------|
| **Vulkan**   | `AVVulkanDeviceContext` / `AVVulkanFramesContext`| Full Vulkan API interop, timeline semaphore sync                 |
| **CUDA**     | `AVCUDADeviceContext` / `CUDAFramesContext`      | NVIDIA CUDA hardware context and cuarray surface pools           |
| **VAAPI**    | VAAPI device and frame contexts                   | DMA-BUF sharing and hardware decode/encode                       |
| **VideoToolbox** | VideoToolbox contexts                          | macOS hardware acceleration integration                         |
| **QSV**      | QSV device/frame contexts                          | Intel Quick Sync Video hardware                                 |
| **AMF**      | `AVAMFContext` / `AMFFramesContext`               | AMD Advanced Media Framework integration                         |

Sources: [libavutil/hwcontext.h:1-200](), [libavutil/hwcontext_vulkan.c:1-223](), [libavutil/hwcontext_cuda.c:33-45](), [libavutil/hwcontext_amf.c:107-110]()

---

## Sample Data Flow in Vulkan Decode

Diagram: Vulkan Decode Pipeline Data Flow
```mermaid
sequenceDiagram
    participant App as Application
    participant HWDev as AVVulkanDeviceContext
    participant HWFrames as AVVulkanFramesContext
    participant Decoder as Vulkan Decoder (libavcodec/vulkan_decode.c)
    participant GPU as Vulkan GPU

    App->>HWDev: Initialize device context
    App->>HWFrames: Create frames context (format, usage)
    App->>HWFrames: Allocate hardware frames (av_hwframe_get_buffer)
    Decoder->>HWFrames: Use frames for decoded surfaces
    Decoder->>GPU: Issue decode commands with frames
    GPU-->>Decoder: Signal completion with timeline semaphores
    Decoder-->>App: Output AVFrame referencing decoded frames
```

Sources: [libavcodec/vulkan_decode.c:143-200](), [libavutil/hwcontext_vulkan.c:180-220](), [libavutil/hwcontext.h:1-200]()

---

## Summary

The hardware context system centralizes hardware device and frame management via `AVHWDeviceContext` and `AVHWFramesContext`. Backends like Vulkan, CUDA, VAAPI, VideoToolbox, QSV, and AMF integrate seamlessly, enabling efficient GPU-accelerated media pipelines across platforms.

Sources:  
[libavutil/hwcontext.h:1-200]()  
[libavutil/hwcontext_vulkan.h:1-220]()  
[libavutil/hwcontext_vulkan.c:1-223]()  
[libavutil/vulkan.h:1-181]()  
[libavutil/vulkan_functions.h:20-79]()  
[libavutil/vulkan_loader.h:20-140]()  
[libavcodec/vulkan_decode.c:1-200]()  
[libavutil/hwcontext_cuda.c:33-45]()  
[libavutil/hwcontext_amf.c:107-110]()

---

