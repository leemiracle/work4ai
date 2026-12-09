<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Vulkan Video Encoding · fetched 2026-12-09 -->

# Vulkan Video Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/apv_encode_vulkan.c](libavcodec/apv_encode_vulkan.c)
- [libavcodec/hw_base_encode.c](libavcodec/hw_base_encode.c)
- [libavcodec/proresenc_kostya_vulkan.c](libavcodec/proresenc_kostya_vulkan.c)
- [libavcodec/vaapi_encode.c](libavcodec/vaapi_encode.c)
- [libavcodec/vaapi_encode.h](libavcodec/vaapi_encode.h)
- [libavcodec/vaapi_encode_av1.c](libavcodec/vaapi_encode_av1.c)
- [libavcodec/vaapi_encode_h264.c](libavcodec/vaapi_encode_h264.c)
- [libavcodec/vaapi_encode_h265.c](libavcodec/vaapi_encode_h265.c)
- [libavcodec/vaapi_encode_vp8.c](libavcodec/vaapi_encode_vp8.c)
- [libavcodec/vaapi_encode_vp9.c](libavcodec/vaapi_encode_vp9.c)
- [libavcodec/vorbisenc.c](libavcodec/vorbisenc.c)
- [libavcodec/vulkan/apv_encode_dct.comp.glsl](libavcodec/vulkan/apv_encode_dct.comp.glsl)
- [libavcodec/vulkan/apv_encode_tiles.comp.glsl](libavcodec/vulkan/apv_encode_tiles.comp.glsl)
- [libavcodec/vulkan/ffv1_dec_reset.comp.glsl](libavcodec/vulkan/ffv1_dec_reset.comp.glsl)
- [libavcodec/vulkan/ffv1_dec_rgb.comp.glsl](libavcodec/vulkan/ffv1_dec_rgb.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_rct_search.comp.glsl](libavcodec/vulkan/ffv1_enc_rct_search.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_reset.comp.glsl](libavcodec/vulkan/ffv1_enc_reset.comp.glsl)
- [libavcodec/vulkan/prores_ks_alpha_data.comp.glsl](libavcodec/vulkan/prores_ks_alpha_data.comp.glsl)
- [libavcodec/vulkan/prores_ks_encode_slice.comp.glsl](libavcodec/vulkan/prores_ks_encode_slice.comp.glsl)
- [libavcodec/vulkan/prores_ks_estimate_slice.comp.glsl](libavcodec/vulkan/prores_ks_estimate_slice.comp.glsl)
- [libavcodec/vulkan/prores_ks_slice_data.comp.glsl](libavcodec/vulkan/prores_ks_slice_data.comp.glsl)
- [libavcodec/vulkan/prores_ks_trellis_node.comp.glsl](libavcodec/vulkan/prores_ks_trellis_node.comp.glsl)
- [libavcodec/vulkan/seg_gather.comp.glsl](libavcodec/vulkan/seg_gather.comp.glsl)
- [libavcodec/vulkan_encode.h](libavcodec/vulkan_encode.h)
- [libavcodec/vulkan_encode_av1.c](libavcodec/vulkan_encode_av1.c)
- [libavcodec/vulkan_encode_h264.c](libavcodec/vulkan_encode_h264.c)
- [libavcodec/vulkan_encode_h265.c](libavcodec/vulkan_encode_h265.c)
- [libavfilter/af_arnndn.c](libavfilter/af_arnndn.c)
- [libavfilter/af_astats.c](libavfilter/af_astats.c)
- [libavfilter/af_silencedetect.c](libavfilter/af_silencedetect.c)
- [libavfilter/vf_libopencv.c](libavfilter/vf_libopencv.c)
- [libavfilter/vf_pixdesctest.c](libavfilter/vf_pixdesctest.c)

</details>



This page documents the implementation of Vulkan-based video encoding within FFmpeg. It covers hardware-accelerated encoders for H.264, H.265, and AV1 using Vulkan Video extensions, as well as compute-shader-based encoders for FFV1, ProRes KS, and APV. The integration with FFmpeg's `hw_base_encode` framework, the data flow for encode operations, rate control mechanisms, and session parameter handling are explained with detailed code references.

Sources: [libavcodec/vulkan_encode.h](), [libavcodec/hw_base_encode.h]()

## Overview of Vulkan Encoding Architecture

FFmpeg leverages Vulkan's modern GPU capabilities for video encoding via a layered architecture:

