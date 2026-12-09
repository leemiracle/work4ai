<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Scaling Implementation and Algorithms · fetched 2026-12-09 -->

# Scaling Implementation and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavutil/tests/rational.c](libavutil/tests/rational.c)
- [libswresample/aarch64/resample.S](libswresample/aarch64/resample.S)
- [libswscale/Makefile](libswscale/Makefile)
- [libswscale/aarch64/asm-offsets.h](libswscale/aarch64/asm-offsets.h)
- [libswscale/aarch64/input.S](libswscale/aarch64/input.S)
- [libswscale/aarch64/output.S](libswscale/aarch64/output.S)
- [libswscale/aarch64/swscale.c](libswscale/aarch64/swscale.c)
- [libswscale/aarch64/swscale_unscaled.c](libswscale/aarch64/swscale_unscaled.c)
- [libswscale/aarch64/xyz2rgb_neon.S](libswscale/aarch64/xyz2rgb_neon.S)
- [libswscale/aarch64/yuv2rgb_neon.S](libswscale/aarch64/yuv2rgb_neon.S)
- [libswscale/hscale_fast_bilinear.c](libswscale/hscale_fast_bilinear.c)
- [libswscale/loongarch/Makefile](libswscale/loongarch/Makefile)
- [libswscale/loongarch/hscale_fast_bilinear_lsx.c](libswscale/loongarch/hscale_fast_bilinear_lsx.c)
- [libswscale/loongarch/swscale.S](libswscale/loongarch/swscale.S)
- [libswscale/loongarch/swscale_init_loongarch.c](libswscale/loongarch/swscale_init_loongarch.c)
- [libswscale/loongarch/swscale_loongarch.h](libswscale/loongarch/swscale_loongarch.h)
- [libswscale/loongarch/swscale_unscaled.c](libswscale/loongarch/swscale_unscaled.c)
- [libswscale/loongarch/yuv2rgb_lsx.c](libswscale/loongarch/yuv2rgb_lsx.c)
- [libswscale/ppc/Makefile](libswscale/ppc/Makefile)
- [libswscale/ppc/swscale.c](libswscale/ppc/swscale.c)
- [libswscale/ppc/swscale_altivec.c](libswscale/ppc/swscale_altivec.c)
- [libswscale/ppc/swscale_vsx.c](libswscale/ppc/swscale_vsx.c)
- [libswscale/ppc/yuv2rgb.c](libswscale/ppc/yuv2rgb.c)
- [libswscale/ppc/yuv2rgb_altivec.c](libswscale/ppc/yuv2rgb_altivec.c)
- [libswscale/ppc/yuv2yuv.c](libswscale/ppc/yuv2yuv.c)
- [libswscale/ppc/yuv2yuv_altivec.c](libswscale/ppc/yuv2yuv_altivec.c)
- [libswscale/rational64.c](libswscale/rational64.c)
- [libswscale/rational64.h](libswscale/rational64.h)
- [libswscale/swscale_internal.h](libswscale/swscale_internal.h)
- [libswscale/tests/.gitignore](libswscale/tests/.gitignore)
- [libswscale/tests/range_convert.c](libswscale/tests/range_convert.c)
- [libswscale/tests/rational64.c](libswscale/tests/rational64.c)
- [libswscale/tests/swscale.c](libswscale/tests/swscale.c)
- [libswscale/tests/unscaled_threaded.c](libswscale/tests/unscaled_threaded.c)
- [libswscale/utils.c](libswscale/utils.c)
- [libswscale/x86/hscale_fast_bilinear_simd.c](libswscale/x86/hscale_fast_bilinear_simd.c)
- [libswscale/x86/output.asm](libswscale/x86/output.asm)
- [libswscale/x86/swscale.c](libswscale/x86/swscale.c)
- [libswscale/x86/swscale_template.c](libswscale/x86/swscale_template.c)
- [libswscale/x86/uops_macros.asm](libswscale/x86/uops_macros.asm)
- [libswscale/x86/uops_macros.h](libswscale/x86/uops_macros.h)
- [libswscale/x86/yuv2yuvX.asm](libswscale/x86/yuv2yuvX.asm)
- [libswscale/yuv2rgb.c](libswscale/yuv2rgb.c)
- [tests/.gitignore](tests/.gitignore)
- [tests/checkasm/sw_rgb.c](tests/checkasm/sw_rgb.c)
- [tests/checkasm/sw_scale.c](tests/checkasm/sw_scale.c)
- [tests/checkasm/sw_xyz2rgb.c](tests/checkasm/sw_xyz2rgb.c)
- [tests/checkasm/sw_yuv2rgb.c](tests/checkasm/sw_yuv2rgb.c)
- [tests/checkasm/sw_yuv2yuv.c](tests/checkasm/sw_yuv2yuv.c)
- [tests/fate/libswscale.mak](tests/fate/libswscale.mak)
- [tests/ref/fate/filter-scale-fast-bilinear-wide-edge](tests/ref/fate/filter-scale-fast-bilinear-wide-edge)
- [tests/ref/fate/source](tests/ref/fate/source)
- [tests/ref/fate/sws-range-convert](tests/ref/fate/sws-range-convert)
- [tests/ref/fate/sws-unscaled-threaded](tests/ref/fate/sws-unscaled-threaded)

