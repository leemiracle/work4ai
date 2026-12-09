<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Vulkan Video Decoding · fetched 2026-12-09 -->

# Vulkan Video Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/ffv1_vulkan.c](libavcodec/ffv1_vulkan.c)
- [libavcodec/ffv1_vulkan.h](libavcodec/ffv1_vulkan.h)
- [libavcodec/ffv1enc_vulkan.c](libavcodec/ffv1enc_vulkan.c)
- [libavcodec/vulkan/Makefile](libavcodec/vulkan/Makefile)
- [libavcodec/vulkan/apv_decode.comp.glsl](libavcodec/vulkan/apv_decode.comp.glsl)
- [libavcodec/vulkan/apv_idct.comp.glsl](libavcodec/vulkan/apv_idct.comp.glsl)
- [libavcodec/vulkan/common.glsl](libavcodec/vulkan/common.glsl)
- [libavcodec/vulkan/dct.glsl](libavcodec/vulkan/dct.glsl)
- [libavcodec/vulkan/dpx_copy.comp.glsl](libavcodec/vulkan/dpx_copy.comp.glsl)
- [libavcodec/vulkan/dpx_unpack.comp.glsl](libavcodec/vulkan/dpx_unpack.comp.glsl)
- [libavcodec/vulkan/ffv1_common.glsl](libavcodec/vulkan/ffv1_common.glsl)
- [libavcodec/vulkan/ffv1_dec.comp.glsl](libavcodec/vulkan/ffv1_dec.comp.glsl)
- [libavcodec/vulkan/ffv1_dec_setup.comp.glsl](libavcodec/vulkan/ffv1_dec_setup.comp.glsl)
- [libavcodec/vulkan/ffv1_enc.comp.glsl](libavcodec/vulkan/ffv1_enc.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_rgb_float_golomb.comp.glsl](libavcodec/vulkan/ffv1_enc_rgb_float_golomb.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_setup.comp.glsl](libavcodec/vulkan/ffv1_enc_setup.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_sort32.comp.glsl](libavcodec/vulkan/ffv1_enc_sort32.comp.glsl)
- [libavcodec/vulkan/prores_idct.comp.glsl](libavcodec/vulkan/prores_idct.comp.glsl)
- [libavcodec/vulkan/prores_raw_decode.comp.glsl](libavcodec/vulkan/prores_raw_decode.comp.glsl)
- [libavcodec/vulkan/prores_raw_idct.comp.glsl](libavcodec/vulkan/prores_raw_idct.comp.glsl)
- [libavcodec/vulkan/prores_vld.comp.glsl](libavcodec/vulkan/prores_vld.comp.glsl)
- [libavcodec/vulkan/rangecoder.glsl](libavcodec/vulkan/rangecoder.glsl)
- [libavcodec/vulkan/rangecoder_subgroup.glsl](libavcodec/vulkan/rangecoder_subgroup.glsl)
- [libavcodec/vulkan_apv.c](libavcodec/vulkan_apv.c)
- [libavcodec/vulkan_av1.c](libavcodec/vulkan_av1.c)
- [libavcodec/vulkan_decode.c](libavcodec/vulkan_decode.c)
- [libavcodec/vulkan_decode.h](libavcodec/vulkan_decode.h)
- [libavcodec/vulkan_dpx.c](libavcodec/vulkan_dpx.c)
- [libavcodec/vulkan_encode.c](libavcodec/vulkan_encode.c)
- [libavcodec/vulkan_ffv1.c](libavcodec/vulkan_ffv1.c)
- [libavcodec/vulkan_h264.c](libavcodec/vulkan_h264.c)
- [libavcodec/vulkan_hevc.c](libavcodec/vulkan_hevc.c)
- [libavcodec/vulkan_prores.c](libavcodec/vulkan_prores.c)
- [libavcodec/vulkan_prores_raw.c](libavcodec/vulkan_prores_raw.c)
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



## Purpose and Scope

This document details FFmpeg's Vulkan-based video decoding implementation. Vulkan video decoding acceleration targets mainstream codecs including H.264, HEVC, AV1, and VP9, along with compute-based decoders for specialized codecs such as FFV1, ProRes RAW, DPX, and APV. The implementation relies on Vulkan's video extensions (notably `VK_KHR_video_decode_queue`) to enable GPU-accelerated parsing, decoding, and post-processing, alongside custom compute shaders for lossless/specialized codecs.

