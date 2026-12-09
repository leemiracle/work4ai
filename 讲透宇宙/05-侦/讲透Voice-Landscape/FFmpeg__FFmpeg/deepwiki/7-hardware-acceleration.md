<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 7 Hardware Acceleration · fetched 2026-12-09 -->

# Hardware Acceleration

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



Hardware acceleration in FFmpeg enables GPU-accelerated decoding, encoding, and filtering operations. This wiki page provides a high-level overview of the hardware acceleration architecture and its various backends. 

For in-depth technical details, see the child pages:
- [Vulkan Acceleration System](#7.1) — Overview of Vulkan hardware acceleration, context, decode, encode, and filter implementations.
- [Other Hardware Acceleration Backends](#7.2) — VAAPI, NVENC/NVDEC, AMF, QSV, VideoToolbox, D3D12VA, and CUDA filters.

---

## 1. Overview of Hardware Acceleration Architecture

Hardware acceleration in FFmpeg operates through three core abstractions defined across `libavutil` and `libavcodec`:

1.  **Device Context** (`AVHWDeviceContext`) — Represents the physical or logical GPU device (`[libavutil/hwcontext.h:39-41]()`).
2.  **Frames Context** (`AVHWFramesContext`) — Manages pools of frames allocated in GPU memory (`[libavutil/hwcontext.h:39-41]()`).
3.  **Accelerator** (`AVHWAccel`) — Integrates hardware decoding and encoding into codec implementations (`[libavcodec/avcodec.h]()`).

### System Architecture

The following diagram associates high-level hardware acceleration concepts with their concrete code entities in FFmpeg.

```mermaid
graph TB
    subgraph "ApplicationLayer"
        FFMPEG["ffmpegCLI"]
        LIBAV["libavcodec/libavfilterAPIs"]
    end
    
    subgraph "HardwareAbstractionlibavutil"
        HWDEVICE["AVHWDeviceContext<br/>(hwcontext.h)"]
        HWFRAMES["AVHWFramesContext<br/>(hwcontext.h)"]
        HWACCEL["AVHWAccel<br/>(avcodec.h)"]
    end
    
    subgraph "BackendImplementations"
        VULKAN["hwcontext_vulkan.c"]
        VAAPI["hwcontext_vaapi.c"]
        QSV["hwcontext_qsv.c"]
        D3D12["hwcontext_d3d12va.c"]
        CUDA["hwcontext_cuda.c"]
    end
    
    FFMPEG --> LIBAV
    LIBAV --> HWDEVICE
    LIBAV --> HWFRAMES
    LIBAV --> HWACCEL
    
    HWDEVICE --> VULKAN
    HWDEVICE --> VAAPI
    HWDEVICE --> QSV
    HWDEVICE --> D3D12
    HWDEVICE --> CUDA
```

Sources: [libavutil/hwcontext.h:39-41](), [libavutil/hwcontext_vulkan.c:39-41](), [libavcodec/vulkan_decode.c:21-23]()

---

## 2. Vulkan Acceleration System

Vulkan is FFmpeg's modern, cross-platform hardware acceleration backend supporting video decoding, encoding, and compute-based filtering. 

Internal device contexts are managed via `VulkanDevicePriv` which extends `AVVulkanDeviceContext` and maintains the core `FFVulkanContext` containing instance handles, logical devices, queues, and physical device properties (`[libavutil/hwcontext_vulkan.c:76-193]`, `[libavutil/vulkan.h:94-180]()`). Frame pools and command submission are managed through `VulkanFramesPriv` (`[libavutil/hwcontext_vulkan.c:195-219]()`).

Video decoding is driven by descriptor structures such as `FFVulkanDecodeDescriptor`, mapping codec IDs to Vulkan video extensions and queue operations (`[libavcodec/vulkan_decode.c:26-92]`, `[libavcodec/vulkan_decode.h:29-36]()`).

```mermaid
graph TD
    FFVulkanDecodeDescriptor["FFVulkanDecodeDescriptor<br/>(vulkan_decode.h)"]
    FFVulkanDecodeDescriptor -- "codec_id = AV_CODEC_ID_H264" --> H264_ACCEL["ff_vk_dec_h264_desc<br/>(vulkan_h264.c)"]
    FFVulkanDecodeDescriptor -- "codec_id = AV_CODEC_ID_HEVC" --> HEVC_ACCEL["ff_vk_dec_hevc_desc<br/>(vulkan_hevc.c)"]
    FFVulkanDecodeDescriptor -- "codec_id = AV_CODEC_ID_AV1" --> AV1_ACCEL["ff_vk_dec_av1_desc<br/>(vulkan_av1.c)"]
```

For detailed coverage of Vulkan context initialization, video decoding, encoding pipelines, compute shaders, and filter integrations, see the child page:
- **[Vulkan Acceleration System](#7.1)**

Sources: [libavutil/hwcontext_vulkan.c:76-219](), [libavutil/vulkan.h:94-180](), [libavcodec/vulkan_decode.c:26-92](), [libavcodec/vulkan_decode.h:29-36]()

---

## 3. Other Hardware Acceleration Backends

FFmpeg integrates several platform- and vendor-specific hardware acceleration APIs alongside Vulkan:

- **VAAPI:** Standardized Unix/Linux API for hardware-accelerated video decoding and encoding, utilizing `hw_base_encode.c` and VAAPI-specific contexts.
- **NVENC / NVDEC:** NVIDIA proprietary hardware acceleration for decoding (`cuviddec.c`) and encoding (`nvenc.c`).
- **QSV:** Intel QuickSync Video backend providing fixed-function hardware acceleration (`qsvenc.c`, `qsvdec.c`).
- **AMF:** AMD Advanced Media Framework integration for GPU-accelerated encoding and decoding.
- **VideoToolbox:** Apple's native hardware acceleration framework for macOS and iOS.
- **D3D12VA:** Microsoft Direct3D 12 Video Acceleration API for Windows decoding pipelines.
- **CUDA:** Interoperability and hardware filtering plugins leveraging CUDA contexts.

For detailed implementation notes, capabilities, and configuration options for these backends, see the child page:
- **[Other Hardware Acceleration Backends](#7.2)**

Sources: [libavutil/hwcontext_vulkan.c:48-74]()

---