</details>



## Purpose and Scope

This page documents the legacy scaling path employed by FFmpeg's `libswscale` through the `SwsContext` interface. This includes the implementation of image resampling algorithms, YUV to RGB (and vice versa) format conversions, unscaled fast path routines, output writers, platform-specific SIMD optimizations, and the testing infrastructure used to maintain correctness and performance. 

It provides detailed information on the data flow, key functions and structures behind scaling, and platform-specific accelerated implementations on x86, AArch64, and LoongArch. This focus complements the modern graph-based system overview in [3.5.1]().

---

## Scaling Algorithms

`libswscale` supports a variety of scaling algorithms, enumerated in `ScaleAlgorithm` tables and selectable via `SwsContext` options. Each algorithm offers a trade-off between quality and computational cost.

| Algorithm               | Description                            | Filter Size Factor | Usage Notes                           |
|-------------------------|------------------------------------|--------------------|-------------------------------------|
| `SWS_POINT`             | Nearest neighbor (point sampling)   | -1                 | Fastest, lowest quality              |
| `SWS_FAST_BILINEAR`     | Fast bilinear interpolation          | -1                 | Faster than bilinear, moderate quality |
| `SWS_BILINEAR`          | Bilinear interpolation                | 2                  | Standard interpolation               |
| `SWS_BICUBIC`           | Bicubic (Mitchell-Netravali)         | 4                  | High quality; parameters B and C tunable |
| `SWS_BICUBLIN`          | Bicubic luma / bilinear chroma       | -1                 | Video-optimized variant              |
| `SWS_LANCZOS`           | Lanczos (windowed sinc)               | -1                 | High quality with configurable size |
| `SWS_SINC`              | Unwindowed sinc                      | 20                 | Artistic or specialized use          |
| `SWS_SPLINE`            | Natural cubic spline                  | 20                 | Smooth curve interpolation           |
| `SWS_GAUSS`             | Gaussian                            | 8                  | Blur smoothing                      |
| `SWS_AREA`              | Area averaging                      | 1                  | Best suited for downscaling          |

The `filterSize` factor indicates the typical width of the resampling kernel relative to a baseline unit.

These algorithms determine how the scaling filter coefficients are computed and applied when resampling horizontally and vertically.

Sources: [libswscale/utils.c:183-195](), [libswscale/swscale.h:96-108]()

---

## Filter Coefficient Generation

Filters are generated as sets of fixed-point coefficients convolving source samples to generate each destination pixel. Filter initialization takes into account scaling ratio, algorithm parameters, and source/destination pixel dimensions.

### Filter Initialization Workflow

The core filter initialization function `initFilter` carries out the following steps:

Title: "Filter Initialization Workflow Diagram"
```mermaid
graph TB
  Input["Input: srcW, dstW, xInc, flags, srcFilter, dstFilter"]
  CheckUnscaled{"Is Unscaled? (xInc == 0x10000)"}
  CheckPoint{"flags & SWS_POINT?"}
  CheckBilinear{"flags & (SWS_FAST_BILINEAR or (SWS_AREA upscale))?"}
  CheckOther{"Other algorithms: BICUBIC, LANCZOS, SPLINE, GAUSS, AREA"}
  GenUnscaled["Generate Identity Filter (filterSize=1)"]
  GenPoint["Generate Point Sampling Filter (filterSize=1)"]
  GenBilinear["Generate Bilinear Filter (filterSize=2)"]
  GenPolyphase["Generate Polyphase Filter Coefficients"]
  ApplySrcFilter["Apply srcFilter Convolution if present"]
  ReduceZeroes["Trim coefficients near zero and reduce filter size"]
  AlignSIMD["Align filter data to SIMD width (2,4,8,16)"]
  Normalize["Normalize coefficients to sum to 1.0"]
  ShuffleAVX2["Shuffle coefficients and positions for AVX2 gather"]
  Output["Output: filter[], filterPos[] (int16_t, int32_t)"]

  Input --> CheckUnscaled
  CheckUnscaled -->|Yes| GenUnscaled
  CheckUnscaled -->|No| CheckPoint
  CheckPoint -->|Yes| GenPoint
  CheckPoint -->|No| CheckBilinear
  CheckBilinear -->|Yes| GenBilinear
  CheckBilinear -->|No| CheckOther
  CheckOther --> GenPolyphase

  GenUnscaled --> ApplySrcFilter
  GenPoint --> ApplySrcFilter
  GenBilinear --> ApplySrcFilter
  GenPolyphase --> ApplySrcFilter

  ApplySrcFilter --> ReduceZeroes --> AlignSIMD --> Normalize --> ShuffleAVX2 --> Output
```

