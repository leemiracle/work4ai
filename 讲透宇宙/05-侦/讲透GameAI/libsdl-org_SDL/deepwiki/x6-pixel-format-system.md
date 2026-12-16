<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Pixel Format System · fetched 2026-11-12 -->

# Pixel Format System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_slow.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_surface.c
- src/video/sdlgenblit.pl
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c
- test/testcolorspace.c

</details>



The Pixel Format System defines how SDL represents and manipulates pixel data in memory. This system provides format enumeration, classification, color component extraction/packing, palette management, and utilities for converting between different pixel representations.

For information about surface-level pixel manipulation, see [Surface and Pixel Manipulation](). For pixel blitting operations, see [Optimized Blitting Pipeline]().

## Format Enumeration and Encoding

SDL defines pixel formats using a compact 32-bit encoding scheme that embeds type, ordering, layout, and size information directly in the format constant.

### Format Constant Encoding

```mermaid
graph LR
    subgraph "SDL_PixelFormat 32-bit Value"
        FLAG["Bits 31-28<br/>Flag (0x1)"]
        TYPE["Bits 27-24<br/>SDL_PixelType"]
        ORDER["Bits 23-20<br/>Order"]
        LAYOUT["Bits 19-16<br/>Layout"]
        BITS["Bits 15-8<br/>Bits per pixel"]
        BYTES["Bits 7-0<br/>Bytes per pixel"]
    end
    
    FLAG --> DEFINE["SDL_DEFINE_PIXELFORMAT()<br/>macro"]
    TYPE --> DEFINE
    ORDER --> DEFINE
    LAYOUT --> DEFINE
    BITS --> DEFINE
    BYTES --> DEFINE
    
    DEFINE --> CONST["SDL_PIXELFORMAT_ARGB8888<br/>0x16362004"]
```

Sources: [include/SDL3/SDL_pixels.h:259-261]()

The `SDL_DEFINE_PIXELFORMAT` macro constructs format constants from component values:

```c
#define SDL_DEFINE_PIXELFORMAT(type, order, layout, bits, bytes) \
    ((1 << 28) | ((type) << 24) | ((order) << 20) | ((layout) << 16) | \
     ((bits) << 8) | ((bytes) << 0))
```

For FourCC formats (YUV, MJPEG), the `SDL_DEFINE_PIXELFOURCC` macro is used instead, which packs four characters into a 32-bit value.

Sources: [include/SDL3/SDL_pixels.h:235-261]()

### Format Type Hierarchy

```mermaid
graph TB
    FORMAT["SDL_PixelFormat"]
    
    FORMAT --> INDEXED["Indexed Formats<br/>SDL_PIXELTYPE_INDEX*"]
    FORMAT --> PACKED["Packed Formats<br/>SDL_PIXELTYPE_PACKED*"]
    FORMAT --> ARRAY["Array Formats<br/>SDL_PIXELTYPE_ARRAY*"]
    FORMAT --> FOURCC["FourCC Formats<br/>YUV/MJPEG"]
    
    INDEXED --> INDEX1["INDEX1LSB/MSB<br/>1 bit per pixel"]
    INDEXED --> INDEX2["INDEX2LSB/MSB<br/>2 bits per pixel"]
    INDEXED --> INDEX4["INDEX4LSB/MSB<br/>4 bits per pixel"]
    INDEXED --> INDEX8["INDEX8<br/>8 bits per pixel"]
    
    PACKED --> PACKED8["PACKED8<br/>RGB332"]
    PACKED --> PACKED16["PACKED16<br/>RGB565, ARGB4444, etc"]
    PACKED --> PACKED32["PACKED32<br/>ARGB8888, XRGB2101010, etc"]
    
    ARRAY --> ARRAYU8["ARRAYU8<br/>RGB24, BGR24"]
    ARRAY --> ARRAYU16["ARRAYU16<br/>RGB48, RGBA64"]
    ARRAY --> ARRAYU32["ARRAYU32<br/>Reserved"]
    ARRAY --> ARRAYF16["ARRAYF16<br/>RGB48_FLOAT, RGBA64_FLOAT"]
    ARRAY --> ARRAYF32["ARRAYF32<br/>RGB96_FLOAT, RGBA128_FLOAT"]
    
    FOURCC --> YUV["YV12, IYUV, YUY2<br/>UYVY, YVYU, NV12<br/>NV21, P010"]
    FOURCC --> MJPG["MJPG"]
```

Sources: [include/SDL3/SDL_pixels.h:134-150](), [include/SDL3/SDL_pixels.h:548-672]()

### Component Ordering

