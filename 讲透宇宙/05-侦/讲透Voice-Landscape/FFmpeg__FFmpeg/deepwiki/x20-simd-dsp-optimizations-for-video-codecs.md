<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page SIMD DSP Optimizations for Video Codecs · fetched 2026-12-09 -->

# SIMD DSP Optimizations for Video Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/aarch64/h264dsp_neon.S](libavcodec/aarch64/h264dsp_neon.S)
- [libavcodec/aarch64/h26x/dsp.h](libavcodec/aarch64/h26x/dsp.h)
- [libavcodec/aarch64/h26x/epel_neon.S](libavcodec/aarch64/h26x/epel_neon.S)
- [libavcodec/aarch64/h26x/qpel_neon.S](libavcodec/aarch64/h26x/qpel_neon.S)
- [libavcodec/aarch64/h26x/sao_neon.S](libavcodec/aarch64/h26x/sao_neon.S)
- [libavcodec/aarch64/hevcdsp_dequant_neon.S](libavcodec/aarch64/hevcdsp_dequant_neon.S)
- [libavcodec/aarch64/hevcdsp_idct_neon.S](libavcodec/aarch64/hevcdsp_idct_neon.S)
- [libavcodec/aarch64/hevcdsp_init_aarch64.c](libavcodec/aarch64/hevcdsp_init_aarch64.c)
- [libavcodec/aarch64/me_cmp_neon.S](libavcodec/aarch64/me_cmp_neon.S)
- [libavcodec/aarch64/vvc/Makefile](libavcodec/aarch64/vvc/Makefile)
- [libavcodec/aarch64/vvc/alf.S](libavcodec/aarch64/vvc/alf.S)
- [libavcodec/aarch64/vvc/alf_template.c](libavcodec/aarch64/vvc/alf_template.c)
- [libavcodec/aarch64/vvc/dsp_init.c](libavcodec/aarch64/vvc/dsp_init.c)
- [libavcodec/aarch64/vvc/inter.S](libavcodec/aarch64/vvc/inter.S)
- [libavcodec/aarch64/vvc/inter_sme2.S](libavcodec/aarch64/vvc/inter_sme2.S)
- [libavcodec/arm/Makefile](libavcodec/arm/Makefile)
- [libavcodec/arm/h264dsp_neon.S](libavcodec/arm/h264dsp_neon.S)
- [libavcodec/arm/vp3dsp_init_arm.c](libavcodec/arm/vp3dsp_init_arm.c)
- [libavcodec/bink.c](libavcodec/bink.c)
- [libavcodec/hevc/dsp.h](libavcodec/hevc/dsp.h)
- [libavcodec/hevc/dsp_template.c](libavcodec/hevc/dsp_template.c)
- [libavcodec/loongarch/h264dsp.S](libavcodec/loongarch/h264dsp.S)
- [libavcodec/me_cmp.c](libavcodec/me_cmp.c)
- [libavcodec/mips/Makefile](libavcodec/mips/Makefile)
- [libavcodec/mips/h264dsp_mmi.c](libavcodec/mips/h264dsp_mmi.c)
- [libavcodec/mips/hevc_mc_biw_msa.c](libavcodec/mips/hevc_mc_biw_msa.c)
- [libavcodec/mips/mpegvideo_mips.h](libavcodec/mips/mpegvideo_mips.h)
- [libavcodec/mips/mpegvideoencdsp_init_mips.c](libavcodec/mips/mpegvideoencdsp_init_mips.c)
- [libavcodec/mips/mpegvideoencdsp_mmi.c](libavcodec/mips/mpegvideoencdsp_mmi.c)
- [libavcodec/mips/vp3dsp_init_mips.c](libavcodec/mips/vp3dsp_init_mips.c)
- [libavcodec/mpegvideoencdsp.c](libavcodec/mpegvideoencdsp.c)
- [libavcodec/mpegvideoencdsp.h](libavcodec/mpegvideoencdsp.h)
- [libavcodec/ppc/vp3dsp_altivec.c](libavcodec/ppc/vp3dsp_altivec.c)
- [libavcodec/riscv/h264dsp_rvv.S](libavcodec/riscv/h264dsp_rvv.S)
- [libavcodec/vp3.c](libavcodec/vp3.c)
- [libavcodec/vp3dsp.c](libavcodec/vp3dsp.c)
- [libavcodec/vp3dsp.h](libavcodec/vp3dsp.h)
- [libavcodec/x86/Makefile](libavcodec/x86/Makefile)
- [libavcodec/x86/fpel.asm](libavcodec/x86/fpel.asm)
- [libavcodec/x86/fpel.h](libavcodec/x86/fpel.h)
- [libavcodec/x86/h264_deblock.asm](libavcodec/x86/h264_deblock.asm)
- [libavcodec/x86/h264_deblock_10bit.asm](libavcodec/x86/h264_deblock_10bit.asm)
- [libavcodec/x86/h264_idct.asm](libavcodec/x86/h264_idct.asm)
- [libavcodec/x86/h264_idct_10bit.asm](libavcodec/x86/h264_idct_10bit.asm)
- [libavcodec/x86/h264_intrapred.asm](libavcodec/x86/h264_intrapred.asm)
- [libavcodec/x86/h264_intrapred_10bit.asm](libavcodec/x86/h264_intrapred_10bit.asm)
- [libavcodec/x86/h264_intrapred_init.c](libavcodec/x86/h264_intrapred_init.c)
- [libavcodec/x86/h264_qpel.c](libavcodec/x86/h264_qpel.c)
- [libavcodec/x86/h264_qpel_10bit.asm](libavcodec/x86/h264_qpel_10bit.asm)
- [libavcodec/x86/h264_qpel_8bit.asm](libavcodec/x86/h264_qpel_8bit.asm)
- [libavcodec/x86/h264_weight.asm](libavcodec/x86/h264_weight.asm)
- [libavcodec/x86/h264_weight_10bit.asm](libavcodec/x86/h264_weight_10bit.asm)
- [libavcodec/x86/h264dsp_init.c](libavcodec/x86/h264dsp_init.c)
- [libavcodec/x86/hevc/add_res.asm](libavcodec/x86/hevc/add_res.asm)
- [libavcodec/x86/hevc/dsp.h](libavcodec/x86/hevc/dsp.h)
- [libavcodec/x86/hevc/dsp_init.c](libavcodec/x86/hevc/dsp_init.c)
- [libavcodec/x86/hevc/mc.asm](libavcodec/x86/hevc/mc.asm)
- [libavcodec/x86/mpegvideoenc.c](libavcodec/x86/mpegvideoenc.c)
- [libavcodec/x86/mpegvideoenc_template.c](libavcodec/x86/mpegvideoenc_template.c)
- [libavcodec/x86/mpegvideoencdsp.asm](libavcodec/x86/mpegvideoencdsp.asm)
- [libavcodec/x86/mpegvideoencdsp.h](libavcodec/x86/mpegvideoencdsp.h)
- [libavcodec/x86/mpegvideoencdsp_init.c](libavcodec/x86/mpegvideoencdsp_init.c)
- [libavcodec/x86/qpel.asm](libavcodec/x86/qpel.asm)
- [libavcodec/x86/qpel.h](libavcodec/x86/qpel.h)
- [libavcodec/x86/qpeldsp.asm](libavcodec/x86/qpeldsp.asm)
- [libavcodec/x86/qpeldsp_init.c](libavcodec/x86/qpeldsp_init.c)
- [libavcodec/x86/vc1dsp_init.c](libavcodec/x86/vc1dsp_init.c)
- [libavcodec/x86/vc1dsp_inv_trans.asm](libavcodec/x86/vc1dsp_inv_trans.asm)
- [libavcodec/x86/vc1dsp_loopfilter.asm](libavcodec/x86/vc1dsp_loopfilter.asm)
- [libavcodec/x86/vc1dsp_mc.asm](libavcodec/x86/vc1dsp_mc.asm)
- [libavcodec/x86/vp3dsp.asm](libavcodec/x86/vp3dsp.asm)
- [libavcodec/x86/vp3dsp_init.c](libavcodec/x86/vp3dsp_init.c)
- [libavcodec/x86/vp9dsp_init.c](libavcodec/x86/vp9dsp_init.c)
- [libavcodec/x86/vp9dsp_init.h](libavcodec/x86/vp9dsp_init.h)
- [libavcodec/x86/vp9dsp_init_16bpp.c](libavcodec/x86/vp9dsp_init_16bpp.c)
- [libavcodec/x86/vp9dsp_init_16bpp_template.c](libavcodec/x86/vp9dsp_init_16bpp_template.c)
- [libavcodec/x86/vp9intrapred.asm](libavcodec/x86/vp9intrapred.asm)
- [libavcodec/x86/vp9itxfm.asm](libavcodec/x86/vp9itxfm.asm)
- [libavcodec/x86/vp9itxfm_16bpp.asm](libavcodec/x86/vp9itxfm_16bpp.asm)
- [libavcodec/x86/vp9itxfm_avx2.asm](libavcodec/x86/vp9itxfm_avx2.asm)
- [libavcodec/x86/vp9itxfm_avx512.asm](libavcodec/x86/vp9itxfm_avx512.asm)
- [libavcodec/x86/vp9mc.asm](libavcodec/x86/vp9mc.asm)
- [libavutil/aarch64/tx_float_init.c](libavutil/aarch64/tx_float_init.c)
- [libavutil/aarch64/tx_float_neon.S](libavutil/aarch64/tx_float_neon.S)
- [libavutil/mem_internal.h](libavutil/mem_internal.h)
- [libavutil/x86/x86util.asm](libavutil/x86/x86util.asm)
- [libswresample/x86/resample.asm](libswresample/x86/resample.asm)
- [tests/checkasm/h264dsp.c](tests/checkasm/h264dsp.c)
- [tests/checkasm/h264pred.c](tests/checkasm/h264pred.c)
- [tests/checkasm/h264qpel.c](tests/checkasm/h264qpel.c)
- [tests/checkasm/hevc_add_res.c](tests/checkasm/hevc_add_res.c)
- [tests/checkasm/hevc_dequant.c](tests/checkasm/hevc_dequant.c)
- [tests/checkasm/hevc_pel.c](tests/checkasm/hevc_pel.c)
- [tests/checkasm/mpegvideoencdsp.c](tests/checkasm/mpegvideoencdsp.c)
- [tests/checkasm/vc1dsp.c](tests/checkasm/vc1dsp.c)
- [tests/checkasm/vp3dsp.c](tests/checkasm/vp3dsp.c)
- [tests/checkasm/vp9dsp.c](tests/checkasm/vp9dsp.c)