This page covers the architecture of the Vulkan decode system, the data flow, critical data structures, codec-specific decode mappings, execution flow, and kernel dispatch management. It bridges FFmpeg's codec processing with Vulkan's video decode API, presenting core code entities and interactions.

For foundational Vulkan context and execution management, see [Vulkan Context and Execution](7.1.1). For Vulkan filters and compute shader operations (including encoding), see [Vulkan Filters and Compute](7.1.4).

Sources: [libavcodec/vulkan_decode.c:29-92](), [libavutil/vulkan_functions.h:62-72]()

---

## Architecture Overview

### Integration in FFmpeg Hardware Acceleration Stack

The Vulkan video decoding system integrates tightly into FFmpeg's hardware acceleration (`hwaccel`) framework. Each codec's decode path uses a Vulkan hwaccel proxy translating FFmpeg codec state into Vulkan video sessions and commands or compute dispatches.

The decoding framework supports the following major codecs and formats:
- **H.264**: Hardware-accelerated via Vulkan video extensions (`ff_vk_dec_h264_desc`) [libavcodec/vulkan_decode.c:36-38]().
- **HEVC (H.265)**: GPU decode support via `ff_vk_dec_hevc_desc` [libavcodec/vulkan_decode.c:39-41]().
- **AV1** and **VP9**: Vulkan video decode descriptors `ff_vk_dec_av1_desc` and `ff_vk_dec_vp9_desc` [libavcodec/vulkan_decode.c:42-47]().
- **FFV1**, **ProRes RAW**, **DPX**, **APV**: Compute-based decoders implemented via Vulkan compute shaders and queue flags (`VK_QUEUE_COMPUTE_BIT`) [libavcodec/vulkan_decode.c:48-62](), [libavcodec/vulkan_ffv1.c:63-66]().

Sources: [libavcodec/vulkan_decode.c:35-92](), [libavcodec/vulkan_ffv1.c:63-66]()

---

### Decode Code Entity Layers and Mapping

```mermaid
graph TB
    subgraph "Codec Layer libavcodec"
        H264["h264dec.c"]
        HEVC["hevcdec.c"]
        AV1["av1dec.c"]
        VP9["vp9dec.c"]
        FFV1["vulkan_ffv1.c"]
        ProRes["vulkan_prores.c"]
        DPX["vulkan_dpx.c"]
        APV["vulkan_apv.c"]
    end
    
    subgraph "Vulkan Hwaccel Layer libavcodec"
        VkH264["ff_vk_dec_h264_desc"]
        VkHEVC["ff_vk_dec_hevc_desc"]
        VkAV1["ff_vk_dec_av1_desc"]
        VkVP9["ff_vk_dec_vp9_desc"]
        VkFFV1["ff_vk_dec_ffv1_desc"]
        VkProRes["ff_vk_dec_prores_desc"]
        VkDPX["ff_vk_dec_dpx_desc"]
        VkAPV["ff_vk_dec_apv_desc"]
    end

    subgraph "Common Decode Infrastructure"
        VkDecodeCtx["FFVulkanDecodeContext"]
        VkDecodeShared["FFVulkanDecodeShared"]
    end

    subgraph "Vulkan Core libavutil"
        VkContext["FFVulkanContext"]
        VkExecPool["FFVkExecPool"]
    end
    
    H264 --> VkH264
    HEVC --> VkHEVC
    AV1 --> VkAV1
    VP9 --> VkVP9
    FFV1 --> VkFFV1
    ProRes --> VkProRes
    DPX --> VkDPX
    APV --> VkAPV
    
    VkH264 --> VkDecodeCtx
    VkHEVC --> VkDecodeCtx
    VkAV1 --> VkDecodeCtx
    VkVP9 --> VkDecodeCtx
    VkFFV1 --> VkDecodeCtx
    VkProRes --> VkDecodeCtx
    VkDPX --> VkDecodeCtx
    VkAPV --> VkDecodeCtx
    
    VkDecodeCtx --> VkDecodeShared
    VkDecodeShared --> VkContext
    VkDecodeCtx --> VkExecPool
```