- **Vulkan Context Management**: Uses `FFVulkanContext` to handle Vulkan device, queue, and memory management [libavutil/vulkan.h]().
- **Vulkan Video Session Management**: `FFVkVideoCommon` manages Vulkan video sessions including reference picture buffers (DPB) and encode session-related state [libavcodec/vulkan_video.h]().
- **Common Hardware Encoding Framework**: `hw_base_encode` [libavcodec/hw_base_encode.h]() provides a unified interface for managing encoder lifecycle, pictures (I/P/B), reference frames, and DPBs, abstracting hardware-specific details.
- **Codec-Specific Vulkan Encode Implementations**: Separate implementations exist for H.264, H.265, and AV1 hardware-accelerated encoding, located in `libavcodec/vulkan_encode_h264.c`, `libavcodec/vulkan_encode_h265.c`, and `libavcodec/vulkan_encode_av1.c`.
- **Compute Shader Encoders**: For lossless and specialized codecs such as FFV1, ProRes KS, and APV, FFmpeg uses Vulkan compute shaders to perform encoding processing on the GPU.

### Vulkan Format Mapping

A critical part of Vulkan encoding is the mapping between FFmpeg pixel formats and Vulkan pixel formats. This ensures video frames residing in CPU memory (`AVPixelFormat`) can be correctly interpreted and handled by Vulkan (`VkFormat`). The mapping is defined in the source file `libavcodec/vulkan_video.c`.

Mapping examples include:

| FFmpeg Pixel Format       | Vulkan VkFormat                                        |
|--------------------------|-------------------------------------------------------|
| `AV_PIX_FMT_GRAY8`        | `VK_FORMAT_R8_UNORM`                                  |
| `AV_PIX_FMT_NV12`         | `VK_FORMAT_G8_B8R8_2PLANE_420_UNORM`                  |
| `AV_PIX_FMT_YUV420P`      | `VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM`                  |
| `AV_PIX_FMT_BGRA`         | `VK_FORMAT_B8G8R8A8_UNORM`                             |
| `AV_PIX_FMT_P010`         | `VK_FORMAT_G10X6_B10X6R10X6_2PLANE_420_UNORM_3PACK16` |

Title: Vulkan Format Mapping Flow
```mermaid
graph TD
    AV_PIX_FMT_GRAY8["AV_PIX_FMT_GRAY8"] --> VK_FORMAT_R8_UNORM["VK_FORMAT_R8_UNORM"]
    AV_PIX_FMT_NV12["AV_PIX_FMT_NV12"] --> VK_FORMAT_G8_B8R8_2PLANE_420_UNORM["VK_FORMAT_G8_B8R8_2PLANE_420_UNORM"]
    AV_PIX_FMT_YUV420P["AV_PIX_FMT_YUV420P"] --> VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM["VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM"]
    AV_PIX_FMT_BGRA["AV_PIX_FMT_BGRA"] --> VK_FORMAT_B8G8R8A8_UNORM["VK_FORMAT_B8G8R8A8_UNORM"]
    AV_PIX_FMT_P010["AV_PIX_FMT_P010"] --> VK_FORMAT_G10X6_B10X6R10X6_2PLANE_420_UNORM_3PACK16["VK_FORMAT_G10X6_B10X6R10X6_2PLANE_420_UNORM_3PACK16"]
```

Sources: [libavcodec/vulkan_video.c:27-98]()

## Hardware-Accelerated Video Encoders (H.264, H.265, AV1)

Vulkan hardware encoders in FFmpeg implement GPU-accelerated video encoding for popular codecs (H.264, H.265, AV1) by interfacing with Vulkan Video extensions and integrating with `hw_base_encode`.

### Common Architecture and Data Flow

The architecture consists of the following layers:
- `AVCodecContext`: The main codec context from FFmpeg.
- `FFVulkanEncodeContext`: Holds Vulkan-specific encoding context and shared state.
- `FFHWBaseEncodeContext`: The hardware encoding base context managing picture lifecycle, reference frames, and hardware resources.
- Vulkan Video Session (`FFVkVideoCommon`): Manages Vulkan video encode session and DPB.
- Vulkan Device Context (`FFVulkanContext`): Manages the Vulkan logical device, queues, and memory.

Sources: [libavcodec/vulkan_encode.h](), [libavcodec/hw_base_encode.h](), [libavcodec/vulkan_video.h]()

### H.264 Vulkan Encoder

Implemented in `libavcodec/vulkan_encode_h264.c`.

- Uses `FFVulkanEncodeDescriptor` struct defining codec ID `AV_CODEC_ID_H264` and Vulkan encode extension properties [libavcodec/vulkan_encode_h264.c:43-51]().
- `VulkanEncodeH264Context` contains the common Vulkan encoder context, H.264-specific bitstream units structure (`FFHWBaseEncodeH264`), and rate control options (`FFHWBaseEncodeH264Opts`) [libavcodec/vulkan_encode_h264.c:88-115]().
- `VulkanEncodeH264Picture` stores per-frame encode info such as frame number, slice types, IDR picture ID, and Vulkan H.264 encode structures [libavcodec/vulkan_encode_h264.c:59-86]().
- Rate control is initialized in `init_pic_rc`, which fills Vulkan rate control structs, adapting them from FFmpeg `AVCodecContext` bitrate, qmin/qmax [libavcodec/vulkan_encode_h264.c:117-160]().
- Picture update on encoding dispatch is done by `vk_enc_h264_update_pic_info`, which computes the correct Vulkan picture info based on frame type and reference lists [libavcodec/vulkan_encode_h264.c:162-188]().