</details>



This section documents the architecture-specific SIMD Digital Signal Processing (DSP) layers utilized in FFmpeg's video codecs. These optimizations include specialized assembly and intrinsic implementations primarily for x86 platforms (MMX, SSE, SSSE3, AVX, AVX2, AVX512), and also extend to AArch64 NEON and RISC-V vector (RVV) kernels. The optimizations accelerate critical video codec operations such as quarter-pixel (`qpel`) interpolation, half-pixel (`hpel`) interpolation, intra prediction, motion estimation comparisons (`me_cmp`), loop filtering, and transform functions.

Function pointers are dynamically dispatched at runtime based on detected CPU features, enabling FFmpeg to exploit available hardware SIMD capabilities without sacrificing portability or maintainability.

---

## 1. Overview of SIMD DSP Layers in Video Codecs

Video codecs rely heavily on pixel-level operations, which are computationally intensive and memory bandwidth-bound. SIMD optimizations enable processing multiple data points in parallel. FFmpeg implements SIMD DSP optimizations across video codecs like H.264, HEVC, VVC, VP9, VP8, VC-1, MPEG-4, and others.

Key SIMD-accelerated components include:  
- **Quarter-pixel (QPEL) interpolation** — Used mainly in motion compensation [libavcodec/x86/h264_qpel.c:43-66](), [libavcodec/x86/qpeldsp_init.c:44-78]().
- **Half-pixel (HPEL) interpolation** — Coarser fractional motion compensation step [libavcodec/x86/hpeldsp.asm:36-95]().
- **Intra prediction** — CPU-intensive operation utilized in spatial prediction of macroblocks or coding units [libavcodec/x86/h264_intrapred.asm:48-65]().
- **Motion estimation comparison (me_cmp)** — Essential for fast block matching.
- **Loop filters** — Used for deblocking and artifact removal [libavcodec/x86/h264_deblock.asm:1-140]().
- **Transforms and inverse transforms (IDCT, IWHT)** — Fundamental codec operations [libavcodec/x86/hevc/dsp_init.c:64-88]().

