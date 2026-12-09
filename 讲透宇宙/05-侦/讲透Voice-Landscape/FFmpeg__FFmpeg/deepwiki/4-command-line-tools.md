<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 4 Command-line Tools · fetched 2026-12-09 -->

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ffmpeg.texi](doc/ffmpeg.texi)
- [doc/ffplay.texi](doc/ffplay.texi)
- [fftools/Makefile](fftools/Makefile)
- [fftools/cmdutils.c](fftools/cmdutils.c)
- [fftools/cmdutils.h](fftools/cmdutils.h)
- [fftools/ffmpeg.c](fftools/ffmpeg.c)
- [fftools/ffmpeg.h](fftools/ffmpeg.h)
- [fftools/ffmpeg_dec.c](fftools/ffmpeg_dec.c)
- [fftools/ffmpeg_demux.c](fftools/ffmpeg_demux.c)
- [fftools/ffmpeg_enc.c](fftools/ffmpeg_enc.c)
- [fftools/ffmpeg_filter.c](fftools/ffmpeg_filter.c)
- [fftools/ffmpeg_mux_init.c](fftools/ffmpeg_mux_init.c)
- [fftools/ffmpeg_opt.c](fftools/ffmpeg_opt.c)
- [fftools/ffplay.c](fftools/ffplay.c)
- [fftools/ffplay_dir.c](fftools/ffplay_dir.c)
- [fftools/ffplay_dir.h](fftools/ffplay_dir.h)
- [fftools/ffplay_list.c](fftools/ffplay_list.c)
- [fftools/ffplay_list.h](fftools/ffplay_list.h)
- [fftools/ffplay_renderer.c](fftools/ffplay_renderer.c)
- [fftools/ffplay_renderer.h](fftools/ffplay_renderer.h)
- [fftools/ffprobe.c](fftools/ffprobe.c)
- [fftools/graph/graphprint.c](fftools/graph/graphprint.c)
- [fftools/graph/graphprint.h](fftools/graph/graphprint.h)
- [fftools/textformat/avtextformat.c](fftools/textformat/avtextformat.c)
- [fftools/textformat/avtextformat.h](fftools/textformat/avtextformat.h)
- [fftools/textformat/avtextwriters.h](fftools/textformat/avtextwriters.h)
- [fftools/textformat/tf_compact.c](fftools/textformat/tf_compact.c)
- [fftools/textformat/tf_default.c](fftools/textformat/tf_default.c)
- [fftools/textformat/tf_flat.c](fftools/textformat/tf_flat.c)
- [fftools/textformat/tf_ini.c](fftools/textformat/tf_ini.c)
- [fftools/textformat/tf_internal.h](fftools/textformat/tf_internal.h)
- [fftools/textformat/tf_json.c](fftools/textformat/tf_json.c)
- [fftools/textformat/tf_xml.c](fftools/textformat/tf_xml.c)
- [fftools/textformat/tw_avio.c](fftools/textformat/tw_avio.c)
- [fftools/textformat/tw_buffer.c](fftools/textformat/tw_buffer.c)
- [fftools/textformat/tw_stdout.c](fftools/textformat/tw_stdout.c)
- [libavutil/bprint.c](libavutil/bprint.c)
- [libavutil/hwcontext_vulkan.h](libavutil/hwcontext_vulkan.h)

</details>



## Purpose and Scope

This page provides a high-level overview of FFmpeg's primary command-line tools: `ffmpeg`, `ffprobe`, and `ffplay`. These utilities are built upon the core FFmpeg libraries (`libavformat`, `libavcodec`, `libavfilter`, `libavutil`) and share common infrastructure for option parsing, internal scheduling, logging, and media processing. Each tool specializes in a distinct domain: transcoding media, analyzing media streams and metadata, and real-time playback.

