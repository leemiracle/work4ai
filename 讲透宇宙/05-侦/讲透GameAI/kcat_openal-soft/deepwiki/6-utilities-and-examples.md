<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 6 Utilities and Examples · fetched 2026-11-12 -->

# Utilities and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/aldebug.cpp
- examples/aldirect.cpp
- examples/alffplay.cpp
- examples/alstreamcb.cpp
- examples/common/alhelpers.hpp
- utils/openal-info.c

</details>



This page provides an overview of the utilities and example applications included with OpenAL Soft. These tools help developers work with OpenAL features, process audio data, and learn implementation patterns through functional examples. For information about the core architecture and components of OpenAL Soft, see [Core Architecture](#2).

## Overview of Utilities and Examples

OpenAL Soft includes several utility programs for processing audio data and creating specialized formats, as well as example applications that demonstrate how to use various OpenAL features. These tools serve both as practical utilities for developers and as educational resources for understanding OpenAL's capabilities.

The codebase includes a shared helper layer, `alhelpers`, used across most examples to simplify device initialization and extension loading [examples/common/alhelpers.hpp:105-174]().

Title: Utility and Example Ecosystem
```mermaid
graph TD
    subgraph "OpenAL Soft Tools"
        Utilities["Utilities"]
        Examples["Examples"]
    end
    
    subgraph "Utilities"
        makemhr["makemhr - HRTF data converter"]
        sofa-info["sofa-info - SOFA file inspector"]
        openal-info["openal-info - Capabilities viewer"]
    end
    
    subgraph "Examples"
        alffplay["alffplay - FFmpeg video playback"]
        alstreamcb["alstreamcb - Callback buffer streaming"]
        altonegen["altonegen - Waveform generator"]
        alrecord["alrecord - Audio recorder"]
        aldebug["aldebug - ALC_EXT_debug usage"]
        aldirect["aldirect - Direct Context API"]
    end
    
    Utilities --> makemhr
    Utilities --> sofa-info
    Utilities --> openal-info
    
    Examples --> alffplay
    Examples --> alstreamcb
    Examples --> altonegen
    Examples --> alrecord
    Examples --> aldebug
    Examples --> aldirect

    alffplay -.-> |"Uses"| alhelpers["alhelpers.hpp"]
    alstreamcb -.-> |"Uses"| alhelpers
    aldebug -.-> |"Uses"| alhelpers
    
    openal-info -.-> |"Queries"| ALC["ALC Device/Context"]
    aldebug -.-> |"Demonstrates"| AL_EXT_debug["AL_EXT_debug"]
    aldirect -.-> |"Demonstrates"| AL_EXT_direct_context["AL_EXT_direct_context"]
```

Sources: [utils/openal-info.c](), [examples/alffplay.cpp](), [examples/alstreamcb.cpp](), [examples/aldebug.cpp](), [examples/aldirect.cpp](), [examples/common/alhelpers.hpp]()

## HRTF Utilities

For detailed information on HRTF dataset creation and management, see [HRTF Utilities](#6.1).

### makemhr and sofa-info
The `makemhr` utility converts HRTF data from SOFA or definition files into the optimized `.mhr` format used by the library. Complementing this, `sofa-info` allows for the inspection of SOFA files to verify measurement structure and compatibility [utils/sofa-info.cpp:23-164]().

### openal-info
The `openal-info` utility is a command-line tool that queries and prints information about the OpenAL implementation, including available devices, versions, and supported extensions [utils/openal-info.c:129-154](). It specifically handles:
- **Device Enumeration**: Lists all available playback and capture devices [utils/openal-info.c:99-107]().
- **Extension Support**: Checks for `ALC_EXTENSIONS` and `AL_EXTENSIONS` [utils/openal-info.c:150-153]().
- **HRTF Profiles**: Lists available HRTF profiles if `ALC_SOFT_HRTF` is present [utils/openal-info.c:156-184]().

Sources: [utils/openal-info.c:1-184](), [utils/sofa-info.cpp:23-164]()

## Example Applications

For a complete guide to all example applications and their usage, see [Example Applications](#6.2).

### alffplay - Audio/Video Synchronization
`alffplay` is a sophisticated example using FFmpeg and SDL3 to demonstrate synchronized media playback. It utilizes `AL_SOFT_source_latency` to maintain tight sync between the audio clock and video frames [examples/alffplay.cpp:134-145]().

### alstreamcb - Callback Buffer Streaming
This example demonstrates the `AL_SOFT_callback_buffer` extension, which allows the application to provide audio data via a callback function rather than manual queue management [examples/alstreamcb.cpp:25-43]().

### aldebug - Debugging Support
`aldebug` shows how to use `ALC_EXT_debug` to receive asynchronous notifications about errors, performance issues, and deprecated behaviors [examples/aldebug.cpp:25-38](). It demonstrates:
- **Debug Context Creation**: Using `ALC_CONTEXT_DEBUG_BIT_EXT` [examples/aldebug.cpp:152-165]().
- **Message Callbacks**: Registering a callback to receive log messages [examples/aldebug.cpp:209-225]().

### aldirect - Direct Context API
`aldirect` demonstrates the Direct Context API, which allows calling AL functions by passing a context pointer directly, bypassing the global "current context" state. This is highly beneficial for multi-threaded applications or when using the OpenAL Router on Windows [examples/aldirect.cpp:25-42]().

Title: Direct API vs Standard API Mapping
```mermaid
graph LR
    subgraph "Standard API (Global State)"
        alSourcePlay["alSourcePlay(source)"]
        alcMakeContextCurrent["alcMakeContextCurrent(ctx)"]
    end

    subgraph "Direct API (Explicit Context)"
        alSourcePlayDirect["alSourcePlayDirect(ctx, source)"]
        alBufferDataDirect["alBufferDataDirect(ctx, buffer, ...)"]
    end

    alcMakeContextCurrent -.-> |"Avoided by"| alSourcePlayDirect
    alSourcePlay -.-> |"Equivalent to"| alSourcePlayDirect
```

Sources: [examples/alffplay.cpp:1-145](), [examples/alstreamcb.cpp:25-127](), [examples/aldebug.cpp:25-225](), [examples/aldirect.cpp:25-102]()

## Common Infrastructure

Most examples rely on a shared utility layer found in `examples/common/`.

### alhelpers
The `InitAL` function in `alhelpers.hpp` provides a standardized way to open a device (including command-line `-device` selection) and create a context [examples/common/alhelpers.hpp:106-174](). It also manages extension loading via `LoadALExtensions()`, which populates function pointers for common extensions like EFX and `AL_SOFT_events` [examples/common/alhelpers.hpp:31-100]().

| Component | File | Role |
| :--- | :--- | :--- |
| `InitAL` | [examples/common/alhelpers.hpp:106]() | Standardized device/context setup |
| `LoadALExtensions` | [examples/common/alhelpers.hpp:100]() | Dynamic loading of extension proc addresses |
| `Handle` | [examples/common/alhelpers.hpp:108]() | RAII wrapper for OpenAL device/context lifecycle |

Sources: [examples/common/alhelpers.hpp:31-174]()

## Conclusion

The utilities and examples in OpenAL Soft serve as both functional tools for asset preparation (like `makemhr`) and as a reference implementation for complex API features. Developers should refer to the [Example Applications](#6.2) child page for detailed walkthroughs of specific features like Ambisonics, HRTF, and streaming.

---

