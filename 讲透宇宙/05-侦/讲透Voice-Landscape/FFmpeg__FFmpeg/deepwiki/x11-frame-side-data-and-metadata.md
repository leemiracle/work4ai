<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Frame Side Data and Metadata · fetched 2026-12-09 -->

# Frame Side Data and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libavcodec/exif.c](libavcodec/exif.c)
- [libavcodec/exif.h](libavcodec/exif.h)
- [libavcodec/exif_internal.h](libavcodec/exif_internal.h)
- [libavcodec/webp.c](libavcodec/webp.c)
- [libavfilter/qsvvpp.c](libavfilter/qsvvpp.c)
- [libavfilter/vf_coreimage.m](libavfilter/vf_coreimage.m)
- [libavfilter/vf_deinterlace_vaapi.c](libavfilter/vf_deinterlace_vaapi.c)
- [libavfilter/vf_estdif.c](libavfilter/vf_estdif.c)
- [libavfilter/vf_field.c](libavfilter/vf_field.c)
- [libavfilter/vf_fieldhint.c](libavfilter/vf_fieldhint.c)
- [libavfilter/vf_fieldorder.c](libavfilter/vf_fieldorder.c)
- [libavutil/frame.c](libavutil/frame.c)
- [libavutil/frame.h](libavutil/frame.h)
- [libavutil/frame_internal.h](libavutil/frame_internal.h)
- [libavutil/raw_color_params.c](libavutil/raw_color_params.c)
- [libavutil/raw_color_params.h](libavutil/raw_color_params.h)
- [libavutil/side_data.c](libavutil/side_data.c)
- [libavutil/side_data.h](libavutil/side_data.h)
- [tests/ref/fate/exif-image-embedded](tests/ref/fate/exif-image-embedded)
- [tests/ref/fate/exif-image-jpg](tests/ref/fate/exif-image-jpg)
- [tests/ref/fate/exif-image-tiff](tests/ref/fate/exif-image-tiff)
- [tests/ref/fate/exif-image-webp](tests/ref/fate/exif-image-webp)
- [tests/ref/fate/ffprobe_compact](tests/ref/fate/ffprobe_compact)
- [tests/ref/fate/ffprobe_csv](tests/ref/fate/ffprobe_csv)
- [tests/ref/fate/ffprobe_default](tests/ref/fate/ffprobe_default)
- [tests/ref/fate/ffprobe_flat](tests/ref/fate/ffprobe_flat)
- [tests/ref/fate/ffprobe_ini](tests/ref/fate/ffprobe_ini)
- [tests/ref/fate/mov-heic-demux-still-image-multiple-thumb](tests/ref/fate/mov-heic-demux-still-image-multiple-thumb)

</details>



## Purpose and Scope

This document details the FFmpeg side data system used to attach auxiliary metadata to `AVFrame` structures. Side data enables associating additional information with decoded or encoded frames beyond the core pixel or sample data. This includes HDR metadata, color and geometric metadata, closed captions, Dolby Vision metadata, EXIF data, film grain parameters, gain maps, raw color parameters, and more.

While the main media data (pixels/samples) resides in `AVFrame.data`, side data entries attached to frames provide a flexible container for diverse metadata that may affect rendering, decoding, or processing logic.

For broader context on frames, buffers, and lifecycle, see [3.1.1 AVFrame and Media Data Management](). For hardware-specific contexts, see [3.1.3 Hardware Context System]().

Sources: [libavutil/frame.h:49-263]()

---

## Overview

FFmpeg’s side data system supports attaching multiple typed metadata buffers to each `AVFrame`. Key characteristics:

- **Typed**: Side data entries are identified by an `AVFrameSideDataType` enum, defining distinct metadata categories.
- **Reference-counted**: Each side data entry owns an `AVBufferRef` for efficient shared memory management.
- **Optional Metadata**: Each entry may include an `AVDictionary` for key-value metadata alongside the core data.
- **Properties**: Side data types carry property flags defining usage constraints (such as color dependence, size dependence, ability to have multiple entries).
- **Widespread Use Cases**: Side data is used for HDR and mastering metadata, geometric transformations (display matrix), closed captions, motion vectors, Dolby Vision RPU metadata, EXIF camera info, and more.