For deep technical details, refer to the dedicated child pages:
- [ffmpeg Transcoding Tool](#4.1) — Main transcoding tool architecture overview, linking to pipeline, options, and filter integration pages.
- [ffprobe Media Analysis Tool](#4.2) — ffprobe output formats, the textformat framework (`AVTextFormat`/`AVTextWriter`), graphprint, and stream inspection.
- [ffplay Media Player](#4.3) — SDL-based player: `VideoState`, A/V sync, clock management, and Vulkan renderer.

Sources: [fftools/ffmpeg.c:89-90](), [fftools/ffprobe.c:20-30](), [fftools/ffplay.c:21-24]()

## Shared Infrastructure and Architecture

The command-line utilities in `fftools/` leverage a common set of shared components for option handling, formatting, and pipeline visualization. Command-line options are parsed and mapped using structures defined in `cmdutils.h` [fftools/ffmpeg.h:132-237]() and managed via `cmdutils.c` [fftools/cmdutils.c:82-223](). Structured data reporting relies on the text formatting framework (`avtextformat.h`) [fftools/textformat/avtextformat.h:133-155](), while pipeline and filter graphs can be exported using `graphprint.c` [fftools/graph/graphprint.c:78-120]().

```mermaid
%% Title: "FFmpeg CLI Tools and Shared Subsystems"
graph TB
    subgraph "Executables"
        FFMPEG["ffmpeg"]
        FFPROBE["ffprobe"]
        FFPLAY["ffplay"]
    end

    subgraph "Shared Tool Infrastructure"
        CMDUTILS["cmdutils.c<br/>Option Parsing & Utils"]
        TEXTFMT["textformat/<br/>AVTextFormatContext"]
        GRAPHP["graph/graphprint.c<br/>Pipeline Visualization"]
    end

    subgraph "Core Libraries"
        LIBAV["libavformat / libavcodec / libavfilter / libavutil"]
    end

    FFMPEG --> CMDUTILS
    FFPROBE --> CMDUTILS
    FFPLAY --> CMDUTILS
    FFPROBE --> TEXTFMT
    FFMPEG --> GRAPHP
    CMDUTILS --> LIBAV
    TEXTFMT --> LIBAV
    GRAPHP --> LIBAV
```

Sources: [fftools/cmdutils.c:82-223](), [fftools/textformat/avtextformat.h:133-155](), [fftools/graph/graphprint.c:78-120]()

---

## 4.1. ffmpeg Transcoding Tool

The `ffmpeg` transcoding utility reads arbitrary input sources (files, network streams, capture devices) specified via `-i`, processes elementary streams through decoders, simple or complex `FilterGraph` instances, and encodes them into output containers using `Muxer` and `OutputStream` structures [doc/ffmpeg.texi:20-35](), [fftools/ffmpeg_filter.c:44-67](), [fftools/ffmpeg_mux_init.c:70-112](). 

The tool relies on a multi-threaded scheduler (`Scheduler`) to coordinate demuxing, decoding, filtering, encoding, and muxing threads concurrently [fftools/ffmpeg_demux.c:160-167](). Command-line options map input files, streams, and filters using specifiers and option contexts (`OptionsContext`) [fftools/ffmpeg.h:132-172]().

```mermaid
%% Title: "ffmpeg Transcoding Pipeline Data Flow"
graph LR
    DEMUX["Demuxer (Demuxer)"] --> DEC["Decoder (Decoder)"]
    DEC --> FILT["FilterGraph (FilterGraphPriv)"]
    FILT --> ENC["Encoder (OutputStream)"]
    ENC --> MUX["Muxer (MuxStream)"]
```

For complete details on thread synchronization, stream mapping logic, and filtergraph binding, see [ffmpeg Transcoding Tool](#4.1).

Sources: [doc/ffmpeg.texi:20-35](), [fftools/ffmpeg_demux.c:160-167](), [fftools/ffmpeg_filter.c:44-67](), [fftools/ffmpeg_mux_init.c:70-112]()

---

## 4.2. ffprobe Media Analysis Tool

`ffprobe` is a dedicated media inspection tool that parses container formats, probes streams, and outputs metadata, packet details, or frame properties in structured formats [fftools/ffprobe.c:97-129](). 

It utilizes the `AVTextFormatContext` and `AVTextFormatter` framework to serialize inspection results into JSON, XML, INI, CSV, or Mermaid diagrams [fftools/textformat/avtextformat.h:97-170](). It also integrates with `graphprint.c` to inspect filtergraphs, decoder/encoder graphs, and hardware frame contexts (`SECTION_ID_HWFRAMESCONTEXT`) [fftools/graph/graphprint.c:78-120]().

```mermaid
%% Title: "ffprobe Analysis and Output Formatting"
graph LR
    INPUT["Input File"] --> PROBE["avformat_open_input()"]
    PROBE --> INSPECT["Stream & Packet Inspection"]
    INSPECT --> TCTX["AVTextFormatContext"]
    TCTX --> FORMATS["JSON, XML, INI, Mermaid Formatters"]
```

For details on section hierarchies, text formatters, and graph printing, see [ffprobe Media Analysis Tool](#4.2).

Sources: [fftools/ffprobe.c:97-129](), [fftools/textformat/avtextformat.h:97-170](), [fftools/graph/graphprint.c:78-120]()

---

## 4.3. ffplay Media Player

`ffplay` is a lightweight, SDL-based media player designed to validate FFmpeg decoding and playback pipelines [fftools/ffplay.c:21-24](). Its internal state is centralized in the `VideoState` structure, which manages packet queues (`PacketQueue`), frame queues (`FrameQueue`), decoders (`Decoder`), and synchronization clocks (`Clock`) [fftools/ffplay.c:118-225]().

It handles audio-video synchronization against audio, video, or external master clocks, supports subtitle rendering (`libass`), and includes advanced rendering pipelines such as Vulkan-accelerated display paths [fftools/ffplay_list.h:82-126]().

```mermaid
%% Title: "ffplay Architecture and Subsystems"
graph TB
    VS["VideoState"] --> PKTQ["PacketQueue (Demux/Packet Buffers)"]
    VS --> DEC["Decoder (AVCodecContext Threads)"]
    VS --> FQ["FrameQueue (Decoded Frames)"]
    VS --> CLK["Clock (A/V Sync & Master Clocks)"]
    VS --> SDL["SDL Renderer / Audio Callback"]
```

For detailed explanations of A/V synchronization algorithms, clock drift correction, and rendering integration, see [ffplay Media Player](#4.3).

Sources: [fftools/ffplay.c:21-24](), [fftools/ffplay.c:118-225](), [fftools/ffplay_list.h:82-126]()

---

