<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page FFV1 Lossless Codec · fetched 2026-12-09 -->

# FFV1 Lossless Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/ffv1.c](libavcodec/ffv1.c)
- [libavcodec/ffv1.h](libavcodec/ffv1.h)
- [libavcodec/ffv1_parse.c](libavcodec/ffv1_parse.c)
- [libavcodec/ffv1_vulkan.c](libavcodec/ffv1_vulkan.c)
- [libavcodec/ffv1_vulkan.h](libavcodec/ffv1_vulkan.h)
- [libavcodec/ffv1dec.c](libavcodec/ffv1dec.c)
- [libavcodec/ffv1dec_template.c](libavcodec/ffv1dec_template.c)
- [libavcodec/ffv1enc.c](libavcodec/ffv1enc.c)
- [libavcodec/ffv1enc_template.c](libavcodec/ffv1enc_template.c)
- [libavcodec/ffv1enc_vulkan.c](libavcodec/ffv1enc_vulkan.c)
- [libavcodec/golomb.h](libavcodec/golomb.h)
- [libavcodec/vulkan/Makefile](libavcodec/vulkan/Makefile)
- [libavcodec/vulkan/ffv1_common.glsl](libavcodec/vulkan/ffv1_common.glsl)
- [libavcodec/vulkan/ffv1_dec.comp.glsl](libavcodec/vulkan/ffv1_dec.comp.glsl)
- [libavcodec/vulkan/ffv1_dec_setup.comp.glsl](libavcodec/vulkan/ffv1_dec_setup.comp.glsl)
- [libavcodec/vulkan/ffv1_enc.comp.glsl](libavcodec/vulkan/ffv1_enc.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_rgb_float_golomb.comp.glsl](libavcodec/vulkan/ffv1_enc_rgb_float_golomb.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_setup.comp.glsl](libavcodec/vulkan/ffv1_enc_setup.comp.glsl)
- [libavcodec/vulkan/ffv1_enc_sort32.comp.glsl](libavcodec/vulkan/ffv1_enc_sort32.comp.glsl)
- [libavcodec/vulkan/rangecoder.glsl](libavcodec/vulkan/rangecoder.glsl)
- [libavcodec/vulkan/rangecoder_subgroup.glsl](libavcodec/vulkan/rangecoder_subgroup.glsl)
- [libavcodec/vulkan_ffv1.c](libavcodec/vulkan_ffv1.c)
- [tests/Makefile](tests/Makefile)
- [tests/fate/ffv1.mak](tests/fate/ffv1.mak)
- [tests/ref/fate/ffv1-float32-slices](tests/ref/fate/ffv1-float32-slices)
- [tests/ref/fate/ffv1-golomb-float32-1bit](tests/ref/fate/ffv1-golomb-float32-1bit)
- [tests/ref/fate/ffv1-golomb-float32-26bit](tests/ref/fate/ffv1-golomb-float32-26bit)

</details>



## Purpose and Scope

FFV1 is a lossless intra-frame video codec specifically designed for archival, preservation, and efficient lossless compression of video data. This page provides an in-depth technical documentation of the FFV1 encoder and decoder implementation within FFmpeg, emphasizing the following:

- The codec’s core data structures and configuration parameters, including `FFV1Context`, `FFV1SliceContext`, and `PlaneContext`.
- Entropy coding mechanisms, comparing range coding and Golomb-Rice VLC coding.
- Quantization tables and context modeling for predictive coding.
- Slice-based parallelism to optimize encoding and decoding throughput.
- Reversible Color Transform (RCT) support for RGB formats.
- Handling of multiple bitstream versions with flexible header parsing.
- Support for floating-point pixel formats via remapping.
- GPU acceleration via Vulkan compute shaders (`libavcodec/vulkan/ffv1_enc.comp.glsl`, `libavcodec/vulkan/ffv1_dec.comp.glsl`) for enhanced performance.

This serves as a leaf page dedicated to the codec implementation (`libavcodec/ffv1*.c` and `.h`) suitable for developers aiming to understand or contribute to FFV1 codec support.

Sources: [libavcodec/ffv1.h:1-222](), [libavcodec/ffv1enc.c:1-135](), [libavcodec/ffv1dec.c:1-200](), [libavcodec/ffv1.c:1-211](), [libavcodec/ffv1enc_template.c:1-195](), [libavcodec/ffv1dec_template.c:1-195](), [libavcodec/ffv1_parse.c:1-189]()  

---

## Core Architecture

### Primary Data Structures

FFV1’s architecture centers around three core data structures defined in `libavcodec/ffv1.h`. 