FFmpeg maintains separate layers for DSP optimizations, each tailored and hand-written for various CPU architectures to maximize decoding and encoding performance.

Sources:
- `libavcodec/x86/h264_qpel.c` (43-66)
- `libavcodec/x86/qpeldsp_init.c` (44-78)
- `libavcodec/x86/hpeldsp.asm` (36-95)
- `libavcodec/x86/h264_intrapred.asm` (48-65)
- `libavcodec/x86/h264_deblock.asm` (1-140)
- `libavcodec/x86/hevc/dsp_init.c` (64-88)

---

## 2. Architecture-Specific SIMD Implementations

### 2.1 x86 SIMD DSP Layers (MMX, SSE, SSSE3, AVX, AVX2, AVX512)

The x86 SIMD optimizations are the richest and most mature, offering hand-tuned assembly for most video codec DSP functions.

- **H.264 Intra Prediction (`libavcodec/x86/h264_intrapred.asm`)**  
  Implements vertical, horizontal, DC, and planar intra prediction modes using SSE, SSSE3, and AVX2 instructions for 8-bit and 10-bit depths. For example, `ff_pred16x16_vertical_8` duplicates a row of pixels vertically using aligned SSE instructions to efficiently fill 16 rows [libavcodec/x86/h264_intrapred.asm:48-65](). Initialization in `libavcodec/x86/h264_intrapred_init.c` configures the context with function pointers depending on detected CPU features [libavcodec/x86/h264_intrapred_init.c:152-182]().

