<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 11 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/APIchanges](doc/APIchanges)
- [libavdevice/version.h](libavdevice/version.h)
- [libavfilter/version.h](libavfilter/version.h)
- [libavformat/avformat.c](libavformat/avformat.c)
- [libavformat/avformat.h](libavformat/avformat.h)
- [libavformat/demux.c](libavformat/demux.c)
- [libavformat/internal.h](libavformat/internal.h)
- [libavformat/mux.c](libavformat/mux.c)
- [libavformat/options.c](libavformat/options.c)
- [libavformat/tests/mkdir.c](libavformat/tests/mkdir.c)
- [libavformat/utils.c](libavformat/utils.c)
- [libavformat/version.h](libavformat/version.h)
- [libavformat/version_major.h](libavformat/version_major.h)
- [libavutil/version.h](libavutil/version.h)
- [libswresample/version.h](libswresample/version.h)
- [libswscale/input.c](libswscale/input.c)
- [libswscale/swscale_unscaled.c](libswscale/swscale_unscaled.c)
- [libswscale/version.h](libswscale/version.h)

</details>



This page provides an overview of FFmpeg's public API, covering versioning conventions, core data structures, and memory management patterns. FFmpeg's API is organized into core libraries (primarily `libavutil`, `libavcodec`, `libavformat`, `libavfilter`), exposing C-language interfaces for multimedia processing.

