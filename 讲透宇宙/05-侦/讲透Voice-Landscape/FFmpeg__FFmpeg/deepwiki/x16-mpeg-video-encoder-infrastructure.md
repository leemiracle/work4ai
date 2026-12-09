<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page MPEG Video Encoder Infrastructure · fetched 2026-12-09 -->

# MPEG Video Encoder Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/flvdec.c](libavcodec/flvdec.c)
- [libavcodec/flvenc.c](libavcodec/flvenc.c)
- [libavcodec/h261enc.c](libavcodec/h261enc.c)
- [libavcodec/h261enc.h](libavcodec/h261enc.h)
- [libavcodec/h263.h](libavcodec/h263.h)
- [libavcodec/h263dec.c](libavcodec/h263dec.c)
- [libavcodec/h263dec.h](libavcodec/h263dec.h)
- [libavcodec/h263enc.h](libavcodec/h263enc.h)
- [libavcodec/h264chroma.c](libavcodec/h264chroma.c)
- [libavcodec/h264chroma.h](libavcodec/h264chroma.h)
- [libavcodec/h264chroma_template.c](libavcodec/h264chroma_template.c)
- [libavcodec/intelh263dec.c](libavcodec/intelh263dec.c)
- [libavcodec/intrax8.c](libavcodec/intrax8.c)
- [libavcodec/intrax8.h](libavcodec/intrax8.h)
- [libavcodec/ituh263dec.c](libavcodec/ituh263dec.c)
- [libavcodec/ituh263enc.c](libavcodec/ituh263enc.c)
- [libavcodec/mips/wmv2dsp_init_mips.c](libavcodec/mips/wmv2dsp_init_mips.c)
- [libavcodec/mips/wmv2dsp_mips.h](libavcodec/mips/wmv2dsp_mips.h)
- [libavcodec/mjpegenc.c](libavcodec/mjpegenc.c)
- [libavcodec/mjpegenc.h](libavcodec/mjpegenc.h)
- [libavcodec/motion_est.c](libavcodec/motion_est.c)
- [libavcodec/motion_est.h](libavcodec/motion_est.h)
- [libavcodec/motion_est_template.c](libavcodec/motion_est_template.c)
- [libavcodec/mpeg12dec.c](libavcodec/mpeg12dec.c)
- [libavcodec/mpeg12enc.c](libavcodec/mpeg12enc.c)
- [libavcodec/mpeg12enc.h](libavcodec/mpeg12enc.h)
- [libavcodec/mpeg4videodec.c](libavcodec/mpeg4videodec.c)
- [libavcodec/mpeg4videodec.h](libavcodec/mpeg4videodec.h)
- [libavcodec/mpeg4videoenc.c](libavcodec/mpeg4videoenc.c)
- [libavcodec/mpeg4videoenc.h](libavcodec/mpeg4videoenc.h)
- [libavcodec/mpegvideo.c](libavcodec/mpegvideo.c)
- [libavcodec/mpegvideo.h](libavcodec/mpegvideo.h)
- [libavcodec/mpegvideo_dec.c](libavcodec/mpegvideo_dec.c)
- [libavcodec/mpegvideo_enc.c](libavcodec/mpegvideo_enc.c)
- [libavcodec/mpegvideo_motion.c](libavcodec/mpegvideo_motion.c)
- [libavcodec/mpegvideodec.h](libavcodec/mpegvideodec.h)
- [libavcodec/mpegvideoenc.h](libavcodec/mpegvideoenc.h)
- [libavcodec/msmpeg4data.c](libavcodec/msmpeg4data.c)
- [libavcodec/msmpeg4data.h](libavcodec/msmpeg4data.h)
- [libavcodec/msmpeg4dec.c](libavcodec/msmpeg4dec.c)
- [libavcodec/msmpeg4dec.h](libavcodec/msmpeg4dec.h)
- [libavcodec/msmpeg4enc.c](libavcodec/msmpeg4enc.c)
- [libavcodec/ratecontrol.c](libavcodec/ratecontrol.c)
- [libavcodec/ratecontrol.h](libavcodec/ratecontrol.h)
- [libavcodec/rv10.c](libavcodec/rv10.c)
- [libavcodec/rv10enc.c](libavcodec/rv10enc.c)
- [libavcodec/rv20enc.c](libavcodec/rv20enc.c)
- [libavcodec/rv40dsp.c](libavcodec/rv40dsp.c)
- [libavcodec/snowenc.c](libavcodec/snowenc.c)
- [libavcodec/speedhqenc.c](libavcodec/speedhqenc.c)
- [libavcodec/speedhqenc.h](libavcodec/speedhqenc.h)
- [libavcodec/svq1enc.c](libavcodec/svq1enc.c)
- [libavcodec/vaapi_mpeg4.c](libavcodec/vaapi_mpeg4.c)
- [libavcodec/vdpau_mpeg4.c](libavcodec/vdpau_mpeg4.c)
- [libavcodec/wmv2.h](libavcodec/wmv2.h)
- [libavcodec/wmv2dec.c](libavcodec/wmv2dec.c)
- [libavcodec/wmv2dec.h](libavcodec/wmv2dec.h)
- [libavcodec/wmv2dsp.c](libavcodec/wmv2dsp.c)
- [libavcodec/wmv2dsp.h](libavcodec/wmv2dsp.h)
- [libavcodec/wmv2enc.c](libavcodec/wmv2enc.c)
- [libavcodec/x86/h264_chromamc.asm](libavcodec/x86/h264_chromamc.asm)
- [libavcodec/x86/h264_chromamc_10bit.asm](libavcodec/x86/h264_chromamc_10bit.asm)
- [libavcodec/x86/h264chroma_init.c](libavcodec/x86/h264chroma_init.c)
- [libavcodec/x86/hpeldsp.asm](libavcodec/x86/hpeldsp.asm)
- [libavcodec/x86/hpeldsp.h](libavcodec/x86/hpeldsp.h)
- [libavcodec/x86/hpeldsp_init.c](libavcodec/x86/hpeldsp_init.c)
- [libavcodec/x86/rv40dsp.asm](libavcodec/x86/rv40dsp.asm)
- [libavcodec/x86/rv40dsp_init.c](libavcodec/x86/rv40dsp_init.c)
- [tests/checkasm/h264chroma.c](tests/checkasm/h264chroma.c)
- [tests/checkasm/rv40dsp.c](tests/checkasm/rv40dsp.c)

