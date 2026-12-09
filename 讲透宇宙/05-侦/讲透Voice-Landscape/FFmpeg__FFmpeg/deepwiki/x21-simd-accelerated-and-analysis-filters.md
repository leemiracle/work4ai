<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page SIMD-Accelerated and Analysis Filters · fetched 2026-12-09 -->

# SIMD-Accelerated and Analysis Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavfilter/aarch64/vf_colordetect_init.c](libavfilter/aarch64/vf_colordetect_init.c)
- [libavfilter/aarch64/vf_colordetect_neon.S](libavfilter/aarch64/vf_colordetect_neon.S)
- [libavfilter/vf_colordetect.c](libavfilter/vf_colordetect.c)
- [libavfilter/vf_colordetectdsp.h](libavfilter/vf_colordetectdsp.h)
- [libavfilter/vf_fspp.c](libavfilter/vf_fspp.c)
- [libavfilter/vf_fsppdsp.c](libavfilter/vf_fsppdsp.c)
- [libavfilter/vf_fsppdsp.h](libavfilter/vf_fsppdsp.h)
- [libavfilter/x86/vf_colordetect.asm](libavfilter/x86/vf_colordetect.asm)
- [libavfilter/x86/vf_colordetect_init.c](libavfilter/x86/vf_colordetect_init.c)
- [libavfilter/x86/vf_fspp.asm](libavfilter/x86/vf_fspp.asm)
- [libavfilter/x86/vf_fspp_init.c](libavfilter/x86/vf_fspp_init.c)
- [tests/checkasm/hpeldsp.c](tests/checkasm/hpeldsp.c)
- [tests/checkasm/mpegvideo_unquantize.c](tests/checkasm/mpegvideo_unquantize.c)
- [tests/checkasm/vf_colordetect.c](tests/checkasm/vf_colordetect.c)
- [tests/checkasm/vf_fspp.c](tests/checkasm/vf_fspp.c)
- [tests/checkasm/vp6dsp.c](tests/checkasm/vp6dsp.c)

</details>



This page covers the architecture, DSP abstraction layers, and SIMD assembly implementations for analysis and post-processing video filters within `libavfilter`. Specifically, it details `vf_colordetect` (automatic color range and alpha mode detection), `vf_fspp` (Fast Simple Post-Processing filter), and their corresponding validation via `checkasm`.

---

## 1. Color Range and Alpha Mode Detection (`vf_colordetect`)

The `vf_colordetect` filter dynamically inspects incoming video frames to auto-detect YUV color ranges (MPEG/limited vs. JPEG/full) and alpha channel properties (straight, transparent, or none). To achieve high throughput across various bit depths (8-bit to 16-bit), the filter offloads pixel-scanning operations to a dispatch structure, `FFColorDetectDSPContext`.

### Core Data Structures and Contexts

The filter state is managed by `ColorDetectContext`, which holds configuration parameters, atomic result stores, and the DSP function pointers `FFColorDetectDSPContext`.

