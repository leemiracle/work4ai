<!-- source: DeepWiki mcp.deepwiki.com · repo vgmstream/vgmstream · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/BUILD.md](doc/BUILD.md)
- [doc/CMAKE.md](doc/CMAKE.md)
- [doc/FORMATS.md](doc/FORMATS.md)
- [doc/USAGE.md](doc/USAGE.md)
- [src/Makefile](src/Makefile)
- [src/coding/coding.h](src/coding/coding.h)
- [src/coding/ima_decoder.c](src/coding/ima_decoder.c)
- [src/formats.c](src/formats.c)
- [src/libvgmstream.vcxproj](src/libvgmstream.vcxproj)
- [src/libvgmstream.vcxproj.filters](src/libvgmstream.vcxproj.filters)
- [src/meta/atsl.c](src/meta/atsl.c)
- [src/meta/ktsc.c](src/meta/ktsc.c)
- [src/meta/ktsr.c](src/meta/ktsr.c)
- [src/meta/meta.h](src/meta/meta.h)
- [src/meta/ngc_dsp_std.c](src/meta/ngc_dsp_std.c)
- [src/vgmstream.c](src/vgmstream.c)
- [src/vgmstream.h](src/vgmstream.h)
- [src/vgmstream_init.c](src/vgmstream_init.c)
- [src/vgmstream_types.h](src/vgmstream_types.h)
- [version.h](version.h)
- [winamp/in_vgmstream.c](winamp/in_vgmstream.c)

</details>



vgmstream is a comprehensive audio playback and decoding library designed for streamed (pre-recorded) video game music `[README.md:1-2]()`. It supports hundreds of proprietary game audio formats, allowing users and developers to decode, loop, and convert game audio assets into standard PCM streams `[README.md:4-8]()`.

Sources: `[README.md:1-8]()`

## Purpose and Scope

The primary objective of vgmstream is to bridge the gap between obscure, proprietary video game audio formats and standard audio playback tools `[README.md:5-8]()`. The library acts as the core decoding engine (`libvgmstream`) behind various media player plugins (such as Winamp and foobar2000) and command-line utilities (`vgmstream-cli`) `[README.md:30-40]()`. 

As a parent page, this document provides a high-level summary of vgmstream's purpose, architectural concepts, and core components. For in-depth technical details on specific workflows, build instructions, tool walkthroughs, and repository layout, refer to the child pages:
- [Getting Started and Usage](#1.1) — How to obtain, build, and run vgmstream, along with tool walkthroughs, companion files, and playback options.
- [Repository Layout](#1.2) — Structural breakdown of the source directories, including `src/base`, `src/meta`, `src/coding`, `src/layout`, `src/util`, plugins, and external dependencies.

Sources: `[README.md:30-40](), [src/Makefile:1-27]()`

## Core Architecture and Data Flow

vgmstream implements a modular pipeline where raw streams are identified via format parsers, managed through an I/O abstraction layer (`STREAMFILE`), routed through layout handlers, and finally decoded into PCM samples by native codecs or external libraries `[README.md:5-15]`, `[src/vgmstream.h:1-30]()`.

```mermaid
graph TB
    subgraph "User Applications"
        CLI["vgmstream-cli<br/>[README.md:32-37]()"]
        WINAMP["in_vgmstream<br/>[winamp/in_vgmstream.c:1-27]()"]
        FB2K["foo_input_vgmstream<br/>[README.md:34]()"]
    end

    subgraph "Core Library (libvgmstream)"
        INIT["init_vgmstream_from_STREAMFILE()<br/>[src/vgmstream.c:40-42]()"]
        DETECT["detect_vgmstream_format()<br/>[src/vgmstream.c:41]()"]
        META["Format Parsers<br/>[src/meta/meta.h:10-204]()"]
        VGMSTREAM["VGMSTREAM Structure<br/>[src/vgmstream.h:162-202]()"]
        RENDER["render_vgmstream()<br/>[src/vgmstream.c:1-176]()"]
    end

    CLI --> INIT
    WINAMP --> INIT
    FB2K --> INIT
    INIT --> DETECT
    DETECT --> META
    META --> VGMSTREAM
    VGMSTREAM --> RENDER
```

**Figure 1: Core Initialization and Playback Pipeline bridging User Layer to libvgmstream Entities.**

Sources: `[src/vgmstream.c:27-176](), [src/vgmstream.h:162-202](), [README.md:30-40]()`

```mermaid
graph LR
    SF["STREAMFILE* sf<br/>[src/vgmstream.h:24]()"] --> DETECT["detect_vgmstream_format()<br/>[src/vgmstream.c:40-42]()"]
    DETECT --> PARSERS["init_vgmstream_functions[]<br/>[src/meta/meta.h:10-204]()"]
    PARSERS --> DSP["init_vgmstream_ngc_dsp_std()<br/>[src/meta/ngc_dsp_std.c:123-125]()"]
    PARSERS --> ADX["init_vgmstream_adx()<br/>[src/meta/meta.h:17-18]()"]
    PARSERS --> FFMPEG["init_vgmstream_ffmpeg()<br/>[src/meta/meta.h:148-152]()"]
    DSP --> STRUCT["VGMSTREAM*<br/>[src/vgmstream.h:162-202]()"]
    ADX --> STRUCT
    FFMPEG --> STRUCT
```

**Figure 2: Format Detection and Parser Dispatch Mechanism Linking STREAMFILE to VGMSTREAM Entities.**

Sources: `[src/vgmstream.c:40-42](), [src/vgmstream.h:24](), [src/meta/meta.h:10-204](), [src/meta/ngc_dsp_std.c:123-125]()`

## Key Features

- **Seamless Looping**: Automatically parses internal metadata loop points (`loop_start_sample`, `loop_end_sample`) to support endless background music playback `[README.md:7-8]`, `[src/vgmstream.h:172-176]()`.
- **Subsongs**: Extracts and plays individual audio streams from multi-track containers (`num_streams`, `stream_index`) `[README.md:9]`, `[src/vgmstream.h:187-190]()`.
- **Companion Files & Containers**: Handles complex multi-file layouts (such as split header/data or dual stereo pairs) and custom container formats `[README.md:10]`, `[src/vgmstream.c:72-75]()`.
- **Extensibility via TXTH and TXTP**: Allows users to define custom raw formats or modify playback behavior (forcing loops, mixing channels, or grouping playlists) without touching codebase sources `[README.md:12-15]()`.

Sources: `[README.md:7-16]`, `[src/vgmstream.h:172-198]`, `[src/vgmstream.c:72-75]()`

## Child Pages

For more detailed guides and structural maps, please navigate to the child pages:
- [Getting Started and Usage](#1.1)
- [Repository Layout](#1.2)

Sources: `[README.md:95-99]()`

---

