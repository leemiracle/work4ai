<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 3 Core Libraries · fetched 2026-12-09 -->

# Core Libraries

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



## Purpose and Scope

This document provides a high-level overview of FFmpeg's core libraries, outlining their roles, responsibilities, and how they integrate within the overall architecture. The main FFmpeg libraries are: `libavutil`, `libavcodec`, `libavformat`, `libavfilter`, `libswscale`, `libswresample`, and `libavdevice`. Each library provides specific capabilities essential for multimedia decoding, encoding, processing, and input/output operations. Detailed documentation on each library is available on their respective child pages: [libavutil - Core Utilities](#3.1), [libavcodec - Codec Library](#3.2), [libavformat - Container Format Library](#3.3), [libavfilter - Filter System](#3.4), [libswscale - Image Scaling and Conversion](#3.5), [libswresample - Audio Resampling](#3.6), and [libavdevice - Device I/O](#3.7).

---

## Library Architecture Overview

FFmpeg employs a modular layered architecture in which each library builds on foundational functionality provided by `libavutil`. 

| Library         | Role                                   | Primary Responsibilities                        |
|-----------------|--------------------------------------|------------------------------------------------|
| `libavutil`     | Core utilities                       | Provides fundamental data structures such as `AVFrame`, reference counting (`AVBufferRef`), pixel/sample format handling, hardware abstraction, mathematical utilities, and common helper functions. |
| `libavcodec`    | Codec library                       | Implements audio, video, and subtitle encoding and decoding. Manages codec context, bitstream filters, and codec registration. |
| `libavformat`   | Container format handling           | Manages container demuxing and muxing, stream representation, network protocols, and format I/O. |
| `libavfilter`   | Filter system                      | Implements filter graphs to process audio/video frames including effects, resampling, scaling, and transformations. |
| `libswscale`    | Image scaling and conversion        | Provides scaling and colorspace conversion between pixel formats and resolutions. |
| `libswresample` | Audio resampling and conversion   | Handles sample format conversion, resampling, and channel remapping for audio frames. |
| `libavdevice`   | Device I/O abstraction              | Interfaces with platform-specific capture and playback devices (e.g., V4L2, ALSA, DirectShow). |

These libraries interact to form the multimedia framework FFmpeg is known for, where higher-level libraries rely on the core abstractions provided below.

Sources: [libavutil/version.h:81-93](), [libavformat/version.h:34-45](), [libavfilter/version.h:34-45]()

---

## Dependency Architecture Diagram

```mermaid
graph TB
    subgraph Foundation_Layer
        libavutil["libavutil"]
    end

    subgraph Media_Processing_Layer
        libavcodec["libavcodec"]
        libswscale["libswscale"]
        libswresample["libswresample"]
    end

    subgraph Container_Layer
        libavformat["libavformat"]
    end

    subgraph Filter_Layer
        libavfilter["libavfilter"]
    end

    subgraph Device_Layer
        libavdevice["libavdevice"]
    end

    libavcodec --> libavutil
    libswscale --> libavutil
    libswresample --> libavutil

    libavformat --> libavutil
    libavformat --> libavcodec

    libavfilter --> libavutil
    libavfilter --> libavcodec
    libavfilter --> libswscale
    libavfilter --> libswresample

    libavdevice --> libavformat
    libavdevice --> libavcodec
```

- `libavutil` forms the foundation with core data types like `AVFrame` and utilities.
- `libavcodec` implements codecs relying on `libavutil`.
- `libavformat` manages container I/O, relying on both utility and codec libraries to process streams.
- `libswscale` and `libswresample` provide image and audio format conversions essential for various codecs and filtering.
- `libavfilter` integrates functionality from utilities, codecs, scaling, and resampling to process frames in filter graphs.
- `libavdevice` links to container and codec libraries to provide device capture/playback interfaces.

Sources: [libavutil/version.h:81-93](), [libavformat/avformat.h:34-47](), [libavutil/opt.h:30-38]()

---

## Core Data Structures and Concepts

### AVFrame — Raw Media Data Container

