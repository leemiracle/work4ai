<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [configure](configure)
- [doc/APIchanges](doc/APIchanges)
- [doc/filters.texi](doc/filters.texi)
- [doc/general_contents.texi](doc/general_contents.texi)
- [libavcodec/Makefile](libavcodec/Makefile)
- [libavcodec/adpcm.c](libavcodec/adpcm.c)
- [libavcodec/allcodecs.c](libavcodec/allcodecs.c)
- [libavcodec/codec_desc.c](libavcodec/codec_desc.c)
- [libavcodec/codec_id.h](libavcodec/codec_id.h)
- [libavcodec/internal.h](libavcodec/internal.h)
- [libavcodec/utils.c](libavcodec/utils.c)
- [libavcodec/version.h](libavcodec/version.h)
- [libavdevice/version.h](libavdevice/version.h)
- [libavfilter/Makefile](libavfilter/Makefile)
- [libavfilter/af_whisper.c](libavfilter/af_whisper.c)
- [libavfilter/allfilters.c](libavfilter/allfilters.c)
- [libavfilter/version.h](libavfilter/version.h)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)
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



## Purpose and Scope

FFmpeg is a cross-platform multimedia framework designed for decoding, encoding, transcoding, muxing, demuxing, streaming, filtering, and playback of media formats. It provides shared C libraries (`libav*`, `libsw*`) for multimedia processing, three command-line tools (`ffmpeg`, `ffprobe`, `ffplay`), and a build system managed by a POSIX-compatible shell script (`configure`) and modular `Makefile`s.

This page serves as a high-level architectural reference for the entire codebase. Detailed documentation for specific subsystems can be found in related component descriptions such as the build system [configure:1-60](), core libraries [libavutil/version.h:81-91](), tools, codecs [libavcodec/Makefile:1-75](), and container formats [libavformat/avformat.h:31-90]().

Sources: [configure:3-60](), [libavcodec/version.h:19-45]()

---

## Repository Layout

The source tree is divided into directories reflecting library boundaries and utility tools:

| Directory       | Contents / Role                                                     |
|-----------------|---------------------------------------------------------------------|
| `libavutil/`    | Core utilities, memory management, pixel formats, and math routines.|
| `libavcodec/`   | Codec implementations (encoders/decoders) and parsing framework.    |
| `libavformat/`  | Container format demuxers and muxers (`AVFormatContext`).           |
| `libavfilter/`  | Audio/video filter graph engine (`AVFilterGraph`).                  |
| `libswscale/`   | Image scaling and pixel format conversion (`SwsContext`).           |
| `libswresample` | Audio resampling, format conversion, and mixing (`SwrContext`).     |
| `libavdevice/`  | Device capture and playback abstraction (`avdevice_register_all`).  |
| `fftools/`      | Source files for `ffmpeg.c`, `ffprobe.c`, and `ffplay.c`.           |
| `doc/`          | Documentation manuals, API changelogs (`doc/APIchanges`).           |
| `tests/`        | FATE regression testing scripts and test data.                      |
| `tools/`        | Utility binaries such as `graph2dot` filter visualizer.             |

Sources: [configure:59-145](), [libavcodec/Makefile:1-10](), [doc/filters.texi:56-80]()

---

## Library Architecture

FFmpeg libraries are layered: `libavutil` forms the foundational base, while `libavcodec`, `libavformat`, `libavfilter`, `libswscale`, `libswresample`, and `libavdevice` build upon it and interact via well-defined public APIs. The `configure` script analyzes platform capabilities and user flags to generate build rules [configure:1-160](), enabling or disabling components via `CONFIG_*` preprocessor macros handled in `Makefile`s [libavcodec/Makefile:73-111]().

### Diagram 1: Core Library Architecture and Build Integration