Packed formats specify component order using `SDL_PackedOrder`:
- `XRGB`, `RGBX` - RGB with unused bits.
- `ARGB`, `RGBA`, `ABGR`, `BGRA` - RGB with alpha.

Array formats specify order using `SDL_ArrayOrder`:
- `RGB`, `BGR` - Byte-ordered RGB.
- `RGBA`, `ARGB`, `BGRA`, `ABGR` - Byte-ordered with alpha.

Indexed formats specify bit ordering using `SDL_BitmapOrder`:
- `4321` (LSB first) - Rightmost pixel in low bits.
- `1234` (MSB first) - Leftmost pixel in high bits.

Sources: [include/SDL3/SDL_pixels.h:157-196]()

## Format Details and Classification

### SDL_PixelFormatDetails Structure

The `SDL_PixelFormatDetails` structure provides expanded information about a format, including bit masks and shifts used for component manipulation.

```mermaid
graph TB
    FMT["SDL_PixelFormat<br/>enum constant"]
    DETAILS["SDL_PixelFormatDetails"]
    
    FMT --> |"SDL_GetPixelFormatDetails()"| DETAILS
    
    DETAILS --> FORMAT["format<br/>Original enum value"]
    DETAILS --> BPP["bits_per_pixel<br/>bytes_per_pixel"]
    DETAILS --> MASKS["Rmask, Gmask<br/>Bmask, Amask"]
    DETAILS --> SHIFTS["Rshift, Gshift<br/>Bshift, Ashift"]
    DETAILS --> BITS["Rbits, Gbits<br/>Bbits, Abits"]
    
    MASKS --> EXTRACT["Component<br/>Extraction"]
    SHIFTS --> EXTRACT
    BITS --> LOOKUP["Lookup Table<br/>Selection"]
```

Sources: [include/SDL3/SDL_pixels.h:780-832](), [src/video/SDL_pixels.c:657-927]()

Format details are cached internally. The structure contains masks, shifts, and precision bits for each channel, allowing the software blitter to perform conversions without re-calculating these values from the format constant.

Sources: [src/video/SDL_pixels.c:557-655]()

### Classification Macros

SDL provides macros to classify format characteristics:

| Macro | Purpose | Example Usage |
|-------|---------|---------------|
| `SDL_ISPIXELFORMAT_INDEXED()` | Check if format uses palette | `INDEX8` → true |
| `SDL_ISPIXELFORMAT_PACKED()` | Check if components packed in integer | `ARGB8888` → true |
| `SDL_ISPIXELFORMAT_ARRAY()` | Check if components in byte array | `RGB24` → true |
| `SDL_ISPIXELFORMAT_ALPHA()` | Check if format has alpha channel | `RGBA8888` → true |
| `SDL_ISPIXELFORMAT_10BIT()` | Check if format is 10-bit | `XRGB2101010` → true |
| `SDL_ISPIXELFORMAT_FLOAT()` | Check if format uses floating point | `RGBA64_FLOAT` → true |
| `SDL_ISPIXELFORMAT_FOURCC()` | Check if format is FourCC (YUV) | `YV12` → true |

Sources: [include/SDL3/SDL_pixels.h:382-507]()

## Color Component Extraction and Packing

### Bit Expansion Lookup Tables

SDL uses pre-computed lookup tables to expand partial-bit color components (e.g., 5-bit or 6-bit) to a full 8-bit range (0-255).

```mermaid
graph LR
    BITS["Component Bits<br/>(e.g., 5-bit red)"]
    VALUE["Raw Value<br/>(0-31)"]
    
    BITS --> SELECT["Select Lookup Table<br/>SDL_expand_byte[bits]"]
    VALUE --> INDEX["Index into Table"]
    
    SELECT --> TABLE["lookup_5[]<br/>Pre-computed<br/>0→0, 31→255"]
    INDEX --> TABLE
    
    TABLE --> EXPANDED["8-bit Value<br/>(0-255)"]
```

Sources: [src/video/SDL_pixels.c:92-138](), [src/video/SDL_blit.h:27-28]()

The expansion tables map N-bit values to 8-bit values using bit replication. For 10-bit formats, a separate `SDL_expand_byte_10` table expands 8-bit values to 10-bit range.

Sources: [src/video/SDL_pixels.c:141-144]()

### Pixel Component Macros

The internal blit system defines macros for component extraction and packing:

**RGB Extraction:**
- `RGB_FROM_PIXEL(Pixel, fmt, r, g, b)`: Extracts R, G, B using bitmasks and `SDL_expand_byte`.
- `DISEMBLE_RGB(src, srcbpp, srcfmt, Pixel, r, g, b)`: Retrieves a pixel from memory and extracts components.

