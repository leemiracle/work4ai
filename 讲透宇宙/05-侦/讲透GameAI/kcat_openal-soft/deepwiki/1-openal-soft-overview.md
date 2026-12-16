<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 1 OpenAL Soft Overview · fetched 2026-11-12 -->

# OpenAL Soft Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- README.md
- appveyor.yml
- config.h.in
- include/AL/al.h
- include/AL/alc.h
- include/AL/efx.h
- registry/scripts/genheaders.py
- registry/xml/al.xml

</details>



OpenAL Soft is an LGPL-licensed, cross-platform, software implementation of the OpenAL 3D audio API. It is forked from the original Windows source code and provides a robust solution for rendering multichannel positional audio in virtual 3D environments. It handles distance attenuation, doppler shift, and directional sound emitters, with advanced environmental effects available through extensions.

For more detailed information about building and installation, see [Building and Installation](#1.2). For a deeper dive into the core architecture, see [Core Architecture](#2).

## Key Features

OpenAL Soft provides a comprehensive set of features for audio processing and playback:

- **3D Audio Spatialization**: Realistic positioning of sound sources in a 3D environment.
- **HRTF Support**: Head-Related Transfer Function processing for immersive 3D audio with headphones.
- **Ambisonics**: Support for B-Format ambisonic audio, including fourth-order support [ChangeLog:47-48]().
- **UHJ**: Support for UHJ format encoding and decoding, including Tetraphonic Surround Matrix Encoding [ChangeLog:14-15]().
- **Effects System**: Comprehensive audio effects via the EFX extension, including reverb, echo, and filters [README.md:7-7]().
- **EAX Support**: Legacy Environmental Audio Extensions (EAX 1.0-5.0) compatibility [CMakeLists.txt:106-106](), [config.h.in:58-59]().
- **Modern C++ Architecture**: The codebase requires C++20 [CMakeLists.txt:59-61]() and supports C++20 modules [config.h.in:46-47]().

Sources: [README.md:1-10](), [CMakeLists.txt:58-64](), [ChangeLog:1-68]().

## Library Version and Evolution

OpenAL Soft is currently at version 1.25.1 [CMakeLists.txt:44-44](). The library has transitioned to modern C++ standards to leverage improved language features and performance.

- **1.25.x**: Migrated the codebase to C++20 [ChangeLog:19-19](). Introduced optional C++20 modules support [ChangeLog:50-53](). Headers are now generated from XML registries [ChangeLog:58-60]().
- **1.24.x**: Codebase was updated to C++17 [ChangeLog:142-142](). Added support for Windows UWP [ChangeLog:183-183](). Integrated `fmtlib` for logging and string formatting [ChangeLog:120-123]().
- **1.23.x**: Implemented UHJ extensions (`AL_SOFT_UHJ_ex`) and improved reverb quality [ChangeLog:203-222]().

For a complete history of changes, see [Library Evolution](#1.1).

Sources: [CMakeLists.txt:43-45](), [ChangeLog:1-230]().

## Basic Architecture

OpenAL Soft separates the public API surface from the internal mixing engine and platform-specific backends.

```mermaid
flowchart TD
    subgraph "Public API [include/AL/]"
        Application["Application"] --> |"AL Calls"| AL_H["al.h / al.xml"]
        Application --> |"ALC Calls"| ALC_H["alc.h / alc.xml"]
        Application --> |"EFX/Extensions"| EFX_H["efx.h / alext.h"]
    end
    
    subgraph "Core Engine"
        ALC_H --> |"Manages"| DeviceBase["DeviceBase (Internal Device)"]
        DeviceBase --> |"Owns"| ContextBase["ContextBase (Internal Context)"]
        ContextBase --> |"Processes"| Voice["Voice / Mixer Thread"]
    end
    
    subgraph "Backends"
        Voice --> |"Samples"| BackendFactory["BackendFactory"]
        BackendFactory --> WASAPI["WASAPI (Windows)"]
        BackendFactory --> PipeWire["PipeWire (Linux)"]
        BackendFactory --> CoreAudio["CoreAudio (macOS/iOS)"]
        BackendFactory --> Others["Others (ALSA, Pulse, OSS, etc.)"]
    end
```

**Architecture Components:**

1.  **API Layer**: Public headers like `al.h` [include/AL/al.h:33-34]() and `alc.h` [include/AL/alc.h:33-34]() define the entry points. These are now generated from XML definitions in `registry/xml/` [registry/scripts/genheaders.py:15-21]().
2.  **Core Processing**: Handles the lifecycle of contexts and devices. It manages the property update pipeline between the API thread and the mixer thread.
3.  **Platform Backends**: Abstracted via `BackendFactory` and `BackendBase` to interface with system APIs like WASAPI, PipeWire, or CoreAudio [CMakeLists.txt:865-1088]().

Sources: [include/AL/al.h:1-40](), [include/AL/alc.h:1-40](), [registry/xml/al.xml:1-27](), [CMakeLists.txt:865-1088]().

## Audio Objects and Relationships

OpenAL organizes audio processing around several key entities defined in the API registry.

```mermaid
classDiagram
    class ALCdevice {
        <<Opaque>>
        +alcOpenDevice()
    }
    class ALCcontext {
        <<Opaque>>
        +alcCreateContext()
    }
    class ALsource {
        +AL_POSITION
        +AL_VELOCITY
        +AL_GAIN
    }
    class ALbuffer {
        +AL_FREQUENCY
        +AL_BITS
        +AL_CHANNELS
    }
    class ALlistener {
        +AL_ORIENTATION
        +AL_METERS_PER_UNIT
    }

    ALCdevice "1" *-- "many" ALCcontext : contains
    ALCcontext "1" *-- "many" ALsource : manages
    ALCcontext "1" *-- "1" ALlistener : has
    ALsource "1" o-- "many" ALbuffer : queues data from
```

**Key Entities:**
- **ALCdevice**: An opaque handle to an audio hardware or software device [include/AL/alc.h:101-101]().
- **ALCcontext**: An environment for audio objects; only one context is current per thread [include/AL/alc.h:104-104]().
- **ALsource**: A point in 3D space that emits sound [include/AL/al.h:147-240]().
- **ALbuffer**: A container for raw PCM data [include/AL/al.h:240-245]().
- **ALlistener**: The "microphone" or user's ears in the 3D scene [include/AL/al.h:195-220]().

Sources: [include/AL/al.h:89-250](), [include/AL/alc.h:89-203](), [registry/xml/al.xml:77-100]().

## Backend System

The backend system is selected at compile-time via CMake and at runtime based on system availability.

| Platform | Primary Backends | CMake Option |
| :--- | :--- | :--- |
| **Windows** | WASAPI, DirectSound, WinMM | `ALSOFT_REQUIRE_WASAPI` [appveyor.yml:20-20]() |
| **Linux** | PipeWire, PulseAudio, ALSA | `ALSOFT_REQUIRE_PULSEAUDIO` [.travis.yml:78-78]() |
| **macOS/iOS** | CoreAudio | `ALSOFT_REQUIRE_COREAUDIO` [.travis.yml:110-110]() |
| **Android** | Oboe, OpenSL ES | `ALSOFT_REQUIRE_OBOE` [.travis.yml:89-89]() |
| **Universal** | SDL3, PortAudio, Null | `ALSOFT_REQUIRE_SDL2` [.travis.yml:102-102]() |

The library supports dynamic loading of optional backend libraries via `dlopen` on Unix-like systems [CMakeLists.txt:87-88]().

Sources: [CMakeLists.txt:865-1088](), [.travis.yml:70-125](), [appveyor.yml:18-22]().

## Configuration System

OpenAL Soft uses a multi-layered configuration system:
1.  **Hardcoded Defaults**: Built into the library.
2.  **Config Files**: System-wide and per-user files (e.g., `alsoft.conf`) [README.md:61-65]().
3.  **Environment Variables**: Overrides like `ALSOFT_CONF` or `ALSOFT_DRIVERS` [ChangeLog:36-37]().

Users can manage these settings using the `alsoft-config` utility, which has been updated to use Qt6 [ChangeLog:42-42]().

Sources: [README.md:58-65](), [ChangeLog:42-45](), [CMakeLists.txt:98-103]().

## Utility Programs

The project includes several tools for development and diagnostics:
- **openal-info**: Prints discovered devices, versions, and extensions [README.md:53-56]().
- **alsoft-config**: A GUI tool for configuring library behavior [CMakeLists.txt:93-93]().
- **makemhr**: A utility for creating custom HRTF datasets [ChangeLog:61-62]().
- **alffplay**: A FFmpeg-based example player [ChangeLog:109-109]().

For details, see [Utilities and Examples](#6).

Sources: [README.md:51-57](), [CMakeLists.txt:92-103](), [ChangeLog:41-56]().

---