</details>



The MPEG video encoder infrastructure in FFmpeg provides a unified, DCT-based hybrid encoding framework supporting a variety of legacy and mainstream video codecs. It centralizes common tasks such as motion estimation, rate control, frame reordering, quantization, and bitstream construction. This enables reuse and consistent behavior across codec implementations including MPEG-1/2, MPEG-4, H.263, H.261, MJPEG, SpeedHQ, and MSMPEG4.

This documentation covers the core encoder contexts, their data flow, rate control, motion estimation, and codec-specific integration as seen in the primary implementation files and headers: `mpegvideo_enc.c`, `mpegvideo.h`, `mpegvideoenc.h`, alongside motion estimation in `motion_est.c`, rate control in `ratecontrol.c`, and the decoder files for MPEG-4/H.263/MSMPEG4 families which share relevant context structures.

---

## Infrastructure Overview

The encoding infrastructure is structured to separate the **generic encoding process** — including DCT transforms, motion estimation, and rate control — from the **codec-specific bitstream formatting** and syntax operations. Central to this design is the `MPVEncContext` struct [libavcodec/mpegvideoenc.h:46-47](), a specialization of the base `MpegEncContext` [libavcodec/mpegvideo.h:67-173](), which maintains state for encoding including quantization matrices, motion vector tables, and bitstream writing buffers.

**Key architectural points:**