```mermaid
flowchart TB
    subgraph BuildSystem ["Build System Space"]
        configure["configure"]
        makefiles["Makefiles (CONFIG_*)"]
    end

    subgraph CoreLibs ["Core Libraries Space"]
        libavutil["libavutil (AVFrame, AVBufferRef)"]
        libavcodec["libavcodec (AVCodec, AVCodecContext)"]
        libavformat["libavformat (AVFormatContext, AVStream)"]
        libavfilter["libavfilter (AVFilterGraph, AVFilterContext)"]
        libswscale["libswscale (SwsContext)"]
        libswresample["libswresample (SwrContext)"]
        libavdevice["libavdevice (avdevice_register_all)"]
    end

    subgraph Tools ["CLI Tools Space"]
        ffmpeg["ffmpeg (Transcoding Pipeline)"]
        ffprobe["ffprobe (Analysis Tool)"]
        ffplay["ffplay (SDL Player)"]
    end

    configure --> makefiles
    makefiles --> libavutil
    makefiles --> libavcodec
    makefiles --> libavformat
    makefiles --> libavfilter
    makefiles --> libswscale
    makefiles --> libswresample
    makefiles --> libavdevice

    libavcodec --> libavutil
    libavformat --> libavutil
    libavformat --> libavcodec
    libavfilter --> libavutil
    libavfilter --> libavcodec
    libswscale --> libavutil
    libswresample --> libavutil
    libavdevice --> libavutil

    ffmpeg --> libavformat
    ffmpeg --> libavcodec
    ffmpeg --> libavfilter
    ffmpeg --> libswscale
    ffprobe --> libavformat
    ffplay --> libavformat
```

Sources: [configure:1-60](), [libavcodec/Makefile:1-75](), [libavcodec/version.h:19-45](), [libavutil/version.h:27-94]()

---

## Core Libraries

### libavutil - Core Utilities
`libavutil` provides foundational infrastructure across all FFmpeg libraries:
- **Media Data Management**: Defines `AVFrame` and `AVPacket` structures along with reference-counted memory management via `AVBufferRef`. Lifecycle functions include `av_frame_alloc()`, `av_frame_ref()`, and `av_frame_unref()`.
- **Hardware Contexts**: Implements `AVHWDeviceContext` and `AVHWFramesContext` for GPU and hardware acceleration interoperability.
- **Descriptors and Formats**: Manages pixel format descriptors (`AVPixelFormat`), color space attributes, rational arithmetic, and channel layouts (`libavutil/version.h`).

Sources: [libavutil/version.h:81-91]()

### libavcodec - Codec Library
`libavcodec` handles audio, video, and subtitle encoding/decoding:
- **Context & Structs**: `AVCodecContext` maintains active instance state, while `AVCodec` defines codec capabilities.
- **Send/Receive API**: Decodes data using `avcodec_send_packet()` and `avcodec_receive_frame()`; encodes data using `avcodec_send_frame()` and `avcodec_receive_packet()`.
- **Registry & Dispatch**: Registers codecs via `allcodecs.o` and maps them using `AVCodecID`.

Sources: [libavcodec/Makefile:30-68](), [libavcodec/version.h:19-45]()

### libavformat - Container Format Library
`libavformat` implements multimedia container demuxing and muxing:
- **Contexts**: `AVFormatContext` manages opened container files or streams, while `AVStream` describes individual elementary tracks (`libavformat/avformat.h`).
- **Lifecycle**: Handles probing (`av_probe_input_format3()`), stream header parsing (`avformat_find_stream_info()`), demuxing (`av_read_frame()`), and muxing operations.
- **Protocols**: Integrates `AVIOContext` for abstract I/O over files, network streams (HTTP, RTMP, SRT), and custom buffers.

Sources: [libavformat/avformat.h:31-90](), [libavformat/demux.c:131-155]()

### libavfilter - Filter System
`libavfilter` coordinates audio and video processing graphs:
- **Graph Topology**: `AVFilterGraph` constructs directed graphs of `AVFilterContext` nodes connected by `AVFilterLink` pads (`doc/filters.texi`).
- **Execution**: Evaluates activation states (`activate()`), negotiates frame formats, and synchronizes streams through framesync components.

Sources: [doc/filters.texi:98-123](), [libavfilter/Makefile:1-25]()