This pipeline ensures filter coefficients adapt to scaling ratios and algorithm flags efficiently, preparing data for SIMD processing when possible.

Sources: [libswscale/utils.c:211-613]()

### Algorithm-Specific Coefficients

- **Bicubic (Mitchell-Netravali)** uses a cubic function parameterized by B and C coefficients, which control the sharpness and ringing of the interpolation. An example default is B=0 and C=0.6 for smooth interpolation.

- **Lanczos** uses a sinc function windowed with a Lanczos kernel, controlled by a size parameter (`a`), commonly 3.

- **Spline** uses natural cubic spline polynomials for smooth interpolation curves.

These mathematical kernels are computed by internal functions such as `getSplineCoeff`, `lanczos_kernel`, and `sinc_kernel` [libswscale/utils.c:154-166](), [libswscale/utils.c:313-377]().

Sources: [libswscale/utils.c:154-166](), [libswscale/utils.c:313-377]()

### AVX2 Coefficient Memory Layout Optimization

On x86_64 platforms supporting AVX2 and without "slow gather" mode, filter coefficients are reordered by `ff_shuffle_filter_coefficients` to optimize cache and SIMD memory access patterns:

- Positions are swapped in pairs for aligned SIMD loads.
- Filter tables are rearranged in groups to feed AVX2 gather instructions efficiently.

This rearrangement maximizes throughput by minimizing cache misses and instruction overhead in vector gather-based convolution kernels.

Sources: [libswscale/utils.c:113-161]()

---

## Horizontal Scaling Implementation

Horizontal scaling applies the prepared filter coefficients across each scanline, combining source pixels into intermediate scaled lines.

### Core Horizontal Scaling Routines

| Function            | Input Bit Depth | Output Precision | Description                                  |
|---------------------|-----------------|------------------|----------------------------------------------|
| `hScale8To15_c`     | 8-bit           | 15-bit fixed     | Baseline 8-bit 2-tap horizontal convolution |
| `hScale8To19_c`     | 8-bit           | 19-bit fixed     | Higher precision 8-bit horizontal scaling    |
| `hScale16To15_c`    | 16-bit          | 15-bit fixed     | Scaling for medium bit-depth formats          |
| `hScale16To19_c`    | 16-bit          | 19-bit fixed     | High-precision scaling for 16-bit data        |

These functions convolve horizontal filters with source pixels using their `filterPos` locations and fixed-point coefficients. The output is intermediate buffer data used for vertical scaling.

### Horizontal Filtering Outline

```c
for (int i = 0; i < dstW; i++) {
    int pos = filterPos[i];
    int val = 0;
    for (int j = 0; j < filterSize; j++) {
        val += src[pos + j] * filter[filterSize * i + j];
    }
    dst[i] = clip(val >> shift);
}
```

Sources: [libswscale/swscale.c:69-159]()

---

## Vertical Scaling Implementation

Vertical scaling processes the horizontally scaled intermediate buffers, applying vertical convolution filters to produce the final resampled output for each image plane.

### Vertical Scaling Functions

The vertical scaler uses templated C functions working on 16-bit intermediate buffers:

- `yuv2plane1_16_c_template`: Single line vertical scaling (no vertical filter).
- `yuv2planeX_16_c_template`: Polyphase vertical filtering over multiple input lines and vertical filter taps.

### Dithering Support

To reduce banding and rounding artifacts, several dithering matrices are used (e.g., `ff_dither_2x2_4`, `ff_dither_4x4_16`, `ff_dither_8x8_32`). These provide ordered dither noise patterns added during vertical scaling.

Sources: [libswscale/output.c:40-134](), [libswscale/output.c:150-187]()

---

## Unscaled Fast Paths

When source and destination dimensions match, `libswscale` can bypass its scaling filters by applying fast copying and pixel format conversion functions:

