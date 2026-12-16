<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Optimized Blitting Pipeline · fetched 2026-11-12 -->

# Optimized Blitting Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_intrin.h
- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/audio/SDL_audiotypecvt.c
- src/render/SDL_yuv_sw.c
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_copy.c
- src/video/SDL_blit_slow.c
- src/video/SDL_fillrect.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_stretch.c
- src/video/SDL_surface.c
- src/video/SDL_surface_c.h
- src/video/arm/SDL_sve2_blit_A.c
- src/video/arm/SDL_sve2_blit_A.h
- src/video/arm/SDL_sve2_blit_N.c
- src/video/arm/SDL_sve2_blit_N.h
- src/video/arm/SDL_sve2_extension.h
- src/video/arm/SDL_sve2_swizzle.h
- src/video/sdlgenblit.pl
- src/video/windows/SDL_windowsshape.c
- src/video/x11/SDL_x11shape.c
- test/testautomation_intrinsics.c
- test/testautomation_main.c
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c

</details>



This document describes SDL's optimized surface blitting system, which efficiently copies pixel data between `SDL_Surface` objects with format conversion, blending, and color modulation. The system uses a caching mechanism and hierarchical function selection to choose the fastest possible blit implementation for each source-destination pair.

For information about the `SDL_Surface` structure itself and pixel manipulation operations, see Surface and Pixel Manipulation. For pixel format details, see Pixel Format System.

## Overview

The optimized blitting pipeline selects and caches the most efficient blit function based on surface formats, blend modes, color keys, and other parameters. When `SDL_BlitSurface()` is called, SDL validates a cached `SDL_BlitMap` structure that contains the optimal blit function pointer. If the cache is invalid (due to palette changes or first use), `SDL_CalculateBlit()` selects the best implementation from a hierarchy of specialized blitters.

### Blitting Pipeline Flow

```mermaid
graph TD
    App["SDL_BlitSurface()"]
    ClipCheck["SDL_GetRectClick(): Clip rectangles"]
    ValidMap["SDL_ValidateMap(): Check BlitMap cache"]
    ValidQ{"BlitMap valid?"}
    CalcBlit["SDL_CalculateBlit(): Select optimal blit function"]
    UpdateMap["Store selected function in SDL_BlitMap"]
    CallBlit["Execute cached blit function"]
    LockSurfaces["SDL_LockSurface() if needed"]
    SetupInfo["Setup SDL_BlitInfo parameters"]
    RunBlit["Run blit loop (SIMD/RLE/Slow)"]
    UnlockSurfaces["SDL_UnlockSurface()"]
    Done["Return"]
    
    App --> ClipCheck
    ClipCheck --> ValidMap
    ValidMap --> ValidQ
    ValidQ -->|Invalid| CalcBlit
    ValidQ -->|Valid| CallBlit
    CalcBlit --> UpdateMap
    UpdateMap --> CallBlit
    CallBlit --> LockSurfaces
    LockSurfaces --> SetupInfo
    SetupInfo --> RunBlit
    RunBlit --> UnlockSurfaces
    UnlockSurfaces --> Done
```

Sources: [src/video/SDL_surface.c:1018-1095](), [src/video/SDL_blit.c:32-95]()

## BlitMap Cache System

The `SDL_BlitMap` structure caches the selected blit function and related parameters to avoid re-evaluating the optimal blitter on every call. The cache is invalidated when surface properties change, such as palette modifications or blend mode updates.

### SDL_BlitMap Structure

| Field | Type | Purpose |
|-------|------|---------|
| `identity` | `int` | Flag indicating if src and dst formats are identical |
| `blit` | `SDL_Blit` | Cached high-level blit function pointer |
| `data` | `void*` | Additional data (e.g., RLE encoded surface) |
| `info` | `SDL_BlitInfo` | Parameters for the blit operation |
| `dst_palette_version` | `Uint32` | Destination palette version for cache validation |
| `src_palette_version` | `Uint32` | Source palette version for cache validation |

