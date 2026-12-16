<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/FORMATS.md](doc/FORMATS.md)
- [src/Makefile](src/Makefile)
- [src/base/codec_info.c](src/base/codec_info.c)
- [src/base/codec_info.h](src/base/codec_info.h)
- [src/base/decode.c](src/base/decode.c)
- [src/base/decode.h](src/base/decode.h)
- [src/base/seek.c](src/base/seek.c)
- [src/coding/coding.h](src/coding/coding.h)
- [src/coding/ima_decoder.c](src/coding/ima_decoder.c)
- [src/coding/ka1a_decoder.c](src/coding/ka1a_decoder.c)
- [src/formats.c](src/formats.c)
- [src/libvgmstream.vcxproj](src/libvgmstream.vcxproj)
- [src/libvgmstream.vcxproj.filters](src/libvgmstream.vcxproj.filters)
- [src/meta/meta.h](src/meta/meta.h)
- [src/meta/ngc_dsp_std.c](src/meta/ngc_dsp_std.c)
- [src/vgmstream.c](src/vgmstream.c)
- [src/vgmstream.h](src/vgmstream.h)
- [src/vgmstream_init.c](src/vgmstream_init.c)
- [src/vgmstream_types.h](src/vgmstream_types.h)
- [winamp/in_vgmstream.c](winamp/in_vgmstream.c)

</details>



This page provides a high-level overview of the fundamental architecture of `vgmstream`, explaining the separation between format detection, central data representation, I/O handling, playback pipeline, mixing layers, and public APIs.

For deep technical details, refer to the child pages:
- Initialization and Format Detection: [Initialization and Format Detection](#2.1)
- VGMSTREAM Structure: [VGMSTREAM Structure](#2.2)
- STREAMFILE I/O System: [STREAMFILE I/O System](#2.3)
- Playback Pipeline: [Playback Pipeline](#2.4)
- Sample Buffers and Mixing: [Sample Buffers and Mixing](#2.5)
- libvgmstream Public API: [libvgmstream Public API](#2.6)

---

## Architectural Overview

```mermaid
graph TB
    subgraph "PublicAPI"
        API["libvgmstream API<br/>libvgmstream.h"]
    end
    
    subgraph "CoreInitialization"
        Init["init_vgmstream_from_STREAMFILE<br/>src/vgmstream.c:40-42"]
        Detect["detect_vgmstream_format<br/>src/vgmstream_init.c:6"]
    end
    
    subgraph "DataAndIO"
        VS["VGMSTREAM Structure<br/>src/vgmstream.h:163"]
        SF["STREAMFILE Abstraction<br/>src/streamfile.h"]
    end
    
    subgraph "ExecutionPipeline"
        Render["render_vgmstream<br/>src/base/render.c"]
        Decode["decode_vgmstream<br/>src/base/decode.c"]
        Mix["MixingAndBuffers<br/>src/base/mixing.h"]
    end
    
    API --> Init
    Init --> Detect
    Detect --> VS
    VS -. references .-> SF
    API --> Render
    Render --> Decode
    Decode --> Mix
```
**Sources**: [src/vgmstream.c:40-42](), [src/vgmstream_init.c:6](), [src/vgmstream.h:163](), [src/streamfile.h]()

---

## 2.1. Initialization and Format Detection

Format detection and initialization coordinate how `vgmstream` identifies and parses over 500 game audio formats. When an audio stream is opened, `init_vgmstream_from_STREAMFILE()` delegates to `detect_vgmstream_format()` [src/vgmstream.c:40-42](). This function sequentially tests candidate parser functions defined in the `init_vgmstream_functions[]` array [src/vgmstream_init.c:6-10]().

Once a parser successfully matches the header or magic bytes, it constructs and validates a `VGMSTREAM` instance via `prepare_vgmstream()` and `setup_vgmstream()` [src/vgmstream.c:45-130](). For details on how parsers are ordered and invoked, see [Initialization and Format Detection](#2.1).

**Sources**: [src/vgmstream.c:40-130](), [src/vgmstream_init.c:6-10]()

---

## 2.2. VGMSTREAM Structure

The central data structure of the library is `VGMSTREAM`, which encapsulates an entire multi-channel, looped audio stream [src/vgmstream.h:2-163](). It stores global stream configurations such as channel counts, sample rates, total samples, encoding (`coding_t`), layout (`layout_t`), and metadata (`meta_t`) types [src/vgmstream.h:163-202]().

Additionally, it tracks loop points, subsong indices, and an array of per-channel states (`VGMSTREAMCHANNEL`) containing codec histories and streamfile pointers [src/vgmstream.h:95-149](). Lifecycle management functions handle initializing, resetting, and freeing this structure. For a comprehensive breakdown of its fields and lifecycle, see [VGMSTREAM Structure](#2.2).

**Sources**: [src/vgmstream.h:2-202]()

---

## 2.3. STREAMFILE I/O System

All file access is mediated through the `STREAMFILE` abstraction layer, decoupling format parsers and decoders from underlying storage mechanisms [src/streamfile.h](). A base implementation provides standard file I/O (`stdio_streamfile`) [src/base/streamfile_stdio.c](), while a rich set of wrapper composition patterns—such as buffering, clamping subfiles, cryptographic decryption (`io`), and multi-file stitching—allow complex file layouts to be treated as uniform linear byte streams [src/base/streamfile_buffer.c](), [src/base/streamfile_clamp.c](), [src/base/streamfile_io.c](), [src/base/streamfile_multifile.c]().

For detailed documentation on wrapper composition and custom streamfile implementations, see [STREAMFILE I/O System](#2.3).

**Sources**: [src/streamfile.h](), [src/base/streamfile_buffer.c](), [src/base/streamfile_clamp.c](), [src/base/streamfile_io.c](), [src/base/streamfile_multifile.c]()

---

## 2.4. Playback Pipeline

The playback pipeline handles the continuous rendering of audio samples via `render_vgmstream()`. It routes requests through layout handlers (such as flat, interleave, blocked, segmented, or layered layouts) that manage how block boundaries and channel synchronization are traversed [src/layout/layout.h]().

Decoders then transform compressed packets into PCM samples, while internal logic handles loop point crossing, seeking, and fade-out behavior [src/base/decode.c](), [src/base/render.c](). For a thorough description of the render flow and block update mechanisms, see [Playback Pipeline](#2.4).

**Sources**: [src/base/render.c](), [src/base/decode.c](), [src/layout/layout.h]()

---

## 2.5. Sample Buffers and Mixing

Following decoding, audio samples flow through sample buffer structures (`sbuf_t`) and the mixer subsystem [src/base/sbuf.h](), [src/base/mixing.h](). The mixer system applies commands for channel remapping, downmixing, volume scaling, and fade curves [src/base/mixer.h]().

Resampling utilities in `src/base` handle sample rate transformations when required by frontends [src/base/resampler.h](). For details on sample buffer formats and mixing commands, see [Sample Buffers and Mixing](#2.5).

**Sources**: [src/base/sbuf.h](), [src/base/mixing.h](), [src/base/mixer.h](), [src/base/resampler.h]()

---

## 2.6. libvgmstream Public API

The modern public API (`libvgmstream.h`) provides a clean, stable interface for external frontends, command-line tools, and media player plugins [src/libvgmstream.h](). It exposes high-level functions like `api_decode_open()` and `api_decode_play()`, along with helper utilities for querying stream metadata, tags, and custom streamfile callbacks.

Examples of usage can be found in `cli/api_example.c` and frontend integrations. For complete API documentation, see [libvgmstream Public API](#2.6).

**Sources**: [src/libvgmstream.h]()

---