- **H.264 Quarter-Pixel Interpolation (QPEL) (`libavcodec/x86/h264_qpel_8bit.asm` and `h264_qpel.c`)**  
  Supports quarter-pixel position interpolation using lowpass FIR filters optimized with MMX, SSE2, SSSE3, and AVX2. Functions like `ff_put_h264_qpel4_h_lowpass_sse2` perform horizontally filtered qpel interpolation on 4x4 blocks [libavcodec/x86/h264_qpel_8bit.asm:118-153](), while higher-level L2 lowpass functions combine results for larger blocks [libavcodec/x86/h264_qpel.c:43-123](), [libavcodec/x86/qpeldsp_init.c:20-107]().

- **Half-Pixel (HPEL) Interpolation (`libavcodec/x86/hpeldsp.asm` and `hpeldsp_init.c`)**  
  Implements half-pixel interpolation with SSE2 and SSSE3 accelerating averaging of adjacent pixels and no-rounding variants. Initialization functions select the best available functions based on runtime CPU flags.

- **HEVC and VVC DSP Optimizations (`libavcodec/x86/hevc/dsp_init.c`, `libavcodec/aarch64/vvc/inter.S`)**  
  Implements 4-tap, 8-tap, and 12-tap fractional motion compensation filters, transform scaling, dequantization, and SAO/loop filters using SSE4, AVX2, and ARM NEON intrinsics/assembly [libavcodec/x86/hevc/dsp_init.c:32-176](), [libavcodec/aarch64/vvc/inter.S:27-183]().

Sources:
- `libavcodec/x86/h264_intrapred.asm` (48-65)
- `libavcodec/x86/h264_intrapred_init.c` (152-182)
- `libavcodec/x86/h264_qpel_8bit.asm` (118-153)
- `libavcodec/x86/h264_qpel.c` (43-123)
- `libavcodec/x86/qpeldsp_init.c` (20-107)
- `libavcodec/x86/hevc/dsp_init.c` (32-176)
- `libavcodec/aarch64/vvc/inter.S` (27-183)

