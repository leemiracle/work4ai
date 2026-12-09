<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Color Space and Pixel Format Handling · fetched 2026-12-09 -->

# Color Space and Pixel Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/fflcms2.c](libavcodec/fflcms2.c)
- [libavfilter/vf_setparams.c](libavfilter/vf_setparams.c)
- [libavutil/csp.c](libavutil/csp.c)
- [libavutil/csp.h](libavutil/csp.h)
- [libavutil/pixdesc.c](libavutil/pixdesc.c)
- [libavutil/pixfmt.h](libavutil/pixfmt.h)
- [libavutil/tests/color_utils.c](libavutil/tests/color_utils.c)
- [libavutil/tests/csp.c](libavutil/tests/csp.c)
- [tests/ref/fate/color_utils](tests/ref/fate/color_utils)
- [tests/ref/fate/csp](tests/ref/fate/csp)
- [tests/ref/fate/imgutils](tests/ref/fate/imgutils)
- [tests/ref/fate/sws-pixdesc-query](tests/ref/fate/sws-pixdesc-query)

</details>



This page documents FFmpeg's color space and pixel format infrastructure in `libavutil`, which provides the foundation for representing and converting color information across the entire codebase. This includes color primaries, transfer characteristics, matrix coefficients, pixel format descriptors, and utility functions for color space conversions.

## Overview and Core Concepts

FFmpeg's color space handling separates color information into several primary dimensions:

1.  **Color Primaries** - The chromaticity coordinates defining the RGB color gamut.
2.  **Transfer Characteristics (TRC)** - The relationship between linear light and encoded signal values (EOTF/OETF).
3.  **Matrix Coefficients** - The conversion parameters between RGB and YUV/YCoCg color spaces.
4.  **Color Range** - Whether values use full range (0-255) or limited/MPEG range (16-235).
5.  **Chroma Location** - The positioning of chroma samples relative to luma samples in subsampled formats.
6.  **Alpha Mode** - How alpha transparency is interpreted (Straight vs. Premultiplied).

These are all represented by enumerations and descriptors throughout the FFmpeg libraries, notably in `libavutil/pixfmt.h` and `libavutil/csp.h`. Color space metadata is carried in structures like `AVFrame` and manipulated by multiple libraries including `libswscale`.

Sources: [libavutil/csp.h:29-42](), [libavutil/pixfmt.h:35-70](), [libavfilter/vf_setparams.c:37-46]()

---

## Color Space Type System

The following diagram bridges high-level color concepts to the specific code entities used in FFmpeg:

Title: "Color Space Entity Mapping"
```mermaid
graph TB
    subgraph "Color_Space_Enumerations_pixfmt_h"
        AS["AVColorSpace"] --> ASV["AVCOL_SPC_*"]
        AP["AVColorPrimaries"] --> APV["AVCOL_PRI_*"]
        AT["AVColorTransferCharacteristic"] --> ATV["AVCOL_TRC_*"]
        AR["AVColorRange"] --> ARV["AVCOL_RANGE_*"]
    end

    subgraph "Descriptor_Structures_csp_h"
        CPD["AVColorPrimariesDesc"] --> wp_prim["wp, prim"]
        LC["AVLumaCoefficients"] --> cgcbcr["cr, cg, cb"]
        TRF["av_csp_trc_function"] --> func["Function pointer double to double"]
    end

    subgraph "Implementation_csp_c"
        LC_Table["luma_coefficients static table"]
        CP_Table["color_primaries static table"]
        Gamma_Table["approximate_gamma static table"]
    end

    AP -->|av_csp_primaries_desc_from_id| CP_Table
    AS -->|av_csp_luma_coeffs_from_avcsp| LC_Table
    AT -->|av_csp_approximate_trc_gamma| Gamma_Table

    CP_Table -.-> CPD
    LC_Table -.-> LC
```

Sources: [libavutil/csp.h:48-91](), [libavutil/csp.c:46-56](), [libavutil/csp.c:76-88](), [libavutil/csp.c:95-106]()

---

## Pixel Format Descriptors

FFmpeg uses `AVPixFmtDescriptor` (defined in `libavutil/pixdesc.c` and declared in `pixdesc.h`) to describe the internal layout of pixel formats. This descriptor abstracts away the complexities of chroma subsampling, bit layouts, endianness, and packing.

### AVPixFmtDescriptor and AVComponentDescriptor

- `AVPixFmtDescriptor` contains:
  - Name and number of components
  - Number of planes used
  - Subsampling factors for chroma (`log2_chroma_w` and `log2_chroma_h`)
  - Flags indicating layout properties (e.g., planar/packed, endianness)
  - Array of `AVComponentDescriptor` for individual components

- Each `AVComponentDescriptor` specifies:
  - Plane index
  - Bit depth of the component
  - Bit offset and step size for iterating pixels
  - Shift for component extraction from packed pixels

