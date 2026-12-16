<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · extra page Common Image Formats · fetched 2026-11-12 -->

# Common Image Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/text/gimptextlayout.c
- plug-ins/common/animation-optimize.c
- plug-ins/common/file-csource.c
- plug-ins/common/file-farbfeld.c
- plug-ins/common/file-gegl.c
- plug-ins/common/file-heif.c
- plug-ins/common/file-html-table.c
- plug-ins/common/file-jpegxl.c
- plug-ins/common/file-lnk.c
- plug-ins/common/file-mng.c
- plug-ins/common/file-pdf-export.c
- plug-ins/common/file-png.c
- plug-ins/common/file-pnm.c
- plug-ins/common/file-psp.c
- plug-ins/common/file-qoi.c
- plug-ins/common/file-raw-data.c
- plug-ins/common/file-tga.c
- plug-ins/common/file-xbm.c
- plug-ins/common/file-xmc.c
- plug-ins/file-bmp/bmp.c
- plug-ins/file-dds/bc7.c
- plug-ins/file-dds/bc7.h
- plug-ins/file-dds/bc7enc_rdo/bc7enc.c
- plug-ins/file-dds/bc7enc_rdo/bc7enc.h
- plug-ins/file-dds/dds.c
- plug-ins/file-dds/dds.h
- plug-ins/file-dds/ddsread.c
- plug-ins/file-dds/ddsread.h
- plug-ins/file-dds/ddswrite.c
- plug-ins/file-dds/ddswrite.h
- plug-ins/file-dds/dxt.c
- plug-ins/file-dds/formats.c
- plug-ins/file-dds/formats.h
- plug-ins/file-dds/meson.build
- plug-ins/file-faxg3/faxg3.c
- plug-ins/file-icns/file-icns-export.c
- plug-ins/file-icns/file-icns-export.h
- plug-ins/file-icns/file-icns-load.c
- plug-ins/file-icns/file-icns.c
- plug-ins/file-ico/ico-dialog.c
- plug-ins/file-ico/ico-dialog.h
- plug-ins/file-ico/ico-export.c
- plug-ins/file-ico/ico-export.h
- plug-ins/file-ico/ico-load.c
- plug-ins/file-ico/ico-load.h
- plug-ins/file-ico/ico.c
- plug-ins/file-ico/ico.h
- plug-ins/file-jpeg/jpeg-load.c
- plug-ins/file-jpeg/jpeg-load.h
- plug-ins/file-jpeg/jpeg.c
- plug-ins/file-jpeg/jpeg.h
- plug-ins/file-sgi/sgi-lib.c
- plug-ins/file-sgi/sgi.c
- plug-ins/file-tiff/file-tiff-load.c
- plug-ins/file-tiff/file-tiff-load.h
- plug-ins/file-tiff/file-tiff.c
- plug-ins/file-tiff/file-tiff.h
- plug-ins/file-webp/file-webp.c

</details>



This page documents the implementation of common image format support in GIMP. It explains how GIMP loads and exports various raster image formats through its plugin system. The focus is on TIFF, JPEG, PNG, HEIF/AVIF, WebP, DDS, and other commonly used formats, their capabilities, and how they're integrated into GIMP's architecture.

## File Format Plugin Architecture

All image format plugins in GIMP follow a common structure that enables consistent handling of different file formats. Most plugins now use the `GimpPlugIn` class-based registration system introduced in GIMP 3.0.

### Plugin Structure Diagram
This diagram maps the natural language concepts of "Loading" and "Exporting" to the specific code entities used in the plugin system.

```mermaid
graph TD
    subgraph "Plugin Registration (Code Entities)"
        GimpPlugIn["GimpPlugIn Subclass"]
        QueryProcs["query_procedures()"]
        CreateProc["create_procedure()"]
        LoadProc["GimpLoadProcedure"]
        ExportProc["GimpExportProcedure"]
        
        GimpPlugIn -->|overrides| QueryProcs
        GimpPlugIn -->|overrides| CreateProc
        CreateProc -->|instantiates| LoadProc
        CreateProc -->|instantiates| ExportProc
    end

    subgraph "Execution Flow"
        LoadFunc["load_image() / read_func()"]
        ExportFunc["export_image() / write_func()"]
        
        LoadProc -->|runs| LoadFunc
        ExportProc -->|runs| ExportFunc
    end
```
Sources: [plug-ins/file-tiff/file-tiff.c:127-135](), [plug-ins/common/file-png.c:101-108](), [plug-ins/common/file-heif.c:58-69](), [plug-ins/file-dds/dds.c:46-57]()

## Supported Image Formats

### TIFF Format
TIFF support is implemented using `libtiff`. It supports advanced features like multi-page loading (where each page becomes a GIMP layer or a separate image) and Sketchbook/Alias layer metadata.