*Diagram 1: Bridging codec modules (`h264dec.c`, `vulkan_ffv1.c`, etc.) to Vulkan hwaccel descriptors (`ff_vk_dec_h264_desc`, etc.), managing execution via `FFVulkanDecodeContext`, `FFVulkanDecodeShared`, and `FFVkExecPool`.*

Sources: [libavcodec/vulkan_decode.c:35-92](), [libavcodec/vulkan_decode.h:29-71](), [libavutil/hwcontext_vulkan.c:1-223]()

---

## Core Data Structures

### Decode Contexts and Picture Management

```mermaid
classDiagram
    class FFVulkanDecodeShared {
        FFVulkanContext s
        FFVkVideoCommon common
        FFVkExecPool exec_pool
        VkVideoCapabilitiesKHR caps
    }
    
    class FFVulkanDecodeContext {
        AVBufferRef *session_params
        FFVulkanDecodeShared *shared_ctx
        int dedicated_dpb
        int external_fg
    }
    
    class FFVulkanDecodePicture {
        VkVideoReferenceSlotInfoKHR ref_slot
        VkVideoDecodeInfoKHR decode_info
        VkSemaphore sem
        size_t slices_size
        FFVkBuffer *slice_data_buf
        FFVkBuffer *slice_state
        FFVkBuffer *slice_feedback_buf
    }
    
    FFVulkanDecodeContext --> FFVulkanDecodeShared : "references"
    FFVulkanDecodePicture --> FFVulkanDecodeContext : "allocated for frame"
```

- **`FFVulkanDecodeShared`**: Holds global per-device Vulkan resources, video capabilities, and execution pools.
- **`FFVulkanDecodeContext`**: Per-thread/codec instance context tracking decode session parameters, shared context pointer, and frame management flags (`dedicated_dpb`) [libavcodec/vulkan_decode.h:38-75]().
- **`FFVulkanDecodePicture`**: Encapsulates per-frame Vulkan resources: reference slots identifying DPB images, decode info structs, semaphores, and slice buffers [libavcodec/vulkan_decode.h:76-106]().

Sources: [libavcodec/vulkan_decode.h:38-106](), [libavcodec/vulkan_decode.c:143-156]()

---

## DPB and Reference Management

### Reference Picture (DPB) Handling

The Vulkan Video API mandates explicit reference picture management using `VkVideoReferenceSlotInfoKHR`. FFmpeg encapsulates this in `FFVulkanDecodePicture`:
- **Layered DPB**: When supported by hardware and enabled (`common.layered_dpb`), multiple reference frames are layered in a single image, indexed by layer in reference slots [libavcodec/vulkan_decode.c:200-225]().
- **Dedicated DPB**: Where hardware requirements dictate, each reference frame is bound to a separate image view (`dedicated_dpb`) [libavcodec/vulkan_decode.c:152-152]().

### Preparing Vulkan Frame for Decode

The function `ff_vk_decode_prepare_frame()` initializes the Vulkan decode picture, allocating image views for DPB and setting up video decode info structures [libavcodec/vulkan_decode.c:179-200]().

Sources: [libavcodec/vulkan_decode.c:164-225](), [libavcodec/vulkan_decode.h:76-106]()

---

## Codec-Specific Implementations

### H.264, HEVC, AV1, and VP9

- **H.264/HEVC**: Described by `ff_vk_dec_h264_desc` and `ff_vk_dec_hevc_desc` [libavcodec/vulkan_decode.c:36-41](). Parameter sets are translated into `StdVideoH264*` / `StdVideoH265*` structures.
- **AV1**: Uses `ff_vk_dec_av1_desc` [libavcodec/vulkan_decode.c:45-47]() and structures like `StdVideoAV1Quantization` and `StdVideoAV1LoopFilter`.
- **VP9**: Uses `ff_vk_dec_vp9_desc` [libavcodec/vulkan_decode.c:42-44]() and manages slot allocation via `frame_id_alloc_mask` [libavcodec/vulkan_vp9.c:105-200]().