Diagram Title: Core Architectural Data Structures in FFV1
```mermaid
graph TB
    subgraph "Natural Language Space"
        GlobalContext["Global Codec Configuration"]
        SliceContext["Slice Processing Partition"]
        PlaneCtx["Entropy Context Model"]
    end

    subgraph "Code Entity Space"
        FFV1Context["FFV1Context\nlibavcodec/ffv1.h:122"]
        FFV1SliceContext["FFV1SliceContext\nlibavcodec/ffv1.h:73"]
        PlaneContext["PlaneContext\nlibavcodec/ffv1.h:64"]
    end

    GlobalContext --> FFV1Context
    SliceContext --> FFV1SliceContext
    PlaneCtx --> PlaneContext

    FFV1Context -->|contains| FFV1SliceContext
    FFV1SliceContext -->|contains array of| PlaneContext
    
    FFV1Context --> version["version, micro_version, combined_version"]
    FFV1Context --> dim["width, height, plane_count"]
    FFV1Context --> slices_ptr["slices: FFV1SliceContext*"]

    FFV1SliceContext --> geom["slice_x, slice_y, slice_width, slice_height"]
    FFV1SliceContext --> buffers["sample_buffer, sample_buffer32"]
    FFV1SliceContext --> coders["RangeCoder c, PutBitContext pb"]

    PlaneContext --> quant["quant_table_index, context_count"]
    PlaneContext --> states["state[][CONTEXT_SIZE] or VlcState*"]
```
Sources: [libavcodec/ffv1.h:64-193](), [libavcodec/ffv1.c:40-211]()

---

## Entropy Coding System

FFV1 supports two entropy coding modes selectable via `FFV1Context.ac`:

- **Range Coding** (`AC_RANGE_DEFAULT_TAB=1`, `AC_RANGE_CUSTOM_TAB=2`): Adaptive arithmetic coding with per-context probability states.
- **Golomb-Rice VLC Coding** (`AC_GOLOMB_RICE=0`): Adaptively parameterized Golomb-Rice variable-length codes.

### Range Coding (`ac` = 1 or 2)

- Uses 256-entry state arrays of 32 bytes (`CONTEXT_SIZE`) per context to model symbol probabilities.
- Encoding calls `put_symbol_inline()` in `libavcodec/ffv1enc_template.c`, which progressively encodes bits using the range coder (`RangeCoder`) with renormalization.
- Decoding uses `get_symbol_inline()` in `libavcodec/ffv1dec_template.c`, reading bits to reconstruct symbols.
- States evolve based on `state_transition[]` tables reflecting bitstream versions.

### Golomb-Rice Coding (`ac` = 0)

- Uses `VlcState`, which holds `error_sum`, `drift`, `bias`, and `count` to adaptively estimate parameter `k` for Golomb-Rice codes dynamically.
- `put_vlc_symbol()` writes values using unary length coding plus binary remainder.
- Decoding counterpart `get_vlc_symbol()` (`libavcodec/ffv1dec.c`) performs signed Rice decoding and updates context adaptively.

Sources: [libavcodec/ffv1.h:57-62,147](), [libavcodec/ffv1enc_template.c:59-134](), [libavcodec/ffv1dec_template.c:79-140](), [libavcodec/ffv1dec.c:48-76](), [libavcodec/ffv1_parse.c:100-112]()  

---

## Quantization and Context Modeling

FFV1 uses quantization tables and spatial predictors to exploit pixel value correlations:

- Up to 8 quantization tables (`quant_tables[MAX_QUANT_TABLES][MAX_CONTEXT_INPUTS][256]`) [libavcodec/ffv1.h:148]().
- Context input count is up to 5 neighboring pixel differences (`MAX_CONTEXT_INPUTS`) [libavcodec/ffv1.h:50]().
- Quantization arrays (e.g., `quant5_10bit`, `quant9_10bit`) map differences to quantized context indices, defined in `libavcodec/ffv1enc.c` [libavcodec/ffv1enc.c:45-119]().
- Prediction uses a median edge predictor combining left, top, and top-left pixel values for residual computation.

Example predictive function (median of three) in `libavcodec/vulkan/ffv1_common.glsl`:

```c
int predict(int L, ivec2 top) {
    return mid_pred(L, L + top[1] - top[0], top[1]);
}
```

Sources: [libavcodec/ffv1enc.c:45-119](), [libavcodec/vulkan/ffv1_common.glsl:195-198]()  

---

## Slice-Based Parallelism

FFV1 divides frames into rectangular slices for parallel processing:

- Number of horizontal and vertical slices is set via `num_h_slices` and `num_v_slices` in `FFV1Context` [libavcodec/ffv1.h:176-177]().
- `FFV1Context.slices` is an array of `FFV1SliceContext` describing each slice’s boundaries and state buffers [libavcodec/ffv1.h:179]().
- `ff_slice_coord()` computes slice coordinates respecting chroma subsampling and alignment rules [libavcodec/ffv1.h:214]().
- Slice contexts manage buffers for prediction, entropy states, and remap tables independently.

Sources: [libavcodec/ffv1.h:177-179](), [libavcodec/ffv1.c:127-183]()  

---

## Reversible Color Transform (RCT)

FFV1 optionally applies a reversible color transform to RGB pixel data:

- Transforms RGB to a decorrelated color space preserving losslessness.
- Applied per-slice in encoding to decorrelate channels and reduce entropy.
- Slice context fields `slice_rct_by_coef` and `slice_rct_ry_coef` control specific coefficients [libavcodec/ffv1.h:85-86]().
- The decoder reverses the transform post entropy decoding.