- `ff_copyPlane`: Efficiently copies plane data given strides and sizes.
- `planarToNv12Wrapper` / `nv12ToPlanarWrapper`: Convert between planar YUV and NV12 semi-planar layouts without scaling.
- `planarToNv24Wrapper`: Handles planar to NV24 format conversions.

These wrappers handle planar and semi-planar subsampling and ensure byte or word interleaving without redundant scaling computation.

Sources: [libswscale/swscale_unscaled.c:126-206]()

---

## Range and Color Conversion

### Range Conversion

`libswscale` implements conversion between limited range (TV range) and full range (PC range) color spaces for luma and chroma components.

Core functions include:

- `lumRangeToJpeg_c` / `lumRangeFromJpeg_c`
- `chrRangeToJpeg_c` / `chrRangeFromJpeg_c`

These are employed to correctly scale pixel values for formats with different expected color ranges.

Sources: [libswscale/swscale.c:163-206]()

### RGB to YUV Conversion Input Routines

High bit-depth RGB formats (e.g., 48-bit, 64-bit) are converted to floating or fixed YUV planes by dedicated templated functions:

- `rgb64ToY_c_template` / `rgb64ToUV_c_template` / `rgb64ToUV_half_c_template`: Convert RGBA64 and BGRA64 formats considering endianness.
- `rgb48ToY_c_template` / `rgb48ToUV_c_template`: Conversion for 48-bit packed RGB variants.

These handle input reading, color matrix multiplication using coefficients (`rgb2yuv`), and output to intermediate buffers.

Sources: [libswscale/input.c:46-77](), [libswscale/input.c:134-166]()

---

## Platform-Specific Optimizations

### x86 SIMD

- The `libswscale/x86/swscale.c` contains optimized MMX, SSE, MMXEXT, and AVX2 implementations of horizontal/vertical scaling and dithering update functions.
- Assembly implementations such as `libswscale/x86/rgb_2_rgb.asm` accelerate RGB format conversions.
- Functions such as `ff_updateMMXDitherTables` update internal filter tables optimized for MMX vectors.

### ARM NEON

- NEON SIMD accelerated scaling and color conversion is implemented in assembly source files like `libswscale/aarch64/yuv2rgb_neon.S`.
- C functions in `libswscale/aarch64/rgb2rgb.c` initialize NEON specific RGB↔RGB conversions.
- ARM NEON kernels perform high-throughput YUV to RGB, RGB to YUV, and scaling matrix operations.

### LoongArch LASX

- LoongArch's LASX SIMD optimizations are used for acceleration, with specific initializations in `libswscale/loongarch/swscale_init_loongarch.c`.

Sources: [libswscale/x86/swscale.c](), [libswscale/x86/rgb2rgb.c](), [libswscale/x86/rgb_2_rgb.asm](), [libswscale/aarch64/yuv2rgb_neon.S](), [libswscale/aarch64/rgb2rgb.c](), [libswscale/loongarch/swscale_init_loongarch.c]()

---

## Testing and Verification

`libswscale` includes robust testing strategies:

- **`libswscale/tests/swscale.c`**: Comprehensive multi-format, multi-algorithm scaling tests with output verification including SSIM quality metrics and benchmarking.
- **`tests/checkasm/sw_rgb.c`**: Assembly verification tests ensuring SIMD implementations conform to reference C function outputs.
- **FATE tests defined in `tests/fate/libswscale.mak`**: Integration tests run as part of FFmpeg's automated testing suite covering pixel format conversions, slice scaling, and backend correctness.

These tests aid detection of regressions, correctness, and platform-specific performance issues.

Sources: [libswscale/tests/swscale.c](), [tests/checkasm/sw_rgb.c](), [tests/fate/libswscale.mak]()

---

## Code Entity Map

