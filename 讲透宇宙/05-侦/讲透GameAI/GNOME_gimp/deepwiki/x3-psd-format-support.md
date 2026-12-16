<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · extra page PSD Format Support · fetched 2026-11-12 -->

# PSD Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plug-ins/common/file-gif-export.c
- plug-ins/file-jpeg/jpeg-export.c
- plug-ins/file-psd/psd-export.c
- plug-ins/file-psd/psd-export.h
- plug-ins/file-psd/psd-image-res-load.c
- plug-ins/file-psd/psd-layer-res-load.c
- plug-ins/file-psd/psd-load.c
- plug-ins/file-psd/psd-load.h
- plug-ins/file-psd/psd-thumb-load.c
- plug-ins/file-psd/psd-util.c
- plug-ins/file-psd/psd-util.h
- plug-ins/file-psd/psd.c
- plug-ins/file-psd/psd.h
- plug-ins/file-tiff/file-tiff-export.c
- plug-ins/file-webp/file-webp-export.c

</details>



This page documents GIMP's implementation of the Photoshop Document (PSD) file format support. The plugin provides compatibility for loading and exporting Adobe Photoshop native files, including support for layers, groups, paths, and various metadata resources.

## Overview of PSD Format

The PSD format is structured into five distinct sections. GIMP's implementation follows this block-based architecture to parse and reconstruct images.

Title: PSD File Block Architecture
```mermaid
flowchart TD
    subgraph "PSD File Structure"
        header["Header Block<br/>Dimensions, BPC, Mode"]
        colorMode["Color Mode Data Block<br/>Indexed Palettes / Duotone"]
        imageRes["Image Resources Block<br/>Metadata, Paths, Profiles"]
        layerMask["Layer & Mask Information Block<br/>Layer Records & Pixel Data"]
        imageData["Image Data Block<br/>Merged Fallback Image"]
    
        header --> colorMode
        colorMode --> imageRes
        imageRes --> layerMask
        layerMask --> imageData
    end
```

Sources: [plug-ins/file-psd/psd-load.c:50-72](), [plug-ins/file-psd/psd.h:60-159]()

## Loading PSD Files

The loading process is managed primarily in `psd-load.c`. The core entry point is `load_image()`, which orchestrates the sequential reading of the PSD blocks.

Title: PSD Loading Sequence (Code Entities)
```mermaid
sequenceDiagram
    participant P as psd.c
    participant L as psd-load.c:load_image
    participant R as Block Readers
    participant G as GimpImage

    P->>L: Invokes load_image()
    L->>R: read_header_block()
    Note over R: Validates "8BPS" signature
    L->>R: read_color_mode_block()
    L->>R: read_image_resource_block()
    Note over R: Delegates to psd-image-res-load.c
    L->>R: read_layer_block()
    Note over R: Delegates to psd-layer-res-load.c
    L->>L: create_gimp_image()
    L->>G: gimp_image_new()
    L->>L: add_layers()
    Note over L: Processes PSDlayer array
    L-->>P: Returns GimpImage*
```

Sources: [plug-ins/file-psd/psd-load.c:25-30](), [plug-ins/file-psd/psd-load.c:50-75](), [plug-ins/file-psd/psd-thumb-load.c:59-150]()

### Header and Color Mode
The `read_header_block` function extracts the basic image geometry and bit depth. Supported depths include 1, 8, 16, and 32 bits per channel [plug-ins/file-psd/psd-load.c:507-639](). The `read_color_mode_block` specifically handles indexed color tables for `PSD_INDEXED` images [plug-ins/file-psd/psd-load.c:641-727]().

### Image Resources Block
Handled in `psd-image-res-load.c`, this block contains metadata identified by unique IDs.

| Resource ID | Constant | Description |
|-------------|----------|-------------|
| 1005 | `PSD_RESN_INFO` | Resolution and units [plug-ins/file-psd/psd-image-res-load.c:29]() |
| 1039 | `PSD_ICC_PROFILE` | ICC Color Profile [plug-ins/file-psd/psd-image-res-load.c:62]() |
| 1058 | `PSD_EXIF_DATA` | Exif metadata [plug-ins/file-psd/psd-image-res-load.c:78]() |
| 1060 | `PSD_XMP_DATA` | XMP metadata [plug-ins/file-psd/psd-image-res-load.c:80]() |
| 2000-2998 | `PSD_PATH_INFO` | Vector paths [plug-ins/file-psd/psd-image-res-load.c:104]() |

Sources: [plug-ins/file-psd/psd-image-res-load.c:21-123]()

### Layer and Mask Parsing
GIMP converts PSD layer records into `GimpLayer` objects. A significant portion of compatibility logic resides in `psd-layer-res-load.c`, which parses "Additional Layer Information" blocks.