- The **generic MPEG video encoder** implemented in `libavcodec/mpegvideo_enc.c` controls the core encoding pipeline, coordinating input frame handling, motion estimation, rate control, DCT and quantization, and macroblock-level bitstream emission.
- Codec-specific functionality is implemented by extending `MPVEncContext` with specialized contexts (e.g., `MPEG12EncContext` [libavcodec/mpeg12enc.c:76-98](), `Mpeg4EncContext` [libavcodec/mpeg4videoenc.c:76-80]()) that provide customized header writing, macroblock encoding, and quantization functions.
- The **rate control module** (`libavcodec/ratecontrol.c`) adjusts quantization parameters dynamically to meet target bitrate constraints and maintain video quality.
- The **motion estimation module** (`libavcodec/motion_est.c`) implements various motion search and sub-pixel refinement strategies abstracted via `MotionEstContext`.
- Decoders for MPEG-4 (`libavcodec/mpeg4videodec.c`), H.263 (`libavcodec/h263dec.c`), and MPEG-1/2 (`libavcodec/mpeg12dec.c`) share many of the context definitions facilitating cross-codec compatibility and state management.

### Supported Codec Integration

| Codec          | Encoder File                      | Output Format Enum                                      |
|----------------|---------------------------------|--------------------------------------------------------|
| MPEG-1/2       | `libavcodec/mpeg12enc.c`        | `FMT_MPEG1` [libavcodec/mpegvideo.h:54-56]()           |
| H.261          | `libavcodec/h261enc.c`          | `FMT_H261` [libavcodec/mpegvideo.h:56]()                |
| MPEG-4 / H.263 | `libavcodec/mpeg4videoenc.c` / `libavcodec/ituh263enc.c` | `FMT_H263` [libavcodec/mpegvideo.h:57]() |
| MJPEG          | `libavcodec/mjpegenc.c`         | `FMT_MJPEG` [libavcodec/mpegvideo.h:58]()              |
| SpeedHQ        | `libavcodec/speedhqenc.c`       | `FMT_SPEEDHQ` [libavcodec/mpegvideo.h:59]()            |

Sources: [libavcodec/mpegvideo_enc.c:1-32](), [libavcodec/mpegvideoenc.h:46-47](), [libavcodec/mpegvideo.h:54-60]()

---

### Diagram: Infrastructure to Codec Entity Mapping

```mermaid
flowchart LR
    subgraph GenericInfrastructure["libavcodec/mpegvideo_enc.c"]
        MPV_BASE["MPVEncContext"]
        PIPELINE["encode_picture"]
        ME["MotionEstContext"]
        RC["RateControlContext"]
    end

    subgraph CodecSpecifics["Codec Implementations"]
        MPEG12["MPEG12EncContext<br/>libavcodec/mpeg12enc.c"]
        MPEG4["Mpeg4EncContext<br/>libavcodec/mpeg4videoenc.c"]
        H263["H263EncContext<br/>libavcodec/ituh263enc.c"]
    end

    MPV_BASE -- "Specialized by" --> MPEG12
    MPV_BASE -- "Specialized by" --> MPEG4
    MPV_BASE -- "Specialized by" --> H263

    PIPELINE -- "Hooks" --> HDR_HOOK["encode_picture_header"]
    PIPELINE -- "Hooks" --> MB_HOOK["encode_mb"]

    HDR_HOOK -.->|"Implemented in"| MPEG12_HDR["mpeg1_encode_sequence_header"]
    MB_HOOK -.->|"Implemented in"| MPEG4_MB["mpeg4_encode_mb"]
```

Sources: [libavcodec/mpegvideoenc.h:46-187](), [libavcodec/mpeg4videoenc.c:76-85](), [libavcodec/mpeg12enc.c:76-98]()

---

## Core Data Structures

The encoder uses a layered set of context structures to organize encoding state and functionality:

| Structure           | Role                                                                                          | Defined In                     |
|---------------------|-----------------------------------------------------------------------------------------------|--------------------------------|
| `MpegEncContext`    | Base context holding picture buffers (`cur_pic`, `last_pic`), macroblock data, DSP contexts. | [libavcodec/mpegvideo.h:67-173]()     |
| `MPVEncContext`     | Extends `MpegEncContext` with encoding state: quantization, motion data, bitstream output.   | [libavcodec/mpegvideoenc.h:46-187]()  |
| `MPVMainEncContext` | Top-level context managing GOP order, input queues, frame reordering, multi-threading.        | [libavcodec/mpegvideoenc.h]() |