Title: "Code Entity Map for SwsContext Legacy Path"
```mermaid
graph LR
  SwsContext["struct SwsContext<br/>libswscale/swscale.h"]
  SwsInternal["struct SwsInternal<br/>libswscale/swscale_internal.h"]

  subgraph Scaling_Backends
    HScale["hScale8To15_c, hScale16To19_c<br/>libswscale/swscale.c"]
    VScale["yuv2plane1_16_c_template, yuv2planeX_16_c_template<br/>libswscale/output.c"]
    Unscaled["ff_copyPlane, planarToNv12Wrapper<br/>libswscale/swscale_unscaled.c"]
  end

  subgraph Filter_System
    InitFilter["initFilter, ff_get_filter_normed<br/>libswscale/utils.c"]
    Shuffle["ff_shuffle_filter_coefficients<br/>libswscale/utils.c"]
    Algorithms["ScaleAlgorithm table<br/>libswscale/utils.c"]
  end

  subgraph Color_Conversion
    RangeConv["lumRangeToJpeg_c, chrRangeToJpeg_c<br/>libswscale/swscale.c"]
    RGB2YUV["rgb64ToY_c_template, rgb48ToY_c_template<br/>libswscale/input.c"]
  end

  subgraph Platform_Optimizations
    X86["x86/swscale.c, x86/rgb_2_rgb.asm"]
    ARM["aarch64/yuv2rgb_neon.S, aarch64/rgb2rgb.c"]
    LOONGARCH["loongarch/swscale_init_loongarch.c"]
  end

  SwsContext --> SwsInternal
  SwsInternal --> HScale
  SwsInternal --> VScale
  SwsInternal --> Unscaled
  SwsInternal --> InitFilter
  InitFilter --> Algorithms
  InitFilter --> Shuffle
  SwsInternal --> RangeConv
  SwsInternal --> RGB2YUV
  SwsInternal --> X86
  SwsInternal --> ARM
  SwsInternal --> LOONGARCH
```

Sources: [libswscale/swscale.h](), [libswscale/swscale_internal.h](), [libswscale/swscale.c](), [libswscale/output.c](), [libswscale/swscale_unscaled.c](), [libswscale/utils.c](), [libswscale/input.c]()

---

## Data Flow: Scaling Pipeline

Title: "Scaling Pipeline Sequence Diagram"
```mermaid
sequenceDiagram
  participant App as Application
  participant Sws as SwsContext (libswscale)
  participant Input as input.c (RGB->YUV Conversion)
  participant HScale as swscale.c (Horizontal Scaling)
  participant VScale as output.c (Vertical Scaling)
  participant Unscaled as swscale_unscaled.c (Unscaled fast paths)

  App->>Sws: sws_scale(src, dst)
  Sws->>Input: rgbXXToY, rgbXXToUV (RGB→YUV planar conversion)
  Input-->>Sws: intermediate YUV planar buffers (fixed point)
  Sws->>HScale: horizontal convolution with filter coefficients
  HScale-->>Sws: horizontal intermediate buffers
  alt Scaling needed
    Sws->>VScale: vertical convolution with vertical filter coefficients
    VScale-->>Sws: final resampled output planes (dithered)
  else No scaling (w,h unchanged)
    Sws->>Unscaled: direct plane copy, planar/semi-planar conversion
    Unscaled-->>Sws: output planes copied/converted fast
  end
  Sws-->>App: output resampled image data
```

Sources: [libswscale/swscale.c](), [libswscale/input.c](), [libswscale/output.c](), [libswscale/swscale_unscaled.c]()

---

# Summary

This page detailed the legacy scaling implementation and algorithms of FFmpeg's `libswscale` library accessed via `SwsContext`. It described supported scaling algorithms, filter coefficient generation including SIMD-friendly data layout, horizontal and vertical scaling functions, unscaled fast path conversions, and internal color range and format conversion operations.

The page also outlined the platform SIMD accelerations for x86-MMX/SSE/AVX2, ARM-NEON, and LoongArch-LASX, complemented by comprehensive tests including assembly verification and FATE regression tests.

This foundation forms the core of image scaling for a broad range of media data in FFmpeg, balancing image quality, performance, and cross-platform portability.

---

# Sources

- [libswscale/utils.c:183-195]()
- [libswscale/swscale.h:96-108]()
- [libswscale/utils.c:211-613]()
- [libswscale/utils.c:154-166]()
- [libswscale/utils.c:313-377]()
- [libswscale/utils.c:113-161]()
- [libswscale/swscale.c:69-159]()
- [libswscale/output.c:40-134]()
- [libswscale/output.c:150-187]()
- [libswscale/swscale_unscaled.c:126-206]()
- [libswscale/swscale.c:163-206]()
- [libswscale/input.c:46-77]()
- [libswscale/input.c:134-166]()
- [libswscale/x86/swscale.c]()
- [libswscale/x86/rgb2rgb.c]()
- [libswscale/x86/rgb_2_rgb.asm]()
- [libswscale/aarch64/yuv2rgb_neon.S]()
- [libswscale/aarch64/rgb2rgb.c]()
- [libswscale/loongarch/swscale_init_loongarch.c]()
- [libswscale/tests/swscale.c]()
- [tests/checkasm/sw_rgb.c]()
- [tests/fate/libswscale.mak]()

---