- **Loading**: Handled by `tiff_load()` which calls `load_image()` in [plug-ins/file-tiff/file-tiff-load.c:265-376]().
- **Color Modes**: Supports `GIMP_TIFF_INDEXED`, `GIMP_TIFF_GRAY`, and `GIMP_TIFF_GRAY_MINISWHITE` [plug-ins/file-tiff/file-tiff-load.c:86-92]().
- **Compression**: Supports None, LZW, PackBits, Deflate, JPEG, and CCITT Fax 3/4 [plug-ins/file-tiff/file-tiff.c:140-147]().

### PNG and APNG
PNG support uses `libpng`. GIMP also supports APNG (Animated PNG) via a specialized load procedure.

- **Procedures**: `file-png-load`, `file-apng-load`, and `file-png-export` [plug-ins/common/file-png.c:43-45]().
- **Export Formats**: Supports Auto, RGB8, GRAY8, RGBA8, GRAYA8, and 16-bit variants [plug-ins/common/file-png.c:63-74]().
- **APNG Handling**: Uses `APNGFrame` structures to manage animation delays and offsets [plug-ins/common/file-png.c:84-96]().

### HEIF / AVIF / HEIC
The HEIF plugin utilizes `libheif` and supports multiple bit depths and modern compression formats like AV1 (AVIF).

- **Export Variants**: Includes specific procedures for `file-heif-av1-export` and `file-heif-hej2-export` [plug-ins/common/file-heif.c:38-40]().
- **Chroma Subsampling**: Users can choose between RGB, YUV444, YUV422, and YUV420 [plug-ins/common/file-heif.c:50-56]().

### DDS (DirectDraw Surface)
DDS is primarily used in game development. GIMP's implementation supports BCn compression (DXT) and complex surface types.

- **Surface Types**: Supports Cubemaps, Volume Maps, and Texture Arrays [plug-ins/file-dds/ddswrite.c:82-87]().
- **Header Parsing**: Uses `dds_load_info_t` to store version-agnostic header data from standard and DX10 headers [plug-ins/file-dds/ddsread.c:61-84]().
- **Mipmaps**: Can automatically generate or load existing mipmap chains [plug-ins/file-dds/ddswrite.c:118-203]().

## Metadata and Color Profile Handling

GIMP uses a unified metadata system to ensure that EXIF, XMP, and IPTC data are preserved across formats where supported.

```mermaid
graph LR
    subgraph "Metadata Flow (Code Entities)"
        File["Disk File"]
        GimpMetadata["GimpMetadata Object"]
        GimpImage["GimpImage Object"]
        
        File --"gimp_image_metadata_load_prepare"--> GimpMetadata
        GimpMetadata --"gimp_image_metadata_load_finish"--> GimpImage
        GimpImage --"gimp_image_metadata_save_prepare"--> GimpMetadata
        GimpMetadata --"gimp_image_metadata_save_finish"--> File
    end
```
Sources: [plug-ins/file-tiff/file-tiff-load.c:280-310](), [plug-ins/common/file-png.c:120-141](), [plug-ins/common/file-heif.c:81-95]()

### Implementation Details
- **TIFF Profiles**: Uses `load_profile()` to extract ICC profiles directly from the TIFF tags [plug-ins/file-tiff/file-tiff-load.c:96]().
- **JPEG Metadata**: Handles EXIF and XMP through `gexiv2` or format-specific markers.
- **HEIF Metadata**: Integrates with `gexiv2` for high-level metadata manipulation [plug-ins/common/file-heif.c:23]().

## Export Options and Dialogs

Most common formats implement a `save_dialog` or `export_dialog` to provide users with control over compression and metadata embedding.

| Format | Key Export Options | Implementation |
| :--- | :--- | :--- |
| **TIFF** | Compression (LZW/JPEG/etc), Layers as Pages, BigTIFF | `tiff_export_rec` [plug-ins/file-tiff/file-tiff.c:103]() |
| **PNG** | Compression Level, Interlacing, Save Transparency | `export_dialog` [plug-ins/common/file-png.c:168]() |
| **HEIF** | Quality, Encoder Speed, Lossless, Bit Depth | `save_dialog` [plug-ins/common/file-heif.c:133]() |
| **DDS** | Compression Format (DXT1-5/BC7), Mipmaps, Flip | `save_dialog` [plug-ins/file-dds/ddswrite.c:51]() |

## Raw Data Handling
For formats without a formal structure, GIMP provides a `file-raw-data` plugin. This allows loading arbitrary binary data by specifying offsets, planar configuration, and endianness.

- **Planar Config**: Supports `RAW_PLANAR_CONTIGUOUS` and `RAW_PLANAR_SEPARATE` [plug-ins/common/file-raw-data.c:82-86]().
- **Data Types**: Supports unsigned/signed integers and floating point [plug-ins/common/file-raw-data.c:88-93]().
- **Endianness**: Explicit toggle between Little and Big Endian [plug-ins/common/file-raw-data.c:95-99]().

Sources: [plug-ins/common/file-raw-data.c:63-131]()

---

