<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page AVFrame and Media Data Management · fetched 2026-12-09 -->

# AVFrame and Media Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes the `AVFrame` structure and its associated memory management system in FFmpeg’s libavutil library. The `AVFrame` abstraction serves as the fundamental container for raw multimedia data, including decoded video frames and audio samples. It provides a unified, reference-counted structure that enables efficient zero-copy data sharing and buffer management throughout the FFmpeg processing pipeline.

Key aspects covered include the anatomy of `AVFrame`, buffer allocation and management with `AVBufferRef`, reference counting semantics, frame lifecycle APIs such as `av_frame_alloc()`, `av_frame_ref()`, `av_frame_unref()`, and the usage of `AVBufferRef` for backing storage. This page also introduces side data (metadata attachment) mechanisms attached to frames, and the copy-on-write system enabling safe frame mutations.

Sources: [libavutil/frame.h:19-47](), [libavutil/frame.c:31-72]()

---

## AVFrame Structure Overview

`AVFrame` is designed as a flexible container for raw multimedia data — both audio and video — supporting multiple data planes, metadata fields, and reference-counted buffer ownership.

### Core Data Layout

```mermaid
graph TB
    AVFrame["AVFrame<br/>(libavutil/frame.h)"]
    Data["data[8]<br/>uint8_t* pointers to media planes"]
    Linesize["linesize[8]<br/>int stride sizes per plane"]
    ExtendedData["extended_data<br/>uint8_t** extra plane pointers for audio"]
    
    Buf["buf[8]<br/>AVBufferRef* (ref-counted buffers)"]
    ExtendedBuf["extended_buf<br/>AVBufferRef** (extra buffers for audio)"]
    
    Metadata["Metadata<br/>pts, duration, format, color, channel layout"]
    SideData["side_data<br/>AVFrameSideData** (attached metadata)"]
    
    AVFrame --> Data
    AVFrame --> Linesize
    AVFrame --> ExtendedData
    AVFrame --> Buf
    AVFrame --> ExtendedBuf
    AVFrame --> Metadata
    AVFrame --> SideData
    
    Data -.points into.-> Buf
    ExtendedData -.points into.-> ExtendedBuf
```

### Important Fields and Their Functions

| Field                        | Type                     | Description                                             |
|------------------------------|--------------------------|---------------------------------------------------------|
| `data[AV_NUM_DATA_POINTERS]` | `uint8_t*` array         | Pointers to media planes (image planes or audio data)  |
| `linesize[AV_NUM_DATA_POINTERS]` | `int` array            | Size in bytes for each data line (stride) per plane    |
| `extended_data`              | `uint8_t**`              | Extra data pointers (used primarily for multi-planar audio) |
| `buf[AV_NUM_DATA_POINTERS]` | `AVBufferRef*` array     | Reference-counted buffers that own the underlying memory|
| `extended_buf`              | `AVBufferRef**`           | Additional buffers for planes beyond 8 (typically audio)|
| `width`, `height`            | `int`                    | Video frame dimensions                                  |
| `nb_samples`                 | `int`                    | Number of audio samples per channel                     |
| `format`                    | `int`                    | Pixel format for video or sample format for audio       |
| `pts`                       | `int64_t`                | Presentation timestamp                                  |
| `side_data`                 | `AVFrameSideData**`       | Array of metadata entries attached to the frame         |

This design allows audio and video data to coexist in a unified structure. The `data[]` pointers refer into buffers managed by the `buf[]` references. This separation facilitates zero-copy sharing through reference counting of underlying memory.

Sources: [libavutil/frame.h:1-200](), [libavutil/frame.c:31-50]()

---

## Buffer Management and Reference Counting

The media data backing an `AVFrame` is managed through the `AVBuffer` system, implementing reference-counted buffers enabling safe zero-copy sharing and automatic destruction.

### Reference Counting Model

```mermaid
graph TB
    FrameA["AVFrame A<br/>buf[0] -> AVBufferRef"]
    FrameB["AVFrame B<br/>buf[0] -> AVBufferRef"]
    AVBuffer["AVBufferRef<br/>refcount = 2"]
    Memory["Raw Data Memory<br/>allocated via av_buffer_alloc()"]
    
    FrameA --> AVBuffer
    FrameB --> AVBuffer
    AVBuffer --> Memory
    FrameA -.data points to.-> Memory
    FrameB -.data points to.-> Memory
```