- **Layer Groups**: Identified via `lsct` (Section Divider) or `lsdk` (Nested Section Divider) keys [plug-ins/file-psd/psd-layer-res-load.c:78-79]().
- **Names**: Unicode names are preferred via the `luni` key [plug-ins/file-psd/psd-layer-res-load.c:58]().
- **Clipping**: GIMP handles clipping groups by identifying base layers and their associated clipped layers in `mark_clipping_groups()` [plug-ins/file-psd/psd-load.c:103-107]().

Sources: [plug-ins/file-psd/psd-layer-res-load.c:25-123](), [plug-ins/file-psd/psd-load.c:87-95]()

## Exporting to PSD

Exporting is handled by `psd-export.c`. The plugin attempts to preserve GIMP's layer structure and metadata while conforming to the PSD specification.

Title: PSD Export Data Flow
```mermaid
flowchart LR
    subgraph "psd-export.c"
        Entry["psd_export()"]
        Header["save_header()"]
        CMap["save_color_mode_data()"]
        Res["save_resources()"]
        LMsk["save_layer_and_mask()"]
        Merged["save_data()"]
        
        Entry --> Header
        Header --> CMap
        CMap --> Res
        Res --> LMsk
        LMsk --> Merged
    end
    
    subgraph "GIMP Core API"
        GImg["GimpImage"]
        GLyr["GimpLayer"]
        GPath["GimpPath"]
    end
    
    GImg -- "Iterate Layers" --> Entry
    GPath -- "Iterate Paths" --> Res
```

Sources: [plug-ins/file-psd/psd-export.c:171-205](), [plug-ins/file-psd/psd.c:71-78]()

### Layer Mode Mapping
The utility file `psd-util.c` maintains the `layer_mode_map[]`, which translates between PSD four-character mode codes and `GimpLayerMode` enums.

| PSD Code | GIMP Mode | Exact Match? |
|----------|-----------|--------------|
| `norm` | `GIMP_LAYER_MODE_NORMAL` | TRUE [plug-ins/file-psd/psd-util.c:62]() |
| `mul ` | `GIMP_LAYER_MODE_MULTIPLY` | TRUE [plug-ins/file-psd/psd-util.c:69]() |
| `scrn` | `GIMP_LAYER_MODE_SCREEN` | TRUE [plug-ins/file-psd/psd-util.c:73]() |
| `lddg` | `GIMP_LAYER_MODE_ADDITION` | FALSE [plug-ins/file-psd/psd-util.c:84]() |
| `pass` | `GIMP_LAYER_MODE_PASS_THROUGH` | TRUE [plug-ins/file-psd/psd-util.c:166]() |

Sources: [plug-ins/file-psd/psd-util.c:57-167]()

## Technical Implementation Details

### Compression
The plugin supports RLE (Run-Length Encoding) and RAW data.
- **Loading**: `read_RLE_channel()` decodes PackBits-style compression [plug-ins/file-psd/psd-load.c:129-133]().
- **Exporting**: `save_data()` writes the final merged image data, often utilizing RLE for space efficiency [plug-ins/file-psd/psd-export.c:204]().

### Path Conversion
PSD paths are stored as a series of 26-byte Bezier knot records. GIMP's TIFF plugin also shares some logic for "Photoshop-style" path conversion via `double_to_psd_fixed()` to map GIMP's normalized path coordinates to PSD's fixed-point format [plug-ins/file-tiff/file-tiff-export.c:79-100]().

### Metadata Handling
Metadata is treated as "parasites" if not directly supported by GIMP's internal structures. This ensures that unknown PSD resources are preserved across a load/save cycle [plug-ins/file-psd/psd-image-res-load.c:21-23]().

## Code Architecture Summary

| File | Responsibility |
|------|----------------|
| `psd.c` | Plugin registration and PDB procedure management [plug-ins/file-psd/psd.c:88-122]() |
| `psd-load.c` | Orchestration of the PSD loading pipeline [plug-ins/file-psd/psd-load.c:25-30]() |
| `psd-export.c` | Implementation of the PSD/PSB export logic [plug-ins/file-psd/psd-export.c:1-122]() |
| `psd-image-res-load.c` | Parsing of Image Resource Blocks (Metadata, Paths) [plug-ins/file-psd/psd-image-res-load.c:1-123]() |
| `psd-layer-res-load.c` | Parsing of Additional Layer Information (Groups, Effects) [plug-ins/file-psd/psd-layer-res-load.c:1-123]() |
| `psd-util.c` | Shared utilities: RLE, endian conversion, layer mode mapping [plug-ins/file-psd/psd-util.c:1-167]() |

Sources: [plug-ins/file-psd/psd.h:34-40](), [plug-ins/file-psd/psd-load.h:25-30]()

---