### 2.2 AArch64 NEON and RISC-V Vector Kernels

Beyond x86, FFmpeg implements NEON-accelerated DSP kernels for AArch64 (such as `libavcodec/aarch64/h26x/qpel_neon.S` and `libavcodec/aarch64/vvc/inter.S`) and RISC-V vector extensions. These kernels utilize wide vector registers (`v0`-`v31`) to perform parallel multiply-accumulate operations (`smlal`, `umull`, `umlal`) for fractional interpolation filters and weighted averaging [libavcodec/aarch64/h26x/qpel_neon.S:53-80](), [libavcodec/aarch64/vvc/inter.S:27-62]().

Sources:
- `libavcodec/aarch64/h26x/qpel_neon.S` (53-80)
- `libavcodec/aarch64/vvc/inter.S` (27-62)

---

## 3. Function Pointer Dispatch and CPU Feature Detection

FFmpeg employs `av_get_cpu_flags()` from `libavutil/cpu.h` to detect SIMD capabilities at runtime. The flags include x86 (`AV_CPU_FLAG_SSE2`, `AV_CPU_FLAG_SSSE3`, `AV_CPU_FLAG_AVX2`, etc.), ARM (`AV_CPU_FLAG_NEON`), and RISC-V (`AV_CPU_FLAG_RVV`).

Based on these flags, DSP contexts associated with individual codecs assign SIMD-optimized function pointers to structure arrays for pixel processing, interpolation, transform, and filtering during initialization (e.g., `ff_h264_pred_init_x86()`) [libavcodec/x86/h264_intrapred_init.c:152-182]().

Sources:
- `libavcodec/x86/h264_intrapred_init.c` (152-182)

---

## 4. Detailed Examples of SIMD DSP Functions

### 4.1 H.264 Intra Prediction (`libavcodec/x86/h264_intrapred.asm`)

- Implements SSE and AVX2 optimized 16x16 vertical, horizontal, and DC predictions via macros and aligned memory operations [libavcodec/x86/h264_intrapred.asm:48-154]().
- Example vertical prediction `ff_pred16x16_vertical_8` subtracts stride from `r0` (src pointer) and replicates the top row (`m0`) over 16 rows via a loop of `movaps` instructions [libavcodec/x86/h264_intrapred.asm:48-65]().
- Horizontal prediction uses shuffle and broadcast instructions (`pshufb`, `vpbroadcastb`) to replicate the left column horizontally [libavcodec/x86/h264_intrapred.asm:68-110]().
- DC prediction accumulates pixel sums along top and left edges using `psadbw` and `paddw` instructions, computing the average to fill the block [libavcodec/x86/h264_intrapred.asm:112-154]().

Sources:
- `libavcodec/x86/h264_intrapred.asm` (48-154)

### 4.2 H.264 Quarter-Pixel Interpolation (`libavcodec/x86/h264_qpel_8bit.asm` and `h264_qpel.c`)

- Uses lowpass FIR filters (`-1, 4, -10, 58, 17, -5, 1, 0`) to interpolate fractional samples horizontally (`_h_lowpass`), vertically (`_v_lowpass`), and combined (`_hv_lowpass`).
- Functions utilize MMX, SSE2, SSSE3, and AVX2 vector instructions to process 4x4, 8x8, and 16x16 pixel blocks [libavcodec/x86/h264_qpel_8bit.asm:118-198]().
- `ff_put_h264_qpel4_h_lowpass` applies horizontal lowpass filtering [libavcodec/x86/h264_qpel_8bit.asm:118-153](), while L2 variants combine neighboring pixels [libavcodec/x86/h264_qpel.c:43-85]().

Sources:
- `libavcodec/x86/h264_qpel_8bit.asm` (118-198)
- `libavcodec/x86/h264_qpel.c` (43-85)

### 4.3 Half-Pixel Interpolation and De-blocking (`libavcodec/x86/hpeldsp.asm`, `h264_deblock.asm`)