**RGBA Extraction:**
- `RGBA_FROM_PIXEL(Pixel, fmt, r, g, b, a)`: Extracts R, G, B, A.
- `DISEMBLE_RGBA(src, srcbpp, srcfmt, Pixel, r, g, b, a)`: Retrieves a pixel and extracts components.

Sources: [src/video/SDL_blit.h:129-228]()

### Color Mapping Functions

```mermaid
graph TB
    subgraph "Color to Pixel"
        RGB["r, g, b, a<br/>8-bit values"]
        FMT["SDL_PixelFormatDetails"]
        
        RGB --> MAP["SDL_MapRGBA()"]
        FMT --> MAP
        MAP --> PIXEL["Uint32 pixel"]
        
        PIXEL --> SHIFT["Shift components<br/>by Rshift, Gshift, etc"]
        SHIFT --> MASK["Apply masks<br/>Rmask, Gmask, etc"]
        MASK --> PACKED["Packed pixel value"]
    end
    
    subgraph "Pixel to Color"
        PIXEL2["Uint32 pixel"]
        FMT2["SDL_PixelFormatDetails"]
        
        PIXEL2 --> GET["SDL_GetRGBA()"]
        FMT2 --> GET
        
        GET --> EXTRACT["Extract components<br/>using masks/shifts"]
        EXTRACT --> EXPAND["Expand to 8-bit<br/>via lookup tables"]
        EXPAND --> RGB2["r, g, b, a<br/>8-bit values"]
    end
```

Sources: [src/video/SDL_pixels.c:1082-1224]()

Key functions:
- `SDL_MapRGB()` / `SDL_MapRGBA()`: Convert 8-bit component values to a pixel value for a specific format. [src/video/SDL_pixels.c:1082-1110]()
- `SDL_GetRGB()` / `SDL_GetRGBA()`: Extract 8-bit component values from a pixel value. [src/video/SDL_pixels.c:1153-1224]()
- `SDL_MapSurfaceRGBA()`: Surface-aware mapping that handles palettes if the surface is indexed. [include/SDL3/SDL_surface.h:698-706]()

## Palette System

### Palette Structure and Lifecycle

```mermaid
graph TB
    PAL["SDL_Palette"]
    COLORS["colors[]<br/>SDL_Color array"]
    NCOLORS["ncolors<br/>Number of entries"]
    REFCOUNT["refcount<br/>Reference count"]
    VERSION["version<br/>Modification counter"]
    
    PAL --> COLORS
    PAL --> NCOLORS
    PAL --> REFCOUNT
    PAL --> VERSION
    
    CREATE["SDL_CreatePalette(ncolors)"]
    SURFACE["SDL_Surface"]
    
    CREATE --> PAL
    PAL --> |"SDL_SetSurfacePalette()"| SURFACE
    SURFACE --> |"Increments refcount"| PAL
    
    SET["SDL_SetPaletteColors()"]
    SET --> |"Updates colors[]<br/>Increments version"| PAL
```

Sources: [include/SDL3/SDL_pixels.h:898-916](), [src/video/SDL_pixels.c:929-1080]()

The palette system supports reference counting, allowing multiple surfaces to share the same palette. The `version` field is incremented whenever colors are updated via `SDL_SetPaletteColors()`, signaling to the blit system that cached mappings (like the `palette_map` in `SDL_BlitInfo`) must be recalculated.

Sources: [src/video/SDL_pixels.c:1016-1025](), [src/video/SDL_pixels.c:1034-1080]()

### Palette Mapping for Blits

When blitting between different indexed surfaces or to an RGB surface, SDL uses a mapping table to accelerate the process.

```mermaid
graph LR
    SRC_PAL["Source Palette<br/>colors[256]"]
    DST_FMT["Destination Format<br/>RGB888"]
    
    SRC_PAL --> MAP["SDL_BlitMap<br/>palette_map hash"]
    DST_FMT --> MAP
    
    MAP --> CACHE["Cached pixel<br/>conversions"]
    
    INDEX["Palette Index<br/>(0-255)"]
    INDEX --> LOOKUP["Hash Table Lookup"]
    LOOKUP --> CACHE
    CACHE --> PIXEL["Destination Pixel"]
```

Sources: [src/video/SDL_blit.c:108-134](), [src/video/SDL_blit_slow.c:54-161]()

The `SDL_BlitMap` structure maintains `src_palette_version` and `dst_palette_version`. If these don't match the current palette versions, the mapping is invalidated and recalculated.

Sources: [src/video/SDL_blit.h:94-105]()

## Format Conversion Utilities

### Format Detection