For detailed information on version numbering and deprecation mechanisms, see [API Versioning and Compatibility](#11.1). For comprehensive documentation of key data structures, see [Core Data Structures Reference](#11.2).

## API Organization and Scope

FFmpeg's API spans several primary libraries, each with distinct responsibilities:

| Library | Purpose | Key Headers | Version Header |
|---------|---------|-------------|----------------|
| `libavutil` | Foundation utilities, data structures, hardware contexts | `frame.h`, `opt.h`, `hwcontext.h` | `libavutil/version.h` |
| `libavcodec` | Codec implementations and encoding/decoding APIs | `avcodec.h`, `codec.h`, `packet.h` | `libavcodec/version.h` |
| `libavformat` | Container formats and I/O protocols | `avformat.h`, `avio.h` | `libavformat/version.h` |
| `libavfilter` | Media filtering and transformation | `avfilter.h`, `buffersrc.h` | `libavfilter/version.h` |
| `libswscale` | Image scaling and pixel format conversion | `swscale.h` | `libswscale/version.h` |
| `libswresample` | Audio resampling and format conversion | `swresample.h` | `libswresample/version.h` |
| `libavdevice` | Hardware device I/O (capture/playback) | `avdevice.h` | `libavdevice/version.h` |

The API follows a layered design where `libavutil` provides foundation types used by all other libraries. Each library maintains independent versioning while ensuring ABI compatibility within major versions.

Sources: [libavutil/version.h:81-93](), [libavformat/version.h:34-42](), [libavfilter/version.h:34-42](), [libswresample/version.h:33-41](), [libavdevice/version.h:32-40]()

## Version Management

### Version Number Format

FFmpeg uses a three-component version scheme similar to Semantic Versioning, with components labeled MAJOR.MINOR.MICRO. Version numbers are encoded as integers for efficient comparison. FFmpeg resets the MICRO component to 100 (instead of 0) to distinguish development branches from releases [libavutil/version.h:40-43]().

Starting with FFmpeg 3.2, released library versions occupy a separate MAJOR.MINOR that is not used on the master development branch [libavutil/version.h:46-49]().

Diagram: Version Integer Encoding and Macros
```mermaid
graph LR
    VERSION["Version 61.20.100"]
    ENCODE["AV_VERSION_INT(61, 20, 100)"]
    RESULT["Integer: 0x3D1464"]
    
    VERSION --> ENCODE
    ENCODE --> RESULT
    
    EXTRACT["AV_VERSION_MAJOR()"]
    MINOR["AV_VERSION_MINOR()"]
    MICRO["AV_VERSION_MICRO()"]
    
    RESULT --> EXTRACT
    EXTRACT --> |">> 16"| MAJOR_OUT["61"]
    RESULT --> MINOR
    MINOR --> |"(x & 0x00FF00) >> 8"| MINOR_OUT["20"]
    RESULT --> MICRO
    MICRO --> |"x & 0xFF"| MICRO_OUT["100"]
```
Sources: [libavutil/version.h:32-70]()

The version encoding macros are defined in [libavutil/version.h:56-66]():

```c
#define AV_VERSION_INT(a, b, c) ((a)<<16 | (b)<<8 | (c))
#define AV_VERSION_MAJOR(a) ((a) >> 16)
#define AV_VERSION_MINOR(a) (((a) & 0x00FF00) >> 8)
#define AV_VERSION_MICRO(a) ((a) & 0xFF)
```

Current library versions are defined in headers:
- `LIBAVUTIL_VERSION_INT`: `AV_VERSION_INT(61, 20, 100)` [libavutil/version.h:85-87]()
- `LIBAVFORMAT_VERSION_INT`: `AV_VERSION_INT(63, 18, 100)` [libavformat/version.h:37-39]()
- `LIBAVFILTER_VERSION_INT`: `AV_VERSION_INT(12, 12, 100)` [libavfilter/version.h:38-40]()
- `LIBSWSCALE_VERSION_INT`: `AV_VERSION_INT(8, 6, 100)` [libswscale/version.h:34-36]()

Sources: [libavutil/version.h:32-91](), [libavformat/version.h:37-39](), [libavfilter/version.h:38-40](), [libswscale/version.h:34-36]()

### API Change Tracking

All API changes are documented in [doc/APIchanges](), which serves as the authoritative record of new functions, deprecated APIs, and version bumps. Recent updates include:
- `av_gain_map_params_from_iso21496()` and `av_gain_map_params_to_iso21496()` [doc/APIchanges:49-52]().
- `AV_PKT_DATA_GAIN_MAP_PARAMS` [doc/APIchanges:53-55]().
- `AVStreamGroupEntry`, `avformat_stream_group_add_stream_group()` [doc/APIchanges:56-61]().
- `AV_RAW_COLOR_PARAMS_RW2` and `AVRW2RawColorParams` [doc/APIchanges:65-67]().

Sources: [doc/APIchanges:1-166]()

## Core Data Structures

### AVFrame - Media Data Container

`AVFrame` is the primary container for decoded raw media data. It uses reference counting through `AVBufferRef` for efficient memory management. Buffers are allocated via `av_frame_get_buffer` which handles both video and audio plane alignment.

Diagram: AVFrame Entity and Fields
```mermaid
graph TB
    subgraph "AVFrame_Entity [libavutil/frame.h]"
        AVFRAME["AVFrame"]
        DATA["data[8]<br/>uint8_t* pointers"]
        LINESIZE["linesize[8]<br/>stride per plane"]
        BUF["buf[8]<br/>AVBufferRef*"]
        EXTENDED["extended_data<br/>uint8_t**"]
    end
    
    subgraph "Media_Properties"
        FORMAT["format (Pixel/Sample)"]
        WIDTH["width / height"]
        NB_SAMPLES["nb_samples"]
        CH_LAYOUT["ch_layout (AVChannelLayout)"]
    end
    
    subgraph "Metadata_Management"
        SIDE_DATA["side_data<br/>AVFrameSideData**"]
        NB_SIDE_DATA["nb_side_data"]
    end
    
    AVFRAME --> DATA
    AVFRAME --> BUF
    AVFRAME --> EXTENDED
    AVFRAME --> FORMAT
    AVFRAME --> WIDTH
    AVFRAME --> NB_SAMPLES
    AVFRAME --> CH_LAYOUT
    AVFRAME --> SIDE_DATA
    AVFRAME --> NB_SIDE_DATA
```
Sources: [libavutil/frame.h:42-193]()

Key lifecycle functions:
- `av_frame_alloc()`: Allocate structure and set defaults.
- `av_frame_get_buffer()`: Allocate data buffers based on format/dimensions.
- `av_frame_free()`: Release reference and free the structure.

Sources: [libavutil/frame.h:42-193]()

### AVCodecContext - Codec Interface

`AVCodecContext` is the central structure for configuring and using codecs. It manages state for both encoding and decoding, including threading, bitrates, and hardware acceleration.

Diagram: AVCodecContext Pipeline
```mermaid
graph TD
    subgraph "AVCodecContext_Interface"
        CTX["AVCodecContext"]
        CODEC["codec (AVCodec*)"]
        PRIV["priv_data (Codec Private)"]
        HW_CTX["hw_device_ctx (AVBufferRef*)"]
    end

    subgraph "Codec_Ops"
        OPEN["avcodec_open2()"]
        SEND["avcodec_send_packet() / avcodec_send_frame()"]
        RECV["avcodec_receive_frame() / avcodec_receive_packet()"]
    end

    CTX --> OPEN
    OPEN --> |"initializes"| PRIV
    SEND --> CTX
    RECV --> CTX
```
Sources: [doc/APIchanges:90-93]()

The send/receive API provides a decoupled mechanism for data flow, allowing the codec to handle internal buffering (e.g., for B-frames).

## Side Data Mechanism

Side data allows attaching auxiliary metadata (HDR10+, Dolby Vision, IAMF params) to frames or packets. FFmpeg maintains a global mapping between packet side data and frame side data to ensure metadata persistence through the transcode pipeline.

Diagram: Side Data and Entity Mapping
```mermaid
graph TD
    AVFrameSideDataType["enum AVFrameSideDataType"]
    AVFrameSideDataType --> AV_FRAME_DATA_GAIN_MAP_PARAMS
    AVFrameSideDataType --> AV_FRAME_DATA_DOWNMIX_MATRIX

    AV_FRAME_DATA_GAIN_MAP_PARAMS --> AVGainMapParams["AVGainMapParams<br/>(libavutil/gain_map.h)"]
    AVGainMapParams --> av_gain_map_params_validate["av_gain_map_params_validate()"]
    AVGainMapParams --> av_gain_map_params_alloc["av_gain_map_params_alloc()"]

    AV_FRAME_DATA_DOWNMIX_MATRIX --> AVDownmixMatrix["AVDownmixMatrix<br/>(libavutil/downmix_info.h)"]
```
Sources: [libavutil/frame.h:49-193](), [libavutil/side_data.c:27-67]()

## Deprecation Guards

FFmpeg uses `FF_API_*` macros to manage API removal. These are typically tied to the next major version bump. Developers are encouraged to disable these individually during a bump to maintain bisect-ability [libavutil/version.h:100-103]().

Example guards defined in [libavutil/version.h:108-112]():
- `FF_API_CPU_FLAG_FORCE`: Guarded by `LIBAVUTIL_VERSION_MAJOR < 62`
- `FF_API_DOVI_L11_INVALID_PROPS`: Guarded by `LIBAVUTIL_VERSION_MAJOR < 62`
- `FF_API_ASSERT_FPU`: Guarded by `LIBAVUTIL_VERSION_MAJOR < 62`
- `FF_API_VULKAN_SYNC_QUEUES`: Guarded by `LIBAVUTIL_VERSION_MAJOR < 62`
- `FF_API_CHANNEL_LAYOUT_BACK`: Guarded by `LIBAVUTIL_VERSION_MAJOR < 62`

Sources: [libavutil/version.h:95-118]()

---

For comprehensive details on API evolution and deprecation mechanisms, see [API Versioning and Compatibility](#11.1).

For detailed documentation of core data structures including field semantics and ownership rules, see [Core Data Structures Reference](#11.2).

---