This structure allows reading and writing individual pixels and components in a generic way without format-specific code.

### Access Functions

The following key functions operate on lines of image data based on the descriptors:

- `av_read_image_line2()` (in `pixdesc.c`) reads a single component line from image data into a destination buffer, handling bitstream-packed formats and endian-specific formats gracefully. It uses the component descriptor details (plane, depth, bit offset, step) to extract bits correctly for each pixel component. This is essential for supporting the diverse range of packed and planar pixel formats with different depths and layouts. [libavutil/pixdesc.c:31-104]()

- `av_write_image_line2()` writes data from a buffer into the image planes respecting bit depth, packing, and endianness using the same descriptor metadata. It similarly handles bitstream formats that pack multiple components in single 32-bit words and planar formats with strides. [libavutil/pixdesc.c:117-193]()

Both functions are low-level pixel access primitives used internally by various FFmpeg components to abstract pixel layout details.

Sources: [libavutil/pixdesc.c:31-193](), [libavutil/pixfmt.h:35-95]()

---

## Color Primaries and Gamut

Color primaries define the specific chromaticity locations of the red, green, blue primaries and the white point in the CIE 1931 color space.

### Structures

`AVColorPrimariesDesc` represents the gamut description as exact rational coordinates for primaries and white point:

```c
typedef struct AVColorPrimariesDesc {
    AVWhitepointCoefficients wp; ///< White point x,y rational coordinates
    AVPrimaryCoefficients prim;  ///< Primaries: red, green, blue x,y rational coordinates
} AVColorPrimariesDesc;
```

This precise representation ensures exact color management.

### Lookup Functions

- `av_csp_primaries_desc_from_id(enum AVColorPrimaries)` returns a pointer to the `AVColorPrimariesDesc` given an enumerated primaries type. It consults a static table of recognized primaries including BT.709, BT.2020, SMPTE, and extended primaries like V-Gamut. If an unknown ID is used, `NULL` is returned. [libavutil/csp.c:76-106]()

- `av_csp_primaries_id_from_desc(const AVColorPrimariesDesc *)` attempts to find the closest matching enum for a given gamut description by computing absolute chromaticity differences with known tables, within a small tolerance. If no match is found, `AVCOL_PRI_UNSPECIFIED` is returned. [libavutil/csp.c:115-138]()

Sources: [libavutil/csp.h:78-81](), [libavutil/csp.c:76-138]()

---

## Transfer Characteristics (TRC)

Transfer characteristics describe the nonlinear relationship between encoded video values and physical light intensities, typically through OETF (Opto-Electronic Transfer Function) and EOTF (Electro-Optical Transfer Function).

### Gamma Approximations

- Function `av_csp_approximate_trc_gamma(enum AVColorTransferCharacteristic)` returns a simple gamma exponent approximating the OETF curve. Examples include:
  - BT.709 ≈ 1.961
  - Gamma 2.2 and 2.8 approximations for legacy curves
  - Linear transfer returns 1.0
- Returns 0.0 if no reasonable approximation exists. [libavutil/csp.c:140-152](), [libavutil/csp.h:122-134]()

### ITU EOTF Functional Interface

For higher fidelity, operations use ITU standard EOTFs to convert linear light to display luminance, such as SMPTE ST 2084 (PQ):

- `av_csp_eotf_function` is defined as:

```c
typedef void (*av_csp_eotf_function)(double Lw, double Lb, double c[3]);
```

Where `Lw` is white point luminance in nits, `Lb` black point luminance in nits, and `c` is the RGB input/output array.

- `av_csp_itu_eotf(enum AVColorTransferCharacteristic)` returns a function pointer for the requested TRC. [libavutil/csp.h:172-188]()

- Because of the complexity of these curves, FFmpeg includes tests that validate EOTF accuracy with SMPTE test vectors. [libavutil/tests/color_utils.c:83-132]()

Sources: [libavutil/csp.c:140-152](), [libavutil/csp.h:122-134](), [libavutil/csp.h:172-188](), [libavutil/tests/color_utils.c:83-132]()

---

## Luma Coefficients (Matrix Coefficients)

Luma coefficients define the weighting applied to individual RGB components to produce the luma (brightness) channel in YUV or YCoCg conversions.

### Key Concepts

- Stored in `AVLumaCoefficients` containing rational coefficients for R, G, B (`cr`, `cg`, `cb`).
- Static table `luma_coefficients` indexed by `AVColorSpace` enum provides coefficients for standards like FCC, BT.709, BT.2020.

### Usage Diagram

Title: "Luma Calculation Data Flow"
```mermaid
graph LR
    R["Input R Channel"]
    G["Input G Channel"]
    B["Input B Channel"]

    LumaCoeffs["AVLumaCoefficients cr cg cb"]
    Calc["Luma Calculation: Y = cr*R + cg*G + cb*B"]

    R --> Calc
    G --> Calc
    B --> Calc
    LumaCoeffs --> Calc
```

