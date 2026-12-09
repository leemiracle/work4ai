<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 6 Container Formats · fetched 2026-12-09 -->

# Container Formats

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



This page provides a high-level overview of container format support in FFmpeg's `libavformat` library: how demuxers and muxers are structured, how formats are registered and discovered, the major format families, and special-purpose containers. For detailed public APIs and architecture, see [Format System Architecture](#6.1). For ISOBMFF/MOV/MP4 specifics, see [ISOBMFF Container Family (MOV/MP4)](#6.2). For DVD-Video, see [DVD-Video Demuxer](#6.3). For DASH streaming, see [DASH Streaming Demuxer](#6.4). For Matroska, MXF, MPEG-TS, and others, see [Other Container Formats](#6.5). For immersive audio, see [IAMF Immersive Audio Format](#6.6).

---

## Purpose of libavformat

`libavformat` (`lavf`) is the core library responsible for handling multimedia container formats. Its primary roles include:

- **Demuxing**: Splitting a container file or stream into elementary component streams (video, audio, subtitles) encapsulated as `AVPacket` objects [libavformat/avformat.h:31-42]().
- **Muxing**: The inverse operation of writing supplied encoded packet data into a specific container format [libavformat/avformat.h:31-42]().
- **I/O Abstraction**: Managing protocol interactions (file, HTTP, TCP, custom I/O) through the `AVIOContext` layer [libavformat/avformat.h:31-42]().

Sources: [libavformat/avformat.h:31-42]()

---

## Core Data Structures

The format system bridges public interfaces and internal implementation details. To maintain ABI stability, `AVFormatContext` serves as the public API structure representing an open media file or stream, embedding pointers to format definitions, streams, and I/O contexts [libavformat/avformat.h:49-66](). Internally, `FFFormatContext` and `FFStream` extend these structs with buffering, parsing, and indexing state [libavformat/internal.h:64-182]().

Diagram: Core Format Data Structures
```mermaid
graph TD
    AVFormatContext["AVFormatContext"] -->|has| iformat["iformat: AVInputFormat"]
    AVFormatContext -->|has| oformat["oformat: AVOutputFormat"]
    AVFormatContext -->|has| streams["streams: AVStream array"]
    AVFormatContext -->|has| stream_groups["stream_groups: AVStreamGroup array"]
    AVFormatContext -->|has| pb["pb: AVIOContext"]
    AVFormatContext -->|points to| priv_data["priv_data: void*"]

    FFFormatContext["FFFormatContext"] -->|embeds| AVFormatContext
    FFFormatContext -->|has| packet_buffer["packet_buffer: PacketList"]
    FFFormatContext -->|has| parse_pkt["parse_pkt: AVPacket*"]

    streams --> AVStream["AVStream"]
    AVStream --> codecpar["codecpar: AVCodecParameters"]
    
    FFStream["FFStream"] -->|embeds| AVStream
    FFStream --> avctx["avctx: AVCodecContext*"]
    FFStream --> parser["parser: AVCodecParserContext*"]
```
Sources: [libavformat/avformat.h:49-66](), [libavformat/internal.h:64-182](), [libavformat/avformat.c:40-80]()

| Structure | Declared In | Role |
| --- | --- | --- |
| `AVFormatContext` | `libavformat/avformat.h` | Main container context for muxing/demuxing. |
| `AVStream` | `libavformat/avformat.h` | Elementary stream description within a container. |
| `AVInputFormat` | `libavformat/avformat.h` | Descriptor of a demuxer format. |
| `AVOutputFormat` | `libavformat/avformat.h` | Descriptor of a muxer format. |
| `FFFormatContext` | `libavformat/internal.h` | Internal extended format context. |
| `FFStream` | `libavformat/internal.h` | Internal extended stream context with parsers and index entries. |

Sources: [libavformat/avformat.h:49-66](), [libavformat/internal.h:64-182](), [libavformat/avformat.c:40-80]()

---

## Format Registration and Discovery

FFmpeg registers and discovers container formats dynamically. Identifying an input format relies on a probing mechanism implemented in `libavformat/demux.c`. When opening an input without an explicit format specifier, `init_input()` inspects headers and extension patterns using `av_probe_input_buffer2()` to match against available demuxers [libavformat/demux.c:158-187]().

Probing assigns confidence scores ranging from `AVPROBE_SCORE_RETRY` (25) up to `AVPROBE_SCORE_MAX` (100) to balance detection speed and accuracy [libavformat/demux.c:158-187]().

Sources: [libavformat/demux.c:158-187]()

---

## Demux and Mux Lifecycle

The lifecycle of container operations follows structured initialization, packet processing, and cleanup phases.

Diagram: Demux and Mux Lifecycle Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant Core as libavformat/demux.c
    participant Fmt as Format Impl (mov.c, etc.)

    Note over App,Fmt: Demuxing Phase
    App->>Core: avformat_open_input()
    Core->>Fmt: AVInputFormat.read_header()
    App->>Core: avformat_find_stream_info()
    loop Reading Packets
        App->>Core: av_read_frame()
        Core->>Fmt: AVInputFormat.read_packet()
    end
    App->>Core: avformat_close_input()

    Note over App,Fmt: Muxing Phase
    App->>Core: avformat_alloc_output_context2()
    App->>Core: avformat_write_header()
    Core->>Fmt: AVOutputFormat.write_header()
    loop Writing Packets
        App->>Core: av_interleaved_write_frame()
        Core->>Fmt: AVOutputFormat.write_packet()
    end
    App->>Core: av_write_trailer()
    Core->>Fmt: AVOutputFormat.write_trailer()
```
Sources: [libavformat/avformat.h:93-118](), [libavformat/demux.c:1-100](), [libavformat/mux.c:1-50]()

---

## Major Format Families

FFmpeg divides its container support into specialized architectural and format-specific subsystems. Refer to the child pages for complete technical details:

- **Format System Architecture**: Core structures (`AVFormatContext`, `AVStream`, `AVIO`), probing, opening lifecycle, and seeking. For details, see [Format System Architecture](#6.1).
- **ISOBMFF Container Family (MOV/MP4)**: ISO Base Media File Format and variants (MOV, MP4, HEIF, AVIF), atom parsing, sample tables, and encryption. For details, see [ISOBMFF Container Family (MOV/MP4)](#6.2).
- **DVD-Video Demuxer**: `libdvdnav`/`libdvdread` integration, title/chapter navigation, and VOB file handling. For details, see [DVD-Video Demuxer](#6.3).
- **DASH Streaming Demuxer**: DASH MPD parsing, segment templates, and fragment processing. For details, see [DASH Streaming Demuxer](#6.4).
- **Other Container Formats**: Matroska/WebM, MXF, FLV, MPEG-TS, OGG, WAV/MP3, ID3v2/ASF metadata, and image sequences. For details, see [Other Container Formats](#6.5).
- **IAMF Immersive Audio Format**: Demuxer/muxer integration for `iamf_parse.c` and `iamf_writer.c`, audio elements, and mix presentations. For details, see [IAMF Immersive Audio Format](#6.6).

Sources: [libavformat/avformat.h:31-42]()

---

## Stream Groups and Metadata

Advanced container formats organize streams into logical collections using the `AVStreamGroup` system (e.g., tile grids or immersive audio element groupings) [libavformat/avformat.c:80-120](). Metadata is stored using `AVDictionary` structures attached at the container, stream, or program level [libavformat/internal.h:116-120]().

Sources: [libavformat/avformat.c:80-120](), [libavformat/internal.h:116-120]()

---