* `ColorDetectContext`: Defined in `[libavfilter/vf_colordetect.c:47-69]`, it tracks detection thresholds, bit depth, slice counts, and atomic counters (`detected_range`, `detected_alpha`).
* `FFColorDetectDSPContext`: Defined in `[libavfilter/vf_colordetectdsp.h:39-50]`, it provides function pointers for `detect_range` and `detect_alpha`.
* `FFAlphaDetect`: Enumeration defined in `[libavfilter/vf_colordetectdsp.h:31-37]` covering alpha states (`FF_ALPHA_NONE`, `FF_ALPHA_UNDETERMINED`, `FF_ALPHA_TRANSPARENT`, `FF_ALPHA_STRAIGHT`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Color Detect Filter"] --> B["Range Detection"]
      A --> C["Alpha Mode Detection"]
    end
    subgraph "Code Entity Space"
      B --> D["FFColorDetectDSPContext->detect_range\n[libavfilter/vf_colordetectdsp.h:41-43]()"]
      C --> E["FFColorDetectDSPContext->detect_alpha\n[libavfilter/vf_colordetectdsp.h:46-49]()"]
      D --> F["ff_detect_range_c\n[libavfilter/vf_colordetectdsp.h:57-80]()"]
      E --> G["ff_detect_alpha_full_c\n[libavfilter/vf_colordetectdsp.h:85-112]()"]
      D --> H["detect_range_avx2 / avx512\n[libavfilter/x86/vf_colordetect.asm:28-70]()"]
    end
```
**Sources:** `[libavfilter/vf_colordetect.c:47-69]`, `[libavfilter/vf_colordetectdsp.h:31-50]`, `[libavfilter/x86/vf_colordetect.asm:28-70]()`

---

## 2. Fast Simple Post-Processing Filter (`vf_fspp`)

The `vf_fspp` filter implements an edge-enhancing, blocking-artifact reduction algorithm based on block-split frequency transforms (DCT/IDCT) and quantization-weighted thresholding matrices.

### Architecture and DSP Abstraction

The filter separates control-flow and framing logic in `[libavfilter/vf_fspp.c:55-76]()` from low-level arithmetic kernels abstracted by `FSPPDSPContext` in `[libavfilter/vf_fsppdsp.h:33-53]()`.

* `store_slice` / `store_slice2`: Accumulate and dither filtered blocks back into output row buffers (`[libavfilter/vf_fsppdsp.h:34-40]()`).
* `mul_thrmat`: Multiplies unquantized threshold matrices by the current block quantizer `q` (`[libavfilter/vf_fsppdsp.h:42-43]()`).
* `column_fidct`: Performs column-wise forward/inverse DCT combined with thresholding (`[libavfilter/vf_fsppdsp.h:45-46]()`).
* `row_idct` / `row_fdct`: Handle horizontal transform passes (`[libavfilter/vf_fsppdsp.h:48-52]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      P["Post-Processing Loop"] --> Q["Row FDCT Pass"]
      P --> R["Column Filtering & Thresholding"]
      P --> S["Row IDCT Pass"]
      P --> T["Slice Storage & Dithering"]
    end
    subgraph "Code Entity Space"
      Q --> U["FSPPDSPContext->row_fdct\n[libavfilter/vf_fsppdsp.h:51-52]()"]
      R --> V["FSPPDSPContext->column_fidct\n[libavfilter/vf_fsppdsp.h:45-46]()"]
      S --> W["FSPPDSPContext->row_idct\n[libavfilter/vf_fsppdsp.h:48-49]()"]
      T --> X["FSPPDSPContext->store_slice\n[libavfilter/vf_fsppdsp.h:34-36]()"]
      U --> Y["ff_row_fdct_mmx\n[libavfilter/x86/vf_fspp_init.c:35]()"]
      V --> Z["ff_column_fidct_sse2\n[libavfilter/x86/vf_fspp_init.c:33]()"]
    end
```
**Sources:** `[libavfilter/vf_fspp.c:55-76]`, `[libavfilter/vf_fsppdsp.h:33-53]`, `[libavfilter/x86/vf_fspp_init.c:26-36]()`

### x86 SIMD Optimizations (`vf_fspp.asm`)

The SSE2 and MMX assembly routines implement vectorized min/max evaluations, packed additions/subtractions, and scaling operations. For instance, `store_slice_sse2` processes 8 pixels in parallel using packed integer operations and dither matrix mixing (`[libavfilter/x86/vf_fspp.asm:48-103]()`).

**Sources:** `[libavfilter/x86/vf_fspp.asm:48-192]()`

---

## 3. DSP Verification and Testing with `checkasm`

To ensure numerical correctness and regressions across different CPU instruction sets (SSE2, AVX2, AVX-512), filters with custom DSP contexts are thoroughly tested via the `checkasm` framework.

### Test Coverage

* **Colordetect Tests:** `[tests/checkasm/vf_colordetect.c:29-152]()` verifies both `detect_range` and `detect_alpha` implementations across 8-bit and 16-bit depths, comparing C reference outputs against SIMD-accelerated kernels (`detect_range_%d`, `detect_alpha_%d_%s`).
* **FSPP Tests:** `[tests/checkasm/vf_fspp.c:45-163]()` exercises `store_slice`, `store_slice2`, `mul_thrmat`, and `column_fidct` with randomized buffers, edge-case quantization values, and boundary alignments.

| Test File | Target DSP Context | Validated Kernels |
| :--- | :--- | :--- |
| `[tests/checkasm/vf_colordetect.c]()` | `FFColorDetectDSPContext` | `detect_range`, `detect_alpha` (full/limited) |
| `[tests/checkasm/vf_fspp.c]()` | `FSPPDSPContext` | `store_slice`, `store_slice2`, `mul_thrmat`, `column_fidct` |

**Sources:** `[tests/checkasm/vf_colordetect.c:29-164]`, `[tests/checkasm/vf_fspp.c:45-171]()`

---