### libswscale - Image Scaling and Conversion
`libswscale` provides image resizing and pixel format conversion:
- **Context**: Uses `SwsContext` to maintain scaling parameters and conversion matrices.
- **Optimization**: Compiles filter operations into optimized instruction sequences leveraging SIMD backends (x86 and AArch64).

Sources: [Changelog:67]()

### libswresample - Audio Resampling
`libswresample` manages audio transformations:
- **Context**: `SwrContext` configures sample rate conversion, sample format casting, dithering, and channel rematrixing.

Sources: [libswresample/version.h:1-26]()

### libavdevice - Device I/O
`libavdevice` provides hardware device capture and playback:
- **Integration**: Registers platform-specific input/output devices (V4L2, ALSA, AVFoundation, DirectShow) through `avdevice_register_all()`.

Sources: [configure:130-136]()

---

## Command-Line Tools & Pipeline Architecture

The tools in `fftools/` (`ffmpeg.c`, `ffprobe.c`, `ffplay.c`) orchestrate the core libraries to execute end-to-end media workflows.

### Diagram 2: Transcoding Pipeline Data Flow (Code Entities)

```mermaid
flowchart LR
    subgraph Demux ["Container Demuxing"]
        AVFormatContext["AVFormatContext"] -->|av_read_frame| AVPacketIn["AVPacket"]
    end

    subgraph Decode ["Decoding"]
        AVPacketIn -->|avcodec_send_packet| AVCodecContext["AVCodecContext (Decoder)"]
        AVCodecContext -->|avcodec_receive_frame| AVFrameDec["AVFrame (Raw)"]
    end

    subgraph Filter ["Filtering"]
        AVFrameDec --> AVFilterGraph["AVFilterGraph"]
        AVFilterGraph --> AVFrameFilt["AVFrame (Filtered)"]
    end

    subgraph Encode ["Encoding"]
        AVFrameFilt -->|avcodec_send_frame| AVCodecContextEnc["AVCodecContext (Encoder)"]
        AVCodecContextEnc -->|avcodec_receive_packet| AVPacketOut["AVPacket (Compressed)"]
    end

    subgraph Mux ["Container Muxing"]
        AVPacketOut --> AVFormatContextOut["AVFormatContext (Output)"]
    end
```

Sources: [libavformat/avformat.h:31-100]()

---

## Codec and Format Coverage Summary

`libavcodec` and `libavformat` support a vast array of codecs and containers:
- **Video Codecs**: H.264, HEVC, VVC, AV1, VP9, MPEG-2, ProRes, FFV1.
- **Audio Codecs**: AAC, AC-3, Opus, Vorbis, FLAC, ALAC, xHE-AAC.
- **Containers**: MOV/MP4, Matroska/WebM, MPEG-TS, FLV, OGG, WAV.

Sources: [libavcodec/allcodecs.c:22-180](), [libavcodec/Makefile:70-111]()

---

## Hardware Acceleration Overview

FFmpeg provides abstraction via `AVHWDeviceContext` and `AVHWFramesContext` for hardware-accelerated processing:
- **Vulkan**: Unified backend for decode, encode, and compute filters (`vf_libplacebo.c`, `libavcodec/vulkan/`).
- **Other Backends**: VAAPI, NVENC/NVDEC, AMF (`amfenc.o`), QSV, and VideoToolbox.

Sources: [libavcodec/Makefile:77-83](), [libavfilter/vf_libplacebo.c:150-160]()

---

## Build and Configuration System

The build system relies on the shell script `configure` and Makefiles:
- **Detection**: Probes target OS, toolchain features, and external libraries.
- **Conditional Compilation**: Generates `config.h` and sets `CONFIG_*` flags used across `Makefile`s.

Sources: [configure:1-160]()

---

## Project Governance and Quality Assurance

Quality and correctness are enforced through:
- **checkasm**: SIMD correctness and performance benchmarking.
- **FATE**: Automated regression test framework (`tests/Makefile`).
- **Fuzzing**: Codec, demuxer, and filter fuzzing harnesses.

Sources: [configure:114]()

---