### Typical Categories of Side Data

| Category               | Examples                                            |
|------------------------|----------------------------------------------------|
| Display & Presentation  | Display matrix, pan-scan, active format description |
| HDR Metadata           | Mastering display metadata (MDCV), content light level (CLL), HDR10+ dynamic metadata (SMPTE 2094-40) |
| Color & Film Processing | ICC profile, film grain parameters, Dolby Vision metadata, raw camera color parameters |
| Encoding Parameters    | Regions of interest, motion vectors, video encoding parameters |
| Audio Metadata         | ReplayGain, downmix info, IAMF gain and demixing params |
| 3D and Spatial Metadata| Stereo 3D, spherical mapping                        |
| Others                 | Closed captions, skip samples info, timecodes, unregistered SEI user data |

Sources: [libavutil/frame.h:49-263](), [libavutil/frame.h:282-288]()

---

## Core Data Structures

### AVFrameSideData

This struct represents a single side data entry attached to a frame:

```c
typedef struct AVFrameSideData {
    enum AVFrameSideDataType type;   // Metadata type identifier
    uint8_t *data;                   // Pointer to raw data buffer
    size_t size;                     // Size of data in bytes
    AVDictionary *metadata;          // Optional key-value metadata
    AVBufferRef *buf;                // Reference to memory buffer holding data
} AVFrameSideData;
```

- The `type` corresponds to an `AVFrameSideDataType` enum constant specifying the kind of metadata.
- `data` points to the contents; usually the payload is opaque and interpreted according to `type`.
- `size` indicates buffer size.
- `metadata` stores optional textual key-value pairs.
- `buf` manages buffer lifetime via reference counting.

Sources: [libavutil/frame.h:282-288]()

### AVSideDataDescriptor

Describes properties of each side data type:

```c
typedef struct AVSideDataDescriptor {
    const char *name;      // Human-readable name of the side data type
    unsigned props;        // Property flags controlling usage
} AVSideDataDescriptor;
```

- Use `av_frame_side_data_desc(type)` to retrieve descriptor for a given `AVFrameSideDataType`.
- Property flags indicate constraints like whether multiple entries can exist, or if the data is dependent on colorspace or frame size.

Sources: [libavutil/side_data.c:27-75]()

---

## Side Data Type Hierarchy

The metadata types attached as side data correspond to natural categories as follows:

```mermaid
graph TD
    "enum AVFrameSideDataType" --> Display["Display & Presentation<br/>AV_FRAME_DATA_DISPLAYMATRIX<br/>AV_FRAME_DATA_PANSCAN<br/>AV_FRAME_DATA_AFD"]
    "enum AVFrameSideDataType" --> HDR["HDR Metadata<br/>AV_FRAME_DATA_MASTERING_DISPLAY_METADATA<br/>AV_FRAME_DATA_CONTENT_LIGHT_LEVEL<br/>AV_FRAME_DATA_DYNAMIC_HDR_PLUS<br/>AV_FRAME_DATA_DYNAMIC_HDR_VIVID<br/>AV_FRAME_DATA_DYNAMIC_HDR_SMPTE_2094_APP5"]
    "enum AVFrameSideDataType" --> Spatial["3D & Spatial<br/>AV_FRAME_DATA_STEREO3D<br/>AV_FRAME_DATA_SPHERICAL"]
    "enum AVFrameSideDataType" --> Encoding["Encoding Parameters<br/>AV_FRAME_DATA_VIDEO_ENC_PARAMS<br/>AV_FRAME_DATA_REGIONS_OF_INTEREST<br/>AV_FRAME_DATA_MOTION_VECTORS"]
    "enum AVFrameSideDataType" --> Color["Color & Film Processing<br/>AV_FRAME_DATA_ICC_PROFILE<br/>AV_FRAME_DATA_FILM_GRAIN_PARAMS<br/>AV_FRAME_DATA_DOVI_METADATA<br/>AV_FRAME_DATA_DOVI_RPU_BUFFER<br/>AV_FRAME_DATA_RAW_COLOR_PARAMS"]
    "enum AVFrameSideDataType" --> Audio["Audio Metadata<br/>AV_FRAME_DATA_AUDIO_SERVICE_TYPE<br/>AV_FRAME_DATA_DOWNMIX_INFO<br/>AV_FRAME_DATA_REPLAYGAIN<br/>AV_FRAME_DATA_IAMF_MIX_GAIN_PARAM<br/>AV_FRAME_DATA_IAMF_DEMIXING_INFO_PARAM<br/>AV_FRAME_DATA_IAMF_RECON_GAIN_INFO_PARAM"]
    "enum AVFrameSideDataType" --> Other["Other<br/>AV_FRAME_DATA_A53_CC<br/>AV_FRAME_DATA_SKIP_SAMPLES<br/>AV_FRAME_DATA_GOP_TIMECODE<br/>AV_FRAME_DATA_S12M_TIMECODE<br/>AV_FRAME_DATA_SEI_UNREGISTERED<br/>AV_FRAME_DATA_DETECTION_BBOXES"]
```