### `MpegEncContext` Highlights

- Holds picture dimensions, macroblock layout (`mb_width`, `mb_height`), and prediction info [libavcodec/mpegvideo.h:84-96]().
- Maintains DSP contexts for block operations (`BlockDSPContext`), half-pel/interpolation (`HpelDSPContext`), IDCT (`IDCTDSPContext`), and others [libavcodec/mpegvideo.h:157-162]().
- Stores pointers to `MPVWorkPicture` for current, last, and next frames [libavcodec/mpegvideo.h:120-132]().
- Contains scan tables (`ScanTable`) describing zig-zag patterns and permutations used for DCT coefficient ordering [libavcodec/mpegvideo.h:48-52]().

### `MPVEncContext` Core Members

- Quantization matrices (both normal 32-bit and SIMD-optimized 16-bit) for intra and inter blocks [libavcodec/mpegvideoenc.h:116-124]().
- Motion vector tables for P- and B-frames, supporting multiple motion types and bidirectional prediction [libavcodec/mpegvideoenc.h:83-91]().
- Rate-distortion optimization parameters (`lambda`, `lambda2`), used especially during trellis quantization [libavcodec/mpegvideoenc.h:52-53]().
- Bitstream output context (`PutBitContext pb`) that manages output bit packing [libavcodec/mpegvideoenc.h:50]().
- Function pointers such as `encode_mb` and `dct_quantize` for codec-specific macroblock encoding and quantization implementations [libavcodec/mpegvideoenc.h:183-186]().
- Embedded `MotionEstContext` for integrating motion search and cost evaluation [libavcodec/mpegvideoenc.h:78]().

### Data Flow and Buffer Management Diagram

```mermaid
graph TD
    INPUT["AVFrame"] -->|"Input Picture Buffer"| REORDER["MPVMainEncContext.input_picture"]
    REORDER -->|"B-frame Reordering"| READY["MPVMainEncContext.reordered_input_picture"]

    READY -->|"prepare_frame"| CUR["MpegEncContext.cur_pic"]

    subgraph MacroblockEncodeLoop["Macroblock Encoding Loop"]
        MB_ME["Motion Estimation<br/>ff_estimate_p_frame_motion"]
        MB_DCT["Forward DCT<br/>fdsp.fdct"]
        MB_QUANT["Quantization<br/>dct_quantize"]
        MB_BITSTREAM["Bitstream Encoding<br/>encode_mb"]
    end

    CUR --> MB_ME --> MB_DCT --> MB_QUANT --> MB_BITSTREAM
```

Sources: [libavcodec/mpegvideoenc.h:46-187](), [libavcodec/mpegvideo_enc.c:86-93](), [libavcodec/mpegvideo.h:120-132]()

---

## The Encoding Pipeline

### Entry Point: `encode_picture()`

`encode_picture()` implemented in `libavcodec/mpegvideo_enc.c` encapsulates the encoding of a single picture [libavcodec/mpegvideo_enc.c:86](). It manages:

1. **Frame queuing and reordering**
   - Incoming frames are queued into input structures.
   - If B-frames are enabled, frames are reordered for proper decode order.

2. **Rate control and quantizer setup**
   - The rate control context allocates bits and determines quantizer scales to meet bitrate targets.
   - Quantization scales (`qscale`) are adjusted dynamically per frame.

3. **Motion Estimation**
   - The motion vectors for P and B frames are found via estimation functions from the motion estimation module (`motion_est.c`).
   - Supports half-pel and quarter-pel refinement with interpolation helpers.

4. **Transform and Quantization**
   - Forward DCT is applied to residuals (`fdsp.fdct()`) [libavcodec/mpegvideo_enc.c:114-130]().
   - Quantization is done using codec-specific quantize functions (`dct_quantize_trellis_c` for trellis or `dct_quantize_c`) [libavcodec/mpegvideo_enc.c:89-92]().
   - Trellis quantization optionally optimizes rate-distortion cost.