The `SDL_BlitInfo` structure passed to blit functions contains all necessary parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `src`, `dst` | `Uint8*` | Source and destination pixel pointers |
| `src_w`, `src_h`, `dst_w`, `dst_h` | `int` | Dimensions of blit region |
| `src_pitch`, `dst_pitch` | `int` | Bytes per row in source and destination |
| `src_fmt`, `dst_fmt` | `const SDL_PixelFormatDetails*` | Pixel format details |
| `flags` | `int` | Blit operation flags (blend mode, colorkey, RLE) |
| `r`, `g`, `b`, `a` | `Uint8` | Color and alpha modulation values |
| `colorkey` | `Uint32` | Color key value for transparency |
| `table` | `Uint8*` | Palette mapping table (for indexed formats) |

Sources: [src/video/SDL_blit.h:56-105]()

### Cache Validation Process

```mermaid
graph TD
    Validate["SDL_ValidateMap()"]
    CheckSrc{"src valid?"}
    CheckDst{"dst valid?"}
    CheckPalSrc{"src palette changed?"}
    CheckPalDst{"dst palette changed?"}
    CalcBlit["SDL_CalculateBlit()"]
    UpdateInfo["Update SDL_BlitInfo structure"]
    Valid["Return valid"]
    
    Validate --> CheckSrc
    CheckSrc -->|No| CalcBlit
    CheckDst -->|No| CalcBlit
    CheckSrc -->|Yes| CheckDst
    CheckDst -->|Yes| CheckPalSrc
    CheckPalSrc -->|Yes| CalcBlit
    CheckPalSrc -->|No| CheckPalDst
    CheckPalDst -->|Yes| CalcBlit
    CheckPalDst -->|No| UpdateInfo
    CalcBlit --> UpdateInfo
    UpdateInfo --> Valid
```

Sources: [src/video/SDL_blit.c:32-95]()

## Blit Function Selection

The `SDL_CalculateBlit()` function implements a hierarchical selection process that checks for increasingly specialized blit functions before falling back to the generic slow blitter.

### Selection Hierarchy

```mermaid
graph TD
    Start["SDL_CalculateBlit()"]
    IdentityCheck{"Identity blit?<br/>(same format, no effects)"}
    IdentityBlit["SDL_BlitCopy: memcpy-based fast path"]
    RLECheck{"RLE acceleration<br/>available?"}
    RLEBlit["RLE blit functions"]
    CheckFormat{"Common format<br/>combination?"}
    AutoBlit["Auto-generated optimized blitters<br/>(SDL_blit_auto.c)"]
    Check0{"Indexed<br/>format?"}
    Blit0["SDL_CalculateBlit0():<br/>1/2/4/8-bit indexed blitters"]
    Check1{"Palette<br/>source?"}
    Blit1["SDL_CalculateBlit1():<br/>8-bit source blitters"]
    CheckN{"Standard<br/>RGB formats?"}
    BlitN["SDL_CalculateBlitN():<br/>Format-specific fast paths"]
    CheckA{"Alpha<br/>blending?"}
    BlitA["SDL_CalculateBlitA():<br/>Alpha blending blitters"]
    SlowBlit["SDL_Blit_Slow():<br/>Generic fallback"]
    Done["Store in SDL_BlitMap"]
    
    Start --> IdentityCheck
    IdentityCheck -->|Yes| IdentityBlit
    IdentityCheck -->|No| RLECheck
    RLECheck -->|Yes| RLEBlit
    RLECheck -->|No| CheckFormat
    CheckFormat -->|Yes| AutoBlit
    CheckFormat -->|No| Check0
    Check0 -->|Yes| Blit0
    Check0 -->|No| Check1
    Check1 -->|Yes| Blit1
    Check1 -->|No| CheckN
    CheckN -->|Yes| BlitN
    CheckN -->|No| CheckA
    CheckA -->|Yes| BlitA
    CheckA -->|No| SlowBlit
    
    IdentityBlit --> Done
    RLEBlit --> Done
    AutoBlit --> Done
    Blit0 --> Done
    Blit1 --> Done
    BlitN --> Done
    BlitA --> Done
    SlowBlit --> Done
```