Sources: [libavcodec/vulkan_encode_h264.c]()

### H.265 Vulkan Encoder

Implemented in `libavcodec/vulkan_encode_h265.c`.

- Defines `FFVulkanEncodeDescriptor` with codec ID `AV_CODEC_ID_H265` and Vulkan H.265 encoding extension [libavcodec/vulkan_encode_h265.c:41-49]().
- `VulkanEncodeH265Context` stores the common Vulkan encode context, H.265 bitstream units (`FFHWBaseEncodeH265`), and rate control options [libavcodec/vulkan_encode_h265.c:80-109]().
- `VulkanEncodeH265Picture` holds per-picture H.265 encoding parameters [libavcodec/vulkan_encode_h265.c:51-78]().
- Rate control setup is handled by `init_pic_rc`, mapping FFmpeg rate control settings (`bit_rate`, `qmin`, `qmax`) to Vulkan encode structures [libavcodec/vulkan_encode_h265.c:111-154]().
- Picture information update occurs in `vk_enc_h265_update_pic_info`, setting Vulkan picture/slice types and references based on frame type [libavcodec/vulkan_encode_h265.c:156-185]().

Sources: [libavcodec/vulkan_encode_h265.c]()

### AV1 Vulkan Encoder

Implemented in `libavcodec/vulkan_encode_av1.c`.

- Uses `FFVulkanEncodeDescriptor` for codec ID `AV_CODEC_ID_AV1` and Vulkan AV1 encode extension [libavcodec/vulkan_encode_av1.c:32-40]().
- `VulkanEncodeAV1Context` manages the common Vulkan encoder context, `CodedBitstreamContext`, codec capabilities, tile layout, quantization data, and HRD buffer fullness parameters [libavcodec/vulkan_encode_av1.c:73-106]().
- `VulkanEncodeAV1Picture` stores per-picture AV1 encoding settings including tile info, quantization, loop filter, segmentation, and Vulkan Video encode structures [libavcodec/vulkan_encode_av1.c:47-71]().
- Rate control is handled by `init_pic_rc`, adapting FFmpeg bitrate control to Vulkan AV1 rate control params [libavcodec/vulkan_encode_av1.c:108-160]().
- Picture parameter initialization is handled via `init_pic_params`, setting up tile and reference frame slots [libavcodec/vulkan_encode_av1.c:177-193]().

Sources: [libavcodec/vulkan_encode_av1.c]()

### Rate Control and Session Parameters

All hardware Vulkan encoders configure rate control via Vulkan API structures such as `VkVideoEncodeRateControlInfoKHR` and codec-specific extensions (`VkVideoEncodeH264RateControlInfoKHR`, `VkVideoEncodeH265RateControlInfoKHR`, `VkVideoEncodeAV1RateControlInfoKHR`). These include parameters:
- Rate control mode (e.g., CQP, CBR, VBR).
- GOP size (`gopFrameCount`).
- IDR period for keyframes.
- Number of consecutive B frames.
- HRD buffer size and initial buffer fullness (in ms).
- Minimum and maximum quantization parameters.

Sources: [libavcodec/vulkan_encode_h264.c:125-157](), [libavcodec/vulkan_encode_h265.c:119-150](), [libavcodec/vulkan_encode_av1.c:125-157]()

## Compute Shader Encoders (FFV1, ProRes KS, APV)

For codecs without dedicated Vulkan video encode extensions, FFmpeg implements encoding using Vulkan compute shaders. This approach takes advantage of GPU parallelism to accelerate discrete transforms, quantization, and entropy coding.

### FFV1 Encoder with Vulkan

Uses Vulkan compute shaders for transform and encoding stages. The shader `libavcodec/vulkan/ffv1_enc_rct_search.comp.glsl` performs the color transform coefficient search, leveraging subgroup arithmetic and synchronization [libavcodec/vulkan/ffv1_enc_rct_search.comp.glsl:1-176](). It iterates over candidate RCT coefficients, computing prediction errors with shared memory, and uses atomic operations and subgroup voting to identify the best transform parameters per slice.

Sources: [libavcodec/vulkan/ffv1_enc_rct_search.comp.glsl]()

### ProRes KS Encoder (Kostya)

Implemented in `libavcodec/proresenc_kostya_vulkan.c`.