Sources: [libavutil/frame.h:49-263](), [libavutil/side_data.c:27-60]()

---

## Side Data Properties

Each side data type is annotated with property flags defined by `enum AVSideDataProps` that affect its handling:

| Property               | Description                                                                                                          | Code Reference                                    |
|------------------------|----------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|
| `AV_SIDE_DATA_PROP_GLOBAL`           | Indicates the data is global and can be present in stream-global structures like `AVCodecParameters`.       | [libavutil/frame.h:302](), [libavutil/side_data.c:50]() |
| `AV_SIDE_DATA_PROP_MULTI`            | Multiple side data entries of this type can coexist in a single frame.                                      | [libavutil/frame.h:304](), [libavutil/side_data.c:58]() |
| `AV_SIDE_DATA_PROP_SIZE_DEPENDENT`   | Data becomes meaningless or invalid if frame size changes (cropping, scaling).                             | [libavutil/frame.h:306](), [libavutil/side_data.c:27-37]() |
| `AV_SIDE_DATA_PROP_COLOR_DEPENDENT`  | Data is dependent on color space and loses meaning if color representation changes.                        | [libavutil/frame.h:312](), [libavutil/side_data.c:38-45]() |
| `AV_SIDE_DATA_PROP_CHANNEL_DEPENDENT`| For audio-related data dependent on channel layout.                                                        | [libavutil/frame.h:318](), [libavutil/side_data.c:30,31,62]() |

### Examples:

- `AV_FRAME_DATA_MASTERING_DISPLAY_METADATA` carries `GLOBAL | COLOR_DEPENDENT` flags.
- `AV_FRAME_DATA_PANSCAN` is `SIZE_DEPENDENT`.
- `AV_FRAME_DATA_SEI_UNREGISTERED` side data is flagged `MULTI` because multiple SEI unregistered user data blocks can be present.

Sources: [libavutil/frame.h:290-324](), [libavutil/side_data.c:27-60]()

---

## Side Data Management API

Side data operations are implemented primarily in `libavutil/side_data.c`. The main APIs allow creating, adding, retrieving, cloning, and removing side data entries attached to frames.

### Creation and Addition

```mermaid
graph TD
    A["av_frame_side_data_new"] --> S["Allocate new side data entry"]
    B["av_frame_side_data_add"] --> S
    C["av_frame_side_data_clone"] --> S
    D["av_frame_new_side_data"] --> A
    E["av_frame_new_side_data_from_buf"] --> B
```

- `av_frame_side_data_new()`: Allocates a new buffer associated with a given side data type and attaches it to the side data array [libavutil/side_data.c:198-221]().
- `av_frame_side_data_add()`: Adds pre-existing `AVBufferRef` buffer as side data [libavutil/side_data.c:223-246]().
- `av_frame_side_data_clone()`: Creates a copy of an existing side data entry including metadata [libavutil/side_data.c:248-304]().
- `av_frame_new_side_data()`: Convenience wrapper to attach new side data to an `AVFrame` [libavutil/frame.c:674-681]().
- `av_frame_new_side_data_from_buf()`: Convenience to attach existing buffer as side data on `AVFrame` [libavutil/frame.c:683-690]().