When multiple `AVFrame`s share buffers via `buf[]` references, the `AVBufferRef`’s reference count tracks ownership. The data is automatically freed only when the last owner releases its reference.

### Buffer-Related API Functions Overview

| Function                     | Purpose                                                        | Source Range                  |
|------------------------------|----------------------------------------------------------------|------------------------------|
| `av_frame_alloc()`           | Allocate and initialize a new empty `AVFrame`                  | [libavutil/frame.c:53-63]()  |
| `ff_frame_get_video_buffer()`| Allocate data buffers for video frame based on dimensions      | [libavutil/frame.c:76-147]() |
| `get_audio_buffer()`         | Allocate data buffers for audio frame based on sample format   | [libavutil/frame.c:149-207]()|
| `av_frame_free()`            | Free frame and unref underlying buffers                        | [libavutil/frame.c:65-72]()  |

Sources: [libavutil/frame.c:53-207](), [libavutil/frame_internal.h:27-36]()

---

## Frame Lifecycle Operations

### Allocation and Initialization

```mermaid
flowchart LR
    A["av_frame_alloc()"] --> B["get_frame_defaults()"]
    B --> C["AVFrame with default, zeroed fields"]
    C --> D["ff_frame_get_video_buffer() / get_audio_buffer()"]
    D --> E["Buffers allocated, linesize set"]
    E --> F["Frame ready for processing"]
```

- `av_frame_alloc()` allocates an `AVFrame` and zero-initializes fields such as `pts` to `AV_NOPTS_VALUE` and `format` to unknown (-1) [libavutil/frame.c:32-63]().

### Video Frame Buffer Allocation

Video frames typically store all planes contiguously in one buffer allocated via `av_buffer_alloc()`:

- Strides (`linesize[]`) for each plane are computed using `av_image_fill_linesizes()`, ensuring alignment for efficient SIMD and filtering operations [libavutil/frame.c:96-108]().

- Padding between planes prevents out-of-bounds reads by optimized code [libavutil/frame.c:94-123]().

- Data pointers are adjusted within the buffer to honor alignment and padding [libavutil/frame.c:131-139]().

### Audio Frame Buffer Allocation

Audio frame buffers differ significantly:

- Planar audio formats have one buffer per channel/plane stored in `buf[]` (and `extended_buf[]` if planes > 8) [libavutil/frame.c:187-204]().

- Packed audio formats allocate a single contiguous buffer spanning all channels [libavutil/frame.c:159-164]().

- `extended_data` and `extended_buf` arrays are allocated dynamically if more than 8 planes are needed (common in multichannel audio) [libavutil/frame.c:169-179]().

Sources: [libavutil/frame.c:76-207]()

---

## Side Data Management

`AVFrame`s can have arbitrary metadata stored as side data attached to them, enhancing frame information with features such as HDR metadata, motion vectors, and codec-specific parameters.

### Side Data Layout

```mermaid
graph TB
    AVFrame --> SideData["side_data (AVFrameSideData**)"]
    AVFrame --> SideDataCount["nb_side_data (int)"]
    
    SideData --> Entry["AVFrameSideData entry"]
    Entry --> Type["type (AVFrameSideDataType enum)"]
    Entry --> Buf["buf (AVBufferRef*) stores side data"]
    Entry --> Data["data (raw pointer to actual metadata bytes)"]
```

### Lifecycle and APIs

- Side data is stored as `AVBufferRef`-backed buffers, enabling reference counting and buffer sharing similar to frame data [libavutil/side_data.c:83-90]().

- Side data entries by type can be removed using `av_frame_side_data_remove()` [libavutil/side_data.c:109-121]().

### Common Side Data Types