Sources: [libavcodec/vulkan_decode.c:35-47](), [libavcodec/vulkan_hevc.c:78-181](), [libavcodec/vulkan_av1.c:37-140](), [libavcodec/vulkan_vp9.c:91-200]()

---

### Compute-Based Decoders (FFV1, ProRes RAW, DPX, APV)

Unlike hardware video decode queues, these codecs use compute shaders executing on `VK_QUEUE_COMPUTE_BIT`:
- **FFV1**: Defined by `ff_vk_dec_ffv1_desc` [libavcodec/vulkan_ffv1.c:63-66](). `vk_ffv1_start_frame()` maps input bitstream data [libavcodec/vulkan_ffv1.c:102-156](), and compute pipelines (`ff_ffv1_dec_comp_spv_data`, etc.) execute symbol decoding and state updates [libavcodec/vulkan_ffv1.c:30-100]().
- **ProRes RAW & ProRes**: Described by `ff_vk_dec_prores_raw_desc` and `ff_vk_dec_prores_desc` [libavcodec/vulkan_prores.c:31-34](); dispatches VLD and IDCT compute shaders [libavcodec/vulkan_prores.c:25-30]().
- **DPX**: Uses `ff_vk_dec_dpx_desc` [libavcodec/vulkan_decode.c:57-59](); dispatches unpack or copy compute shaders [libavcodec/vulkan/Makefile:51-52]().
- **APV**: Uses `ff_vk_dec_apv_desc` [libavcodec/vulkan_decode.c:60-62](); dispatches decode and IDCT compute shaders [libavcodec/vulkan/Makefile:4-5]().

Sources: [libavcodec/vulkan_decode.c:48-62](), [libavcodec/vulkan_ffv1.c:63-100](), [libavcodec/vulkan_prores.c:19-54](), [libavcodec/vulkan/Makefile:1-52]()

---

## Execution Flow

```mermaid
sequenceDiagram
    participant Codec as "h264dec.c / ffv1.c"
    participant DecCtx as "ff_vk_decode_prepare_frame"
    participant VkExec as "ff_vk_exec_pool"
    participant GPU as "VkQueue / vkCmdDecodeVideoKHR"
    
    Codec->>DecCtx: "ff_vk_decode_prepare_frame()"
    DecCtx->>VkExec: "ff_vk_get_pooled_buffer()"
    Codec->>GPU: "vkCmdBeginVideoCodingKHR()"
    Codec->>GPU: "vkCmdDecodeVideoKHR() / compute dispatch"
    Codec->>GPU: "vkCmdEndVideoCodingKHR()"
    GPU-->>Codec: "Semaphore signal (completion)"
```

*Diagram 2: Execution sequence showing entry points like `ff_vk_decode_prepare_frame()` and Vulkan command buffer recording for video decode or compute shaders.*

Sources: [libavcodec/vulkan_decode.c:179-220](), [libavcodec/vulkan_ffv1.c:102-179]()

---

## Session and Parameter Management

- **`VkVideoSessionParametersKHR`**: Represents decoded parameter sets. Stored in `FFVulkanDecodeContext->session_params` [libavcodec/vulkan_decode.h:54-56]().
- **Parameter Invalidation**: Triggered via `ff_vk_params_invalidate()` when bitstream configuration changes [libavcodec/vulkan_decode.c:158-162]().
- **Pixel Format Mapping**: Handled via `vulkan_video.c` utilities like `ff_vk_pix_fmt_from_vkfmt()` and `ff_vk_subsampling_from_av_desc()` [libavcodec/vulkan_video.c:99-126]().

Sources: [libavcodec/vulkan_decode.c:158-162](), [libavcodec/vulkan_decode.h:54-56](), [libavcodec/vulkan_video.c:99-126]()

---

## Summary

FFmpeg's Vulkan video decoding implementation merges Vulkan's hardware video decode queues and custom compute shader pipelines to provide accelerated decoding across standard and specialized codecs. Through structured descriptors (`FFVulkanDecodeDescriptor`) and robust frame/reference management (`FFVulkanDecodePicture`), it achieves efficient GPU execution and synchronization.

Sources: [libavcodec/vulkan_decode.c:35-92](), [libavcodec/vulkan_decode.h:76-106]()

---