#### Flags for Creation

- `AV_FRAME_SIDE_DATA_FLAG_UNIQUE`: Enforce only one side data of that type.
- `AV_FRAME_SIDE_DATA_FLAG_REPLACE`: Replace existing side data of that type automatically.

Sources: [libavutil/side_data.c:198-304](), [libavutil/frame.c:674-690]()

### Querying Side Data

- `av_frame_side_data_get(sd_array, nb_sd, type)`: Returns the first side data of given type from array [libavutil/side_data.c:306-315]().
- `av_frame_get_side_data(frame, type)`: Wrapper to fetch from an `AVFrame` [libavutil/frame.c:659-666]().

### Removal

- `av_frame_side_data_remove(&sd_array, &nb_sd, type)`: Removes side data of specified type from the array with cleanup [libavutil/side_data.c:109-118]().

Sources: [libavutil/side_data.c:109-118, 306-315](), [libavutil/frame.c:659-666]()

---

## Dolby Vision and HDR Metadata

### Dolby Vision (DOVI)

Dolby Vision metadata is encapsulated using:

- `AV_FRAME_DATA_DOVI_METADATA`: Side data holding parsed Dolby Vision metadata.
- `AV_FRAME_DATA_DOVI_RPU_BUFFER`: Raw RPU (Reference Processing Unit) payload buffer side data.

Internally, `DOVIContext` manages parsing and encoding state [libavcodec/dovi_rpu.h:42-91]().

- Parsing raw RPU buffers is done by `ff_dovi_rpu_parse()` [libavcodec/dovi_rpu.h:117-118]().
- Side data attachment happens in decoder routines like `ff_dovi_attach_side_data()` which creates Dolby Vision side data on frames [libavcodec/dovi_rpudec.c:64-88]().
- Encoding integration occurs via `ff_dovi_configure()` creating `AVDOVIDecoderConfigurationRecord` from codec context info and attaching it to encoders (e.g. libx265 [libavcodec/libx265.c:91](), libsvtav1 [libavcodec/libsvtav1.c:69](), libvpx [libavcodec/libvpxenc.c:73-78]() ).

This system allows FFmpeg codecs and filters to carry Dolby Vision metadata cleanly alongside frame data.

Sources: [libavcodec/dovi_rpu.h:42-91](), [libavcodec/dovi_rpudec.c:64-88](), [libavutil/frame.h:197-204](), [libavcodec/dovi_rpuenc.c:56-67]()

### HDR10+ (Dynamic HDR Plus)

HDR10+ dynamic metadata according to SMPTE 2094-40:

- Attached as `AV_FRAME_DATA_DYNAMIC_HDR_PLUS` side data type.
- SMPTE 2094-50 (Application 5) metadata is attached as `AV_FRAME_DATA_DYNAMIC_HDR_SMPTE_2094_APP5`.
- Data structures such as `AVDynamicHDRSmpte2094App5` represent HDR10+ dynamic metadata [libavutil/frame.h:159,250]().
- Propagated by encoders including libvpx [libavcodec/libvpxenc.c:76-77]() and libx265 [libavcodec/libx265.c:224-233]().

These side data entries enable passing dynamic metadata that client devices can use for enhanced HDR rendering.

Sources: [libavutil/frame.h:159-159](), [libavutil/frame.h:250-250](), [libavcodec/libvpxenc.c:76-77](), [libavcodec/libx265.c:224-233]()

---

## Gain Maps

FFmpeg supports gain map parameters as side data (`AV_FRAME_DATA_GAIN_MAP_PARAMS`), holding `AVGainMapParams` structures.

- Gain maps provide spatially varying gain adjustment information for HDR rendering.
- APIs to allocate, validate and manipulate gain map params are provided, including functions:
  - `av_gain_map_params_alloc()`
  - `av_gain_map_params_create_side_data()`
  - `av_gain_map_params_validate()`
  - `av_gain_map_channels_identical()`

Gain maps are reference-counted attached side data with color-dependent properties.