5. **Bitstream Construction**
   - Macroblock headers and compressed coefficients are written via codec-specific `encode_mb()` callbacks [libavcodec/mpegvideoenc.h:183-184]().
   - Encodes motion vectors, coded block patterns, and quantized coefficients.

Sources: [libavcodec/mpegvideo_enc.c:86-93](), [libavcodec/mpegvideoenc.h:183-187]()

---

## Rate Control

The rate control system is separated into its own module (`libavcodec/ratecontrol.c`) which provides APIs to estimate the appropriate quantizer scales and bit budgets.

- `ff_rate_estimate_qscale()` computes the quantizer scale to meet target bits per frame based on buffer fullness, coding complexity, and past statistics.
- Rate control state is encapsulated within a `RateControlContext` embedded in the main encoder context.
- Adjusts quantizer scales at a frame or macroblock level to maintain overall bitrate and quality.

Sources: [libavcodec/ratecontrol.c](), [libavcodec/mpegvideoenc.h:42]()

---

## Motion Estimation

Motion estimation is implemented through the `MotionEstContext` found in `libavcodec/motion_est.h` and implemented in `libavcodec/motion_est.c`.

- Supports various block search algorithms such as full search, diamond search, EPZS, and UMH.
- Provides cost evaluation functions: SAD, SSE, SATD via `MECmpContext`.
- Supports half-pixel and quarter-pixel refinement for accurate subpixel motion vectors.
- Integrated tightly with `MPVEncContext` to provide best motion vector candidates for encoding efficiency.

Sources: [libavcodec/motion_est.c](), [libavcodec/mpegvideoenc.h:78]()

---

## Quantization and Matrices

### Quantization Matrix Conversion (`ff_convert_matrix`)

Located in `libavcodec/mpegvideo_enc.c`, `ff_convert_matrix()` initializes quantization tables for all quantizer scales [libavcodec/mpegvideo_enc.c:109-113](). It precomputes:

- Fixed point reciprocal matrices for both intra and inter quantization.
- SIMD-optimized 16-bit versions of these matrices to accelerate quantization [libavcodec/mpegvideo_enc.c:168-176]().
- Adjustments based on the DCT algorithm selected (`fdsp->fdct`) and whether non-linear quantization scaling is used (`q_scale_type`) [libavcodec/mpegvideo_enc.c:122-125]().

The function performs this initialization once during encoder setup based on specified quantization matrices and quantization parameter ranges.

### Trellis Quantization

Trellis quantization is a rate-distortion optimized quantization method aimed at minimizing a linear combination of distortion and coded bits:

$$Cost = Distortion + \lambda \times Rate$$

- The function `dct_quantize_trellis_c()` performs trial quantizations using dynamic programming to select coefficient levels [libavcodec/mpegvideo_enc.c:92]().
- This optimizes compression efficiency by balancing bit rate and perceived distortion.
- When disabled, a simpler `dct_quantize_c()` function performs straightforward quantization [libavcodec/mpegvideo_enc.c:89-91]().

Sources: [libavcodec/mpegvideo_enc.c:87-194](), [libavcodec/mpegvideoenc.h:52-53]()

---

## Codec-Specific Implementation Details

### MPEG-1/2 Encoder (`libavcodec/mpeg12enc.c`)

- Implements sequence and group of pictures headers as per MPEG standard (`mpeg1_encode_sequence_header`) [libavcodec/mpeg12enc.c:149-150]().
- Manages GOP timecode, VBV rate buffer settings, and frame numbering [libavcodec/mpeg12enc.c:76-90]().
- Uses specific VLC tables, non-linear quantizer scales, and motion vector encoding aligned with MPEG-1/2 standards.
- Overrides generic context hooks to insert MPEG-1/2 bitstream syntax.

Sources: [libavcodec/mpeg12enc.c:1-205](), [libavcodec/mpegvideo_enc.c:26-64]()