Sources: [src/video/SDL_blit.c:97-217]()

### Blit Function Categories

| Category | Source File | Purpose | Example Use Cases |
|----------|-------------|---------|-------------------|
| Identity | `SDL_blit_copy.c` | Fast memcpy when formats match | Screen refresh, buffer swap |
| RLE | `SDL_RLEaccel.c` | Run-length encoded surfaces | Sprites with colorkey, transparent UI |
| Auto-generated | `SDL_blit_auto.c` | Generated 32-bit format conversions | ARGB8888 ↔ RGBA8888 |
| Indexed (0-bit) | `SDL_blit_0.c` | 1/2/4-bit indexed sources | Monochrome fonts, low-color icons |
| Indexed (1-bit) | `SDL_blit_1.c` | 8-bit indexed sources | Paletted images, retro graphics |
| N-bit | `SDL_blit_N.c` | Common RGB format conversions | RGB565 ↔ XRGB8888 conversions |
| Alpha | `SDL_blit_A.c` | Alpha blending operations | Translucent overlays, fading effects |
| Slow | `SDL_blit_slow.c` | Generic pixel-by-pixel fallback | Uncommon format pairs, HDR surfaces |

Sources: [src/video/SDL_blit.c:97-217](), [src/video/SDL_blit.h:108-114]()

## Identity Blits

Identity blits handle the special case where source and destination surfaces have identical formats and no color modulation, alpha blending, or color keying is required. This allows using fast memory copy operations.

The identity check in `SDL_CalculateBlit()` sets `map->identity = 1` when:
- `src->format == dst->format`
- No color modulation (`r == 255 && g == 255 && b == 255 && a == 255`)
- No color key (`!(info->flags & SDL_COPY_COLORKEY)`)
- Blend mode is `SDL_BLENDMODE_NONE`

Sources: [src/video/SDL_blit.c:97-217](), [src/video/SDL_blit_copy.c:1-150]()

## RLE Acceleration

Run-Length Encoding (RLE) provides a significant performance boost for surfaces with large transparent or repeated pixel regions, commonly used in sprites and UI elements with color keys or alpha channels.

### RLE Encoding Format

RLE encodes surfaces as a stream of segments: `<skip> <run> <data>`.
- `<skip>`: Number of transparent pixels to skip.
- `<run>`: Number of opaque pixels to copy.
- `<data>`: The actual pixel values to blit.

Two encoding schemes exist:
1. **Colorkey RLE**: For surfaces with binary transparency.
2. **Alpha RLE**: For surfaces with per-pixel alpha values.

RLE surfaces are marked with the `SDL_INTERNAL_SURFACE_RLEACCEL` flag. The encoded data is stored in `map->data` and freed when the surface is destroyed.

Sources: [src/video/SDL_RLEaccel.c:1-1850](), [src/video/SDL_blit.c:141-158]()

## Auto-Generated Optimized Blitters

SDL uses a generation script to produce hundreds of optimized blit functions for common 32-bit format conversions. These include SIMD implementations for SSE2, SSE4.1, AVX2, NEON, LSX, and LASX.

### Auto-Generated Blitter Selection