Sources: [doc/APIchanges:5-20](), (files: libavutil/gain_map.c, gain_map.h, not fully shown)

---

## Raw Color Parameters

Raw camera color parameters can be attached as `AV_FRAME_DATA_RAW_COLOR_PARAMS`. This side data provides detailed metadata from RAW images useful for color processing and conversion pipelines.

- This type is color-dependent and global in scope.
- It is part of the frame side data to preserve camera-specific colorimetry.

Sources: [doc/APIchanges:21-23](), (files: libavutil/raw_color_params.c, raw_color_params.h, not fully shown)

---

## EXIF Metadata Handling

FFmpeg supports parsing and attaching EXIF metadata from images and video streams as side data type `AV_FRAME_DATA_EXIF`:

- EXIF metadata is parsed via the EXIF parser in `libavcodec/exif.c`.
- The metadata is stored in an `AVBufferRef` associated with an `AVFrameSideData`.
- Orientation tags are specially handled by extracting them into a display matrix side data for proper image orientation.
- Key functions include:
  - `ff_exif_get_buffer()` to serialize frame side data into an EXIF block [libavcodec/exif_internal.h:43-59]().
  - `ff_decode_exif_attach_buffer()` attaches EXIF side data buffers to frames, also handling orientation [libavcodec/exif_internal.h:62-87]().
  - `av_exif_parse_buffer()` to parse raw EXIF data [libavcodec/exif.h:185-193]().

This integration allows retrieving and writing EXIF metadata in media frames.

Sources: [libavcodec/exif.c:1-170](), [libavcodec/exif_internal.h:30-87](), [libavcodec/exif.h:30-194]()

---

## Side Data APIs Summary (Key Functions)

| API                               | Description                                    | Location                         |
|----------------------------------|------------------------------------------------|----------------------------------|
| `av_frame_side_data_new()`        | Allocate new side data buffer and attach it    | libavutil/side_data.c:198-221    |
| `av_frame_side_data_add()`        | Add existing buffer as side data                | libavutil/side_data.c:223-246    |
| `av_frame_side_data_clone()`      | Clone and attach side data                       | libavutil/side_data.c:248-304    |
| `av_frame_new_side_data()`        | Convenience wrapper to add new side data        | libavutil/frame.c:674-681        |
| `av_frame_new_side_data_from_buf()`| Convenience wrapper using existing buffer       | libavutil/frame.c:683-690        |
| `av_frame_get_side_data()`        | Retrieve side data from a frame type             | libavutil/frame.c:659-666        |
| `av_frame_side_data_remove()`     | Remove side data of specified type               | libavutil/side_data.c:109-118    |
| `av_packet_side_data_from_frame()`| Copy side data from frame to packet              | doc/APIchanges:181-183            |
| `av_packet_side_data_to_frame()`  | Copy side data from packet to frame              | doc/APIchanges:184-186            |

Also see side data property queries:

- `av_frame_side_data_desc()`: Returns descriptor with name and properties.
- `av_frame_side_data_name()`: Returns the name string of a side data type.

Sources: [libavutil/side_data.c:198-304](), [libavutil/frame.c:659-690](), [doc/APIchanges:5-189]()

---

## Side Data Lifecycle and Memory Management

- Side data buffers are reference counted via `AVBufferRef` to allow zero-copy sharing and efficient memory usage.
- When `av_frame_ref()` clones a frame, it increments the reference counts of all attached side data buffers, preserving metadata integrity.
- During `av_frame_unref()`, side data buffers are unreferenced and released if the count reaches zero.
- Copying side data during frame property duplication uses `av_frame_side_data_clone()`.
- Proper management ensures side data lifetime is bound to the owning frame or packet lifecycle.

Sources: [libavutil/frame.c:220-573](), [libavutil/side_data.c:133-140]()

---

## Diagrams: From Metadata Concept to Code Entities

### Mapping Metadata Categories to Code Constants