- `ProresVulkanContext`: Main Vulkan encode context holding device context, queues, buffers, and shader pipelines for alpha data, slice data, estimation, encoding, and trellis optimization [libavcodec/proresenc_kostya_vulkan.c:95-125]().
- `VulkanEncodeProresFrameData`: Holds buffers like `out_data_ref`, `slice_sizes_ref`, and `gathered_ref` used across compute dispatches [libavcodec/proresenc_kostya_vulkan.c:80-93]().
- Compute Shaders: `prores_ks_estimate_slice.comp.glsl` estimates bits and distortion for VLC coding of DC and AC coefficients [libavcodec/vulkan/prores_ks_estimate_slice.comp.glsl:1-196](), while `prores_ks_encode_slice.comp.glsl` performs the VLC encoding of slice coefficients [libavcodec/vulkan/prores_ks_encode_slice.comp.glsl:1-188](). Trellis optimization runs via `prores_ks_trellis_node.comp.glsl` [libavcodec/vulkan/prores_ks_trellis_node.comp.glsl:1-139]().

Sources: [libavcodec/proresenc_kostya_vulkan.c](), [libavcodec/vulkan/prores_ks_estimate_slice.comp.glsl](), [libavcodec/vulkan/prores_ks_encode_slice.comp.glsl](), [libavcodec/vulkan/prores_ks_trellis_node.comp.glsl]()

### APV (Adaptive Picture Vector) Encoder

Implemented in `libavcodec/apv_encode_vulkan.c`.

- `VulkanEncodeAPVContext`: Manages Vulkan context, device queues, shader programs for DCT transform, entropy encoding, compaction, encode loop, and buffer pools [libavcodec/apv_encode_vulkan.c:85-151]().
- `DCTPushData` and `EntropyPushData`: Define push constants for frame dimensions, tile counts, and bytestream addresses [libavcodec/apv_encode_vulkan.c:49-70]().
- Quantization Matrix: `apv_qmatrix_value` supplies quantization weights, supporting flat or HEVC-derived scaling lists [libavcodec/apv_encode_vulkan.c:182-186]().

Sources: [libavcodec/apv_encode_vulkan.c]()

---

# Summary Diagrams

## High-Level Code Entity Mapping for Vulkan Encoding

This diagram bridges natural language concepts to actual code structures and types defined across `libavcodec` and `libavutil`:

Title: Code Entity Mapping for Vulkan Encoding
```mermaid
graph TD
    AVCodecContext["AVCodecContext"] --> FFVulkanEncodeContext["FFVulkanEncodeContext (libavcodec/vulkan_encode.h)"]
    FFVulkanEncodeContext --> FFHWBaseEncodeContext["FFHWBaseEncodeContext (libavcodec/hw_base_encode.h)"]
    FFHWBaseEncodeContext --> VulkanEncodeH264Context["VulkanEncodeH264Context (vulkan_encode_h264.c)"]
    FFHWBaseEncodeContext --> VulkanEncodeH265Context["VulkanEncodeH265Context (vulkan_encode_h265.c)"]
    FFHWBaseEncodeContext --> VulkanEncodeAV1Context["VulkanEncodeAV1Context (vulkan_encode_av1.c)"]

    FFVulkanEncodeContext --> ProresVulkanContext["ProresVulkanContext (proresenc_kostya_vulkan.c)"]
    FFVulkanEncodeContext --> VulkanEncodeAPVContext["VulkanEncodeAPVContext (apv_encode_vulkan.c)"]
```

Sources: [libavcodec/vulkan_encode.h](), [libavcodec/hw_base_encode.h](), [libavcodec/vulkan_encode_h264.c](), [libavcodec/vulkan_encode_h265.c](), [libavcodec/vulkan_encode_av1.c](), [libavcodec/proresenc_kostya_vulkan.c](), [libavcodec/apv_encode_vulkan.c]()

## Vulkan Video Encoding Data Flow for Hardware Encode

Title: Hardware Encode Data Flow
```mermaid
flowchart TD
    InputAVFrame["AVFrame Input"] --> PictureManagement["hw_base_encode Picture Management"]
    PictureManagement --> PictureInfo["Codec-Specific Picture Info"]
    PictureInfo --> RateControlSetup["init_pic_rc Rate Control Setup"]
    RateControlSetup --> VulkanEncodeInfo["VkVideoEncodeInfoKHR Construction"]
    VulkanEncodeInfo --> CommandBufferSubmit["Vulkan Command Buffer Submission"]
    CommandBufferSubmit --> EncodedPacket["AVPacket Output"]
```

Sources: [libavcodec/hw_base_encode.h](), [libavcodec/vulkan_encode_h264.c](), [libavcodec/vulkan_encode_h265.c](), [libavcodec/vulkan_encode_av1.c]()

---