- Implements average-based half-pixel interpolation using SIMD averaging instructions (`pavgb`) for horizontal and vertical taps.
- Deblocking filters (`ff_h264_h_loop_filter_luma_sse2`) evaluate boundary conditions (`DIFF_GT`, `LOAD_MASK`) and apply clipping and smoothing via `pminub`, `paddusb`, and `psubusb` [libavcodec/x86/h264_deblock.asm:144-233]().

Sources:
- `libavcodec/x86/hpeldsp.asm` (36-259)
- `libavcodec/x86/h264_deblock.asm` (144-233)

---

## 5. Data Flow: SIMD Function Dispatch and Processing Pipeline

The SIMD DSP framework integrates into the video codec decoding pipeline as follows:

1. **Initialization Phase (Codec open):**  
   - Runtime CPU feature detection via `av_get_cpu_flags()`.  
   - DSP context structures (`H264PredContext`, `H264QpelContext`, etc.) are allocated.  
   - Function pointers are bound to optimized SIMD routines.

2. **Decoding Phase (Per-macroblock/CTU):**  
   - Decoder invokes pixel processing functions via DSP context pointers.  
   - SIMD routines execute vectorized operations for prediction, interpolation, transform, or filtering.

Sources:
- `libavcodec/x86/h264_intrapred_init.c` (152-182)

---

## 6. Mermaid Diagrams

### 6.1 System Overview: SIMD DSP Function Dispatch in Video Codecs

```mermaid
graph TB
    NL["CPU Architecture & SIMD Capability"]
    CPU_FLAGS["av_get_cpu_flags()"]
    DSP_CTX_INIT["ff_h264_pred_init_x86()"]
    DSP_CTX["H264PredContext Struct"]
    FUNC_PTRS["Function Pointer Tables"]
    SIMD_FUNCS["ff_pred16x16_horizontal_8_sse2"]
    DECODE_PIPELINE["H.264/HEVC Decoder Pipeline"]

    NL --> CPU_FLAGS --> DSP_CTX_INIT --> DSP_CTX --> FUNC_PTRS --> SIMD_FUNCS
    DECODE_PIPELINE --> FUNC_PTRS
    DECODE_PIPELINE --> SIMD_FUNCS
```

Sources:
- `libavcodec/x86/h264_intrapred_init.c` (152-182)

### 6.2 Code Entity Mapping: H.264 Intra Prediction SIMD Layer

```mermaid
graph LR
    FLAGS["av_get_cpu_flags()"]
    INIT["ff_h264_pred_init_x86()\nlibavcodec/x86/h264_intrapred_init.c"]
    CONTEXT["H264PredContext pred16x16[]"]
    SSE2_FUNCS["ff_pred16x16_horizontal_8_sse2\nff_pred16x16_dc_8_sse2\nlibavcodec/x86/h264_intrapred.asm"]
    SSSE3_FUNCS["ff_pred16x16_horizontal_8_ssse3"]
    AVX2_FUNCS["ff_pred16x16_horizontal_8_avx2"]
    DECODER["H.264 Decoder Context"]

    FLAGS --> INIT
    INIT -.assigns pointers.-> CONTEXT
    CONTEXT --> SSE2_FUNCS
    CONTEXT --> SSSE3_FUNCS
    CONTEXT --> AVX2_FUNCS
    DECODER --> CONTEXT
```

Sources:
- `libavcodec/x86/h264_intrapred_init.c` (152-182)
- `libavcodec/x86/h264_intrapred.asm` (48-154)

---

## 7. Summary

FFmpeg’s video codec implementations leverage architecture-specific SIMD DSP optimizations across x86, AArch64, and RISC-V to accelerate fractional interpolation, intra prediction, motion estimation, and loop filtering. Function pointers are assigned dynamically via runtime CPU feature detection, ensuring optimal execution performance.

Sources:
- `libavcodec/x86/h264_intrapred_init.c` (152-182)
- `libavcodec/aarch64/h26x/qpel_neon.S` (53-80)

---