SDL provides utilities to identify a pixel format based on bitmasks or to retrieve masks for a known format.

**SDL_GetPixelFormatForMasks()**: Finds the closest matching `SDL_PixelFormat` for a given bit depth and RGBA masks.

```mermaid
graph TB
    BPP["Bits per pixel"]
    MASKS["R/G/B/A masks"]
    
    BPP --> DETECT["SDL_GetPixelFormatForMasks()"]
    MASKS --> DETECT
    
    DETECT --> CHECK["Check common<br/>format patterns"]
    CHECK --> MATCH1["8 bpp → INDEX8 or RGB332"]
    CHECK --> MATCH2["16 bpp → RGB565, ARGB1555, etc"]
    CHECK --> MATCH3["24 bpp → RGB24 or BGR24"]
    CHECK --> MATCH4["32 bpp → ARGB8888, XRGB8888, etc"]
    
    MATCH1 --> FORMAT["SDL_PixelFormat"]
    MATCH2 --> FORMAT
    MATCH3 --> FORMAT
    MATCH4 --> FORMAT
```

Sources: [src/video/SDL_pixels.c:399-548]()

**SDL_GetMasksForPixelFormat()**: Decomposes a format constant into its constituent masks and bit depth.

Sources: [src/video/SDL_pixels.c:227-397]()

## Colorspace Integration

Pixel formats are closely tied to colorspaces, which define how the numeric values in the pixels map to real-world colors.

```mermaid
graph TB
    SURFACE["SDL_Surface"]
    FORMAT["format<br/>SDL_PIXELFORMAT_RGBA8888"]
    COLORSPACE["colorspace<br/>SDL_COLORSPACE_SRGB"]
    FMT_DETAILS["SDL_PixelFormatDetails<br/>masks, shifts, bits"]
    
    SURFACE --> FORMAT
    SURFACE --> COLORSPACE
    
    FORMAT --> |"SDL_GetPixelFormatDetails()"| FMT_DETAILS
    FORMAT --> |"SDL_GetDefaultColorspaceForFormat()"| DEFAULT_CS["Default Colorspace"]
    
    FMT_DETAILS --> PIXEL_OPS["Pixel component<br/>extraction/packing"]
    COLORSPACE --> COLOR_OPS["Color interpretation<br/>sRGB, linear, HDR"]
    
    PIXEL_OPS --> BLIT["Blit operations"]
    COLOR_OPS --> BLIT
```

Sources: [src/video/SDL_surface.c:137-189](), [src/video/SDL_pixels_c.h:33]()

When a surface is created, if no colorspace is specified, SDL assigns a default based on the format:
- **YUV Formats**: Typically assigned `SDL_COLORSPACE_BT709_FULL` or similar.
- **Floating Point Formats**: Assigned `SDL_COLORSPACE_SRGB_LINEAR`.
- **Standard RGB Formats**: Assigned `SDL_COLORSPACE_SRGB`.

Sources: [src/video/SDL_surface.c:169-173]()

## Blit System Integration

The pixel format system drives the software blitting pipeline. `SDL_CalculateBlit()` selects the most appropriate blit function based on source and destination formats, flags (like colorkey or alpha blending), and CPU features.

```mermaid
graph TB
    SRC["Source Surface<br/>format, palette"]
    DST["Destination Surface<br/>format, palette"]
    
    SRC --> MAP["SDL_BlitMap"]
    DST --> MAP
    
    MAP --> VALIDATE["SDL_CalculateBlit()<br/>Select blit function"]
    
    VALIDATE --> IDENTITY["Identity check<br/>Same format?"]
    IDENTITY --> |"Yes"| COPY["SDL_BlitCopy<br/>memcpy"]
    IDENTITY --> |"No"| SELECT["Select converter"]
    
    SELECT --> AUTO["Auto-generated<br/>format converters"]
    SELECT --> OPTIMIZED["Hand-optimized<br/>SIMD converters"]
    SELECT --> SLOW["SDL_Blit_Slow<br/>Generic converter"]
    
    AUTO --> BLIT_INFO["SDL_BlitInfo<br/>src_fmt, dst_fmt<br/>conversion params"]
    OPTIMIZED --> BLIT_INFO
    SLOW --> BLIT_INFO
```

Sources: [src/video/SDL_blit.c:188-218](), [src/video/SDL_blit.c:134-184]()

The system uses `SDL_ChooseBlitFunc` to iterate through a table of available blitters, matching the source/destination format pair and required flags. If no optimized blitter is found, it falls back to `SDL_Blit_Slow`.

Sources: [src/video/SDL_blit.c:134-184](), [src/video/SDL_blit_slow.c:54-161]()

---