```mermaid
graph TD
    subgraph "MetadataConcept"
        MD_Display["Display Metadata"]
        MD_HDR["HDR Metadata"]
        MD_Color["Color Processing"]
        MD_Encoding["Encoding Parameters"]
        MD_Audio["Audio Metadata"]
        MD_Spatial["3D/Spatial Metadata"]
        MD_Exotic["Other Metadata"]
    end

    subgraph "AVFrameSideDataType"
        Code_Display["AV_FRAME_DATA_DISPLAYMATRIX, AV_FRAME_DATA_PANSCAN, AV_FRAME_DATA_AFD"]
        Code_HDR["AV_FRAME_DATA_MASTERING_DISPLAY_METADATA, AV_FRAME_DATA_CONTENT_LIGHT_LEVEL, AV_FRAME_DATA_DYNAMIC_HDR_PLUS"]
        Code_Color["AV_FRAME_DATA_ICC_PROFILE, AV_FRAME_DATA_FILM_GRAIN_PARAMS, AV_FRAME_DATA_DOVI_METADATA"]
        Code_Encoding["AV_FRAME_DATA_VIDEO_ENC_PARAMS, AV_FRAME_DATA_REGIONS_OF_INTEREST, AV_FRAME_DATA_MOTION_VECTORS"]
        Code_Audio["AV_FRAME_DATA_REPLAYGAIN, AV_FRAME_DATA_DOWNMIX_INFO, AV_FRAME_DATA_IAMF_MIX_GAIN_PARAM"]
        Code_Spatial["AV_FRAME_DATA_STEREO3D, AV_FRAME_DATA_SPHERICAL"]
        Code_Exotic["AV_FRAME_DATA_A53_CC, AV_FRAME_DATA_SKIP_SAMPLES, AV_FRAME_DATA_EXIF"]
    end

    MD_Display --> Code_Display
    MD_HDR --> Code_HDR
    MD_Color --> Code_Color
    MD_Encoding --> Code_Encoding
    MD_Audio --> Code_Audio
    MD_Spatial --> Code_Spatial
    MD_Exotic --> Code_Exotic
```

Sources: [libavutil/frame.h:49-263](), [libavutil/side_data.c:27-60]()

---

### Side Data API Workflow

```mermaid
graph TD
    frame["AVFrame"] -->|attach| create_side_data["av_frame_new_side_data"]
    create_side_data --> side_data["AVFrameSideData"]
    side_data -->|refcounted| buffer["AVBufferRef"]
    side_data -->|contains| metadata["AVDictionary"]

    frame -->|query| get_side_data["av_frame_get_side_data"]
    frame -->|clone| clone_frame["av_frame_ref/av_frame_clone"]
    clone_frame -->|clone side data| av_frame_side_data_clone["av_frame_side_data_clone"]
    frame -->|remove| remove_side_data["av_frame_side_data_remove"]

    buffer -->|share| clone_buffer["av_buffer_ref"]
```

This diagram illustrates how side data is allocated, attached to frames, referenced, queried, cloned, and removed, emphasizing the role of reference-counted buffers and optional metadata dictionaries.

Sources: [libavutil/frame.c:674-690](), [libavutil/side_data.c:198-304]()

---

# Summary

The FFmpeg frame side data system provides a robust and extensible mechanism to associate rich metadata with decoded or encoded frames. Side data types cover a broad spectrum from presentation attributes (display matrix, color profiles) to content metadata (EXIF, Dolby Vision / HDR10+) and encoding hints (motion vectors, gain maps). Managed through reference-counted buffers and a well-defined API, side data ensures metadata survives frame cloning, copying, and transcoding operations, enabling complex multimedia workflows and accurate rendering pipelines.

Sources:  
- [libavutil/frame.h:49-263]()  
- [libavutil/side_data.c:1-118, 198-304]()  
- [libavutil/frame.c:659-690, 220-573]()  
- [libavcodec/dovi_rpu.h:42-118]()  
- [libavcodec/dovi_rpudec.c:64-88]()  
- [libavcodec/libx265.c:91, 224-233]()  
- [libavcodec/libsvtav1.c:69]()  
- [libavcodec/libvpxenc.c:73-78, 76-77]()  
- [libavcodec/exif.c:1-170]()  
- [libavcodec/exif_internal.h:30-87]()  
- [libavcodec/exif.h:185-193]()  
- [doc/APIchanges:5-189]()

---