- Function `av_csp_luma_coeffs_from_avcsp(enum AVColorSpace)` returns a pointer to the corresponding coefficients from the table. [libavutil/csp.c:46-56]()

Sources: [libavutil/csp.c:46-56](), [libavutil/csp.h:48-50](), [libavutil/csp.h:94-100]()

---

## Swscale Interaction and Range Conversion

`libswscale` uses this color and pixel format metadata to perform color conversions and scaling.

### Range Conversion

YUV formats may use limited (MPEG) or full (JPEG) range components. `libswscale` provides conversion routines:

- `lumRangeToJpeg_c()` converts limited luma to full range.
- `chrRangeToJpeg_c()` converts limited chroma to full range.
- Inverse functions convert back from full to limited range.

These operations are implemented in C and optimized using SIMD (SSE2, NEON) for performance on x86 and ARM platforms.

Sources: [libswscale/swscale.c:163-208](), [libswscale/x86/swscale.c:60-164](), [libswscale/aarch64/range_convert_neon.S]()

---

## ICC Profile Support

FFmpeg integrates with Little CMS (`lcms2`) to generate and sanitize ICC profiles representing color space metadata.

### ICC Profile Generation

- `ff_icc_profile_generate()` constructs an ICC profile from FFmpeg internal color primaries and transfer characteristics.
- It maps various TRC types to LCMS parametric curves using `get_curve()`.
- The profile is represented in memory for embedding or color management use. [libavcodec/fflcms2.c:143-168]()

### Profile Sanitization

- `ff_icc_profile_sanitize()` corrects ICC profiles to conform to ICC specifications, e.g., shifting white points relative to D50 for ICC v4 profiles. [libavcodec/fflcms2.c:211-230]()

### Profile Attachment

- `ff_icc_profile_attach()` encodes the ICC profile to a memory buffer and attaches it to an `AVFrame` as side data (`AV_FRAME_DATA_ICC_PROFILE`). This enables color management during decoding/filtering pipelines. [libavcodec/fflcms2.c:170-193]()

Sources: [libavcodec/fflcms2.c:143-230]()

---

## Format Utilities and Testing

### Best Format Selection

- `av_find_best_pix_fmt_of_2()` is a utility used to select the closest matching pixel format from two candidates given a source format, prioritizing properties like bit depth and alpha presence.

- A comprehensive test suite in `pixfmt_best.c` verifies correct format ranking across extensive format pairs, ensuring pixel format utilities behave as expected. [libavutil/tests/pixfmt_best.c:79-110]()

### Verification of Color Utility Functions

- The `color_utils.c` test program validates transfer characteristics and EOTF functions by applying round-trip conversions to test data sets.

- The references include BT.709, SMPTE 240M, and other common TRCs.

- Mismatches beyond epsilon thresholds cause test failures ensuring correctness in color conversion math. [libavutil/tests/color_utils.c:52-81]()

Sources: [libavutil/tests/pixfmt_best.c:79-110](), [libavutil/tests/color_utils.c:52-81]()

---

This comprehensive infrastructure in FFmpeg's `libavutil` forms the core foundation for correct pixel format representation and color space handling across all libraries and tools, ensuring color fidelity and proper conversions throughout video and image processing pipelines.

Title: "Summary From Concepts to Code Entities"
```mermaid
graph TD
    ColorConcepts["Color Concepts"]
    ColorspaceEnums["Enumerations pixfmt h"]
    ColorDescStructs["Descriptor Structs csp h"]
    ImplCode["Implementation csp c and pixdesc c"]

    ColorConcepts --> ColorspaceEnums
    ColorspaceEnums --> ColorDescStructs
    ColorDescStructs --> ImplCode

    ColorspaceEnums -->|enum AVColorPrimaries| CPDesc["AVColorPrimariesDesc"]
    ColorspaceEnums -->|enum AVColorSpace| LumaCoeff["AVLumaCoefficients"]
    ColorspaceEnums -->|enum AVColorTransferCharacteristic| TRCFuncs["av_csp_trc_function"]

    CPDesc -->|av_csp_primaries_desc_from_id| ImplCode
    LumaCoeff -->|av_csp_luma_coeffs_from_avcsp| ImplCode
    TRCFuncs -->|av_csp_trc_func_from_id| ImplCode

    ImplCode -->|Pixel layouting| PixFmtDesc["AVPixFmtDescriptor"]
    PixFmtDesc -->|Used by| ReadWriteFuncs["av_read_image_line2 and av_write_image_line2"]
```

Sources: [libavutil/csp.c:46-158](), [libavutil/csp.h:29-190](), [libavutil/pixdesc.c:31-193](), [libavutil/pixfmt.h:35-95]()

---