`AVFrame` is the central structure for uncompressed audio or video data within FFmpeg. It encapsulates pointers to media data planes, line sizes (stride), associated buffer references (`AVBufferRef`) for efficient memory management with reference counting, and optional side data for extended metadata. For detailed sub-topics including memory lifecycle, hardware contexts, and pixel formats, see [libavutil - Core Utilities](#3.1).

```mermaid
graph LR
    subgraph AVFrameStructure ["libavutil/frame.h"]
        AVFrame["AVFrame"]
        data["data[AV_NUM_DATA_POINTERS]"]
        linesize["linesize[AV_NUM_DATA_POINTERS]"]
        buf["buf[AV_NUM_DATA_POINTERS]"]
        side_data["side_data"]
    end

    subgraph AVFrameAPI ["libavutil/frame.c"]
        av_frame_alloc["av_frame_alloc()"]
        av_frame_get_buffer["av_frame_get_buffer()"]
        av_frame_unref["av_frame_unref()"]
    end

    AVFrame --> data
    AVFrame --> linesize
    AVFrame --> buf
    AVFrame --> side_data

    av_frame_alloc --> AVFrame
    av_frame_get_buffer --> buf
    av_frame_unref --> AVFrame
```

- `av_frame_alloc()` creates and initializes an `AVFrame` with default values [libavutil/frame.c:52-62]().
- `av_frame_get_buffer()` requests and assigns physical buffer memory for media planes according to frame format and dimensions [libavutil/frame.c:206-218]().
- `av_frame_unref()` cleans and releases all associated resources of a frame [libavutil/frame.c:64-71]().

Sources: [libavutil/frame.c:31-71](), [libavutil/frame.c:206-218](), [libavutil/frame.h:41-47]()

---

### AVOptions — Generic Configurable Options System

FFmpeg libraries use a unified option system known as AVOptions that allows structured declaration and querying of configuration parameters in components (codecs, filters, protocols). Options are annotated with types, ranges, default values, and descriptions.

```mermaid
graph TD
    AVClass["AVClass"]
    AVOption["AVOption"]
    AVOptionType["AVOptionType"]

    av_opt_set["av_opt_set()"]
    av_opt_find2["av_opt_find2()"]
    av_opt_next["av_opt_next()"]

    AVClass --> AVOption
    AVOption --> AVOptionType

    av_opt_set --> AVClass
    av_opt_find2 --> AVOption
```

This system standardizes how settings are exposed and manipulated uniformly across FFmpeg components.

Sources: [libavutil/opt.h:30-38](), [libavutil/opt.c:47-58]()

---

### AVFrame Side Data — Frame Metadata Extensions

`AVFrameSideData` provides a flexible mechanism to attach auxiliary metadata to frames beyond core frame fields. Examples include downmix matrices, dynamic HDR metadata, and Dolby Vision processing units. For complete details, see [Frame Side Data and Metadata](#3.1.2).

Sources: [libavutil/frame.h:49-193]()

---

## Summary of Core Libraries

### 3.1. libavutil - Core Utilities
Foundational utility library providing core data structures (`AVFrame`, `AVPacket`), reference counting, dynamic memory management, pixel/sample format descriptors, math routines, and option parsing. For details, see [libavutil - Core Utilities](#3.1).

### 3.2. libavcodec - Codec Library
Encapsulates codec infrastructure, configuration contexts (`AVCodecContext`), and the asynchronous send/receive decoding and encoding APIs. For details, see [libavcodec - Codec Library](#3.2).

### 3.3. libavformat - Container Format Library
Manages container structures (`AVFormatContext`, `AVStream`), muxing/demuxing operations, probing, and custom I/O via `AVIOContext`. For details, see [libavformat - Container Format Library](#3.3).

### 3.4. libavfilter - Filter System
Implements filter graphs (`AVFilterGraph`), pads, format negotiation, and frame scheduling for video and audio processing pipelines. For details, see [libavfilter - Filter System](#3.4).

### 3.5. libswscale - Image Scaling and Conversion
Provides image scaling, colorspace conversion, pixel format translation, and graph-based transformation passes via `SwsContext`. For details, see [libswscale - Image Scaling and Conversion](#3.5).

### 3.6. libswresample - Audio Resampling
Handles audio sample format conversion, resampling, rematrixing, and channel layout mixing using `SwrContext`. For details, see [libswresample - Audio Resampling](#3.6).

### 3.7. libavdevice - Device I/O
Bridges platform-specific capture and playback devices (such as V4L2, ALSA, AVFoundation) into FFmpeg's standard I/O and format framework. For details, see [libavdevice - Device I/O](#3.7).

---

## Child Pages

- [libavutil - Core Utilities](#3.1)
- [libavcodec - Codec Library](#3.2)
- [libavformat - Container Format Library](#3.3)
- [libavfilter - Filter System](#3.4)
- [libswscale - Image Scaling and Conversion](#3.5)
- [libswresample - Audio Resampling](#3.6)
- [libavdevice - Device I/O](#3.7)

---

# Appendices

## Versioning Scheme of Core Libraries

FFmpeg core libraries use a three-component version numbering format `MAJOR.MINOR.MICRO` where micro versions start from 100. Major version increments indicate API/ABI breaking changes, minor versions introduce new features backward compatible, and micro versions provide bug fixes and small improvements.

| Library       | Current Major | Minor | Micro | Version Macro              |
|---------------|---------------|-------|-------|----------------------------|
| libavutil     | 61            | 20    | 100   | `LIBAVUTIL_VERSION_INT`    |
| libavcodec    | 63            | -     | -     | See source for details     |
| libavformat   | 63            | 18    | 100   | `LIBAVFORMAT_VERSION_INT`  |
| libavfilter   | 12            | 12    | 100   | `LIBAVFILTER_VERSION_INT`  |
| libswscale    | 9             | 6     | 100   | `LIBSWSCALE_VERSION_INT`   |
| libswresample | 4             | -     | -     | See source for details     |
| libavdevice   | 59            | -     | -     | See source for details     |

Deprecation macros (`FF_API_*`) guard legacy APIs to facilitate eventual removal and API evolution.

Sources: [libavutil/version.h:81-93](), [libavformat/version.h:34-45](), [libavfilter/version.h:34-45](), [libswscale/version.h:31-32]()

---

# Summary

FFmpeg's core libraries constitute a layered and modular multimedia framework. At the base, `libavutil` provides essential data structures and utilities. The codec library (`libavcodec`) and container library (`libavformat`) build on top by providing codec implementations and container format handling, respectively. Media processing utilities like image scaling (`libswscale`), audio resampling (`libswresample`), and filter graphs (`libavfilter`) provide flexible transformation capabilities. Device I/O support (`libavdevice`) integrates platform-specific hardware for capture/playback.

Refer to each child page for in-depth technical details and API descriptions.

---

# Sources

- [libavutil/version.h:81-93]()
- [libavutil/frame.h:41-47]()
- [libavutil/frame.c:31-71]()
- [libavutil/frame.c:206-218]()
- [libavutil/opt.h:30-38]()
- [libavutil/opt.c:47-58]()
- [libavformat/version.h:34-45]()
- [libavformat/avformat.h:34-47]()
- [libavfilter/version.h:34-45]()
- [libswscale/version.h:31-32]()

---