Sources: [libavcodec/ffv1.h:85-86](), [libavcodec/ffv1enc_template.c:174-203]()  

---

## Multi-Version Bitstream Support

FFV1 bitstreams specify `version` and `micro_version` for feature and compatibility management:

- Version 2 through 4 are supported, where version 4 adds advanced features such as floating-point remapping [libavcodec/ffv1.h:127-128]().
- Slice coordinate computation differs based on version, with stricter alignment from version 3 onwards [libavcodec/vulkan/ffv1_common.glsl:136-143]().
- Backward compatibility is maintained through conditional logic and header parsing (`ff_ffv1_parse_header`) [libavcodec/ffv1.h:204]().

Sources: [libavcodec/ffv1.h:127-128](), [libavcodec/ffv1_parse.c:70-189](), [libavcodec/ffv1.c:133-140]()  

---

## Vulkan GPU Acceleration

To leverage modern GPU compute power, FFV1 supports Vulkan-based hardware acceleration via compute shaders (`libavcodec/vulkan/ffv1_enc.comp.glsl` and `libavcodec/vulkan/ffv1_dec.comp.glsl`).

Diagram Title: Vulkan GPU Acceleration Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        BitstreamInput["Encoded Bitstream Buffer"]
        HeaderSetup["GPU Header Parsing"]
        MainDecoder["Compute Shader Decoding"]
        ImageOutput["Decoded Vulkan Image Array"]
    end

    subgraph "Code Entity Space"
        SliceOffsetBuf["slice_offsets_buf\nlibavcodec/vulkan/ffv1_dec_setup.comp.glsl:34"]
        SetupComp["ffv1_dec_setup.comp.glsl\nlibavcodec/vulkan/ffv1_dec_setup.comp.glsl:157"]
        DecComp["ffv1_dec.comp.glsl\nlibavcodec/vulkan/ffv1_dec.comp.glsl:77"]
        DecImage["uimage2D dec[]\nlibavcodec/vulkan/ffv1_dec.comp.glsl:39"]
    end

    BitstreamInput --> SliceOffsetBuf
    SliceOffsetBuf --> SetupComp
    SetupComp --> HeaderSetup
    HeaderSetup --> DecComp
    MainDecoder --> DecComp
    DecComp --> DecImage
    DecImage --> ImageOutput
```
Sources: [libavcodec/vulkan/ffv1_dec_setup.comp.glsl:34-157](), [libavcodec/vulkan/ffv1_dec.comp.glsl:39-77](), [libavcodec/vulkan/Makefile:27-37]()

---

## Floating-Point and Remapping Support

### Motivation

FFV1 version 4 supports lossless encoding of floating-point pixel formats. Direct float entropy coding is inefficient; remapping offers a compact integral representation.

### Remapping Workflow

1. **Frequency Analysis**: The encoder scans all pixels to identify unique float values and constructs a `fltmap` representing a remapping table [libavcodec/ffv1enc_template.c:139-172]().
2. **Run-Length Encoding of Remap**: The remap table is encoded with runs of identical values using the range coder [libavcodec/vulkan/ffv1_enc_setup.comp.glsl:79-119]().
3. **Encoding Using Remap**: Pixels are replaced with remap indices for entropy coding.
4. **Decoding with Remap**: During decode, remap tables are reconstructed (`decode_remap` in `libavcodec/vulkan/ffv1_dec_setup.comp.glsl`), then used to translate indices back to floating-point values [libavcodec/ffv1dec.c:110-117]().

Sources: [libavcodec/ffv1enc_template.c:139-172](), [libavcodec/ffv1dec.c:110-117](), [libavcodec/vulkan/ffv1_dec_setup.comp.glsl:94-155](), [libavcodec/ffv1.h:111-115]()  

---

## Summary Diagram: FFV1 Codec System and Code Entities

Diagram Title: FFV1 System to Code Entities Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Encoder["Encoder Pipeline"]
        Decoder["Decoder Pipeline"]
        RangeCoderSys["Range Coder"]
        SliceSys["Slice Parallelism"]
        VulkanAccel["Vulkan GPU Acceleration"]
    end

    subgraph "Code Entity Space"
        FFV1Context["FFV1Context\nlibavcodec/ffv1.h:122"]
        FFV1SliceContext["FFV1SliceContext\nlibavcodec/ffv1.h:73"]
        enc_c["ffv1enc.c"]
        dec_c["ffv1dec.c"]
        vulkan_dec["ffv1_dec.comp.glsl"]
    end

    Encoder --> enc_c
    Decoder --> dec_c
    SliceSys --> FFV1SliceContext
    VulkanAccel --> vulkan_dec
    
    enc_c --> FFV1Context
    dec_c --> FFV1Context
    FFV1Context --> FFV1SliceContext
```
Sources: [libavcodec/ffv1.h:73-193](), [libavcodec/ffv1enc.c:1-45](), [libavcodec/ffv1dec.c:1-48](), [libavcodec/vulkan/ffv1_dec.comp.glsl:1-40]()

---