| Enum Symbol                     | Use Case                                       |
|--------------------------------|------------------------------------------------|
| `AV_FRAME_DATA_DYNAMIC_HDR_PLUS`| HDR10+ dynamic metadata                         |
| `AV_FRAME_DATA_DOVI_METADATA`  | Dolby Vision metadata                           |
| `AV_FRAME_DATA_IAMF_MIX_GAIN_PARAM`| Immersive Audio Mix Gain parameters           |
| `AV_FRAME_DATA_RAW_COLOR_PARAMS`| RAW camera sensor color parameters             |
| `AV_FRAME_DATA_DOWNMIX_MATRIX` | Audio downmix coefficients                      |

Sources: [libavutil/frame.h:49-193](), [libavutil/side_data.c:27-67]()

---

## Writability and Copy-on-Write Mechanism

To avoid corruption or unexpected changes due to shared buffer ownership, `AVFrame` employs a copy-on-write (CoW) model for writable data.

### Writability Check

- Exclusive ownership of underlying buffers (`refcount == 1`) guarantees writability, checked via helper routines before mutating frame planes.

Sources: [libavutil/frame.c:76-207]()

---

## Frame Properties and Metadata Details

### Video Properties

- Colorimetry: `color_primaries`, `color_trc`, `colorspace`, `color_range` hold color space and transfer function information critical for correct display and processing [libavutil/frame.c:44-48]().  

### Audio Properties

- `ch_layout` describes audio channel layout spatial configuration [libavutil/frame.c:19]().  

### RAW Camera Parameters

- Carried as side data (`AV_FRAME_DATA_RAW_COLOR_PARAMS`), these include sensor black/white levels and per-frame color matrix transformations [libavutil/side_data.c:64]().  
- The `AVRawColorParams` structure enables handling codec-specific raw color interpretations such as ProRes RAW and RW2 [libavutil/raw_color_params.h:30-159]().

Sources: [libavutil/frame.c:32-51](), [libavutil/side_data.c:27-67](), [libavutil/raw_color_params.h:30-159]()

---

# Code Entity Mapping Diagram: AVFrame and Buffer Management

```mermaid
graph LR
    subgraph "libavutil/frame.c"
        af_alloc["av_frame_alloc()"]
        af_free["av_frame_free()"]
        ff_get_video_buffer["ff_frame_get_video_buffer()"]
        get_audio_buffer["get_audio_buffer()"]
    end
    subgraph "libavutil/frame.h"
        AVFrame_struct["AVFrame struct"]
    end
    subgraph "libavutil/buffer.h"
        av_buffer_alloc["av_buffer_alloc()"]
    end
    
    af_alloc --> AVFrame_struct
    af_free --> AVFrame_struct
    ff_get_video_buffer --> AVFrame_struct
    ff_get_video_buffer --> av_buffer_alloc
    get_audio_buffer --> AVFrame_struct
    get_audio_buffer --> av_buffer_alloc
```

Sources: [libavutil/frame.c:53-207](), [libavutil/frame.h:1-200]()

# Code Entity Mapping Diagram: Side Data Management in AVFrame

```mermaid
graph LR
    subgraph "libavutil/side_data.c"
        sd_desc["av_frame_side_data_desc()"]
        sd_name["av_frame_side_data_name()"]
        sd_remove["av_frame_side_data_remove()"]
        free_side_data_entry["free_side_data_entry()"]
    end
    subgraph "libavutil/raw_color_params.c"
        raw_color_alloc["av_raw_color_params_alloc()"]
        raw_color_side_data["av_raw_color_params_create_side_data()"]
    end
    subgraph "libavutil/raw_color_params.h"
        AVRawColorParams_struct["AVRawColorParams struct"]
    end
    
    sd_desc --> sd_name
    sd_remove --> free_side_data_entry
    raw_color_side_data --> AVRawColorParams_struct
    raw_color_alloc --> AVRawColorParams_struct
```

Sources: [libavutil/side_data.c:27-121](), [libavutil/raw_color_params.c:24-47](), [libavutil/raw_color_params.h:30-175]()

---

# References

- `libavutil/frame.h` [libavutil/frame.h:1-193]()  
- `libavutil/frame.c` [libavutil/frame.c:31-207]()  
- `libavutil/side_data.c` [libavutil/side_data.c:27-121]()  
- `libavutil/raw_color_params.h` [libavutil/raw_color_params.h:30-177]()  
- `libavutil/raw_color_params.c` [libavutil/raw_color_params.c:24-47]()

---