### MPEG-4 Encoder (`libavcodec/mpeg4videoenc.c`)

- Supports MPEG-4 features including data partitioning and reversible VLCs [libavcodec/mpeg4videoenc.c:165-170]().
- Implements AC/DC coefficient prediction modes via `mpeg4_pred_dc()` [libavcodec/mpeg4videoenc.c:154-177]().
- Uses unified run-length and VLC tables optimized for MPEG-4 macroblock encoding [libavcodec/mpeg4videoenc.c:47-60]().
- Maintains `Mpeg4EncContext` which extends `MPVMainEncContext` with MPEG-4 time increment bits and encoding state [libavcodec/mpeg4videoenc.c:76-80]().
- Decides AC prediction direction via `decide_ac_pred()` for better compression efficiency [libavcodec/mpeg4videoenc.c:187-194]().

Sources: [libavcodec/mpeg4videoenc.c:1-194](), [libavcodec/mpegvideoenc.h:164-170]()

### H.263 Encoder (`libavcodec/ituh263enc.c`)

- Implements motion vector encoding specific to H.263 standard (`ff_h263_encode_motion`) [libavcodec/ituh263enc.c:157-181]().
- Contains unique run-length VLC tables and advanced intra coding prediction (AIC) [libavcodec/ituh263enc.c:95-129]().
- Supports unrestricted motion vectors and motion vector penalty tables (`init_mv_penalty`) used to optimize motion vector coding bitrate [libavcodec/ituh263enc.c:57-84]().
- Initializes static tables for run-length VLC and motion vector costs [libavcodec/ituh263enc.c:132-146]().

Sources: [libavcodec/ituh263enc.c:1-215](), [libavcodec/mpegvideo_enc.c:141-180]()

### MPEG-4 / H.263 / MSMPEG4 Decoders Overview

The MPEG video encoder infrastructure shares common data structures and DSP functions with decoders such as the MPEG-4 decoder (`libavcodec/mpeg4videodec.c`), H.263 decoder (`libavcodec/h263dec.c`), and MPEG-1/2 decoder (`libavcodec/mpeg12dec.c`).

- `ff_h263_decode_init()` sets up shared H.263/MPEG-4/MSMPEG4 decoding contexts and DSP dispatchers [libavcodec/h263dec.c:94-190]().
- `ff_mpv_decode_init()` initializes common motion compensation, IDCT, and edge emulation structures (`MpegEncContext`) [libavcodec/mpegvideo_dec.c:86-123]().
- Decoders implement parsing, motion compensation (`gmc1_motion` in `libavcodec/mpeg4videodec.c`), inverse transforms, and error resilience mechanisms using `MpegEncContext` and associated DSP contexts (`idsp`, `vdsp`, `hdsp`).

Sources: [libavcodec/mpeg4videodec.c:1-186](), [libavcodec/h263dec.c:1-212](), [libavcodec/mpegvideo_dec.c:86-123]()

---

# Conclusion

The MPEG video encoder infrastructure in FFmpeg provides a robust and extensible DCT-based hybrid encoding framework. By separating codec-generic components (motion estimation, rate control, DCT quantization) from codec-specific bitstream processing, it achieves code reuse across legacy video codecs including MPEG-1/2, MPEG-4, H.263, and others. This design supports efficient compression via trellis quantization and adaptive rate control, while enabling codec-level customization for syntax and header formats.

---

# References / Sources

- [libavcodec/mpegvideo_enc.c:1-182]()
- [libavcodec/mpegvideo.h:1-173]()
- [libavcodec/mpegvideoenc.h:46-187]()
- [libavcodec/mpeg4videoenc.c:1-194]()
- [libavcodec/ituh263enc.c:1-215]()
- [libavcodec/mpeg12enc.c:1-205]()
- [libavcodec/ratecontrol.c]()
- [libavcodec/motion_est.c]()
- [libavcodec/mpeg4videodec.c:1-186]()
- [libavcodec/h263dec.c:1-212]()
- [libavcodec/mpegvideo_dec.c:1-210]()

---