```mermaid
graph TD
    CheckFormats{"Both src and dst<br/>in auto-generated set?"}
    DetectCPU["Detect CPU capabilities:<br/>SDL_HasAVX2(), SDL_HasSSE2()"]
    SearchTable["Search SDL_GeneratedBlitFuncTable"]
    CheckCPU{"CPU supports<br/>blit variant?"}
    UseOptimized["Use SIMD-optimized blit"]
    UseGeneric["Use generic C blit"]
    StoreFunc["Store function pointer"]
    Continue["Continue to other blitters"]
    
    CheckFormats -->|Yes| DetectCPU
    CheckFormats -->|No| Continue
    DetectCPU --> SearchTable
    SearchTable --> CheckCPU
    CheckCPU -->|Yes| UseOptimized
    CheckCPU -->|No| UseGeneric
    UseOptimized --> StoreFunc
    UseGeneric --> StoreFunc
```

Sources: [src/video/SDL_blit_auto.c:1-20000](), [src/video/SDL_blit_auto.h:1-30]()

## Format-Specific Fast Paths

### SDL_CalculateBlitN: N-bit Format Conversions

Provides optimized blitters for common RGB format conversions, including SIMD variants.

**SIMD Implementations:**
- **SSE2/SSE4.1**: `Blit888to888SurfaceAlphaSSE2` [src/video/SDL_blit_A.c:176-243]().
- **AltiVec**: Includes cache prefetching control using `DST_CTRL` [src/video/SDL_blit_N.c:113-115]().
- **NEON/LSX**: Architecture-specific vector processing for ARM and LoongArch [include/SDL3/SDL_intrin.h:86-100]().

Sources: [src/video/SDL_blit_N.c:1-5000](), [src/video/SDL_blit_A.c:1-2000]()

## Generic Slow Blitter

The `SDL_Blit_Slow()` function serves as the universal fallback. It handles all possible pixel format combinations, scaling, and blend modes through a generic pixel-by-pixel approach.

### Slow Blitter Pipeline

```mermaid
graph TD
    Start["SDL_Blit_Slow()"]
    GetAccess["GetPixelAccessMethod():<br/>Index8, RGB, RGBA, 10Bit, Large"]
    InitScale["Initialize scaling increments"]
    LoopY["For each destination row"]
    LoopX["For each destination pixel"]
    CalcSrcPos["Calculate source position"]
    ReadSrc["Read source pixel using access method"]
    CheckColorkey{"Colorkey?"}
    CheckBlend{"Blending?"}
    ReadDst["Read destination pixel"]
    BlendPixel["ALPHA_BLEND_RGB()"]
    ConvertFormat["Convert to destination format"]
    WriteDst["Write destination pixel"]
    
    Start --> GetAccess
    GetAccess --> InitScale
    InitScale --> LoopY
    LoopY --> LoopX
    LoopX --> CalcSrcPos
    CalcSrcPos --> ReadSrc
    ReadSrc --> CheckColorkey
    CheckColorkey -->|Match| LoopX
    CheckColorkey -->|No match| CheckBlend
    CheckBlend -->|Yes| ReadDst
    ReadDst --> BlendPixel
    BlendPixel --> ConvertFormat
    CheckBlend -->|No| ConvertFormat
    ConvertFormat --> WriteDst
    WriteDst --> LoopX
```

Sources: [src/video/SDL_blit_slow.c:54-245]()

## Tiled and 9-Grid Blitting

SDL3 introduces specialized blitting modes for UI and background rendering:

- **Tiled Blitting**: Repeatedly blits a source surface to fill a destination area using `SDL_BlitSurfaceTiled` [include/SDL3/SDL_surface.h:614-633]().
- **9-Grid (Nine-Slice) Blitting**: Scales a surface while preserving corners or edges via `SDL_BlitSurface9Grid` [include/SDL3/SDL_surface.h:640-664]().

These operations leverage the underlying optimized blitting pipeline but include additional logic to handle coordinates and scaling segments. Scaling behavior is influenced by `SDL_ScaleMode` (Nearest, Linear, or PixelArt) [include/SDL3/SDL_surface.h:87-93]().

Sources: [include/SDL3/SDL_surface.h:614-664](), [src/video/SDL_surface.c:1150-1250]()

---

