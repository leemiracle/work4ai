# Page: OpenAL Soft Overview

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

# Page: Library Evolution

# Library Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- README.md
- appveyor.yml
- config.h.in

</details>



## Purpose

This document outlines the historical development of OpenAL Soft, tracking its progression through major versions and highlighting key feature additions, architectural changes, and technical innovations. It provides context for understanding how the library has grown and improved over time, specifically detailing the recent transition to modern C++ standards and the introduction of C++20 modules.

## Version Timeline

OpenAL Soft has evolved significantly since its earlier versions. The library follows a consistent release cycle, with the recent v1.25 series marking a major milestone in language adoption.

```mermaid
gantt
    title "OpenAL Soft Version Timeline"
    dateFormat  YYYY-MM
    axisFormat %Y
    
    section "C++ Evolution"
    "C++11 Adoption"       : milestone, 2018-02, 0d
    "C++14 Adoption"       : milestone, 2019-04, 0d
    "C++17 Adoption"       : milestone, 2023-01, 0d
    "C++20 Adoption"       : milestone, 2024-01, 0d
    
    section "Major Versions"
    "v1.20.x"              : 2018-07, 2019-04
    "v1.21.x"              : 2019-04, 2020-04
    "v1.22.x"              : 2020-04, 2021-03
    "v1.23.x"              : 2021-03, 2023-01
    "v1.24.x"              : 2023-01, 2024-01
    "v1.25.x"              : 2024-01, 2024-12
```

Sources: [ChangeLog:1-134](), [CMakeLists.txt:43-45]()

## Language and Framework Evolution

OpenAL Soft has evolved from C to modern C++20, enabling sophisticated compile-time optimizations and improved type safety.

### C++20 Migration
Starting with version 1.25.0, the codebase officially moved to C++20 [ChangeLog:19-19](). This change is enforced in the build system via the `ALSOFT_STD_VERSION_PROPS` variable, which sets `CXX_STANDARD 20` and `CXX_STANDARD_REQUIRED TRUE` [CMakeLists.txt:58-61]().

### C++20 Modules
Version 1.25.0 introduced optional support for C++20 modules [ChangeLog:51-54](). This is managed via the `HAVE_CXXMODULES` definition in the configuration header [config.h.in:46-47](). Modules are intended to provide faster compilation and better encapsulation for downstream projects.

```mermaid
graph TD
    subgraph "Language Evolution"
        C["C"] --> CPP11["C++11 Adoption<br>v1.20.0 (2018)"]
        CPP11 --> CPP14["C++14 Adoption<br>v1.21.0 (2019)"]
        CPP14 --> CPP17["C++17 Adoption<br>v1.24.0 (2023)"]
        CPP17 --> CPP20["C++20 Adoption<br>v1.25.0 (2024)"]
    end
    
    subgraph "Modern Infrastructure"
        FMT["fmtlib Integration<br>v1.24.1"]
        XML["XML Header Registry<br>v1.25.0"]
        MOD["C++20 Modules<br>v1.25.0"]
    end
    
    CPP17 --> FMT
    CPP20 --> XML
    CPP20 --> MOD
```

Sources: [ChangeLog:19-19](), [ChangeLog:51-54](), [ChangeLog:58-61](), [CMakeLists.txt:58-61]()

## Backend System Evolution

The backend system interfaces OpenAL Soft with platform-specific audio APIs. Recent versions have expanded support for modern protocols like PipeWire and updated existing integrations for SDL3.

### Backend Support Matrix

| Version | Backend | Platform | Status |
|---------|---------|----------|--------|
| 1.22.0  | PipeWire | Linux | Modern Linux Standard |
| 1.24.0  | UWP | Windows | Added for Windows Store [ChangeLog:183-183]() |
| 1.24.2  | SDL3 | Cross-platform | Added as optional backend [ChangeLog:115-117]() |
| 1.25.0  | CAF Writer | Generic | Added CAF support to Wave Writer [ChangeLog:49-49]() |
| 1.25.1  | OpenSL/JACK | Mobile/Linux | Stability fixes [ChangeLog:3-3]() |

Sources: [ChangeLog:3-7](), [ChangeLog:49-49](), [ChangeLog:115-117](), [ChangeLog:183-183]()

## Feature Evolution

### Core API and Header Generation
A major shift in version 1.25.0 was the conversion of public headers to XML files [ChangeLog:58-60](). This allows for:
1.  **Automated Header Generation**: Ensuring consistency across `al.h`, `alc.h`, and `efx.h`.
2.  **Module Generation**: Creating C++20 module interfaces from the same source of truth.
3.  **Language Bindings**: Easier creation of bindings for other languages (C#, Java, Python) [README.md:67-104]().

### Advanced Audio Processing
OpenAL Soft continues to push spatial audio boundaries:
*   **Ambisonics**: Added support for fourth-order ambisonics in v1.25.0 [ChangeLog:47-47]().
*   **Stereo Encoding**: Introduced Tetraphonic Surround Matrix Encoding (TSME) in v1.25.1 [ChangeLog:14-16]().
*   **Resampling**: Introduced `bsinc48` and `fast_bsinc48` resamplers for high-quality sample rate conversion [ChangeLog:89-89]().

```mermaid
graph LR
    subgraph "Spatial Processing Evolution"
        BFORM["B-Format<br>(v1.17.0)"] --> HOA["HOA Support<br>(v1.24.2)"]
        HOA --> HOA4["4th Order Ambisonics<br>(v1.25.0)"]
        
        UHJ["UHJ Encoding<br>(v1.18.0)"] --> UHJEX["UHJ Extensions<br>(v1.23.1)"]
        UHJEX --> TSME["TSME Stereo Encoding<br>(v1.25.1)"]
    end
```

Sources: [ChangeLog:14-16](), [ChangeLog:47-47](), [ChangeLog:89-89](), [README.md:67-104]()

## Technical Milestones

### Build System and Hardening
The build system (CMake) has been updated to support modern security and performance features:
*   **STL Hardening**: Version 1.25.0 added build options for STL hardening (`ALSOFT_STL_HARDENING`). "Performance" checks are enabled by default for production builds [ChangeLog:44-46](), [CMakeLists.txt:172-176]().
*   **ELF Metadata**: Added `.note.dlopen` section to record dynamic dependencies in Linux builds [ChangeLog:55-57](), [CMakeLists.txt:88-88]().
*   **MinGW Alignment**: Fixed memory alignment issues for 32-bit MinGW by forcing 8-byte alignment on `operator new` [ChangeLog:38-39](), [CMakeLists.txt:151-158]().

### EAX Compatibility
While OpenAL Soft is a modern implementation, it maintains a legacy EAX compatibility layer for older games. This is primarily enabled on Windows builds via the `ALSOFT_EAX` option [CMakeLists.txt:106-106](), [config.h.in:59-59](). Recent fixes in v1.24.0 addressed EAX occlusion and distance factor calculations [ChangeLog:158-160]().

### Configuration Evolution
The `alsoft-config` utility was updated to **Qt6** in version 1.25.0 [ChangeLog:42-42](). This ensures the configuration GUI remains compatible with modern desktop environments.

Sources: [ChangeLog:38-46](), [ChangeLog:158-160](), [CMakeLists.txt:88-88](), [CMakeLists.txt:106-106](), [CMakeLists.txt:151-176](), [config.h.in:59-59]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .travis.yml
- CMakeLists.txt
- ChangeLog
- OpenALConfig.cmake.in
- XCompile.txt
- appveyor.yml
- config.h.in
- configs/HRTF/alsoft.ini
- logging/log.cmd
- modules/al.cppm
- modules/alc.cppm
- modules/alext.cppm
- modules/efx.cppm
- resources/openal32.rc
- resources/resource.h
- resources/router.rc
- resources/soft_oal.rc
- tests/CMakeLists.txt
- tests/example.t.cpp
- version.h.in

</details>



This document provides comprehensive instructions for building OpenAL Soft from source code and installing it on various platforms. OpenAL Soft is a high-performance, software-based implementation of the OpenAL 3D audio API, requiring a modern C++20 toolchain.

## Overview

OpenAL Soft is built using the CMake build system (version 3.13 to 3.31), which enables cross-platform development and configuration. The library supports multiple platforms including Windows, macOS, Linux, Android, and iOS, with various backend options for each platform. Recent versions have migrated the codebase to C++20 and introduced support for C++20 modules.

```mermaid
flowchart TD
    subgraph "Build Prerequisites"
        CMake["CMake 3.13+"]
        Compiler["C++20 Compiler"]
        Dependencies["Platform Dependencies"]
    end

    subgraph "Build Process"
        Configure["Configure with CMake"]
        Build["Build with Native Tools"]
        Install["Install Library & Data"]
    end

    subgraph "Generated Components"
        Library["OpenAL Library (soft_oal.dll/libopenal.so)"]
        Utilities["Utility Programs (openal-info, alsoft-config)"]
        Examples["Example Programs (alplay, alstream)"]
        Config["Configuration Files (alsoft.conf)"]
        Data["HRTF Data (.mhr files)"]
        Modules["C++20 Modules (openal.al, openal.alc)"]
    end

    CMake --> Configure
    Compiler --> Build
    Dependencies --> Configure
    Configure --> Build
    Build --> Install
    Install --> Library
    Install --> Utilities
    Install --> Examples
    Install --> Config
    Install --> Data
    Install --> Modules
```

Sources: [CMakeLists.txt:3-4](), [CMakeLists.txt:58-63](), [ChangeLog:17-19]()

## Prerequisites

### Required Tools

- **CMake** (version 3.13 or newer) [CMakeLists.txt:3-3]()
- **C++ Compiler** with C++20 support (required for the library codebase) [CMakeLists.txt:58-61]()
- **C Compiler** (C17 preferred) [CMakeLists.txt:62-63]()

### Platform-Specific Dependencies

The build system utilizes `PkgConfig` and standard CMake `find_package` routines to locate dependencies.

| Platform | Required/Optional Dependencies | CI Configuration Reference |
|----------|--------------------------------|----------------------------|
| **Windows** | Windows SDK, WinMM, DirectSound, WASAPI | [.github/workflows/ci.yml:16-21]() |
| **Linux** | PThread, ALSA, PulseAudio, PipeWire, JACK, OSS, DBus/RTKit | [.github/workflows/ci.yml:101-109]() |
| **macOS** | CoreAudio | [.github/workflows/ci.yml:73-77]() |
| **Android** | Android NDK, OpenSL ES, Oboe | [.github/workflows/ci.yml:145-151]() |

Sources: [CMakeLists.txt:82-86](), [.github/workflows/ci.yml:111-118]()

## Build System Configuration

### Generated Config Headers
CMake generates `config.h` from `config.h.in` to communicate build-time choices to the C++ source. Key macros defined include:
- `ALSOFT_EAX`: Enables legacy EAX extensions [config.h.in:58-59]()
- `HAVE_CXXMODULES`: Indicates C++20 module support [config.h.in:46-47]()
- `ALSOFT_EMBED_HRTF_DATA`: Whether HRTF data is baked into the binary [config.h.in:4-5]()
- `HAVE_RTKIT`: Support for real-time priority via DBus/RTKit [config.h.in:52-53]()

### Cross-Compilation
For cross-compiling (e.g., Linux to Windows), the `XCompile.txt` toolchain file provides a template. It sets the `CMAKE_SYSTEM_NAME` to Windows and configures the host-prefixed compilers (`gcc`, `g++`, `windres`) [XCompile.txt:6-12](). It also adjusts `CMAKE_FIND_ROOT_PATH_MODE` to ensure headers and libraries are pulled from the target environment rather than the build host [XCompile.txt:23-25]().

Sources: [config.h.in:1-60](), [XCompile.txt:1-38]()

## C++20 Modules Support

OpenAL Soft provides optional support for C++20 modules, which are auto-generated from XML API definitions. These modules are intended to be imported by modern C++ projects to avoid macro pollution and improve compile times.

| Module Name | Description | Source File |
|-------------|-------------|-------------|
| `openal.al` | Core AL API (Sources, Buffers, Listener) | [modules/al.cppm:98-98]() |
| `openal.alc` | AL Context API (Devices, Contexts) | [modules/alc.cppm:98-98]() |
| `openal.efx` | Effects Extension (Reverb, Filters) | [modules/efx.cppm:62-62]() |
| `openal.ext` | Vendor/Soft Extensions | [modules/alext.cppm:68-68]() |

**Note:** Modules must be built with the same compiler flags as the importing project [ChangeLog:51-53]().

Sources: [modules/al.cppm:35-40](), [modules/alc.cppm:35-40](), [ChangeLog:58-60]()

## Build Instructions

### Basic Build

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Windows-Specific Considerations
On Windows, the build produces `soft_oal.dll`. If `ALSOFT_BUILD_ROUTER` is enabled, it also produces `OpenAL32.dll`, which acts as a wrapper to route calls to different OpenAL drivers [appveyor.yml:20-20](). Windows builds also include resource files (`.rc`) for versioning and metadata [resources/soft_oal.rc:1-20]().

#### Static Runtime (MSVC)
The `FORCE_STATIC_VCRT` option allows forcing the `/MT` flag for static Visual C++ runtimes [CMakeLists.txt:131-133]().

### Android Build
Android builds require the NDK toolchain and often embed HRTF data to simplify deployment:
```bash
cmake -B build \
  -DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake \
  -DALSOFT_EMBED_HRTF_DATA=TRUE \
  -DALSOFT_REQUIRE_OBOE=ON \
  -DOBOE_SOURCE=oboe
```
Sources: [.github/workflows/ci.yml:145-153](), [CMakeLists.txt:131-149]()

## Configuration Options Reference

| Option | Description | Default |
|--------|-------------|---------|
| `ALSOFT_DLOPEN` | Use `dlopen` to load optional backends at runtime | `ON` [CMakeLists.txt:87-87]() |
| `ALSOFT_WERROR` | Treat compiler warnings as errors | `OFF` [CMakeLists.txt:90-90]() |
| `ALSOFT_EAX` | Enable EAX 2.0 to 5.0 compatibility layer | `ON` (Windows) [CMakeLists.txt:106-106]() |
| `ALSOFT_STL_HARDENING` | Level of STL safety checks (`None`, `Performance`, `Debug`) | `Performance` [CMakeLists.txt:172-173]() |
| `ALSOFT_INSTALL_CONFIG` | Install the `alsoft.conf` sample file | `ON` [CMakeLists.txt:99-99]() |
| `ALSOFT_UPDATE_BUILD_VERSION` | Use git to update version info in headers | `ON` [CMakeLists.txt:104-104]() |

Sources: [CMakeLists.txt:87-112](), [CMakeLists.txt:172-180]()

## Integration with CMake Projects

OpenAL Soft installs a `OpenALConfig.cmake` file, allowing other projects to use `find_package(OpenAL)`.

```mermaid
graph LR
    UserProject["User CMakeLists.txt"] -- "find_package(OpenAL)" --> ConfigFile["OpenALConfig.cmake"]
    ConfigFile -- "include" --> TargetsFile["OpenALTargets.cmake"]
    TargetsFile -- "defines" --> TargetObj["OpenAL::OpenAL"]
    UserProject -- "target_link_libraries" --> TargetObj
```

The exported target `OpenAL::OpenAL` provides the necessary include directories and link libraries automatically [OpenALConfig.cmake.in:8-10]().

Sources: [OpenALConfig.cmake.in:1-13](), [CMakeLists.txt:79-79]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/device.cpp
- alc/device.h
- alc/effects/convolution.cpp
- alc/panning.cpp
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/voice.cpp
- core/voice.h

</details>



This document provides an overview of the core architecture components in OpenAL Soft. It covers the fundamental building blocks of the library, including the context and device management system, audio objects, and how they interact with each other to create the 3D audio environment.

## Architecture Overview

OpenAL Soft implements the OpenAL API specification, providing a cross-platform interface for 3D positional audio. The architecture follows a layered design that separates application-facing API calls from the underlying audio processing and hardware interaction.

```mermaid
flowchart TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "API Layer (AL/ALC)"
        ALInterface["alcOpenDevice / alcCreateContext"]
        ALObjects["al::Source / al::Buffer / al::EffectSlot"]
    end
    
    subgraph "Core Processing Layer (Core)"
        Context["ContextBase / Voice Management"]
        Mixer["DeviceBase::renderSamples"]
        Processor["Voice::mix / Resampling / Panning"]
        EffectProcessor["EffectState / Convolution / Reverb"]
    end
    
    subgraph "Hardware Abstraction Layer (Backends)"
        BackendFactory["BackendFactory"]
        Backends["WasapiBackend / PulseBackend / AlsaBackend"]
    end
    
    App --> ALInterface
    ALInterface --> ALObjects
    ALObjects --> Context
    Context --> Mixer
    Mixer --> Processor
    Processor --> EffectProcessor
    EffectProcessor --> BackendFactory
    BackendFactory --> Backends
```

Sources: [alc/alc.cpp:229-276](), [alc/alu.cpp:30-81](), [core/voice.cpp:129-183](), [core/device.h:225-270]().

## Device and Context Management

The two fundamental components are **Devices** and **Contexts**. A Device represents a physical or virtual audio output, while a Context represents an audio processing environment.

```mermaid
classDiagram
    class DeviceBase {
        +DeviceType Type
        +uint mSampleRate
        +uint mUpdateSize
        +MixParams Dry
        +RealMixParams RealOut
        +NfcFilter mNFCtrlFilter
        +renderSamples()
    }
    
    class Device {
        +std::mutex StateLock
        +unique_ptr~BackendBase~ Backend
        +vector~BufferSubList~ BufferList
        +vector~EffectSubList~ EffectList
    }
    
    class ContextBase {
        +DeviceBase* mDevice
        +atomic~VoiceChange*~ mCurrentVoiceChange
        +FlexArray~Voice*~ mVoices
        +allocVoices()
        +allocVoiceChanges()
    }
    
    class Context {
        +ALlistener mListener
        +vector~SourceSubList~ mSourceList
    }
    
    Device --|> DeviceBase : inherits
    Context --|> ContextBase : inherits
    Context --> Device : references
```

For details, see [Device and Context Management](#2.1).

Sources: [core/device.h:225-270](), [alc/device.h:39-130](), [core/context.h:86-186](), [alc/device.cpp:47-76]().

## Audio Objects

OpenAL Soft represents audio components as C++ entities managed via sub-list allocators for performance and cache locality.

1.  **Sources** (`al::Source`): Emitters in 3D space with position, velocity, and gain properties.
2.  **Buffers** (`al::Buffer`): Containers for raw sample data, supporting various formats and storage types.
3.  **Listener**: Each context has one listener defining the "ears" of the simulation.
4.  **Effect Slots** (`al::EffectSlot`): Auxiliary destinations where source audio is mixed for global processing (e.g., environmental reverb).

For details, see [Sources, Buffers, and Effect Slots](#2.2).

Sources: [alc/device.h:78-88](), [core/voice.h:176-270](), [alc/context.h:137-142]().

## Audio Processing Pipeline

The pipeline transforms source data into final speaker output through several stages:

*   **Input**: `Voice::mix` retrieves samples from `VoiceBufferItem` [core/voice.h:82-97]().
*   **DSP**: Applies resampling (Point, Linear, Spline, or BSinc) and filters (Biquad, NFC) [core/voice.cpp:129-183]().
*   **Spatialization**: Panning or HRTF processing [alc/alu.cpp:117-137]().
*   **Post-Processing**: Final device-wide effects like the mastering limiter, UHJ encoding, or Ambisonic decoding [core/device.h:186-193]().

For details, see [Audio Processing Pipeline](#2.3).

Sources: [alc/alu.cpp:167-238](), [core/voice.cpp:74-125](), [alc/panning.cpp:174-195]().

## Voice Management

A `Voice` is the internal representation of a playing source. The mixer thread iterates over active voices to render audio.

*   **Thread Safety**: Property updates are handled via `VoicePropsItem` and `VoiceChange` objects, allowing the API thread to update parameters without locking the mixer thread [core/context.h:98-112]().
*   **Voice Lifecycle**: Managed through `ContextBase::allocVoices` and recycled using a free-list pattern [core/context.cpp:82-114]().

Sources: [core/voice.h:176-270](), [core/context.h:159-165](), [core/context.cpp:47-60]().

## Memory Management

OpenAL Soft avoids standard heap allocations in the audio hot-path. It uses:

*   **Sub-List Allocators**: For `AL` objects to ensure stable pointers and fast allocation [alc/device.h:78-88]().
*   **Intrusive Pointers**: `intrusive_ptr` for shared resource management [alc/device.h:39-40]().
*   **Lock-Free Structures**: `RingBuffer` and `FlexArray` for inter-thread communication [core/context.h:120-134]().

For details, see [Memory Management](#2.4).

Sources: [core/context.cpp:117-135](), [alc/device.cpp:59-76](), [core/device.h:98-102]().

## Architecture Subsystems

For deep dives into specific subsystems, refer to the following child pages:

*   **[Device and Context Management](#2.1)**: Initialization and the ALC layer.
*   **[Sources, Buffers, and Effect Slots](#2.2)**: Audio object lifecycle and properties.
*   **[Audio Processing Pipeline](#2.3)**: Mixing, resampling, and spatialization logic.
*   **[Memory Management](#2.4)**: High-performance allocation strategies and thread safety.

---

# Page: Device and Context Management

# Device and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/debug.cpp
- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/context.cpp
- alc/device.cpp
- alc/device.h
- alc/panning.cpp
- core/device.cpp

</details>



This page documents the architecture and functionality of device and context management in OpenAL Soft, which forms the foundation of the library's audio processing capabilities. Devices represent audio hardware connections, while contexts provide the environment for 3D audio rendering. Understanding this relationship is essential for working with the OpenAL API effectively.

For information about sources, buffers, and effect slots, see [Sources, Buffers, and Effect Slots](#2.2).

## Core Architecture

The device and context system forms the foundation of OpenAL Soft. A device represents a connection to audio hardware (real or virtual), while a context provides an environment for 3D audio rendering with its own listener, sources, and effects.

```mermaid
classDiagram
    class DeviceBase {
        +DeviceType Type
        +std::atomic~ContextArray*~ mContexts
        +removeContext(ContextBase* context)
    }

    class al::Device {
        +std::mutex StateLock
        +std::unique_ptr~BackendBase~ Backend
        +ALCuint SourcesMax
        +ALCuint AuxiliaryEffectSlotMax
        +std::vector~BufferSubList~ BufferList
        +std::vector~EffectSubList~ EffectList
        +std::vector~FilterSubList~ FilterList
        +enumerateHrtfs()
        +setError(ALCenum errorCode)
    }

    class al::Context {
        +intrusive_ptr~Device~ mALDevice
        +ContextFlagBitset mContextFlags
        +std::atomic~bool~ mDebugEnabled
        +std::vector~SourceSubList~ mSourceList
        +std::vector~EffectSlotSubList~ mEffectSlotList
        +init()
        +allocVoiceChanges()
    }

    class ContextBase {
        +DeviceBase* mDevice
        +std::atomic~EffectSlotArray*~ mActiveAuxSlots
    }

    class ALCdevice {
        <<interface>>
    }

    ALCdevice <|-- al::Device
    DeviceBase <|-- al::Device
    ContextBase <|-- al::Context
```

The diagram above shows the relationship between the core classes. `DeviceBase` handles the low-level context list and type information, while `al::Device` (defined in `alc/device.h`) adds OpenAL-specific resource management like backends and object sub-lists. `ContextBase` provides the shared interface for the mixer, and `al::Context` (defined in `alc/context.hpp`) manages the public AL state.

Sources: [core/device.h:184-343](), [alc/device.h:33-130](), [alc/context.cpp:164-172](), [core/device.cpp:13-16]()

## Device Lifecycle

The device lifecycle follows a sequence of states: creation, configuration, and potential destruction.

```mermaid
stateDiagram-v2
    [*] --> Unprepared: Device Creation (alcOpenDevice)
    Unprepared --> Configured: Configure Device (alcCreateContext/alcSetThreadContext)
    Configured --> Playing: Start Playback (Backend->start())
    Playing --> Configured: Stop Playback (Backend->stop())
    Configured --> [*]: Device Destruction (alcCloseDevice)
    Playing --> [*]: Device Destruction
    
    note right of Unprepared
        Initial state after creation.
        Device has type but no hardware format yet.
    end note
    
    note right of Configured
        Device has configured format via Backend.
        Ready for context creation and resource allocation.
    end note
```

During device initialization in `alcOpenDevice`, OpenAL Soft selects an appropriate backend (e.g., WASAPI, PulseAudio) from the `BackendList` based on the available options and configuration.

Sources: [alc/alc.cpp:234-276](), [alc/alc.cpp:3054-3220](), [alc/device.cpp:47-51]()

## Context Management

### Context Creation and Thread Association

Contexts are created via `alcCreateContext` and can be associated with threads as either "Global" or "Thread-local". OpenAL Soft uses a `ThreadCtx` helper to ensure that if a thread is destroyed while a context is still current, the context is safely released.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ALC as "alc/alc.cpp"
    participant Device as "al::Device"
    participant Context as "al::Context"
    participant Thread as "ThreadCtx (TLS)"
    
    App->>ALC: alcCreateContext(device, attrs)
    ALC->>Device: Create context
    Device->>Context: Context::Create(device, flags)
    Context->>Context: init()
    Context-->>ALC: Return context
    ALC-->>App: Context handle
    
    App->>ALC: alcMakeContextCurrent(context)
    ALC->>Context: Set as current
    alt Global
        Context->>Context: sGlobalContext.store(context)
    else Thread-local
        Context->>Thread: sThreadContext.set(context)
    end
    ALC-->>App: Status
```

Sources: [alc/context.cpp:115-139](), [alc/context.cpp:146-161](), [alc/alc.cpp:3235-3375]()

### Context Reference Counting

OpenAL Soft utilizes `intrusive_ptr` for managing the lifetime of `al::Device` and `al::Context`. When a context is made current, its reference count is managed to prevent premature deletion. The `ContextDeleter` ensures proper cleanup when the reference count reaches zero.

Sources: [alc/context.cpp:152-161](), [alc/device.h:38-39](), [alc/device.cpp:44-45]()

## Device and Context Configuration

### Device Configuration Parameters

The device configuration determines how audio is processed and output to the hardware. Key parameters are stored in `DeviceBase` and initialized during backend negotiation.

| Parameter | Description | Code Entity |
|-----------|-------------|-------------|
| Sample Rate | Frequency of audio processing | `DeviceBase::Frequency` |
| Channels | Channel configuration (Mono, Stereo, etc.) | `DeviceBase::FmtChans` |
| Sample Type | Bit depth / Format (Int16, Float32) | `DeviceBase::FmtType` |
| Update Size | Samples per processing block | `DeviceBase::UpdateSize` |
| HRTF Status | Whether HRTF is active | `al::Device::mHrtfStatus` |

Sources: [core/device.h:184-210](), [alc/device.h:57](), [alc/device.cpp:90-115]()

### Context Creation Attributes

`alcCreateContext` parses an attribute list to configure resource limits and features like the number of auxiliary sends or the debug bit.

Sources: [alc/alc.cpp:3235-3320]()

## Backends and Device Discovery

The backend architecture uses `BackendFactory` to abstract platform-specific APIs. `alcOpenDevice` iterates through `BackendList` to find a suitable driver.

```mermaid
flowchart TD
    A["alcOpenDevice(name)"] --> B["Load Config"]
    B --> C["Select BackendFactory"]
    C --> D{"OS / Platform"}
    
    D -->|"Windows"| E1["WasapiBackendFactory<br/>DSoundBackendFactory"]
    D -->|"Linux"| E2["PipeWireBackendFactory<br/>PulseBackendFactory<br/>AlsaBackendFactory"]
    D -->|"Android"| E3["OboeBackendFactory<br/>OSLBackendFactory"]
    
    E1 --> F["Create BackendBase"]
    E2 --> F
    E3 --> F
    
    F --> G["al::Device::Backend"]
```

Sources: [alc/alc.cpp:234-276](), [alc/alc.cpp:3054-3220]()

## Context Updates and Processing

OpenAL Soft implements a lock-free update pipeline. Property changes (e.g., source position) are written to a "Voice Change" or "Context Update" structure and then "pushed" to the mixer thread.

1.  **Property Change**: Application thread calls `alSourcef`.
2.  **Staging**: The change is staged in the context.
3.  **Update**: If `AL_SOFT_deferred_updates` is not used, `applyAllUpdates()` is called immediately.
4.  **Sync**: The mixer thread picks up the update in a lock-free manner during the next render cycle.

Sources: [alc/context.cpp:221-228](), [alc/context.h:142-163]()

## Thread Safety Model

The threading model balances API responsiveness with real-time mixing requirements:

*   **`StateLock`**: A `std::mutex` in `al::Device` that protects device-level state (format, backend) from concurrent API calls. [alc/device.h:44]()
*   **`BufferLock` / `EffectLock`**: Fine-grained mutexes for protecting object lists (Buffers, Effects, Filters). [alc/device.h:78-87]()
*   **Lock-Free Mixer**: The mixer thread (inside the backend) accesses audio data and context properties using atomic pointers and update queues, avoiding mutexes to prevent priority inversion. [core/device.cpp:20-44]()
*   **`sGlobalContextLock`**: Protects the global current context pointer. [alc/context.cpp:146]()

## Error Handling

Errors are tracked at both global and device levels. `al::Device::setError` and `al::Device::SetGlobalError` store the last error code atomically.

Sources: [alc/device.h:114-117](), [alc/device.cpp:118-137]()

## Summary

*   **Devices** (`al::Device`) manage the hardware connection and shared resources (Buffers, Effects).
*   **Contexts** (`al::Context`) manage the 3D scene state (Listener, Sources).
*   **Backends** interface with OS audio APIs and run the mixer thread.
*   **Thread Safety** is achieved via a mix of mutexes for setup and lock-free structures for the high-priority audio path.

---

# Page: Sources, Buffers, and Effect Slots

# Sources, Buffers, and Effect Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/auxeffectslot.cpp
- al/auxeffectslot.h
- al/buffer.cpp
- al/buffer.h
- al/direct_defs.h
- al/eax/effect.h
- al/effect.cpp
- al/effect.h
- al/error.cpp
- al/event.cpp
- al/extension.cpp
- al/filter.cpp
- al/filter.h
- al/listener.cpp
- al/listener.h
- al/source.cpp
- al/source.h
- al/state.cpp

</details>



This document covers the core audio objects in OpenAL Soft: Sources, Buffers, and Effect Slots. These components form the foundation of OpenAL's audio playback architecture, allowing applications to play sounds in a 3D environment with various effects. For information about the audio processing pipeline, see [Audio Processing Pipeline](#2.3).

## Overview

In OpenAL Soft, audio playback involves three primary object types:

1.  **Sources**: Emit sound in the virtual environment, with properties such as position, velocity, and gain. Defined by the `al::Source` struct.
2.  **Buffers**: Store audio sample data, defining format, sample rate, and other characteristics. Defined by the `al::Buffer` struct.
3.  **Effect Slots**: Process audio with effects like reverb, chorus, or echo. Defined by the `al::EffectSlot` struct.

Together, these components form a flexible audio system where applications can create sound sources that play audio data from buffers, optionally passing the sound through effect slots for additional processing.

```mermaid
flowchart LR
    subgraph "Audio Objects"
        Buffer["al::Buffer\n(Audio Data)"]
        Source["al::Source\n(Sound Emitter)"]
        EffectSlot["al::EffectSlot\n(Audio Processor)"]
    end
    
    Buffer -->|"Attached to"| Source
    Source -->|"Main Output"| Listener["al::Listener\n(Virtual Microphone)"]
    Source -->|"Auxiliary Send"| EffectSlot
    EffectSlot -->|"Processed Audio"| Listener
```

Sources: [al/source.h:74-168](), [al/buffer.h:33-80](), [al/auxeffectslot.h:51-75]()

## Object Structure and Management

OpenAL Soft manages Sources, Buffers, and Effect Slots through a similar allocation strategy. Each object type uses a SubList structure for efficient memory management and identifier assignment.

```mermaid
classDiagram
    class Source {
        +float mPitch
        +float mGain
        +std::array~float,3~ mPosition
        +std::array~float,3~ mVelocity
        +std::array~float,3~ mDirection
        +bool mHeadRelative
        +bool mLooping
        +ALenum mState
        +std::deque~BufferQueueItem~ mQueue
        +ALuint mId
        +unsigned mVoiceIdx
    }
    
    class Buffer {
        +std::variant mDataStorage
        +ALuint mOriginalSize
        +ALuint mLoopStart
        +ALuint mLoopEnd
        +std::atomic~ALuint~ mRef
        +ALuint mId
    }
    
    class EffectSlot {
        +ALuint mEffectId
        +float mGain
        +bool mAuxSendAuto
        +EffectData mEffect
        +SlotState mState
        +std::atomic~ALuint~ mRef
        +ALuint mId
    }
    
    class BufferQueueItem {
        +al::intrusive_ptr~Buffer~ mBuffer
    }
    
    class EffectData {
        +EffectSlotType Type
        +EffectProps Props
        +al::intrusive_ptr~EffectState~ State
    }
    
    Source "1" o-- "many" BufferQueueItem : mQueue
    BufferQueueItem --> Buffer : mBuffer
    EffectSlot *-- EffectData : mEffect
```

Sources: [al/source.h:74-168](), [al/buffer.h:33-80](), [al/auxeffectslot.h:51-75]()

### Object Allocation

OpenAL Soft uses a similar allocation strategy for all three object types, leveraging a sub-list allocator pattern:

1.  **SubLists**: Objects are stored in `SubList` arrays (64 elements each).
2.  **FreeMask**: A 64-bit bitmask (`mFreeMask`) tracks available slots in each SubList.
3.  **ID Generation**: IDs are calculated as `(lidx << 6) | slidx + 1`.
4.  **Reference Counting**: `al::intrusive_ptr` and atomic `mRef` counters prevent deletion of in-use objects (buffers and effect slots).

```mermaid
flowchart TB
    subgraph "al::Context"
        SourceList["mSourceList\n(vector of SourceSubList)"]
        EffectSlotList["mEffectSlotList\n(vector of EffectSlotSubList)"]
    end
    
    subgraph "al::Device"
        BufferList["BufferList\n(vector of BufferSubList)"]
    end
    
    subgraph "Allocation Pattern"
        SubList["BufferSubList / SourceSubList"]
        FreeMask["mFreeMask (u64)"]
        Objects["Array of 64 Objects"]
        
        SubList --- FreeMask
        SubList --- Objects
    end
    
    SourceList -.-> SubList
    BufferList -.-> SubList
    EffectSlotList -.-> SubList
    
    Alloc["AllocBuffer / AllocEffect / AllocSource\n1. Find SubList with free bit\n2. countr_zero to find index\n3. construct_at object\n4. Clear bit in mFreeMask"]
```

Sources: [al/source.cpp:733-805](), [al/buffer.cpp:189-240](), [al/auxeffectslot.cpp:239-294](), [al/buffer.h:84-97]()

## Sources

Sources (`al::Source`) are virtual sound emitters. They maintain a voice index (`mVoiceIdx`) to map the API-side source to a mixer-side `Voice`.

### Key Properties

| Property | Code Symbol | Description |
| :--- | :--- | :--- |
| Position | `mPosition` | 3D coordinates |
| Velocity | `mVelocity` | Used for Doppler calculation |
| State | `mState` | Initial, Playing, Paused, Stopped |
| Buffer Queue | `mQueue` | `std::deque` of `BufferQueueItem` |
| Voice Index | `mVoiceIdx` | Cached index into context's voice array |

Sources: [al/source.h:74-168](), [al/source.cpp:191-203]()

### Property Update Pipeline

When source properties are modified via `alSourcef`, they are marked dirty. The `UpdateSourceProps` function synchronizes these changes to the mixer thread using a lock-free property container system.

1.  **API Thread**: Updates `al::Source` members and sets `mPropsDirty = true`.
2.  **Synchronization**: `UpdateSourceProps` retrieves a `VoicePropsItem` from `mFreeVoiceProps`.
3.  **Mixer Thread**: The mixer picks up the new properties during the next render cycle.

Sources: [al/source.cpp:206-260](), [al/source.cpp:159]()

### Buffer Queuing

Sources support both static buffers and streaming queues. `BufferQueueItem` inherits from `VoiceBufferItem` to allow the mixer to traverse the queue.

Sources: [al/source.h:70-72](), [al/source.h:157]()

## Buffers

Buffers (`al::Buffer`) store audio sample data in a `std::variant` called `mDataStorage`, supporting multiple numeric types (u8, i16, f32, etc.).

### Buffer Storage and Formats

Buffers inherit from `BufferStorage`, which tracks metadata like sample rate, channel configuration (`FmtChannels`), and sample type (`FmtType`).

Sources: [al/buffer.h:33-44](), [al/buffer.h:46-58]()

### Memory Management

Buffers use atomic reference counting (`mRef`). When a buffer is attached to a source's queue, its reference count is incremented via `inc_ref()`.

Sources: [al/buffer.h:64-70]()

## Effect Slots

Effect Slots (`al::EffectSlot`) hold an `EffectState` which performs the actual DSP.

### Effect Slot Chaining

OpenAL Soft supports effect slot targeting (`mTarget`), allowing the output of one effect slot to be fed into another, creating a processing chain.

Sources: [al/auxeffectslot.h:55](), [al/auxeffectslot.cpp:456-545]()

### Active Slot Management

The context maintains a list of active slots in `mActiveAuxSlots`. This list is updated using a copy-on-write pattern with atomic pointers to ensure the mixer thread always has a consistent view of the effect graph.

Sources: [al/auxeffectslot.cpp:180-208]()

## Voice Management

The bridge between `al::Source` and the audio engine is the `Voice`. 

1.  **Lookup**: `GetSourceVoice` retrieves the `Voice` associated with a source ID.
2.  **Validation**: It verifies that the `Voice`'s `mSourceID` matches the source's `mId` to handle cases where a voice was recycled.

Sources: [al/source.cpp:191-203](), [al/source.cpp:206-210]()

## Event System

OpenAL Soft provides an asynchronous event system for notifying the application of state changes (e.g., buffer completion, source state changes).

1.  **Event Thread**: `EventThread` polls `mAsyncEvents` (a ring buffer).
2.  **Dispatch**: Events are visited using a `std::visit` pattern and dispatched to the user-provided `mEventCb`.

Sources: [al/event.cpp:52-134](), [al/event.cpp:199-205]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/effects/convolution.cpp
- alc/panning.cpp
- common/bitset.hpp
- core/bsinc_defs.h
- core/bsinc_tables.cpp
- core/bsinc_tables.h
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/cubic_tables.cpp
- core/cubic_tables.h
- core/device.h
- core/mastering.cpp
- core/mastering.h
- core/mixer.cpp
- core/mixer.h
- core/mixer/defs.h
- core/mixer/hrtfbase.h
- core/mixer/hrtfdefs.h
- core/mixer/mixer_c.cpp
- core/mixer/mixer_neon.cpp
- core/mixer/mixer_sse.cpp
- core/mixer/mixer_sse2.cpp
- core/mixer/mixer_sse41.cpp
- core/voice.cpp
- core/voice.h

</details>



This document describes the audio processing pipeline within OpenAL Soft, which transforms source audio data into the final output delivered to audio hardware. The pipeline encompasses all processing from loading audio samples through applying effects, spatial positioning, mixing, and final output rendering.

For information about audio objects (sources, buffers, effect slots), see [Sources, Buffers, and Effect Slots](). For detailed information about specific audio processing algorithms, see [Audio Processing]().

## Pipeline Overview

The OpenAL Soft audio processing pipeline handles the transformation of audio data through several distinct stages, from source to listener. The primary entry point for rendering is `DeviceBase::renderSamples`, which drives the mixer.

```mermaid
flowchart TD
    "al::Buffer"["al::Buffer"] --> "Voice::mix"["Voice::mix"]
    
    subgraph "Audio Pipeline Stages"
        "Voice::mix" --> SpatialProc["Spatial Processing"]
        SpatialProc --> EffectsProc["Effects Processing"]
        EffectsProc --> "DeviceBase::renderSamples"["DeviceBase::renderSamples"]
        "DeviceBase::renderSamples" --> FinalProc["Final Processing"]
    end
    
    FinalProc --> DeviceOutput["Device Output"]
    
    subgraph "Processing Elements"
        direction LR
        "Resample_Linear_C"["Resample_Linear_C"]
        "BiquadFilter"["BiquadFilter"]
        "MixHrtfSamples"["MixHrtfSamples"]
        "BFormatDec"["BFormatDec"]
        "EffectSlot"["EffectSlot"]
    end
    
    "Voice::mix" -.-> "Resample_Linear_C"
    "Voice::mix" -.-> "BiquadFilter"
    SpatialProc -.-> "MixHrtfSamples"
    "DeviceBase::renderSamples" -.-> "BFormatDec"
    EffectsProc -.-> "EffectSlot"
```

Sources: [alc/alu.cpp:32-60](), [core/voice.cpp:264-265](), [core/device.h:225-250]()

## Voice Processing Stage

The voice processing stage begins the pipeline, handling audio sample generation from source buffers and performing initial transformations within the `Voice::mix` function.

```mermaid
flowchart LR
    subgraph "Source Data"
        "SampleVariant"["SampleVariant"]
        "VoiceBufferItem"["VoiceBufferItem"]
    end

    subgraph "Voice Processing"
        LoadSamples["LoadSamples()"]
        Resample["SelectResampler()"]
        DirectFilter["DirectParams\n(Low/High-pass)"]
    end

    "SampleVariant" --> LoadSamples
    "VoiceBufferItem" --> LoadSamples
    
    LoadSamples --> Resample
    Resample --> DirectFilter
    DirectFilter --> NextStage["To Spatial Processing"]
```

### Audio Sample Loading

The first step is loading sample data. The `LoadSamples` function [alc/effects/convolution.cpp:102-113]() handles the conversion of various source formats (PCM8, PCM16, Float, etc.) into the internal floating-point format used for mixing.

### Resampling

After loading, sample data undergoes resampling to match the device sample rate. The `SelectResampler` function [alc/alu.cpp:167-238]() selects the algorithm based on the `Resampler` enum:

| Resampler | Quality | Implementation |
|-----------|---------|----------------|
| `Point` | Lowest | `Resample_Point_C` |
| `Linear` | Low | `Resample_Linear_SSE2/NEON/C` |
| `Spline` | Medium | `Resample_Cubic_SSE2/NEON/C` |
| `BSinc12/24/48` | Highest | `Resample_BSinc_SSE/NEON/C` |

### Direct Filtering

Each voice can have direct filters applied before spatial processing. These are stored in `DirectParams` [core/voice.h:50-68]():
- `LowPass`: A `BiquadInterpFilter` for high-frequency attenuation.
- `HighPass`: A `BiquadInterpFilter` for low-frequency attenuation.
- `NFCtrlFilter`: Near-Field Compensation filter [core/voice.h:54-54]().

Sources: [alc/alu.cpp:167-238](), [core/voice.cpp:129-183](), [core/voice.h:50-68](), [core/voice.h:227-230]()

## Spatial Processing Stage

After basic voice processing, the spatial processing stage positions sounds in 3D space.

### Panning Methods

OpenAL Soft supports several panning methods depending on the `RenderMode` [core/device.h:59-63]():

#### HRTF (Head-Related Transfer Function)
If `RenderMode::Hrtf` is active, the mixer uses `MixHrtfSamples` or `MixHrtfBlendSamples` [core/voice.cpp:64-71](). This applies direction-dependent filters from an `HrtfStore` to simulate binaural cues for headphones.

#### Ambisonic Panning
Sources can be encoded into spherical harmonics. The `mAmbiLayout` and `mAmbiScale` [core/device.h:244-245]() determine the encoding format (e.g., ACN/N3D or FuMa).

#### Speaker Panning
For standard speaker layouts, gains are calculated for each output channel and stored in `DirectParams::Gains` [core/voice.h:63-67]().

### Distance Compensation
The `DistanceComp` class [core/device.h:83-102]() handles per-channel delay and gain adjustments to compensate for physical speaker distance offsets in a real-world listening environment.

Sources: [alc/alu.cpp:242-248](), [core/voice.cpp:64-71](), [core/device.h:59-63](), [core/device.h:83-102]()

## Effects Processing Stage

Audio is routed to auxiliary effect slots via `SendParams` [core/voice.h:70-79]().

### Send Paths and Effect Slots
Each voice supports multiple sends (up to `MaxSendCount`). Each send has its own:
- `LowPass` and `HighPass` filters.
- `Gains`: Current and target gain levels for the specific `EffectSlot`.

### Effect Processing
Effects are implemented as `EffectState` objects. For example, `ConvolutionState` [alc/effects/convolution.cpp:204-213]() performs frequency-domain convolution using FFTs (`pffft`) to simulate complex acoustic environments.

Sources: [core/voice.h:70-79](), [core/voice.h:149-158](), [alc/effects/convolution.cpp:204-213]()

## Mixing and Post-Processing

The `DeviceBase::renderSamples` function orchestrates the final mix.

### Post-Processing Selection
OpenAL Soft applies a `PostProcess` variant [core/device.h:186-192]() to the main mix:
- `AmbiDecPostProcess`: Decodes ambisonic fields to speaker signals using `BFormatDec`.
- `HrtfPostProcess`: Renders the final mix for headphones using `DirectHrtfState`.
- `UhjPostProcess`: Encodes the mix into UHJ surround format.
- `StablizerPostProcess`: Uses a `FrontStablizer` to improve center-channel imaging.
- `Bs2bPostProcess`: Applies Bauer stereophonic-to-binaural cross-feed.

### Final Output
The pipeline concludes with:
1. **Mastering**: Applying a limiter or compressor if configured.
2. **Dithering**: Adding noise to reduce quantization artifacts when converting to the output bit depth.
3. **Backend Write**: Writing the final `MixBuffer` to the hardware via `BackendBase`.

Sources: [core/device.h:160-192](), [core/device.h:254-264](), [alc/panning.cpp:160-172]()

## Optimization and SIMD

The pipeline is heavily optimized for modern CPUs.

### SIMD Dispatch
The system detects CPU features (SSE, SSE2, SSE4.1, NEON) and assigns optimized function pointers at runtime.

| Component | SSE Implementation | NEON Implementation |
|-----------|--------------------|---------------------|
| Mixing | `Mix_SSE` [core/voice.cpp:80-84]() | `Mix_NEON` [core/voice.cpp:76-79]() |
| Resampling | `Resample_Linear_SSE2` [alc/alu.cpp:185-187]() | `Resample_Linear_NEON` [alc/alu.cpp:175-177]() |
| HRTF | `MixDirectHrtf_SSE` [alc/alu.cpp:131-133]() | `MixDirectHrtf_NEON` [alc/alu.cpp:127-129]() |

### Data Alignment
Critical buffers like `MixBuffer` and `HistoryLine` are aligned to 16-byte boundaries (using `alignas(16)`) to facilitate efficient SIMD vector loads/stores [core/voice.h:247-248]().

Sources: [core/voice.cpp:74-126](), [alc/alu.cpp:125-137](), [core/mixer/mixer_sse.cpp:40-92](), [core/mixer/mixer_neon.cpp:60-78]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- common/alformat.hpp
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/almalloc.cpp
- common/almalloc.h
- common/altypes.hpp
- common/atomic.h
- common/comptr.h
- common/flexarray.h
- common/intrusive_ptr.h
- common/ringbuffer.h
- core/async_event.h
- core/devformat.cpp
- core/devformat.h
- core/hrtf_loader.cpp
- core/storage_formats.cpp
- core/storage_formats.h
- core/voice_change.h
- examples/allafplay.cpp

</details>



This page documents the memory management facilities used throughout OpenAL Soft. It covers the sub-list allocator pattern, custom allocators, reference-counted smart pointers, and lock-free data structures used in the high-performance audio path.

## Overview

OpenAL Soft implements several memory management abstractions to ensure efficient, safe, and properly aligned memory use. The library must handle various memory requirements, including aligned memory for SIMD, lock-free communication between the API and mixer threads, and variable-sized object allocation.

```mermaid
flowchart TD
    subgraph "Memory Utilities"
        al_alloc["al::allocator<T>"]
        flex_arr["al::FlexArray<T>"]
        int_ptr["al::intrusive_ptr<T>"]
    end

    subgraph "Lock-Free Structures"
        ring_buf["RingBuffer<T>"]
        atom_ptr["al::atomic_unique_ptr<T>"]
    end

    subgraph "Audio Path Entities"
        HrtfStore["HrtfStore"]
        Voice["Voice"]
        Buffer["al::Buffer"]
    end

    al_alloc -->|"Aligned memory for"| flex_arr
    flex_arr -->|"Storage for"| ring_buf
    int_ptr -->|"Ref counting for"| HrtfStore
    atom_ptr -->|"Safe updates for"| Voice
```

Sources: [common/almalloc.h:1-167](), [common/ringbuffer.h:29-53](), [common/intrusive_ptr.h:56-125]()

## Custom Allocator and Aligned Memory

OpenAL Soft implements `al::allocator<T, AlignV>` to provide aligned memory allocation. This is critical for audio processing code that uses SIMD instructions (SSE, NEON) requiring 16-byte or 32-byte alignment.

### Key Implementation Details
- **Alignment**: Defaults to `alignof(T)` but can be overridden. It uses `std::align_val_t` for C++17-style aligned new/delete [common/almalloc.h:48-51]().
- **Compatibility**: Provides a standard-compliant interface for use with `std::vector` or `std::basic_string` [common/almalloc.h:72-79]().
- **macOS Fallback**: On older macOS versions (pre-10.13), it provides a fallback using `posix_memalign` [common/almalloc.cpp:7-36]().

Sources: [common/almalloc.h:48-86](), [common/almalloc.cpp:11-50]()

## Reference Counting and Intrusive Pointers

For objects shared across threads (like HRTF datasets or effect states), OpenAL Soft uses an intrusive reference counting pattern.

### `al::intrusive_ptr<T>`
Unlike `std::shared_ptr`, `al::intrusive_ptr` stores the reference count inside the object itself. This avoids a separate control block allocation and improves cache locality.

- **`al::intrusive_ref<T>`**: A base class that provides the atomic `mRef` counter [common/intrusive_ptr.h:15-17]().
- **`inc_ref` / `dec_ref`**: Use `std::memory_order_acq_rel` to ensure thread-safe visibility of object data during ownership transfers [common/intrusive_ptr.h:24-31]().
- **`releaseIfNoDelete`**: A specialized method used to release a reference only if it wouldn't result in the object's destruction, useful in certain lock-free update scenarios [common/intrusive_ptr.h:41-52]().

```mermaid
classDiagram
    class intrusive_ref {
        -atomic~uint~ mRef
        +inc_ref() uint
        +dec_ref() uint
        +releaseIfNoDelete() bool
    }
    class HrtfStore {
        +mSampleRate
        +mIrSize
    }
    intrusive_ref <|-- HrtfStore : inherits
    intrusive_ptr ..> HrtfStore : manages
```

Sources: [common/intrusive_ptr.h:12-130](), [core/hrtf_loader.cpp:63-88]()

## Lock-Free Data Structures

The mixer thread must never block on mutexes held by the API thread. OpenAL Soft uses several lock-free primitives to manage memory and state updates.

### RingBuffer
The `RingBuffer<T>` is a single-producer/single-consumer (SPSC) lock-less ringbuffer, adapted from the JACK Audio Connection Kit implementation [common/ringbuffer.h:23-27]().

- **Memory Layout**: Uses `al::FlexArray` for storage, ensuring the buffer is contiguous with the header [common/ringbuffer.h:46-50]().
- **Memory Barriers**: Uses `std::memory_order_acquire` for reading the write counter and `std::memory_order_release` when updating the read counter [common/ringbuffer.h:70-97]().
- **Cache Alignment**: Employs `alignas(sCacheAlignment)` (typically 64 bytes) on the read and write counters to prevent "false sharing" between the producer and consumer threads [common/ringbuffer.h:33-40]().

### `al::atomic_unique_ptr<T>`
This class provides an atomic wrapper around a unique pointer, allowing the mixer thread to "consume" a new state object (like a voice update) that was allocated and prepared by the API thread.

Sources: [common/ringbuffer.h:29-185](), [common/atomic.h:187-203]()

## Flexible Arrays and Sub-list Allocation

OpenAL Soft uses a "Flexible Array Member" (FAM) pattern to allocate objects and their associated variable-length data in a single contiguous memory block.

### `al::FlexArray<T>`
This utility manages a `std::span` that points to memory immediately following the object header.

- **`DEF_FAM_NEWDEL`**: A macro that overrides `operator new` to calculate the total size required for the object plus `N` elements of the array [common/almalloc.h:23-43]().
- **Contiguous Allocation**: `FlexArrayStorage` constructs the array using placement new at `this + 1` [common/flexarray.h:33-35]().

### Application: `HrtfStore` Allocation
When loading an HRTF dataset, the library calculates the exact size needed for all elevations, coefficients, and delays, then performs a single allocation.

```mermaid
flowchart LR
    subgraph "Contiguous HrtfStore Block"
        Header["HrtfStore Header"]
        Fields["Field Infos"]
        Elevs["Elevation Infos"]
        Coeffs["SIMD Coeffs (Aligned)"]
        Delays["Delay Values"]
    end
    Header --> Fields
    Header --> Elevs
    Header --> Coeffs
    Header --> Delays
```

Sources: [common/flexarray.h:19-75](), [core/hrtf_loader.cpp:76-132](), [common/almalloc.h:23-43]()

## Atomic Operations and Synchronization

The library provides helpers for common atomic patterns:

- **`IncrementRef` / `DecrementRef`**: Wrappers for `fetch_add`/`fetch_sub` with `acq_rel` semantics [common/atomic.h:51-57]().
- **`AtomicReplaceHead`**: Implements a lock-free stack update (push to head) using `compare_exchange_weak` [common/atomic.h:64-72]().
- **`atomic_wait` / `atomic_notify`**: Provides a cross-platform abstraction for `std::atomic::wait` (C++20), including fallbacks for older macOS versions using `__ulock_wait` or condition variables [common/atomic.h:76-113]().

Sources: [common/atomic.h:4-184]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/effects/convolution.cpp
- alc/panning.cpp
- core/ambidefs.cpp
- core/ambidefs.h
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/voice.cpp
- core/voice.h

</details>



This document provides an overview of the audio processing algorithms and techniques used in OpenAL Soft. It covers the core audio processing capabilities including spatialization, HRTF rendering, ambisonic decoding, and other techniques that enable 3D audio. For information about the complete audio pipeline flow from input to output, see [Audio Processing Pipeline](#2.3).

## Core Audio Processing Architecture

OpenAL Soft implements a comprehensive set of audio processing algorithms to create realistic 3D audio environments. The audio processing system handles various aspects of sound rendering including spatialization, distance modeling, and environmental effects.

```mermaid
flowchart TD
    Source["Audio Source (Voice)"] --> Converter["Format Conversion (SampleVariant)"]
    Converter --> Resampler["Resampler (SelectResampler)"]
    Resampler --> Spatialization["Spatial Processing"]
    
    subgraph "Spatial Processing Methods"
        Spatialization --> HRTF["HRTF Processing (MixDirectHrtf)"]
        Spatialization --> Panning["Panning Algorithms (ChannelCoeffs)"]
        Spatialization --> Ambisonics["Ambisonic Decoder (BFormatDec)"]
    end
    
    HRTF --> Mixer["Audio Mixer (MixSamplesOut)"]
    Panning --> Mixer
    Ambisonics --> Mixer
    
    Mixer --> Effects["Effects Processing (EffectState)"]
    Effects --> DistanceModel["Distance Modeling (DistanceComp)"]
    DistanceModel --> Output["Final Output (DeviceBase::MixBuffer)"]
    
    Environment["Room Configuration"] -.-> Spatialization
    ListenerProps["Listener Properties (ContextParams)"] -.-> Spatialization
    SourceProps["Source Properties (VoiceProps)"] -.-> Spatialization
```

Sources: [alc/panning.cpp:1-200](), [core/context.h:67-84](), [alc/alu.h:1-42](), [core/voice.cpp:129-183](), [core/device.h:83-102]()

## Audio Spatialization Methods

OpenAL Soft supports multiple spatialization methods to create the illusion of 3D sound positioning. The method used depends on the output configuration, device capabilities, and user preferences.

```mermaid
flowchart LR
    Source["Source Data (Voice)"] --> Processor["Spatial Processor"]
    
    Processor --> Method{"Spatialization Method"}
    
    Method -->|"Headphones"| HRTF["HRTF Processing\n(HrtfStore)"]
    Method -->|"Stereo Speakers"| Stereo["Stereo Panning\n(StereoEncoding)"]
    Method -->|"Surround Setup"| Speaker["Speaker Panning\n(DecoderConfig)"]
    Method -->|"B-Format"| Ambisonics["Ambisonic Decoding\n(BFormatDec)"]
    
    HRTF --> Binaural["Binaural Output"]
    Stereo --> Output["Processed Audio"]
    Speaker --> Output
    Ambisonics --> Output
    
    SourcePosition["Source Position"] -.-> Processor
    ListenerPosition["Listener Position"] -.-> Processor
    RoomProperties["Room Properties"] -.-> Processor
```

OpenAL Soft selects the appropriate spatialization method based on device configuration and user settings, with the most realistic 3D audio experience achieved through HRTF processing for headphones. For details, see [Panning and Ambisonics](#3.2).

Sources: [alc/panning.cpp:199-240](), [core/device.h:59-73](), [alc/alu.h:32-38]()

## HRTF Processing

Head-Related Transfer Function (HRTF) processing is a key component for realistic 3D audio on headphones. It simulates how sounds are filtered by the head, pinna (outer ear), and torso before reaching the ear drums.

```mermaid
flowchart TD
    HRTFData["HRTF Data Files (.mhr)"] --> HRTFStore["HrtfStore"]
    
    SourceAudio["Source Audio"] --> DirectHRTF["DirectHrtfState"]
    SourcePosition["Source Position"] --> DirectHRTF
    ListenerOrientation["Listener Orientation"] --> DirectHRTF
    
    HRTFStore --> DirectHRTF
    DirectHRTF --> Convolution["HRTF Mixer (MixDirectHrtf)"]
    Convolution --> Interpolation["HRIR Interpolation"]
    Interpolation --> Output["Binaural Output"]
    
    subgraph "Runtime Components"
        DirectHRTF
        Convolution
        Interpolation
    end
    
    subgraph "Data Components"
        HRTFStore
        HRTFCoeffs["HRIR Coefficients"]
        HRTFDelays["HRIR Delays"]
    end
    
    HRTFStore --> HRTFCoeffs
    HRTFStore --> HRTFDelays
```

HRTF processing involves selecting and interpolating impulse responses (HRIRs) based on the relative position of sound sources to the listener. OpenAL Soft supports multiple HRTF datasets and SIMD-optimized mixers (SSE, NEON). For details, see [HRTF Processing](#3.3).

Sources: [alc/alu.cpp:117-137](), [core/voice.cpp:64-72](), [core/device.h:164-167](), [core/voice.h:56-61]()

## Ambisonic Processing

OpenAL Soft provides robust support for ambisonic audio, which is a full-sphere surround sound technique. It can encode sound field information in various ambisonic formats and decode them to different speaker layouts.

```mermaid
flowchart LR
    Input["Audio Input"] --> AmbiEnc["Ambisonic Encoder"]
    AmbiEnc --> AmbiProc["Ambisonic Processor"]
    
    subgraph "Ambisonic Formats"
        FuMa["FuMa (DevAmbiLayout)"]
        ACN["ACN (DevAmbiLayout)"]
        SN3D["SN3D (DevAmbiScaling)"]
        N3D["N3D (DevAmbiScaling)"]
    end
    
    subgraph "Decoder Components"
        AmbiDec["BFormatDec"]
        NFC["NfcFilter"]
        Splitter["BandSplitter"]
        HFMatrix["HF Scaling (HFScales)"]
    end
    
    AmbiProc --> AmbiDec
    AmbiDec --> Splitter
    Splitter --> HFMatrix
    NFC --> AmbiDec
    
    HFMatrix --> Mix["Channel Mixer"]
    Mix --> Output["Speaker Output"]
    
    Orders["Ambisonic Order\n(MaxAmbiOrder=4)"] -.-> AmbiProc
    Distance["Speaker Distance"] -.-> NFC
```

OpenAL Soft implements both first-order and higher-order ambisonic processing (up to 4th order), with dual-band decoding for improved spatial precision. It supports different ambisonic layouts (FuMa, ACN) and scalings (FuMa, SN3D, N3D). For details, see [Panning and Ambisonics](#3.2).

Sources: [core/ambidefs.h:11-43](), [core/ambidefs.cpp:37-55](), [alc/panning.cpp:135-157](), [core/device.h:237-246]()

## Distance Models and Environmental Effects

OpenAL Soft simulates the behavior of sound over distance using various mathematical models. It also applies filters to simulate air absorption and other environmental effects.

```mermaid
flowchart TD
    Source["Audio Source"] --> Distance["Distance Calculation"]
    Distance --> Model{"DistanceModel"}
    
    Model -->|"Inverse"| Inverse["InverseClamped"]
    Model -->|"Linear"| Linear["LinearClamped"]
    Model -->|"Exponent"| Exponent["ExponentClamped"]
    
    Inverse --> Atten["Attenuation Factor"]
    Linear --> Atten
    Exponent --> Atten
    
    Source --> AirAbsorption["Air Absorption (BiquadFilter)"]
    AirAbsorption --> HFAtten["High Frequency Attenuation"]
    
    Atten --> GainApply["Apply Gain (GainParams)"]
    HFAtten --> GainApply
    
    GainApply --> Output["Attenuated Output"]
    
    RoomProps["Room Properties"] -.-> AirAbsorption
    DistanceParams["Distance Parameters\n- RefDistance\n- MaxDistance\n- RolloffFactor"] -.-> Model
```

Distance modeling in OpenAL Soft includes options for inverse, linear, and exponential attenuation with configurable parameters. Additional processing includes air absorption simulation through high-frequency filtering proportional to distance.

Sources: [core/context.h:32-43](), [core/context.h:77-84](), [core/voice.h:102-120]()

## Audio Effects System

OpenAL Soft includes a flexible effects system that allows for various audio processing effects to be applied to sounds. Effects can be applied both directly to sources and through auxiliary send paths.

```mermaid
flowchart LR
    Source["Voice"] --> Direct["DirectParams"]
    Source --> Send["SendParams"]
    
    Send --> EffectSlot["EffectSlotBase"]
    
    subgraph "Effect Implementations"
        Reverb["EAXReverb"]
        Convolution["ConvolutionState"]
        Chorus["Chorus"]
        Echo["Echo"]
        Equalizer["Equalizer"]
    end
    
    EffectSlot --> EffectState["EffectState"]
    EffectState --> Reverb
    EffectState --> Convolution
    EffectState --> Chorus
    EffectState --> Echo
    EffectState --> Equalizer
    
    Direct --> Mixer["Final Mixer"]
    Reverb --> Wet["Wet Signal"]
    Wet --> Mixer
    
    Mixer --> Output["Processed Output"]
```

Effects in OpenAL Soft are implemented as separate processing units called Effect Slots, which receive audio from one or more sources. Each effect slot has an `EffectState` and associated properties that control the effect parameters. For details, see [Effects System](#3.5).

Sources: [core/voice.h:50-80](), [core/context.h:137-142](), [alc/effects/convolution.cpp:204-215]()

## Memory Management for Audio Processing

OpenAL Soft uses specialized memory management techniques to handle audio data efficiently, particularly for real-time processing needs.

| Structure | Management Strategy | Source |
| :--- | :--- | :--- |
| `Voice` | Pre-allocated in `VoiceCluster` | [core/context.h:159-160]() |
| `ContextProps` | Linked list of free containers | [core/context.h:98-103]() |
| `EffectState` | Reference counted via `intrusive_ptr` | [alc/effects/convolution.cpp:41-45]() |
| `VoiceChange` | Lock-free linked list for async updates | [core/context.cpp:47-60]() |
| `HrtfStore` | Reference counted shared resource | [core/device.h:41-42]() |

OpenAL Soft employs reference counting (through `intrusive_ptr`) for shared resources like HRTF data and effect states. This allows efficient sharing of these resources among multiple audio sources while ensuring proper cleanup when no longer needed.

Sources: [core/context.h:155-178](), [core/context.cpp:62-80](), [core/device.h:186-193]()

## Runtime Performance Optimizations

OpenAL Soft implements various optimizations to ensure efficient real-time audio processing.

| Optimization Technique | Description | Implementation |
|------------------------|-------------|----------------|
| SIMD Dispatch | CPU capability detection for SSE, SSE2, SSE4.1, and NEON | [alc/alu.cpp:167-235]() |
| FPU Control | Manages floating-point behavior (denormals-to-zero) | [alc/alc.cpp:91]() |
| FFT Processing | Uses PFFFT for frequency-domain effects | [alc/effects/convolution.cpp:42-82]() |
| Distance Compensation | Delays audio based on speaker distance | [core/device.h:83-102]() |
| Near-Field Control | Near-field compensation for low-frequency signals | [core/filters/nfc.h]() |
| Frequency Splitting | Dual-band decoding for Ambisonics | [alc/panning.cpp:199-230]() |

These optimizations allow OpenAL Soft to process complex 3D audio scenes with multiple sources in real-time, even on modest hardware.

Sources: [alc/alu.cpp:125-137](), [alc/alu.cpp:167-238](), [alc/effects/convolution.cpp:48-82](), [core/device.h:83-102]()

## Configuration and Customization

Audio processing in OpenAL Soft is highly configurable, allowing users to tailor the processing to their specific needs and hardware capabilities. For details on initialization, see [Initialization and Rendering](#3.1).

- **HRTF Configuration**: Users can select specific HRTF datasets or provide custom `.mhr` or SOFA files.
- **Stereo Encoding**: Supports Basic, UHJ, HRTF, and TSME (Temporal-Spatial Multi-channel Expansion) modes.
- **Ambisonic Settings**: Configurable layout (ACN/FuMa) and scaling (N3D/SN3D/FuMa) for B-Format input/output.
- **Resampling**: Multiple algorithms available, from Point and Linear to high-quality BSinc (12, 24, or 48-point).

Sources: [core/device.h:65-73](), [core/device.h:241-246](), [core/voice.cpp:131-177](), [alc/alu.h:32-37]()

## Conclusion

OpenAL Soft's audio processing system provides a comprehensive set of algorithms and techniques for realistic 3D audio rendering. From HRTF-based binaural rendering to ambisonic decoding and distance simulation, the library offers advanced capabilities for immersive audio experiences. The system is designed to be efficient, configurable, and adaptable to various hardware configurations and use cases.

For more detailed information on specific aspects of the audio processing system, see the related pages:
- [Initialization and Rendering](#3.1)
- [Panning and Ambisonics](#3.2)
- [HRTF Processing](#3.3)
- [UHJ Encoding and Decoding](#3.4)
- [Effects System](#3.5)

---

# Page: Initialization and Rendering

# Initialization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/effects/effects.cpp
- al/effects/effects.h
- alc/alc.cpp
- alc/alconfig.cpp
- alc/alu.cpp
- alc/alu.h
- alc/panning.cpp
- core/ambdec.cpp
- core/ambdec.h
- core/cpu_caps.cpp
- core/cpu_caps.h
- core/fpu_ctrl.cpp
- core/fpu_ctrl.h
- core/helpers.cpp
- core/helpers.h
- core/logging.cpp
- core/logging.h
- core/rtkit.cpp
- core/rtkit.h

</details>



This page explains how the audio rendering system in OpenAL Soft is initialized and operates. It covers CPU capability detection, FPU control, real-time priority management, and the lifecycle of the rendering loop.

## Overview

The rendering system is responsible for transforming raw source data into spatialized audio buffers. This process requires tight integration with the host CPU's SIMD capabilities for performance and specific FPU settings to ensure numerical stability and speed (e.g., handling denormals).

## System Initialization

Initialization occurs in several stages, starting from global library setup to device-specific renderer configuration.

### Core Utility Initialization (`aluInit`)

The `aluInit` function serves as the primary entry point for setting up global DSP constants and selecting optimized function pointers based on CPU capabilities.

1.  **SIMD Dispatch**: It calls `SelectHrtfMixer` and other selection logic to assign optimized versions of functions (SSE, NEON, or C) to global function pointers like `MixDirectHrtf` [alc/alu.cpp:125-137](), [alc/alu.cpp:244]().
2.  **Coordinate Scaling**: It sets global scalars `XScale`, `YScale`, and `ZScale` based on `CompatFlags` to handle coordinate system reversals [alc/alu.cpp:245-247]().
3.  **Near-Field Control**: Initializes the `NfcScale` used for distance-dependent filtering [alc/alu.cpp:248]().

Sources: [alc/alu.cpp:242-249](), [alc/alu.h:30]()

### Renderer Configuration (`aluInitRenderer`)

Once a device is opened, `aluInitRenderer` configures the specific panning and mixing strategy.

-   **HRTF Selection**: It identifies the requested HRTF dataset [alc/alu.h:37]().
-   **Channel Allocation**: It determines the internal channel layout (e.g., Mono, Stereo, Quad, 5.1, 7.1, or Ambisonics) and allocates the `MixBuffer` and `RealOut` buffers in the `al::Device` [alc/panning.cpp:174-195]().
-   **Front Stabilizer**: If configured, it initializes a `FrontStablizer` to prevent "hole-in-the-middle" effects for wide stereo/surround setups [alc/panning.cpp:160-172]().

Sources: [alc/alu.h:32-38](), [alc/panning.cpp:174-195]()

## CPU and Floating Point Management

OpenAL Soft performs heavy floating-point math. To maintain performance, it must manage CPU features and FPU state.

### CPU Capability Detection

The library detects SIMD support at runtime to choose the fastest available code paths.

-   **x86/x64**: Uses `cpuid` (via `__get_cpuid` or `__cpuid` intrinsics) to check for SSE, SSE2, SSE3, and SSE4.1 [core/cpu_caps.cpp:30-52](), [core/cpu_caps.cpp:106-117]().
-   **ARM**: Checks for NEON support. On Windows, it uses `IsProcessorFeaturePresent(PF_ARM_NEON_INSTRUCTIONS_AVAILABLE)` [core/cpu_caps.cpp:137-147]().

Sources: [core/cpu_caps.cpp:56-150](), [core/cpu_caps.h:5]()

### FPU Control (`FPUCtl`)

Audio processing is sensitive to **denormal numbers** (extremely small floats near zero), which can cause massive CPU spikes on some architectures.

-   **Flush-to-Zero (FTZ)** and **Denormals-Are-Zero (DAZ)**: The `FPUCtl::Set()` method modifies the MXCSR register on x86/SSE systems to treat denormals as zero [core/fpu_ctrl.cpp:32-40](), [core/fpu_ctrl.cpp:76-89]().
-   **RAII Scope**: Typically, `FPUCtl` is used as an RAII object to ensure the FPU state is reset after the mixing block finishes [core/fpu_ctrl.h:13-24]().

Sources: [core/fpu_ctrl.cpp:32-100](), [core/fpu_ctrl.h:13-24]()

## Real-Time Priority and RTKit

To prevent audio glitches (underruns), the mixer thread often requires elevated priority.

### Windows Priority
On Windows, the library uses `SetThreadPriority` with `THREAD_PRIORITY_TIME_CRITICAL` if `RTPrioLevel` is configured [core/helpers.cpp:197-206]().

### Linux/Unix and RTKit
On Linux, standard users cannot usually set real-time priority. OpenAL Soft uses **RTKit** (via D-Bus) to request real-time scheduling from the system.

1.  **D-Bus Connection**: It attempts to load `libdbus-1.so.3` dynamically [core/rtkit.cpp:106-127]().
2.  **Priority Request**: It calls `MakeThreadRealtimeWithLimit` on the RTKit service, passing the thread's PID and the requested priority [core/rtkit.cpp:356-384]().
3.  **RLIMIT_RTTIME**: It manages the watchdog limit to ensure the thread doesn't lock up the system [core/rtkit.cpp:230-233]().

Sources: [core/rtkit.cpp:356-423](), [core/helpers.cpp:226-234]()

## Rendering Lifecycle

The following diagram illustrates the lifecycle of a single rendering block within the mixer thread.

### Mixer Thread Execution Loop
```mermaid
sequenceDiagram
    participant B as Backend Thread
    participant D as DeviceBase
    participant F as FPUCtl
    participant V as Voice/Mixer

    B->>D: renderSamples(buffer, numSamples)
    activate D
    D->>F: Set() (Enable FTZ/DAZ)
    
    loop Every Voice
        D->>V: Voice::mix()
        V->>V: Resample (Point/Linear/BSinc)
        V->>V: Apply Filters (Biquad/NFC)
        V->>V: Panning/HRTF
    end

    D->>D: Process Effect Slots
    D->>D: Master Limiter / Dithering
    
    D->>F: Reset() (Restore FPU state)
    deactivate D
    B->>B: Write to Hardware/OS
```
Sources: [alc/alu.cpp:167-238](), [core/fpu_ctrl.cpp:76-99](), [alc/alc.cpp:217-224]()

### Code Entity Mapping

The following diagram maps the logical initialization components to the specific code entities that implement them.

#### Initialization Architecture
```mermaid
graph DT
    subgraph "Hardware & OS Layer"
        CPUID["get_cpuid()"]
        RTK["rtkit_make_realtime()"]
        MXCSR["_mm_setcsr()"]
    end

    subgraph "Core Logic"
        CAPS["GetCPUInfo()"]
        FPU["FPUCtl::Set()"]
        PRIO["SetRTPriority()"]
    end

    subgraph "ALU Renderer"
        INIT["aluInit()"]
        REND["aluInitRenderer()"]
        SELECT["SelectResampler()"]
    end

    CAPS --> INIT
    INIT --> SELECT
    PRIO --> RTK
    FPU --> MXCSR
    INIT -.-> CAPS
```
Sources: [core/cpu_caps.cpp:56](), [core/fpu_ctrl.cpp:76](), [core/rtkit.cpp:356](), [alc/alu.cpp:242]()

## Summary of Key Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `aluInit` | `alc/alu.cpp` | Global library setup, SIMD function pointer dispatch. |
| `aluInitRenderer` | `alc/alu.cpp` | Device-specific layout and panning configuration. |
| `GetCPUInfo` | `core/cpu_caps.cpp` | Detects SSE, NEON, and other CPU extensions. |
| `FPUCtl::Set` | `core/fpu_ctrl.cpp` | Configures FPU for performance (denormal handling). |
| `SetRTPriority` | `core/helpers.cpp` | Entry point for requesting RT thread priority. |
| `SelectResampler` | `alc/alu.cpp` | Logic to pick optimized resamplers based on CPU caps. |

Sources: [alc/alu.cpp:242](), [alc/alu.h:32](), [core/cpu_caps.cpp:56](), [core/fpu_ctrl.cpp:76](), [core/helpers.cpp:197]()

---

# Page: Panning and Ambisonics

# Panning and Ambisonics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/panning.cpp
- cmake/bin2h.script.cmake
- core/ambidefs.cpp
- core/ambidefs.h
- core/bformatdec.cpp
- core/bformatdec.h
- core/filters/biquad.cpp
- core/filters/biquad.h
- core/filters/nfc.cpp
- core/filters/nfc.h
- core/filters/splitter.cpp
- core/filters/splitter.h
- core/hrtf_resource.cpp
- core/hrtf_resource.hpp
- docs/3D7.1.txt
- docs/ambdec.txt
- docs/ambisonics.txt
- docs/env-vars.txt
- docs/hrtf.txt
- [hrtf/Default HRTF.mhr](hrtf/Default HRTF.mhr)
- presets/3D7.1.ambdec
- presets/hexagon.ambdec
- presets/itu5.1.ambdec
- presets/presets.txt
- presets/rectangle.ambdec
- presets/square.ambdec

</details>



## Purpose and Scope

This document details OpenAL Soft's spatial audio panning system and ambisonic support. It covers how positional audio is mapped to output channels, the ambisonic rendering pipeline, and the various decoding methods used for different output configurations. It includes technical details on `aluInitEffectPanning`, B-Format encoding, scaling conventions (N3D/SN3D/FuMa), Near-Field Control (NFC) filters, and the Front Stabilizer. For HRTF processing specifics, see [HRTF Processing](#3.3). For UHJ encoding and decoding techniques, see [UHJ Encoding and Decoding](#3.4).

## Panning Overview

Panning in OpenAL Soft refers to the process of distributing audio signals across output channels based on the perceived direction of the sound source. The library supports several panning methods, with the primary approach using ambisonic techniques for spatial representation.

```mermaid
flowchart TD
    Source["Audio Source"] --> |"Position (x,y,z)"| AmbiEnc["Ambisonic Encoder"]
    AmbiEnc --> |"B-format signals"| AmbiProc["Ambisonic Processor"]
    Listener["Listener Position/Orientation"] --> AmbiProc
    AmbiProc --> AmbiDec["Ambisonic Decoder"]
    
    subgraph "Decoding Method"
        AmbiDec --> |"Speaker Config"| Regular["Regular Panning"]
        AmbiDec --> |"Stereo Output"| HRTF["HRTF Processing"]
        AmbiDec --> |"Stereo Output"| UHJ["UHJ Encoding"]
        AmbiDec --> |"Stereo Output"| BS2B["BS2B Processing"]
    end
    
    Regular --> |"Channel gains"| Speakers["Speaker Outputs"]
    HRTF --> |"Binaural output"| Headphones["Headphone Output"]
    UHJ --> |"UHJ encoded"| Stereo["Stereo Output"]
    BS2B --> |"Crossfeed"| StereoCF["Stereo w/ Crossfeed"]
```

Sources: [alc/panning.cpp:685-807](), [alc/alu.cpp:242-260]()

## Ambisonic Fundamentals

Ambisonics is a full-sphere surround sound technique that captures and reproduces sound using spherical harmonics to represent a sound field.

### Ambisonic Orders and Channels

Ambisonic audio resolution is determined by its order, with higher orders offering greater spatial precision. OpenAL Soft supports up to 4th order ambisonics [core/ambidefs.h:18-19]().

| Order | 2D Channels | 3D Channels | Description |
|-------|-------------|-------------|-------------|
| 1st   | 3           | 4           | Basic directional resolution |
| 2nd   | 5           | 9           | Improved spatial resolution |
| 3rd   | 7           | 16          | Better spatial accuracy |
| 4th   | 9           | 25          | High spatial precision |

Sources: [core/ambidefs.h:15-43]()

### Ambisonic Formats and Scaling

OpenAL Soft supports multiple ambisonic conventions:

1.  **Channel Ordering**:
    *   **ACN** (Ambisonic Channel Number): Standard ordering (0,1,2,3,...) [alc/panning.cpp:141-141]().
    *   **FuMa** (Furse-Malham): Traditional B-format ordering (W,X,Y,Z,...) [alc/panning.cpp:140-140]().

2.  **Normalization/Scaling**:
    *   **SN3D** (Semi-Normalized 3D): Schmidt semi-normalization [core/ambidefs.h:57-83]().
    *   **N3D** (Normalized 3D): Fully normalized harmonics [core/ambidefs.h:50-56]().
    *   **FuMa**: Historical scaling used with Furse-Malham ordering [core/ambidefs.h:84-126]().

```mermaid
flowchart LR
    Source["Source Signal"] --> AmbiEncode["Ambisonic Encoding"]
    AmbiEncode --> BFormat["B-format Signal"]
    
    subgraph "Ambisonic Representation"
        BFormat --> |"Order, Layout, Scaling"| AmbiCh["Ambisonic Channels"]
        AmbiCh --> ACN["ACN Ordering"]
        AmbiCh --> FuMa["FuMa Ordering"]
        ACN --> SN3D["SN3D Scaling"]
        ACN --> N3D["N3D Scaling"]
        FuMa --> FuMaS["FuMa Scaling"]
    end
    
    AmbiCh --> |"Channel Coefficients"| Decoder["Ambisonic Decoder"]
    Decoder --> Speakers["Speaker Outputs"]
```

Sources: [alc/panning.cpp:136-156](), [core/ambidefs.h:49-126]()

## Ambisonic Decoding

Ambisonic decoding transforms B-format signals into speaker feeds. The `BFormatDec` class handles the actual processing [core/bformatdec.h:18-45]().

### Built-in Decoders

OpenAL Soft includes optimized decoders for common speaker layouts. The system uses a `DecoderConfig` template to define these [alc/panning.cpp:207-230]().

```mermaid
classDiagram
    class DecoderConfig {
        +uint8_t mOrder
        +SpatialMode m3DMode
        +std::array channels
        +DevAmbiScaling mScaling
        +std::array mOrderGain
        +std::array mCoeffs
        +std::array mOrderGainLF
        +std::array mCoeffsLF
    }
    
    class BFormatDec {
        -SBandDecoderVector mSingleBand
        -DBandDecoderVector mDualBand
        +process(OutBuffer, InSamples, SamplesToDo)
    }
    
    DecoderConfig <|-- MonoConfig
    DecoderConfig <|-- StereoConfig
    BFormatDec o-- ChannelDecoderSingle
    BFormatDec o-- ChannelDecoderDual
```

Sources: [alc/panning.cpp:197-230](), [core/bformatdec.h:18-36]()

### Dual-band Decoding

For better perceptual results, OpenAL Soft can use different decoding matrices for low and high frequencies using `ChannelDecoderDual` [core/bformatdec.h:28-32](). A `BandSplitter` filter is used for the crossover [core/bformatdec.cpp:44-46]().

```mermaid
flowchart TD
    BFormat["B-format Signal"] --> Crossover["BandSplitter::process"]
    Crossover --> |"Low Frequencies"| LowBand["Low-band Processing"]
    Crossover --> |"High Frequencies"| HighBand["High-band Processing"]
    
    LowBand --> |"LF Gains"| LFOut["LF Channel Outputs"]
    HighBand --> |"HF Gains"| HFOut["HF Channel Outputs"]
    
    LFOut --> Mixer["MixSamples"]
    HFOut --> Mixer
    Mixer --> Output["OutBuffer"]
```

Sources: [core/bformatdec.cpp:66-82](), [core/filters/splitter.cpp:15-26]()

### Custom Decoders via AmbDec Files

OpenAL Soft supports custom decoders through `.ambdec` configuration files. These are parsed to create custom `BFormatDec` instances [alc/panning.cpp:377-519](). The parser reads speaker positions, matrix coefficients, and frequency-dependent order gains [alc/panning.cpp:430-470]().

Sources: [alc/panning.cpp:377-519](), [core/ambdec.h:1-20]()

## Advanced Features

### Front Stabilizer

The `FrontStablizer` improves center imaging for speaker configurations without a center channel. It uses a `BandSplitter` to separate mid-signal frequencies [alc/panning.cpp:160-172]().

```mermaid
flowchart TD
    Input["Ambisonic Input"] --> AmbiDec["Ambisonic Decoder"]
    AmbiDec --> |"Front Channels"| FrontExt["Front Channel Extractor"] 
    
    FrontExt --> |"Mid Signal"| BandSplit["BandSplitter::MidFilter"]
    BandSplit --> |"LF Mid"| LFProc["LF Processing"]
    BandSplit --> |"HF Mid"| HFProc["HF Processing"]
    
    LFProc --> Recombine["Recombiner"]
    HFProc --> Recombine
    
    Recombine --> |"Stabilized Front"| FrontOut["Front Outputs"]
```

Sources: [alc/panning.cpp:160-172](), [core/front_stablizer.h:1-20]()

### Near-Field Control (NFC)

NFC filters compensate for the proximity effect in ambisonic reproduction. The `NfcFilter` class implements low-shelf filters for different ambisonic orders [core/filters/nfc.cpp:11-47]().

```mermaid
flowchart LR
    Dist["NfcScale / Distance"] --> |"w0"| NFCAdjust["NfcFilter::adjust"]
    DeviceDist["Control Distance"] --> |"w1"| NFCInit["NfcFilter::init"]
    
    AmbiSignal["Ambisonic Signal"] --> NFCProc["NfcFilter::process"]
    NFCInit --> NFCProc
    NFCAdjust --> NFCProc
    NFCProc --> CompAmbi["Compensated Signal"]
```

Sources: [core/filters/nfc.cpp:205-219](), [core/filters/nfc.h:1-30]()

### Initialization and Effect Panning

`aluInitEffectPanning` sets up the panning for auxiliary effect slots, ensuring effects like reverb are correctly spatialized relative to the listener [alc/alu.h:39-39]().

```mermaid
flowchart TD
    Init["aluInitRenderer"] --> PanningInit["aluInitEffectPanning"]
    PanningInit --> |"Context/Device"| Slot["EffectSlotBase"]
    Slot --> |"Initialize"| PanningState["Panning State"]
```

Sources: [alc/alu.cpp:242-260](), [alc/alu.h:32-39]()

## Selection Process

The panning system is initialized in `aluInitRenderer`, which selects the appropriate method based on device properties [alc/alu.cpp:37-37]().

```mermaid
flowchart TD
    Start["aluInitRenderer()"] --> FormatCheck{"Device Format"}
    FormatCheck --> |"Stereo"| StereoMode{"Stereo Mode"}
    FormatCheck --> |"Multi-channel"| MultiDec{"Decoder Selection"}
    
    StereoMode --> |"HRTF"| HRTF["Init HRTF"]
    StereoMode --> |"UHJ"| UHJ["Init UHJ"]
    StereoMode --> |"Standard"| Pairwise["Pairwise Panning"]
    
    MultiDec --> |"AmbDec"| Custom["Custom AmbDec"]
    MultiDec --> |"Default"| BuiltIn["Built-in Decoder"]
```

Sources: [alc/panning.cpp:1091-1276](), [alc/alu.cpp:32-38]()

---

# Page: HRTF Processing

# HRTF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/bin2h.script.cmake
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/altypes.hpp
- core/converter.cpp
- core/converter.h
- core/hrtf.cpp
- core/hrtf.h
- core/hrtf_loader.cpp
- core/hrtf_resource.cpp
- core/hrtf_resource.hpp
- docs/ambdec.txt
- docs/ambisonics.txt
- docs/env-vars.txt
- docs/hrtf.txt
- examples/allafplay.cpp
- [hrtf/Default HRTF.mhr](hrtf/Default HRTF.mhr)
- utils/makemhr/loaddef.cpp
- utils/makemhr/loaddef.h
- utils/makemhr/loadsofa.cpp
- utils/makemhr/loadsofa.h
- utils/makemhr/makemhr.cpp
- utils/makemhr/makemhr.h
- utils/sofa-info.cpp
- utils/sofa-support.cpp
- utils/sofa-support.h

</details>



Head-Related Transfer Function (HRTF) processing is the core component of OpenAL Soft's binaural audio system. It simulates how sound is filtered by the human head, pinnae, and torso, allowing for convincing 3D spatialization—including elevation and distance cues—over headphones.

## Overview

The HRTF system manages the lifecycle of HRTF datasets, from file discovery and loading to real-time coefficient interpolation and filtering. The system supports multiple measurement distances (fields) and can resample datasets to match the device's output sample rate.

```mermaid
flowchart TD
    subgraph "Data Storage"
        HrtfStore["HrtfStore (Ref-Counted)"]
        LoadedHrtfs["LoadedHrtfs (Global Cache)"]
    end

    subgraph "Processing Logic"
        DoHrtfMix["DoHrtfMix (Mixer Loop)"]
        GetCoeffs["HrtfStore::getCoeffs"]
        DirectHrtfState["DirectHrtfState (Ambisonics)"]
    end

    subgraph "Data Loading"
        Loader["hrtf_loader.cpp"]
        File[".mhr file / SOFA"]
    end

    File --> Loader
    Loader --> HrtfStore
    HrtfStore --> LoadedHrtfs
    LoadedHrtfs --> GetCoeffs
    GetCoeffs --> DoHrtfMix
    DirectHrtfState --> DoHrtfMix
```
Sources: [core/hrtf.h:21-58](), [core/hrtf.cpp:1-44]()

## Core Data Structures

### HrtfStore
The `HrtfStore` is an immutable, reference-counted container for a complete HRTF dataset. It is designed to be shared across multiple contexts and sources.

| Member | Type | Description |
| :--- | :--- | :--- |
| `mSampleRate` | `unsigned:24` | The native sample rate of the dataset. |
| `mIrSize` | `unsigned:8` | Length of the impulse response (HRIR) in samples. |
| `mFields` | `span<Field>` | List of distance-based measurement fields (stored farthest to nearest). |
| `mElev` | `span<Elevation>` | Elevation-specific metadata (azimuth counts and IR offsets). |
| `mCoeffs` | `span<HrirArray>` | The raw HRIR coefficients (aligned for SIMD). |
| `mDelays` | `span<u8x2>` | Propagation delays for left and right ears. |

Sources: [core/hrtf.h:21-43](), [core/hrtf.h:59-60]()

### DirectHrtfState
While individual sources use dynamic interpolation, `DirectHrtfState` is used for rendering HRTF-filtered Ambisonic (B-Format) content. It builds a static set of filters based on virtual speaker positions.

Sources: [core/hrtf.h:84-108]()

## HRTF File Formats (.mhr)

OpenAL Soft uses a custom binary format (`.mhr`) to store HRTF data. The format has evolved through several versions, primarily to add support for multiple distances and higher precision.

| Version | Marker | Description |
| :--- | :--- | :--- |
| 00 | `MinPHR00` | Legacy: Single distance, 16-bit fixed point IRs. [core/hrtf_loader.cpp:192-200]() |
| 01 | `MinPHR01` | Legacy: Improved metadata, 16-bit fixed point IRs. [core/hrtf_loader.cpp:278-285]() |
| 02 | `MinPHR02` | Multi-field support, 16/24-bit IRs. [core/hrtf_loader.cpp:383-395]() |
| 03 | `MinPHR03` | Current: Multi-field, 32-bit floating point IRs. [core/hrtf_loader.cpp:525-535]() |

Sources: [core/hrtf_loader.cpp:52-60](), [utils/makemhr/makemhr.cpp:132-132]()

## Processing Pipeline

### 1. Dataset Selection and Loading
The system enumerates HRTF files from standard paths (e.g., `AppData` on Windows, `/usr/share` on Linux). When a device is initialized with HRTF enabled, `GetLoadedHrtf` is called. If the dataset's sample rate doesn't match the device, the system automatically resamples the HRIRs using a polyphase resampler.

Sources: [core/hrtf.cpp:812-850](), [core/hrtf.cpp:1034-1060]()

### 2. Coefficient Interpolation
During mixing, the source's relative elevation, azimuth, and distance are used to calculate the specific HRIR to apply. The function `HrtfStore::getCoeffs` performs bilinear interpolation between the four nearest measured points.

```mermaid
flowchart TD
    Input["Input: Elevation, Azimuth, Distance"] --> Field["Find Distance Field"]
    Field --> ElevIdx["CalcEvIndex: Find nearest elevations"]
    ElevIdx --> AzIdx["CalcAzIndex: Find nearest azimuths"]
    AzIdx --> Blend["Bilinear Blend 4 HRIRs"]
    Blend --> Output["Interpolated Coeffs & Delays"]
```
Sources: [core/hrtf.cpp:191-221](), [core/hrtf.cpp:229-280]()

### 3. Real-time Mixing
The interpolated coefficients are applied to the audio stream. OpenAL Soft handles smooth transitions between positions by interpolating the filter coefficients over the duration of the mix buffer to prevent "clicking" artifacts.

## Utilities and Tools

### makemhr
`makemhr` is the primary tool for creating `.mhr` files. It processes raw measurement data (in `.def` or SOFA formats) and performs:
1. **Diffuse-field Equalization**: Removes the common response of the measurement system. [utils/makemhr/makemhr.cpp:29-44]()
2. **Minimum-phase Reconstruction**: Converts HRIRs to minimum-phase to minimize filter length. [utils/makemhr/makemhr.cpp:41-41]()
3. **Delay Calculation**: Uses a spherical head model or dataset onset detection to determine ITD. [utils/makemhr/makemhr.cpp:45-52]()

### SOFA Support
The library supports the **Spatially Oriented Format for Acoustics (SOFA)** through the `mysofa` library. `sofa-info` can be used to inspect SOFA files and verify if they have a compatible measurement grid (e.g., uniform azimuths per elevation).

Sources: [utils/sofa-info.cpp:116-147](), [utils/makemhr/loadsofa.cpp:69-105]()

## Default Dataset
OpenAL Soft includes a default HRTF dataset embedded in the binary via `hrtf_resource.cpp`. This ensures HRTF is available even if no external `.mhr` files are present.

Sources: [core/hrtf_resource.cpp:1-20](), [cmake/bin2h.script.cmake:1-10]()

---

# Page: UHJ Encoding and Decoding

# UHJ Encoding and Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alsoft-modules/hann_window.cppm
- alsoft-modules/phase_shifter.cppm
- common/hann_window.hpp
- common/phase_shifter.hpp
- core/allpass_conv.hpp
- core/encoderbase.hpp
- core/tsmefilter.cpp
- core/tsmefilter.hpp
- core/uhjfilter.cpp
- core/uhjfilter.h
- utils/uhjdecoder.cpp
- utils/uhjencoder.cpp

</details>



This document describes the UHJ (Universal HJ-format) encoding and decoding system implemented in OpenAL Soft. UHJ is a surround sound encoding format that allows encoding multi-channel B-Format Ambisonic audio into stereo-compatible signals, which can be later decoded back to B-Format. For information about Ambisonic rendering, see [Panning and Ambisonics](#3.2).

## UHJ Format Overview

UHJ is a hierarchical stereo-compatible format that encodes spatial audio information:

- 2-channel UHJ (BHJ): Can be played as regular stereo but also decoded to recover horizontal B-Format.
- 3-channel UHJ (THJ): Adds a third channel (T) for improved horizontal reproduction.
- 4-channel UHJ (PHJ): Adds a fourth channel (Q) carrying height information.

The main advantage of UHJ is that the first two channels remain fully compatible with standard stereo playback systems, while containing spatial information that can be extracted when properly decoded.

```mermaid
graph TD
    subgraph "B-Format Input (Ambisonics)"
        BF["B-Format Signals"]
        W["W (Omni)"]
        X["X (Front-Back)"]
        Y["Y (Left-Right)"]
        Z["Z (Up-Down)"]
        BF --> W
        BF --> X
        BF --> Y
        BF --> Z
    end

    subgraph "UHJ Format"
        UHJ["UHJ Signals"]
        L["Left"]
        R["Right"]
        T["T (Third Channel)"]
        Q["Q (Fourth Channel)"]
        UHJ --> L
        UHJ --> R
        UHJ --> T
        UHJ --> Q
    end

    subgraph "Applications"
        ST["Stereo Playback"]
        BFD["B-Format Decoding"]
        AMB["Ambisonic Rendering"]
    end

    W --> Encoder["UhjEncoder / UhjEncoderIIR"]
    X --> Encoder
    Y --> Encoder
    Z --> Encoder
    
    Encoder --> L
    Encoder --> R
    Encoder --> T
    Encoder --> Q
    
    L --> ST
    R --> ST
    
    L --> Decoder["UhjDecoder / UhjDecoderIIR"]
    R --> Decoder
    T --> Decoder
    Q --> Decoder
    
    Decoder --> W2["W"]
    Decoder --> X2["X"]
    Decoder --> Y2["Y"]
    Decoder --> Z2["Z"]
    
    W2 --> BFD
    X2 --> BFD
    Y2 --> BFD
    Z2 --> BFD
    
    BFD --> AMB
```

Sources: [core/uhjfilter.h:16-158](), [core/uhjfilter.cpp:24-44](), [utils/uhjencoder.cpp:101-113](), [utils/uhjdecoder.cpp:132-145]()

## UHJ Encoding Process

### Mathematical Foundation

UHJ encoding transforms B-Format signals (traditionally FuMa, but OpenAL Soft handles N3D scaling adjustments internally) into UHJ channels. The implementation in `core/uhjfilter.cpp` accounts for N3D input scaling by scaling X/Y/Z coefficients by `sqrt(2/3)` [core/uhjfilter.cpp:41-43]().

The base equations for N3D input are:
```
S = 0.4698463*W + 0.0757602682546*X
D = j(-0.17101005*W + 0.208149636675*X) + 0.267586995182*Y

Left = S + D
Right = S - D
T = j(-0.1432*W + 0.5317025735*X) - 0.57735026919*Y
Q = 0.797880458882*Z
```
Where `j` represents a wide-band +90 degree phase shift [core/uhjfilter.cpp:68-76]().

```mermaid
graph LR
    subgraph "B-Format Input (N3D)"
        W["W"]
        X["X"]
        Y["Y"]
        Z["Z"]
    end

    subgraph "Intermediate Signals"
        S["S = 0.4698463*W + 0.0757602682546*X"]
        jWX["j(-0.17101005*W + 0.208149636675*X)"]
        D["D = jWX + 0.267586995182*Y"]
        jWX2["j(-0.1432*W + 0.5317025735*X)"]
        T["T = jWX2 - 0.57735026919*Y"]
        Q["Q = 0.797880458882*Z"]
    end

    subgraph "UHJ Output"
        L["Left = S + D"]
        R["Right = S - D"]
        TO["T (3-channel)"]
        QO["Q (4-channel)"]
    end

    W --> S
    X --> S
    W --> jWX
    X --> jWX
    jWX --> D
    Y --> D
    W --> jWX2
    X --> jWX2
    jWX2 --> T
    Y --> T
    Z --> Q

    S --> L
    D --> L
    S --> R
    D --> R
    T --> TO
    Q --> QO
```

Sources: [core/uhjfilter.cpp:67-80](), [utils/uhjencoder.cpp:101-113]()

### Implementation Variants

OpenAL Soft provides two different UHJ encoder implementations:

1.  **FIR-based Encoder** (`UhjEncoder<N>`): Uses segmented FFT convolution for accurate phase shifting [core/uhjfilter.cpp:83-171]().
2.  **IIR-based Encoder** (`UhjEncoderIIR`): Uses cascaded all-pass IIR filters (`AllPassFilter`) for phase shifting, offering lower latency [core/uhjfilter.h:73-103]().

The quality is controlled by the `UhjEncodeQuality` global setting, which selects between IIR, FIR256, and FIR512 [core/uhjfilter.h:16-24]().

Sources: [core/uhjfilter.h:27-103](), [core/uhjfilter.cpp:83-321]()

## UHJ Decoding Process

### Mathematical Foundation

UHJ decoding transforms UHJ signals back to B-Format. The implementation in `core/uhjfilter.cpp` outputs N3D scaled B-Format, requiring the X/Y/Z coefficients to be scaled up by `sqrt(3/2)` [core/uhjfilter.cpp:42-43]().

The decoding logic follows:
```
S = Left + Right
D = Left - Right

W = 0.981532*S + 0.197484*j(0.828331*D + 0.767820*T)
X = 0.418496*S - j(0.828331*D + 0.767820*T)
Y = 0.795968*D - 0.676392*T + j(0.186633*S)
Z = 1.023332*Q
```
Sources: [utils/uhjdecoder.cpp:136-145](), [core/uhjfilter.cpp:389-401]()

### Implementation Variants

Similar to encoding, the decoder has FIR and IIR variants:
-   **FIR-based Decoder** (`UhjDecoder<N>`): Uses `sInputPadding` (N/2) to handle filter delay [core/uhjfilter.h:106-133]().
-   **IIR-based Decoder** (`UhjDecoderIIR`): Uses `AllPassFilter` chains (`mFilter1S`, `mFilter2DT`, etc.) [core/uhjfilter.h:135-158]().

### Super Stereo Decoding
Super Stereo (`UhjStereoDecoder`) is a technique to expand a standard stereo signal into B-Format by applying UHJ-like phase shifting and width control [core/uhjfilter.h:160-205](). It uses a `mCurrentWidth` parameter to control the spread of the decoded soundstage [core/uhjfilter.h:165]().

Sources: [core/uhjfilter.h:106-236](), [core/uhjfilter.cpp:402-717]()

## Technical Implementation Details

### Phase Shifting Implementation

The critical component is the wide-band +90 degree phase shift (`j`).

1.  **FIR Phase Shifter**: The `PhaseShifterT<N>` class implements this using a windowed FIR filter approximating the Hilbert transform [common/phase_shifter.hpp:29-30](). It calculates coefficients using a Blackman-Nuttall window [common/phase_shifter.hpp:70-84](). The implementation is SIMD-optimized for NEON and SSE [common/phase_shifter.hpp:87-176]().
2.  **Segmented FFT Convolution**: `SegmentedFilter<FilterSize>` breaks the impulse response into segments (e.g., 128 samples) and uses `PFFFT` for frequency-domain multiplication [core/allpass_conv.hpp:18-41](). This is used by `UhjEncoder<N>` to perform the `j` shift [core/uhjfilter.cpp:136-161]().

```mermaid
graph TD
    subgraph "Phase Shifting Entities"
        PST["PhaseShifterT<N>"]
        SF["SegmentedFilter<N>"]
        APF["AllPassFilter (IIR)"]
    end

    subgraph "Code Logic"
        SIMD["SIMD (SSE/NEON)"]
        FFT["PFFFT (FFT/IFFT)"]
        IIR_MATH["Biquad/All-pass Math"]
    end

    PST --> SIMD
    SF --> FFT
    APF --> IIR_MATH
```

Sources: [common/phase_shifter.hpp:29-176](), [core/allpass_conv.hpp:18-104](), [core/uhjfilter.cpp:136-161]()

### TSME (Tetraphonic Surround Matrix-Encoded)
The `TsmeEncoder` and `TsmeStereoDecoder` classes provide an alternative matrix encoding for tetraphonic surround [core/tsmefilter.hpp:27-152](). It follows a similar structure to UHJ but uses different coefficients and intermediate signals (Flt, Frt, Blt, Brt) to encode height and surround information into a stereo-compatible stream [core/tsmefilter.cpp:25-39]().

Sources: [core/tsmefilter.hpp:27-152](), [core/tsmefilter.cpp:25-82]()

## Utility Programs

OpenAL Soft includes command-line utilities for offline UHJ processing:

1.  **uhjencoder**: Encodes B-Format or multi-channel audio into UHJ. It supports 2, 3, or 4 channel output [utils/uhjencoder.cpp:94-113]().
2.  **uhjdecoder**: Decodes 2-channel UHJ audio files back into B-Format [utils/uhjdecoder.cpp:123-127](). It uses a `PhaseShifterT` with a fixed filter delay of 1024 samples for high-quality offline decoding [utils/uhjdecoder.cpp:110-129]().

Sources: [utils/uhjencoder.cpp](), [utils/uhjdecoder.cpp]()

## Integration with Post-Processing

UHJ encoding and decoding are integrated into the device rendering pipeline. When a device is configured for UHJ output, the mixer applies the encoder as a final step before outputting to the backend. Conversely, UHJ-encoded buffers can be decoded during the source mixing stage if the source is identified as UHJ.

The `UhjQualityType` enum defines the available processing paths:
- `IIR`: Low latency, recursive filters.
- `FIR256`: Medium latency, 256-point FIR.
- `FIR512`: High latency, 512-point FIR.

Sources: [core/uhjfilter.h:16-24](), [core/uhjfilter.cpp:83-103]()

---

# Page: Effects System

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/auxeffectslot.cpp
- al/auxeffectslot.h
- al/eax/effect.h
- al/effects/autowah.cpp
- al/effects/chorus.cpp
- al/effects/compressor.cpp
- al/effects/convolution.cpp
- al/effects/dedicated.cpp
- al/effects/distortion.cpp
- al/effects/echo.cpp
- al/effects/equalizer.cpp
- al/effects/fshifter.cpp
- al/effects/modulator.cpp
- al/effects/pshifter.cpp
- al/effects/reverb.cpp
- al/effects/vmorpher.cpp
- alc/effects/autowah.cpp
- alc/effects/base.h
- alc/effects/chorus.cpp
- alc/effects/compressor.cpp
- alc/effects/dedicated.cpp
- alc/effects/distortion.cpp
- alc/effects/echo.cpp
- alc/effects/equalizer.cpp
- alc/effects/fshifter.cpp
- alc/effects/modulator.cpp
- alc/effects/pshifter.cpp
- alc/effects/reverb.cpp
- alc/effects/vmorpher.cpp
- core/effects/base.h
- core/effectslot.cpp
- core/effectslot.h
- include/AL/efx-presets.h

</details>



This document explains the audio effects system in OpenAL Soft, which enables audio processing like reverb, chorus, and modulation. It covers the architecture of the effects system, the available effect types, and how they process audio data.

## Overview

The OpenAL Soft effects system provides a framework for applying various audio transformations to sound sources. Effects can be applied to individual sound sources or to groups of sounds through auxiliary effect slots. The system implements a wide range of audio effects from basic echo and distortion to complex 3D reverb simulation.

The effects system integrates with the overall audio processing pipeline and the mixer system to provide high-quality spatial audio effects.

## Effect System Architecture

The effects system follows a consistent architecture across all effect types, with a base effect class and specialized implementations for each effect.

```mermaid
classDiagram
    class EffectState {
      <<abstract>>
      +deviceUpdate(device, buffer)*
      +update(context, slot, props, target)*
      +process(samplesToDo, samplesIn, samplesOut)*
      #mOutTarget FloatBufferLine*
    }
    
    class EffectStateFactory {
      <<abstract>>
      +create()* EffectState
    }
    
    class ReverbState {
      -mSampleBuffer vector~float~
      -mPipelines array~ReverbPipeline,2~
      -mOffset size_t
      -mTempSamples array~ReverbUpdateLine,NUM_LINES~
      +deviceUpdate(device, buffer)
      +update(context, slot, props, target)
      +process(samplesToDo, samplesIn, samplesOut)
    }
    
    class ChorusState {
      -mDelayBuffers vector~float~
      -mOffset uint
      -mLfoOffset uint
      -mModDelays array~array~uint,256~,2~
      +deviceUpdate(device, buffer)
      +update(context, slot, props, target)
      +process(samplesToDo, samplesIn, samplesOut)
    }
    
    EffectState <|-- ReverbState
    EffectState <|-- ChorusState
    EffectState <|-- PshifterState
    EffectState <|-- FshifterState
    EffectState <|-- VmorpherState
    EffectState <|-- ModulatorState
    EffectState <|-- DistortionState
    EffectState <|-- DedicatedState
    EffectState <|-- EqualizerState
    EffectState <|-- AutowahState
    EffectState <|-- CompressorState
    EffectState <|-- EchoState
    EffectState <|-- ConvolutionState
    
    EffectStateFactory ..> EffectState : creates
```
Sources: [alc/effects/base.h:38-54](), [alc/effects/reverb.cpp:487-545](), [alc/effects/chorus.cpp:79-133](), [alc/effects/pshifter.cpp:85-133]()

### Effect State Interface

All effects implement the `EffectState` interface, defined in `alc/effects/base.h`. This interface decouples the high-level OpenAL effect properties from the low-level rendering logic.

1.  **deviceUpdate**: Called when device parameters (like sample rate or Ambisonic order) change. It is used to resize internal buffers and recompute frequency-dependent constants. [alc/effects/reverb.cpp:599-681]()
2.  **update**: Updates effect parameters based on the current `EffectProps` stored in the `EffectSlot`. This is where panning gains and filter coefficients are typically calculated. [alc/effects/reverb.cpp:683-793]()
3.  **process**: The hot-path function that performs the actual DSP. It takes a span of input samples and writes to a span of output samples. [alc/effects/reverb.cpp:795-888]()

### Effect Slot and Property Management

The `al::EffectSlot` class (defined in `al/auxeffectslot.h`) manages the lifecycle of an effect instance. It acts as the bridge between the public AL API and the internal `EffectState`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AES["al::EffectSlot (al/auxeffectslot.h)"]
        EP["EffectProps (core/effects/base.h)"]
        ESB["EffectSlotBase (core/effectslot.h)"]
        EST["EffectState (alc/effects/base.h)"]
        ESF["EffectStateFactory (alc/effects/base.h)"]
    end

    subgraph "Natural Language Space"
        API["AL API Thread"]
        MIX["Mixer Thread"]
    end

    API -->|alAuxiliaryEffectSloti| AES
    AES -->|initEffect| ESF
    ESF -->|create| EST
    AES -->|updateProps| EP
    EP -->|Applied in| EST
    MIX -->|Voice::mix| ESB
    ESB -->|calls| EST
```
Sources: [al/auxeffectslot.h:51-76](), [al/auxeffectslot.cpp:82-104](), [core/effectslot.h:42-75]()

When an application sets an effect on a slot, `getFactoryByType` is called to retrieve the appropriate `EffectStateFactory`. [al/auxeffectslot.cpp:82-104]() The slot then maintains an `EffectProps` variant containing the specific parameters (e.g., `ReverbProps`, `ChorusProps`). [al/auxeffectslot.h:58-63]()

## EFX Extension and Property Translation

OpenAL Soft supports the **EFX (Effects Extension)** for managing effect properties. It also includes an extensive **EAX (Environmental Audio Extensions)** compatibility layer.

*   **Property Translation**: Effect properties are stored in a `std::variant` called `EffectProps`. [core/effects/base.h:176-191]()
*   **EAX Committer**: For EAX compatibility, specialized committer classes (e.g., `EaxReverbCommitter`) translate EAX-specific structures into the internal `EffectProps` format. [al/eax/effect.h:56-117]()
*   **Dirty Flags**: The system uses a `mPropsDirty` flag to signal when the API thread has modified parameters that the mixer thread needs to synchronize. [al/auxeffectslot.h:66-66]()

## Available Effects Detail

### Reverb (Standard and EAX)
The reverb engine is a sophisticated Ambisonic-based processor. It uses a tetrahedral A-Format array of discrete signals for internal processing to maintain spatial characteristics. [alc/effects/reverb.cpp:88-94]()
*   **Early Reflections**: Uses a series of taps and all-pass filters to simulate initial room response. [alc/effects/reverb.cpp:182-184]()
*   **Late Reverb**: Uses a feedback delay network (FDN) with modulation to simulate dense decay. [alc/effects/reverb.cpp:447-485]()

### Pitch and Frequency Shifters
*   **Pitch Shifter**: Implements an FFT-based phase vocoder (based on Stephan Bernsee's algorithm). It uses a Hann window and STFT (Short-Time Fourier Transform) with an oversampling factor of 8. [alc/effects/pshifter.cpp:67-77]()
*   **Frequency Shifter**: Uses a Hilbert transform to shift frequencies linearly. It processes signals through an analytic filter bank. [alc/effects/fshifter.cpp:84-91]()

### Modulation Effects
*   **Chorus/Flanger**: Utilizes LFO-modulated delay lines. Supported waveforms include Sinusoid and Triangle. [alc/effects/chorus.cpp:39-47]()
*   **Modulator**: Provides Ring Modulation using Sine, Sawtooth, or Square waves. [alc/effects/modulator.cpp:50-70]()
*   **Vmorpher**: A vocal morpher that applies formant filters (simulating vowels like A, E, I, O, U) using state-variable filters. [alc/effects/vmorpher.cpp:98-145]()

### Dynamic and Spectral Effects
*   **Compressor**: Implements an AGC (Automatic Gain Control) style compressor. [al/auxeffectslot.cpp:90-90]()
*   **Equalizer**: A multi-band parametric equalizer. [al/auxeffectslot.cpp:95-95]()
*   **Autowah**: An envelope-following resonant filter. [al/auxeffectslot.cpp:89-89]()

## Data Flow: From Source to Effect

Audio data flows from a `Voice` into one or more `EffectSlot` objects.

```mermaid
flowchart LR
    Source["al::Source"] -->|Send| Slot["al::EffectSlot"]
    Slot -->|Wet Buffer| State["EffectState::process"]
    State -->|Apply DSP| Temp["Internal Temp Buffers"]
    Temp -->|Mix Out| Target["Device Output / Next Slot"]
```
Sources: [core/effectslot.h:42-75](), [alc/effects/reverb.cpp:795-805]()

1.  **Input**: The mixer populates the input buffer lines for the effect slot.
2.  **DSP**: `EffectState::process` is called. For Ambisonic effects, the input is often converted from B-Format to A-Format (tetrahedral) for processing and then back to B-Format for output. [alc/effects/reverb.cpp:88-120]()
3.  **Output**: The resulting samples are accumulated into the `mOutTarget` buffer, which points to either the main device buffer or another auxiliary slot (for effect chaining). [alc/effects/base.h:53-53]()

Sources: [alc/effects/base.h](), [alc/effects/reverb.cpp](), [al/auxeffectslot.cpp](), [al/auxeffectslot.h](), [core/effects/base.h](), [core/effectslot.h](), [alc/effects/pshifter.cpp](), [alc/effects/fshifter.cpp](), [alc/effects/chorus.cpp](), [alc/effects/modulator.cpp](), [alc/effects/vmorpher.cpp](), [al/eax/effect.h]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- alc/backends/base.cpp
- alc/backends/base.h
- appveyor.yml
- config.h.in

</details>



The Backend System in OpenAL Soft provides the interface between the audio API and platform-specific audio implementations. It manages device enumeration, playback, and capture across different operating systems and audio subsystems. This page explains the architecture of the backend system, how different backends are implemented, and how they interact with the core parts of OpenAL Soft.

For information about the audio processing pipeline that uses these backends, see [Audio Processing Pipeline](#2.3).

## Architecture Overview

The backend system uses an abstraction layer that allows OpenAL Soft to work with different audio APIs across various platforms. The architecture follows a factory pattern that creates appropriate backend instances based on the platform and available audio subsystems.

**Diagram: Backend System Class Structure**
```mermaid
classDiagram
    class BackendBase {
        <<abstract>>
        +DeviceBase* mDevice
        +string mDeviceName
        +open(string_view name)
        +reset()
        +start()
        +stop()
        +captureSamples(span outbuffer)
        +availableSamples()
        +getClockLatency()
        +setDefaultChannelOrder()
        +setDefaultWFXChannelOrder()
    }
    
    class BackendFactory {
        <<abstract>>
        +init()
        +querySupport(BackendType)
        +queryEventSupport(EventType, BackendType)
        +enumerate(BackendType)
        +createBackend(DeviceBase*, BackendType)
    }
    
    class PlatformBackends {
        WASAPI
        CoreAudio
        PulseAudio
        ALSA
        JACK
        OSS
        DirectSound
        WinMM
        OpenSL
        Wave
        SndIO
        PortAudio
        Solaris
        SDL2/3
        Oboe
        PipeWire
    }
    
    BackendFactory ..> BackendBase : creates
    PlatformBackends --|> BackendBase : implements
    
    class DeviceBase {
        +BackendBase* Backend
    }
    
    BackendBase --> DeviceBase : references
    DeviceBase --> BackendBase : owns
```

Sources: [alc/backends/base.h:25-95](), [alc/backends/base.cpp:23-53]()

## Backend Base Interface

The `BackendBase` class defines the interface that all backend implementations must follow. This abstract base class contains methods for device management, playback control, and audio data handling.

**Diagram: BackendBase Interface**
```mermaid
classDiagram
    class BackendBase {
        <<abstract>>
        +DeviceBase* mDevice
        +string mDeviceName
        +open(string_view name)*
        +reset()
        +start()*
        +stop()*
        +captureSamples(span outbuffer)
        +availableSamples()
        +getClockLatency()
    }
    
    class ClockLatency {
        +nanoseconds ClockTime
        +nanoseconds Latency
    }
    
    BackendBase ..> ClockLatency : returns
    
    note for BackendBase "* = pure virtual method"
```

Sources: [alc/backends/base.h:25-54]()

The `BackendBase` interface includes the following key methods:

- **open()**: Opens a device with the specified name [alc/backends/base.h:26-26]().
- **reset()**: Resets and reconfigures the device with new parameters [alc/backends/base.h:28-28]().
- **start()**: Starts playback or capture [alc/backends/base.h:29-29]().
- **stop()**: Stops playback or capture [alc/backends/base.h:30-30]().
- **captureSamples()**: Retrieves captured audio samples [alc/backends/base.h:32-32]().
- **availableSamples()**: Returns the number of available samples for capture [alc/backends/base.h:33-33]().
- **getClockLatency()**: Returns timing information for the device, approximating latency based on buffer and update sizes [alc/backends/base.cpp:32-51]().

Each method is implemented differently depending on the backend's specific audio API. The `BackendBase` class also includes helper methods for setting default channel orders for standard or `WaveFormatEx` layouts [alc/backends/base.cpp:53-198]().

## Backend Factory System

The `BackendFactory` class is responsible for creating appropriate backend instances. It defines an interface for initializing backends, querying device support, and enumerating available devices.

**Diagram: Backend Factory Interface**
```mermaid
classDiagram
    class BackendFactory {
        <<abstract>>
        +init()*
        +querySupport(BackendType)*
        +queryEventSupport(EventType, BackendType)
        +enumerate(BackendType)*
        +createBackend(DeviceBase*, BackendType)*
    }
    
    class BackendType {
        <<enumeration>>
        Playback
        Capture
    }
    
    BackendFactory ..> BackendType : uses
    BackendFactory ..> BackendBase : creates
    
    note for BackendFactory "* = pure virtual method"
```

Sources: [alc/backends/base.h:75-95]()

Each backend implementation typically provides its own factory implementation that knows how to create instances of the specific backend.

## Sub-Topic Overview

The backend system is divided into several platform-specific and architectural groups. For detailed technical information, see the following child pages:

- **[Backend Architecture](#4.1)**: Detailed look at `BackendBase`, `BackendFactory`, the mixer thread lifecycle, and the null/loopback/wave backends.
- **[Windows Backends](#4.2)**: Covers WASAPI (including spatial audio), DirectSound, and WinMM.
- **[Linux/Unix Backends](#4.3)**: Covers PipeWire, PulseAudio, ALSA, JACK, OSS, SndIO, Solaris, and PortAudio.
- **[macOS and Mobile Backends](#4.4)**: Covers CoreAudio (macOS/iOS), OpenSL ES/Oboe (Android), and SDL cross-platform backends.
- **[OpenAL Router](#4.5)**: Explains the Windows router system for switching between different OpenAL implementations.

## Error Handling

The backend system uses a custom exception class `al::backend_exception` for error handling. This class is derived from `al::base_exception` and includes specific error codes for device or memory failures.

**Diagram: Backend Exception Hierarchy**
```mermaid
classDiagram
    class "al::base_exception" {
        +string mMessage
        +char* what()
    }
    
    class "al::backend_exception" {
        +backend_error mErrorCode
        +backend_error errorCode()
    }
    
    "al::base_exception" <|-- "al::backend_exception"
    
    class "backend_error" {
        <<enumeration>>
        NoDevice
        DeviceError
        OutOfMemory
    }
    
    "al::backend_exception" --> "backend_error" : uses
```

Sources: [alc/backends/base.h:96-124](), [alc/backends/base.cpp:16-20]()

## Integration with the Core System

The backend system integrates with the core OpenAL Soft system primarily through the `DeviceBase` class. The backend is responsible for providing the clock time and latency used by the core mixer to synchronize audio updates.

**Diagram: Backend Integration with Core System**
```mermaid
flowchart TD
    Application["Application"] -->|"Uses"| ALContext["AL Context"]
    ALContext -->|"Contains"| Device["DeviceBase"]
    Device -->|"Contains"| Backend["BackendBase"]
    
    Backend -->|"Uses"| PlatformAPI["Platform Audio API"]
    PlatformAPI -->|"Accesses"| Hardware["Audio Hardware"]
    
    Device -->|"renderSamples()"| Backend
    Backend -->|"mDevice->"| Device
```

Sources: [alc/backends/base.h:37-38](), [alc/backends/base.cpp:32-51]()

The key integration points are:
1. **Device Ownership**: The `DeviceBase` owns its `BackendBase` instance.
2. **Audio Rendering**: The backend calls `mDevice->renderSamples()` to get processed audio data from the core mixer.
3. **Clock Synchronization**: `BackendBase::getClockLatency()` uses `mDevice->getClockTime()` and `mDevice->waitForMix()` to provide accurate timing to the API layer [alc/backends/base.cpp:38-41]().

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/backends/base.cpp
- alc/backends/base.h
- alc/backends/null.cpp
- alc/backends/oss.cpp
- alc/backends/portaudio.cpp
- alc/backends/sndio.cpp
- alc/backends/solaris.cpp
- alc/backends/wave.cpp
- common/dynload.cpp
- common/dynload.h

</details>



The backend architecture in OpenAL Soft forms the critical boundary between audio processing and hardware output. This system is responsible for delivering processed audio data to the underlying platform-specific audio APIs, providing a uniform interface for the rest of OpenAL Soft while handling the diverse requirements of different operating systems and audio APIs.

For specific implementations of backends for various platforms, see [Windows Backends](#4.2), [Linux/Unix Backends](#4.3), and [macOS and Mobile Backends](#4.4).

## Overview of the Backend System

The OpenAL Soft backend system provides a platform-independent interface to various audio output and capture systems. It isolates the core audio processing from platform-specific details, enabling the same audio processing pipeline to work across different platforms.

```mermaid
graph TD
    Core["OpenAL Core Processing"] --> |"Processed Audio"| Backend["BackendBase Interface"]
    Backend --> |"Platform Selection"| BackendFactory["BackendFactory Interface"]
    BackendFactory --> |"Creates"| SpecificBackend["Platform-Specific Backend"]
    SpecificBackend --> |"Audio Output"| Hardware["Audio Hardware"]
    
    subgraph "Backend System"
        Backend
        BackendFactory
        SpecificBackend
    end
    
    Config["Configuration"] --> |"Influences"| BackendFactory
```

Sources: [alc/backends/base.h:25-54](), [alc/backends/base.h:75-95]()

## Backend Interface Design

OpenAL Soft defines a common interface for all backends through the `BackendBase` class. This abstract class specifies the operations that all backends must implement, allowing the core system to interact with different audio hardware through a consistent interface.

```mermaid
classDiagram
    class BackendBase {
        +DeviceBase* mDevice
        +std::string mDeviceName
        +virtual void open(std::string_view name)
        +virtual bool reset()
        +virtual void start()
        +virtual void stop()
        +virtual void captureSamples(std::span~std_byte~ outbuffer)
        +virtual size_t availableSamples()
        +virtual ClockLatency getClockLatency()
        #setDefaultChannelOrder()
        #setDefaultWFXChannelOrder()
    }
    
    class BackendFactory {
        +virtual bool init()
        +virtual bool querySupport(BackendType type)
        +virtual EventSupport queryEventSupport(EventType, BackendType)
        +virtual std::vector~std_string~ enumerate(BackendType type)
        +virtual BackendPtr createBackend(DeviceBase* device, BackendType type)
    }
    
    class PlatformBackend {
        +open(std::string_view name)
        +reset()
        +start()
        +stop()
        +mixerProc()
    }
    
    BackendBase <|-- PlatformBackend
    BackendFactory ..> BackendBase : creates
    BackendFactory ..> PlatformBackend : creates
```

Sources: [alc/backends/base.h:25-54](), [alc/backends/base.h:75-95]()

### Key Backend Methods

The `BackendBase` class defines several key methods that backends must implement:

1.  **Device Opening**: `open(std::string_view name)` - Opens a specific audio device by name.
2.  **Device Control**: `reset()`, `start()`, `stop()` - Controls the audio device state and format negotiation.
3.  **Capture Support**: `captureSamples()`, `availableSamples()` - For audio capture functionality.
4.  **Timing Information**: `getClockLatency()` - Provides timing and latency information.

The base implementation provides default behaviors for some methods, such as `reset()` which by default throws an exception [alc/backends/base.cpp:23-24](), and `captureSamples()`/`availableSamples()` which have no-op implementations [alc/backends/base.cpp:26-30]().

Sources: [alc/backends/base.h:25-38](), [alc/backends/base.cpp:23-51]()

## Mixer Thread Lifecycle

Most backends implement a dedicated mixer thread (often named `mixerProc`) to pull samples from the core renderer and push them to the hardware.

### Thread Management Pattern
Backends like `WaveBackend`, `SndioPlayback`, and `NullBackend` use a standard lifecycle:
1.  **Start**: `start()` creates a `std::thread` and sets a `mKillNow` atomic to `false` [alc/backends/null.cpp:120-130]().
2.  **Execution**: The `mixerProc` runs in a loop while `!mKillNow` and the device is connected [alc/backends/wave.cpp:163-165]().
3.  **Rendering**: Inside the loop, `mDevice->renderSamples()` is called to generate the next block of audio [alc/backends/wave.cpp:178-178]().
4.  **Stop**: `stop()` sets `mKillNow` to `true` and joins the thread [alc/backends/null.cpp:132-137]().

### Real-Time Priority
Backends typically call `SetRTPriority()` and `althrd_setname()` at the start of the mixer thread to ensure low-latency processing and easier debugging [alc/backends/sndio.cpp:94-95](), [alc/backends/null.cpp:64-65]().

Sources: [alc/backends/wave.cpp:152-208](), [alc/backends/sndio.cpp:89-116](), [alc/backends/null.cpp:60-100]()

## Backend Factory and Selection System

The `BackendFactory` class serves as a factory for creating backend instances. It handles backend initialization, capability queries, and device enumeration.

```mermaid
graph TD
    Initialize["Initialize Audio System"] --> |"Init"| Factory["BackendFactory::init()"]
    Factory --> |"Query Support"| Query["BackendFactory::querySupport()"]
    Query --> |"If supported"| Enumerate["BackendFactory::enumerate()"]
    Enumerate --> |"List of devices"| Select["Select Device"]
    Select --> |"Create Backend"| CreateBackend["BackendFactory::createBackend()"]
    CreateBackend --> |"Open Device"| Open["BackendBase::open()"]
    
    subgraph "Backend Selection Flow"
        Factory
        Query
        Enumerate
        Select
        CreateBackend
        Open
    end
```

Sources: [alc/backends/base.h:75-95]()

### Backend Selection Process

The backend selection process typically follows these steps:

1.  Each available `BackendFactory` is initialized via its `init()` method.
2.  The system queries each factory to determine if it supports the desired backend type (playback or capture).
3.  The supported backends are used to enumerate available devices.
4.  Based on configuration and available devices, a specific backend is selected.
5.  The selected `BackendFactory` creates a backend instance for the device.
6.  The backend is opened with a specific device name.

Sources: [alc/backends/base.h:75-95]()

## Dynamic Library Loading

Many backends (like PortAudio or OSS) support dynamic loading to avoid hard dependencies on libraries that might not be present at runtime. This is handled via the `dynload.h` utility.

| Function | Description |
| :--- | :--- |
| `LoadLib(name)` | Loads a dynamic library (`.dll`, `.so`) and returns a handle [common/dynload.cpp:15-31](). |
| `GetSymbol(handle, name)` | Retrieves a function pointer from the loaded library [common/dynload.cpp:36-55](). |
| `CloseLib(handle)` | Unloads the library [common/dynload.cpp:33-34](). |

The `PortAudio` backend demonstrates this pattern by defining function pointers for all `Pa_*` functions and assigning them via `GetSymbol` during initialization [alc/backends/portaudio.cpp:46-77]().

Sources: [common/dynload.h:17-21](), [alc/backends/portaudio.cpp:46-77]()

## Core Utility Backends

OpenAL Soft includes several "utility" backends that serve testing or specific output needs:

### Null Backend
The `NullBackend` acts as a timing-only device. It runs a mixer thread that calls `renderSamples` but discards the output, effectively simulating the passage of time based on the sample rate [alc/backends/null.cpp:45-100]().

### Wave File Writer
The `WaveBackend` writes the mixed audio data directly to a `.wav` or `.caf` file. It handles byte-swapping for little-endian output on big-endian systems and manages the RIFF header updates upon stopping [alc/backends/wave.cpp:128-148](), [alc/backends/wave.cpp:181-202]().

### Loopback Backend
While not explicitly detailed in the provided files, the loopback backend allows applications to pull the rendered samples back into their own memory space rather than sending them to hardware.

Sources: [alc/backends/null.cpp:45-100](), [alc/backends/wave.cpp:128-208]()

## Backend Channel and Format Management

The backend system is responsible for mapping OpenAL's internal channel configurations to the format expected by the underlying audio API. The `BackendBase` class provides helper methods for setting default channel orders:

1.  **`setDefaultChannelOrder()`**: Sets the default channel order used by most non-WaveFormatEx-based APIs (e.g., OSS, Solaris) [alc/backends/base.cpp:146-193]().
2.  **`setDefaultWFXChannelOrder()`**: Sets the default channel order used by WaveFormatEx (Windows standard format) [alc/backends/base.cpp:53-144]().

```mermaid
graph LR
    subgraph "Channel Format Management"
        DevFmt["Device Format<br>(DevFmtChannels)"] --> |"Format Selection"| FormatHandler["Format Handling"]
        FormatHandler --> |"Windows API"| WFX["setDefaultWFXChannelOrder()"]
        FormatHandler --> |"Other APIs"| Default["setDefaultChannelOrder()"]
    end
    
    WFX --> |"Maps to"| WFXChannel["Windows Channel Layout"]
    Default --> |"Maps to"| APIChannel["API-specific Channel Layout"]
```

Sources: [alc/backends/base.cpp:53-193]()

The channel mapping process handles various configurations including Mono, Stereo, Quad, 5.1, 7.1, and even 7.1.4 (with height channels) [alc/backends/base.cpp:99-112]().

## Clock and Latency Handling

Backends provide timing information through the `getClockLatency()` method, which returns both a clock time and a latency value.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Core as "OpenAL Core"
    participant Backend as "BackendBase"
    participant Device as "DeviceBase"
    
    App->>Core: Request timing info
    Core->>Backend: getClockLatency()
    Backend->>Device: waitForMix()
    Backend->>Device: getClockTime()
    Backend->>Backend: Calculate Latency (BufferSize - UpdateSize)
    Backend->>Core: ClockLatency {ClockTime, Latency}
    Core->>App: Timing information
```

Sources: [alc/backends/base.h:20-23](), [alc/backends/base.cpp:32-51](), [alc/backends/base.h:66-72]()

The helper function `GetClockLatency()` combines the backend's reported latency with any `FixedLatency` from the device's post-processing pipeline [alc/backends/base.h:66-72]().

---

# Page: Windows Backends

# Windows Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/backends/coreaudio.cpp
- alc/backends/coreaudio.h
- alc/backends/dsound.cpp
- alc/backends/opensl.cpp
- alc/backends/pulseaudio.h
- alc/backends/wasapi.cpp
- alc/backends/wasapi.h
- alc/backends/winmm.cpp

</details>



This page documents the audio backends specifically for Windows platforms in OpenAL Soft. These backends provide the interface between OpenAL Soft's core audio processing and the various Windows-specific audio APIs. For information about backend architecture in general, see [Backend Architecture](#4.1).

## Overview of Windows Backends

OpenAL Soft offers three backend implementations for Windows platforms, each utilizing a different Windows audio API:

1.  **WASAPI** (Windows Audio Session API) - The modern, recommended backend for Windows Vista and later. It supports advanced features like Spatial Audio and exclusive mode.
2.  **DirectSound** - Legacy backend for compatibility with older systems.
3.  **WinMM** - Oldest backend based on the Windows Multimedia API, used as a maximum-compatibility fallback.

```mermaid
flowchart TD
    subgraph "Application Space"
        APP["OpenAL Application"]
    end

    subgraph "OpenAL Soft Core"
        CORE["alcOpenDevice()"]
        FACTORY["BackendFactory"]
    end

    subgraph "Windows Backends"
        WASAPI["WasapiPlayback"]
        DSOUND["DSoundPlayback"]
        WINMM["WinMMPlayback"]
    end

    APP --> CORE
    CORE --> FACTORY
    FACTORY -->|"Primary"| WASAPI
    FACTORY -->|"Secondary"| DSOUND
    FACTORY -->|"Fallback"| WINMM

    WASAPI -->|"MMDeviceAPI / AudioClient"| OS["Windows Audio Engine"]
    DSOUND -->|"dsound.dll"| OS
    WINMM -->|"winmm.dll"| OS
```
Sources: [alc/backends/wasapi.cpp:110-157](), [alc/backends/dsound.cpp:158-177](), [alc/backends/winmm.cpp:124-152]()

---

## WASAPI Backend

The WASAPI backend is the most sophisticated Windows implementation. It uses the COM-based `IMMDevice` and `IAudioClient` interfaces.

### Proxy Thread Architecture
A key feature of the WASAPI backend is its use of a proxy thread for COM operations. Because WASAPI's `IAudioClient` often requires COM to be initialized in a specific apartment state (MTA or STA), OpenAL Soft uses a dedicated thread to handle device activation and lifecycle management to avoid blocking the main API thread.

### Spatial Audio and Format Negotiation
WASAPI supports "Spatial Audio" (Microsoft Spatial Sound) through the `ISpatialAudioClient` interface [alc/backends/wasapi.cpp:36](). When enabled, it allows the mixer to output to dynamic audio objects rather than fixed channel beds.

For standard audio, the backend negotiates formats using `IAudioClient::IsFormatSupported`. It prioritizes `WAVEFORMATEXTENSIBLE` to support high bit-depths and multi-channel layouts [alc/backends/wasapi.cpp:39-46]().

### WASAPI Data Flow
```mermaid
sequenceDiagram
    participant M as Mixer Thread
    participant B as WasapiPlayback
    participant AC as IAudioClient
    participant RC as IAudioRenderClient

    M->>B: process()
    B->>AC: GetCurrentPadding()
    AC-->>B: padding
    B->>RC: GetBuffer(frames_to_fill)
    RC-->>B: buffer_ptr
    B->>B: DeviceBase::renderSamples(buffer_ptr)
    B->>RC: ReleaseBuffer()
```
Sources: [alc/backends/wasapi.cpp:128-148](), [alc/backends/wasapi.cpp:354-373]()

---

## DirectSound Backend

DirectSound is maintained for legacy support. It operates by managing a circular secondary buffer and using Win32 events for synchronization.

### Implementation Details
- **Device Enumeration**: Uses `DirectSoundEnumerateW` and `DirectSoundCaptureEnumerateW` to populate `PlaybackDevices` and `CaptureDevices` vectors [alc/backends/dsound.cpp:132-156]().
- **Mixing Loop**: The `DSoundPlayback::mixerProc` runs in a high-priority thread [alc/backends/dsound.cpp:192-195](). It waits on `mNotifyEvent`, which is triggered by the `IDirectSoundNotify` interface when the hardware play cursor reaches specific offsets [alc/backends/dsound.cpp:169-173]().
- **Buffer Locking**: It uses `IDirectSoundBuffer::Lock` and `Unlock` to write rendered PCM data directly into the DirectSound circular buffer [alc/backends/dsound.cpp:243-260]().

### Code Entities: DirectSound
| Entity | Role |
| :--- | :--- |
| `DSoundPlayback` | Main backend class inheriting from `BackendBase` [alc/backends/dsound.cpp:158](). |
| `mDS` | ComPtr to the `IDirectSound` interface [alc/backends/dsound.cpp:169](). |
| `mPrimaryBuffer` | The primary buffer used to set the global hardware format [alc/backends/dsound.cpp:170](). |
| `mBuffer` | The secondary buffer where OpenAL Soft writes mixed audio [alc/backends/dsound.cpp:171](). |

Sources: [alc/backends/dsound.cpp:158-189](), [alc/backends/dsound.cpp:192-283]()

---

## WinMM Backend

The WinMM backend is the most basic implementation, using the `waveOut` API. It is used primarily when modern APIs are unavailable or explicitly disabled.

### Architecture
WinMM uses a "double-buffering" (or multi-buffering) scheme. It allocates an array of `WAVEHDR` structures [alc/backends/winmm.cpp:143](). 

1.  The `waveOutProc` callback is triggered with `WOM_DONE` when the driver finishes playing a buffer [alc/backends/winmm.cpp:166-171]().
2.  This increments `mWritable`, an atomic counter [alc/backends/winmm.cpp:141]().
3.  The `mixerProc` thread waits on `mWritable`, renders new samples into the now-empty `WAVEHDR.lpData`, and submits it back to the driver via `waveOutWrite` [alc/backends/winmm.cpp:173-197]().

```mermaid
flowchart LR
    subgraph "WinMMPlayback"
        HDR1["WAVEHDR 0"]
        HDR2["WAVEHDR 1"]
        HDR3["WAVEHDR 2"]
        HDR4["WAVEHDR 3"]
        MIX["mixerProc"]
    end
    
    DRV["waveOut Driver"]
    
    MIX -->|"renderSamples"| HDR1
    HDR1 -->|"waveOutWrite"| DRV
    DRV -->|"WOM_DONE"| CB["waveOutProc"]
    CB -->|"mWritable++"| MIX
```
Sources: [alc/backends/winmm.cpp:124-152](), [alc/backends/winmm.cpp:173-197]()

---

## Device Enumeration and Format Support

Windows backends handle a variety of speaker layouts by mapping OpenAL's internal channel formats to Windows `SPEAKER_` masks.

| OpenAL Format | Windows Channel Mask |
| :--- | :--- |
| `DevFmtMono` | `SPEAKER_FRONT_CENTER` [alc/backends/wasapi.cpp:131]() |
| `DevFmtStereo` | `SPEAKER_FRONT_LEFT \| SPEAKER_FRONT_RIGHT` [alc/backends/wasapi.cpp:132]() |
| `DevFmtX51` | `SPEAKER_FRONT_LEFT \| SPEAKER_FRONT_RIGHT \| SPEAKER_FRONT_CENTER \| SPEAKER_LOW_FREQUENCY \| SPEAKER_SIDE_LEFT \| SPEAKER_SIDE_RIGHT` [alc/backends/wasapi.cpp:134]() |
| `DevFmtX71` | `SPEAKER_FRONT_LEFT \| ... \| SPEAKER_BACK_LEFT \| SPEAKER_BACK_RIGHT \| SPEAKER_SIDE_LEFT \| SPEAKER_SIDE_RIGHT` [alc/backends/wasapi.cpp:137]() |

### Format Negotiation
Backends attempt to use `DevFmtFloat` (32-bit float) by default for the highest dynamic range. If the hardware does not support it, they fall back to `DevFmtShort` (16-bit PCM) or `DevFmtUByte` (8-bit unsigned PCM) [alc/backends/winmm.cpp:217-230](), [alc/backends/dsound.cpp:352-370]().

Sources: [alc/backends/wasapi.cpp:131-157](), [alc/backends/dsound.cpp:110-117](), [alc/backends/winmm.cpp:213-235]()

---

# Page: Linux/Unix Backends

# Linux/Unix Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/backends/alsa.cpp
- alc/backends/jack.cpp
- alc/backends/oss.cpp
- alc/backends/pipewire.cpp
- alc/backends/portaudio.cpp
- alc/backends/pulseaudio.cpp
- alc/backends/sndio.cpp
- alc/backends/solaris.cpp
- alc/backends/wave.cpp

</details>



This page details the Linux and Unix-specific audio backends in OpenAL Soft. These backends provide the interface between the core OpenAL Soft mixer and various platform-specific audio subsystems, including modern sound servers (PipeWire, PulseAudio), low-level kernel interfaces (ALSA, OSS, Solaris), and professional audio APIs (JACK, PortAudio, SndIO).

## Backend Hierarchy and Data Flow

All Linux/Unix backends inherit from `BackendBase` and implement the necessary lifecycle methods to manage the mixer thread and device connectivity.

```mermaid
classDiagram
    class BackendBase {
        <<interface>>
        +open(string_view name)*
        +reset()* bool
        +start()*
        +stop()*
    }

    class PipeWireBackend {
        -PwStreamPtr mStream
        -SpaHook mStreamListener
        +mixerProc()
    }

    class PulseBackend {
        -pa_stream* mStream
        -pa_threaded_mainloop* mLoop
        +mixerProc()
    }

    class AlsaBackend {
        -snd_pcm_t* mPcmHandle
        +mixerProc()
    }

    BackendBase <|-- PipeWireBackend
    BackendBase <|-- PulseBackend
    BackendBase <|-- AlsaBackend
    BackendBase <|-- JackBackend
    BackendBase <|-- OSSBackend
    BackendBase <|-- SolarisBackend
```

Sources: [alc/backends/base.h](), [alc/backends/pipewire.cpp:787-800](), [alc/backends/pulseaudio.cpp:520-540](), [alc/backends/alsa.cpp:440-460]()

---

## PipeWire Backend

PipeWire is the primary backend for modern Linux distributions. It uses an asynchronous, graph-based architecture managed by a `pw_thread_loop`.

### Initialization and Discovery
The backend uses a global `EventManager` to track PipeWire nodes and metadata. It discovers sinks and sources via the PipeWire registry and maps them to `DeviceNode` objects.

```mermaid
sequenceDiagram
    participant B as PipeWireBackend
    participant EM as EventManager
    participant PW as PipeWire Daemon
    
    B->>EM: init()
    EM->>PW: pw_context_connect()
    PW-->>EM: Registry Event (Global)
    EM->>EM: NodeProxy::infoCallback()
    EM->>EM: DeviceNode::Add(id)
    B->>B: open(device_name)
    B->>B: reset() [Negotiate SPA Pods]
```

### Key Components
- **`EventManager`**: Manages the `pw_context`, `pw_core`, and `pw_registry`. It handles global synchronization and node discovery [alc/backends/pipewire.cpp:464-500]().
- **`NodeProxy`**: Listens for node-specific info and parameter changes (like sample rate or channel maps) [alc/backends/pipewire.cpp:395-410]().
- **`DeviceNode`**: A static registry within the backend that tracks available PipeWire nodes and their capabilities (e.g., `mIsHeadphones`, `mSampleRate`) [alc/backends/pipewire.cpp:675-710]().

Sources: [alc/backends/pipewire.cpp:464-645](), [alc/backends/pipewire.cpp:675-782]()

---

## PulseAudio Backend

PulseAudio remains a widely used backend, utilizing a threaded mainloop (`pa_threaded_mainloop`) to handle communication with the `pulseaudio` daemon.

### Implementation Details
- **Threaded Mainloop**: PulseAudio operations are performed within `pa_threaded_mainloop_lock` blocks to ensure thread safety between the OpenAL mixer and the PulseAudio event thread [alc/backends/pulseaudio.cpp:114-122]().
- **Subscription Model**: The backend uses `pa_context_subscribe` to listen for `PA_SUBSCRIPTION_MASK_SINK` and `PA_SUBSCRIPTION_MASK_SOURCE` events, enabling dynamic device hot-plugging [alc/backends/pulseaudio.cpp:75-76]().
- **Data Flow**: The `mixerProc` calls `mDevice->renderSamples` and writes to the stream using `pa_stream_write` [alc/backends/pulseaudio.cpp:91]().

Sources: [alc/backends/pulseaudio.cpp:69-137](), [alc/backends/pulseaudio.cpp:520-600]()

---

## ALSA Backend

The ALSA backend provides direct access to the Linux kernel sound system. It supports both standard interleaved access and memory-mapped (`mmap`) access for lower latency.

### Key Functions
- **`snd_pcm_open`**: Opens the ALSA device (e.g., "default" or "hw:0,0") [alc/backends/alsa.cpp:69]().
- **`snd_pcm_hw_params`**: Configures hardware parameters like `access` (MMAP/Interleaved), `format`, `channels`, and `rate` [alc/backends/alsa.cpp:74-102]().
- **`mixerProc`**: The rendering loop. It uses `snd_pcm_wait` to block until the hardware buffer has space, then writes samples via `snd_pcm_writei` or `mmap` [alc/backends/alsa.cpp:113-120]().

Sources: [alc/backends/alsa.cpp:67-137](), [alc/backends/alsa.cpp:700-850]()

---

## Professional and Unix-Specific Backends

### JACK Backend
Designed for professional audio, the JACK backend relies on a callback mechanism.
- **`jack_set_process_callback`**: JACK triggers this callback when it needs audio frames. OpenAL Soft writes from its internal `RingBuffer` to the JACK ports [alc/backends/jack.cpp:77]().
- **Dynamic Ports**: The backend registers ports using `jack_port_register` based on the device's channel configuration [alc/backends/jack.cpp:69]().

### OSS (Open Sound System)
A legacy backend that interacts with `/dev/dsp`. It uses `ioctl` for configuration (e.g., `SNDCTL_DSP_SETFMT`, `SNDCTL_DSP_CHANNELS`) and standard `write()` calls for audio data [alc/backends/oss.cpp:25-29](), [alc/backends/oss.cpp:137-142]().

### Solaris Backend
Interacts with the Solaris `audioio` interface. It uses `/dev/audio` and `audio_info_t` structures for configuration [alc/backends/solaris.cpp:51-54](). The `mixerProc` uses `poll()` to wait for `POLLOUT` before writing samples [alc/backends/solaris.cpp:108-112]().

### SndIO Backend
The primary backend for OpenBSD. It uses `sio_open`, `sio_setpar`, and `sio_write` to manage audio streams [alc/backends/sndio.cpp:40]().

### PortAudio Backend
A cross-platform wrapper used on some Unix systems. It uses `Pa_OpenStream` with a `writeCallback` that invokes `mDevice->renderSamples` [alc/backends/portaudio.cpp:152-186]().

---

## Summary of Backend Features

| Backend | Primary Platform | Threading Model | Discovery Mechanism |
| :--- | :--- | :--- | :--- |
| **PipeWire** | Linux (Modern) | Async / Event-based | Registry/Metadata Proxies |
| **PulseAudio** | Linux (Desktop) | Threaded Mainloop | Context Subscription |
| **ALSA** | Linux (Kernel) | Blocking / Poll | `snd_ctl_pcm_next_device` |
| **JACK** | Linux (Pro) | Callback-based | `jack_get_ports` |
| **OSS** | BSD / Legacy Linux | Blocking Write | `SNDCTL_SYSINFO` / `SNDCTL_AUDIOINFO` |
| **Solaris** | Solaris / Illumos | Poll / Blocking Write | Static (`/dev/audio`) |
| **SndIO** | OpenBSD | Blocking Write | `sio_open` |

Sources: [alc/backends/pipewire.cpp:464](), [alc/backends/pulseaudio.cpp:114](), [alc/backends/alsa.cpp:130](), [alc/backends/jack.cpp:195](), [alc/backends/oss.cpp:197](), [alc/backends/solaris.cpp:157](), [alc/backends/sndio.cpp:127]()

---

# Page: macOS and Mobile Backends

# macOS and Mobile Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/backends/coreaudio.cpp
- alc/backends/dsound.cpp
- alc/backends/oboe.cpp
- alc/backends/opensl.cpp
- alc/backends/sdl2.cpp
- alc/backends/sdl3.cpp
- alc/backends/wasapi.cpp
- alc/backends/winmm.cpp

</details>



## Purpose and Scope

This document details the audio backends specific to macOS, iOS, and Android platforms in OpenAL Soft. These backends enable OpenAL Soft to interface with the native audio systems on these platforms, providing efficient audio output and capture capabilities. It also covers the SDL2 and SDL3 cross-platform backends which are frequently used on these systems.

## macOS and iOS Backend (CoreAudio)

The `CoreAudio` backend is the primary interface for Apple platforms. It utilizes the `AudioUnit` framework for low-latency playback and capture.

### CoreAudio Implementation Details

The backend implements `CoreAudioPlayback` and `CoreAudioCapture` classes. For playback, it typically uses the `kAudioUnitType_Output` component [alc/backends/coreaudio.cpp:635-638]().

- **Device Enumeration**: On macOS, it uses `AudioObjectGetPropertyData` to query available devices [alc/backends/coreaudio.cpp:140-146](). Enumeration is disabled on iOS/tvOS as they use a single system-managed audio session [alc/backends/coreaudio.cpp:49-54]().
- **Data Flow**: Audio is provided to CoreAudio via the `ca_render_callback` [alc/backends/coreaudio.cpp:525-528](). This callback triggers `mDevice->renderSamples` to mix the OpenAL stream into the provided `AudioBufferList` [alc/backends/coreaudio.cpp:553-556]().
- **Device Notifications**: It uses `AudioObjectAddPropertyListener` to detect changes in the default output device or hardware sample rate [alc/backends/coreaudio.cpp:1063-1070]().

### CoreAudio Entity Mapping

```mermaid
graph LR
    subgraph "Apple Core Audio Space"
        AU["AudioUnit (kAudioUnitType_Output)"]
        ACD["AudioComponentDescription"]
        AURCB["AURenderCallbackStruct"]
    end

    subgraph "OpenAL Soft Code Space"
        CAP["CoreAudioPlayback"]
        CAC["CoreAudioCapture"]
        CB["ca_render_callback"]
    end

    CAP -->|Initializes| AU
    CAP -->|Configures| ACD
    AU -->|Invokes| CB
    CB -->|Calls| RENDER["DeviceBase::renderSamples"]
```
Sources: [alc/backends/coreaudio.cpp:525-560](), [alc/backends/coreaudio.cpp:635-650]()

## Android Backends

OpenAL Soft provides two native Android backends: **OpenSL ES** for broad compatibility and **Oboe** for high-performance, low-latency audio.

### Oboe Backend (Recommended)

Oboe is the modern choice for Android, wrapping AAudio (on Android 8.0+) or OpenSL ES.

- **Callback System**: Implements `oboe::AudioStreamCallback`. The `onAudioReady` function serves as the mixer entry point [alc/backends/oboe.cpp:47-53]().
- **Latency Management**: Specifically requests `oboe::PerformanceMode::LowLatency` [alc/backends/oboe.cpp:74-75]().
- **Format Negotiation**: If a requested format is rejected by the device, it falls back through a loop, eventually allowing Oboe to choose defaults [alc/backends/oboe.cpp:137-148]().

### OpenSL ES Backend

The `OpenSL` backend directly uses the Android OpenSL ES extensions.

- **Buffer Queue**: It uses `SLAndroidSimpleBufferQueueItf` to feed audio to the device [alc/backends/opensl.cpp:202-202]().
- **Mixing Loop**: Unlike backends with a native system callback, OpenSL can run its own `mixerProc` thread which waits on a semaphore or uses the buffer queue callback to trigger the next mix [alc/backends/opensl.cpp:204-204]().

### Android Backend Mapping

```mermaid
graph TD
    subgraph "Android System"
        AAudio["AAudio API"]
        SLES_API["OpenSL ES API"]
    end

    subgraph "OpenAL Soft Backends"
        OboeB["OboePlayback"]
        OpenSLB["OpenSLPlayback"]
    end

    OboeB -->|Wraps| AAudio
    OboeB -->|Fallback| SLES_API
    OpenSLB -->|Direct Call| SLES_API
    
    OboeB -->|Callback| OAR["onAudioReady"]
    OpenSLB -->|Callback| SLBQ["SLAndroidSimpleBufferQueueCallback"]
```
Sources: [alc/backends/oboe.cpp:30-44](), [alc/backends/opensl.cpp:198-215]()

## Cross-Platform Backends (SDL2 and SDL3)

SDL backends are often used on mobile and macOS when the application is already using the SDL framework.

### SDL3 Backend

The SDL3 backend utilizes the new `SDL_AudioStream` API, which simplifies format conversion and buffering.

- **Event Handling**: Uses `SDL_EVENT_AUDIO_DEVICE_ADDED` and `SDL_EVENT_AUDIO_DEVICE_REMOVED` to support hot-plugging [alc/backends/sdl3.cpp:71-86]().
- **Data Push**: In `audioCallback`, it renders samples and then calls `SDL_PutAudioStreamData` to feed the SDL stream [alc/backends/sdl3.cpp:179-196]().

### SDL2 Backend

The SDL2 backend uses the traditional `SDL_OpenAudioDevice` callback-based approach.

- **Callback**: The `audioCallback` is invoked by SDL's internal thread to fill the provided buffer [alc/backends/sdl2.cpp:72-76]().
- **Format Mapping**: Maps `DevFmtType` to SDL constants like `AUDIO_F32` or `AUDIO_S16SYS` [alc/backends/sdl2.cpp:82-91]().

## Comparison of Mobile Backends

| Backend | Platform | Primary API | Latency | Key Feature |
| :--- | :--- | :--- | :--- | :--- |
| **CoreAudio** | macOS/iOS | AudioUnit | Low | Native system integration |
| **Oboe** | Android | AAudio/OpenSL | Very Low | Automatic low-latency path |
| **OpenSL** | Android | OpenSL ES | Moderate | Legacy Android support |
| **SDL3** | All | SDL_AudioStream | Moderate | Simplified stream management |

## Technical Implementation Summary

### Sample Rendering Data Flow

Regardless of the backend, the final step for output is calling `mDevice->renderSamples`.

```mermaid
sequenceDiagram
    participant OS as System Audio Thread
    participant BE as Backend (CoreAudio/Oboe/SDL)
    participant Core as DeviceBase::renderSamples
    participant Mixer as Mixer Pipeline

    OS->>BE: Callback / Buffer Request
    BE->>Core: renderSamples(buffer, frames, channels)
    Core->>Mixer: Process Voices & Effects
    Mixer-->>Core: Mixed PCM Data
    Core-->>BE: Filled Buffer
    BE-->>OS: Return Buffer to System
```
Sources: [alc/backends/coreaudio.cpp:553-556](), [alc/backends/oboe.cpp:50-51](), [alc/backends/sdl3.cpp:194-194](), [alc/backends/sdl2.cpp:75-75]()

---

# Page: OpenAL Router

# OpenAL Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/direct_defs.h
- common/strutils.cpp
- resources/openal32.rc
- resources/resource.h
- resources/router.rc
- resources/soft_oal.rc
- router/al.cpp
- router/alc.cpp
- router/router.cpp
- router/router.h
- version.h.in

</details>



The OpenAL Router is a specialized component within OpenAL Soft designed for the Windows platform. It acts as a middleware layer that intercepts OpenAL API calls and routes them to various OpenAL implementations (drivers) available on the system. This allows multiple OpenAL libraries (such as the hardware-accelerated Creative drivers and the software-based OpenAL Soft) to coexist and be selectable by the application.

## Overview

The OpenAL Router provides a dynamic mechanism for loading, selecting, and managing multiple OpenAL implementations. It exposes the standard OpenAL API to applications while maintaining an internal registry of drivers discovered on the host system.

```mermaid
flowchart TB
    Application["Application"] --> |"AL/ALC API calls"| Router["OpenAL Router (OpenAL32.dll)"]
    Router --> |"Routes via DriverIface"| Drivers["OpenAL Drivers"]
    
    subgraph "OpenAL Drivers (*oal.dll)"
        Driver1["Generic Software\n(soft_oal.dll)"]
        Driver2["Hardware Driver\n(ctp10al.dll)"]
        Driver3["Third Party\n(rapture3d_oal.dll)"]
    end
    
    Router --> Driver1
    Router --> Driver2
    Router --> Driver3
    
    Driver1 --> |"Direct Output"| AudioDevice["Audio Endpoint"]
```
Sources: [router/router.h:1-176](), [router/router.cpp:1-100]()

## Architecture

The router architecture is centered around the `DriverIface` structure, which maps the standard OpenAL function signatures to specific entry points within a loaded DLL.

### Key Components

| Component | Description |
| :--- | :--- |
| `DriverIface` | A structure containing function pointers (e.g., `alcOpenDevice`, `alSourcePlay`) for a single OpenAL implementation. [router/router.h:25-176]() |
| `DriverList` | A global `std::vector` of `std::unique_ptr<DriverIface>` representing all detected and valid OpenAL drivers. [router/router.h:177-177]() |
| `ThreadDriver` | A thread-local pointer to the `DriverIface` currently active for the calling thread. [router/router.h:179-179]() |
| `CurrentCtxDriver` | An atomic pointer to the `DriverIface` associated with the current global context. [router/router.h:181-181]() |

```mermaid
classDiagram
    class DriverIface {
        +std::wstring Name
        +HMODULE Module
        +int ALCVer
        +LPALCOPENDEVICE alcOpenDevice
        +LPALCCREATECONTEXT alcCreateContext
        +LPALSOURCEPLAY alSourcePlay
        +std::once_flag InitOnceCtx
    }
    
    class RouterGlobals {
        +vector~DriverIface~ DriverList
        +atomic~DriverIface~ CurrentCtxDriver
        +ThreadLocal~DriverIface~ ThreadDriver
    }

    RouterGlobals "1" --> "*" DriverIface : manages
```
Sources: [router/router.h:25-181](), [router/alc.cpp:45-49]()

## Driver Enumeration and Loading

The router populates the `DriverList` by searching for dynamic libraries that follow the OpenAL driver naming convention.

### Search Logic
The function `LoadDriverList` performs the discovery [router/router.cpp:309-413]():
1. **Search Paths**: It scans the application directory, the system directory, and paths relative to the router DLL itself.
2. **Pattern Matching**: It looks for files matching `*oal.dll`.
3. **Validation**: For each found DLL, `AddModule` is called [router/router.cpp:68-244]().
4. **Function Binding**: The router uses `GetProcAddress` to map every mandatory OpenAL 1.1 and ALC function into the `DriverIface` [router/router.cpp:105-204]().

### Accept/Reject Filtering
Drivers can be filtered using environment variables:
- `ALROUTER_ACCEPT`: If set, only drivers in this list are loaded [router/router.cpp:83-92]().
- `ALROUTER_REJECT`: Drivers in this list are explicitly skipped [router/router.cpp:93-99]().

Sources: [router/router.cpp:68-244](), [router/router.cpp:309-413]()

## Function Routing (Thunking)

The router exports the standard OpenAL symbols (e.g., `alEnable`, `alcOpenDevice`). These exported functions act as "thunks" that forward the call to the appropriate driver.

### ALC Routing
ALC functions (Audio Library Context) are routed based on the device or context pointer provided in the arguments.
- **alcOpenDevice**: The router determines which driver's `alcOpenDevice` to call by parsing the device name string [router/alc.cpp:427-507]().
- **alcCreateContext**: Uses the driver associated with the `ALCdevice` handle [router/alc.cpp:510-532]().

### AL Routing
AL functions (Audio Library) do not take device/context handles. The router identifies the target driver using the current context state [router/al.cpp:23-57]():
1. Check `GetThreadDriver()` (Thread-local context).
2. If null, check `CurrentCtxDriver` (Global context).
3. Forward the call to the identified `DriverIface`.

```mermaid
sequenceDiagram
    participant App as Application
    participant Router as OpenAL32.dll (Router)
    participant Driver as soft_oal.dll (Driver)

    App->>Router: alSourcePlay(sourceID)
    Note over Router: GetThreadDriver()
    Router->>Driver: DriverIface->alSourcePlay(sourceID)
    Driver-->>Router: return
    Router-->>App: return
```
Sources: [router/al.cpp:23-57](), [router/alc.cpp:534-574]()

## Direct Context API

OpenAL Soft provides a "Direct Context" mechanism to bypass the router's thread-local or global lookups. This is useful for performance-critical applications or when using multiple contexts across threads.

### Implementation
In `al/direct_defs.h`, macros like `DECL_FUNC` define "Direct" versions of standard functions (e.g., `alSourcePlayDirect`) [al/direct_defs.h:26-39](). These functions take an explicit `ALCcontext*` as the first argument, allowing the implementation to skip the expensive lookup of the current context [al/direct_defs.h:34-37]().

Sources: [al/direct_defs.h:1-120]()

## Build Targets and Resources

The router system involves different DLL targets on Windows:

| DLL Name | Role | Resource File |
| :--- | :--- | :--- |
| `OpenAL32.dll` | The Router (loads other drivers). | [resources/router.rc:43-74]() |
| `soft_oal.dll` | The actual OpenAL Soft implementation. | [resources/soft_oal.rc:43-74]() |

When OpenAL Soft is built without the router, the implementation itself is named `OpenAL32.dll` [resources/openal32.rc:43-74]().

Sources: [resources/router.rc:1-90](), [resources/soft_oal.rc:1-90](), [resources/openal32.rc:1-90]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alconfig.cpp
- alsoftrc.sample
- core/ambdec.cpp
- core/ambdec.h
- core/helpers.cpp
- core/helpers.h
- utils/alsoft-config/main.cpp
- utils/alsoft-config/mainwindow.cpp
- utils/alsoft-config/mainwindow.h
- utils/alsoft-config/mainwindow.ui

</details>



This document provides a high-level overview of OpenAL Soft's configuration system. The system allows users and developers to customize library behavior, including audio quality, spatialization techniques, backend selection, and hardware-specific optimizations.

## Configuration File Format and Locations

OpenAL Soft utilizes a text-based configuration file format (typically `alsoft.conf` or `alsoft.ini`) with an INI-like structure. Options are organized into sections (blocks) containing key-value pairs.

```mermaid
graph TD
    subgraph "Configuration File Structure"
        ConfigFile["Configuration File"] --> Section["Section [name]"]
        Section --> Options["Options (key = value)"]
        Section --> Comments["Comments (#)"]
        
        Section --> GeneralSection["[general]"]
        Section --> BackendSection["[backend-name]"]
        Section --> DecoderSection["[decoder]"]
        Section --> DeviceSection["[device-name]"]
        
        Options --> EnvironmentVars["Environment Variable Expansion ($VAR)"]
    end
```

Sources: [alsoftrc.sample:1-15](), [alc/alconfig.cpp:191-285]()

### File Locations and Precedence

OpenAL Soft searches for configuration files in a specific order, where later sources override earlier ones. This allows for system-wide defaults, user-specific preferences, and application-specific overrides.

| Platform | Location Type | Path / Mechanism |
| :--- | :--- | :--- |
| **Linux/Unix** | System-wide | `/etc/xdg/alsoft.conf` (via `XDG_CONFIG_DIRS`) |
| | User-specific | `$HOME/.config/alsoft.conf` (via `XDG_CONFIG_HOME`) |
| | App-specific | `alsoft.conf` alongside the executable |
| **Windows** | User-specific | `%AppData%\alsoft.ini` |
| | App-specific | `alsoft.ini` alongside the executable |
| **All** | Override | `ALSOFT_CONF` environment variable |

Sources: [alsoftrc.sample:17-26](), [alc/alconfig.cpp:332-486]()

For more details on available options and syntax, see **[Configuration Files and Options](#5.1)**.

## Configuration Loading Process

The library initializes its configuration state during `alc_initconfig` (called during device opening). The system parses text files into an internal representation and handles environment variable substitution.

```mermaid
flowchart TD
    subgraph "Configuration System Core"
        direction TB
        ReadALConfig["ReadALConfig()"] -->|"Calls"| LoadConfigFromFile["LoadConfigFromFile()"]
        LoadConfigFromFile -->|"Populates"| ConfOpts["std::vector&lt;ConfigEntry&gt; ConfOpts"]
        
        subgraph "Access API (alconfig.cpp)"
            ConfigValueStr["ConfigValueStr()"]
            ConfigValueInt["ConfigValueInt()"]
            ConfigValueFloat["ConfigValueFloat()"]
            ConfigValueBool["ConfigValueBool()"]
        end
        
        ConfigValueStr & ConfigValueInt & ConfigValueFloat -->|"Search"| ConfOpts
        Environment["Environment Variables"] -->|"Override"| ReadALConfig
    end
```

Sources: [alc/alconfig.cpp:77-85](), [alc/alconfig.cpp:191-285](), [alc/alconfig.cpp:489-569]()

The loading logic handles:
1. **UTF-8 Validation**: Ensures config files use valid encoding [alc/alconfig.cpp:107-134]().
2. **Variable Expansion**: Replaces `$VAR` or `${VAR}` with environment values [alc/alconfig.cpp:143-189]().
3. **Precedence**: Environment variables like `ALSOFT_DRIVERS` or `ALSOFT_LOGLEVEL` take precedence over file-based settings.

For details on the internal loading logic and precedence, see **[Configuration Loading](#5.2)**.

## Key Configuration Categories

The system categorizes options to manage different aspects of the audio engine:

*   **General**: Global settings like `drivers` (backend priority), `channels` (output layout), and `frequency` [alsoftrc.sample:36-81]().
*   **HRTF**: Head-Related Transfer Function settings for binaural audio, including `hrtf-mode` and `hrtf-paths` [alsoftrc.sample:124-155]().
*   **Ambisonics**: Settings for B-Format decoding, such as `ambi-format` and `.ambdec` file paths [alsoftrc.sample:118-122](), [core/ambdec.cpp:61-72]().
*   **Backends**: Backend-specific blocks (e.g., `[wasapi]`, `[pulse]`) for fine-tuning low-level audio API behavior [alsoftrc.sample:491-645]().

## GUI Configuration Tool

OpenAL Soft provides a Qt-based graphical utility, `alsoft-config`, to simplify the management of these settings. It provides a visual way to reorder backends, manage HRTF datasets, and configure speaker layouts without manually editing text files.

```mermaid
classDiagram
    class MainWindow {
        -Ui::MainWindow* ui
        -loadConfig(QString fname)
        -saveConfig(QString fname)
        -collectHrtfs()
        +saveCurrentConfig()
    }
    class QSettings {
        <<Qt Utility>>
    }
    MainWindow --> QSettings : "Saves/Loads"
    MainWindow ..> ConfigValueStr : "Queries defaults"
```

Sources: [utils/alsoft-config/mainwindow.cpp:168-185](), [utils/alsoft-config/mainwindow.h:13-86]()

The tool handles:
*   **HRTF Discovery**: Automatically scans paths to list available `.mhr` files [utils/alsoft-config/mainwindow.cpp:520-545]().
*   **Backend Priority**: Provides a drag-and-drop interface for the `drivers` list [utils/alsoft-config/mainwindow.ui:470-520]().
*   **Validation**: Uses `QValidator` to ensure user input for period sizes and sample rates is within library limits [utils/alsoft-config/mainwindow.cpp:218-230]().

For a guide on using the utility, see **[GUI Configuration Tool](#5.3)**.

## Resource Search Infrastructure

The configuration system is tightly coupled with `core/helpers.cpp`, which provides the infrastructure for finding data files (like HRTF datasets or Ambisonic decoders) based on configured paths.

*   **`SearchDataFiles`**: A utility function that looks for files with specific extensions across configured search paths [core/helpers.cpp:152-164]().
*   **`GetProcBinary`**: Locates the application executable to support "portable" configuration files placed in the same directory [core/helpers.cpp:83-140]().

Sources: [core/helpers.h:9-25](), [core/helpers.cpp:42-74]()

---

# Page: Configuration Files and Options

# Configuration Files and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alsoftrc.sample
- cmake/bin2h.script.cmake
- core/hrtf_resource.cpp
- core/hrtf_resource.hpp
- docs/3D7.1.txt
- docs/ambdec.txt
- docs/ambisonics.txt
- docs/env-vars.txt
- docs/hrtf.txt
- [hrtf/Default HRTF.mhr](hrtf/Default HRTF.mhr)
- presets/3D7.1.ambdec
- presets/hexagon.ambdec
- presets/itu5.1.ambdec
- presets/presets.txt
- presets/rectangle.ambdec
- presets/square.ambdec
- utils/alsoft-config/main.cpp
- utils/alsoft-config/mainwindow.cpp
- utils/alsoft-config/mainwindow.h
- utils/alsoft-config/mainwindow.ui

</details>



This document explains the configuration file system for OpenAL Soft, including file locations, format, and available options. For information about how the configuration is loaded and applied programmatically, see [Configuration Loading](#5.2). For details about the graphical configuration utility, see [GUI Configuration Tool](#5.3).

## Configuration File Locations

OpenAL Soft searches for configuration files in several locations with increasing priority:

| Platform | System-wide Configuration | User Configuration | Application-specific Configuration |
|----------|---------------------------|-------------------|-----------------------------------|
| Windows | N/A | `%AppData%\alsoft.ini` | `alsoft.ini` next to the executable |
| Unix-like (Linux, macOS) | `/etc/xdg/alsoft.conf` | `$HOME/.config/alsoft.conf` | `alsoft.conf` next to the executable |

Options defined in later files override those in earlier ones. This allows system administrators to set global defaults, while users can customize their own settings, and applications can define app-specific behaviors.

Sources: [alsoftrc.sample:17-26]()

## Configuration File Structure and Format

### File Format

OpenAL Soft uses a text-based INI-style configuration format. The file is plain text, and comments start with a hash/pound character (`#`).

```ini
[section]
option = value
```

The configuration file is divided into sections like `[general]`, `[decoder]`, `[reverb]`, etc. Option and block names are case-sensitive [alsoftrc.sample:28-28]().

### Environment Variable Substitution

Environment variables can be specified within option values and are automatically substituted when the config file is loaded [alsoftrc.sample:4-5](). They are prefixed with `$`:

```ini
device = $HOME/audio_device
```

To specify an actual `$` character, use `$$` [alsoftrc.sample:9-9]().

### Device-Specific Configuration

Device-specific values may be specified by including the device name in the block name, with "general" replaced by the device name [alsoftrc.sample:11-13]().

```ini
[MyAudioDevice]  # General settings for "MyAudioDevice"
frequency = 48000

[alsa/MyAudioDevice]  # ALSA-specific settings for "MyAudioDevice"
mmap = true
```

Options marked as "(global)" in `alsoftrc.sample` are not influenced by device-specific blocks [alsoftrc.sample:15-15]().

Sources: [alsoftrc.sample:1-31]()

## Configuration Loading Hierarchy

The diagram below illustrates how OpenAL Soft finds and loads configuration, and how these settings map to the internal `Config` state.

**Configuration Data Flow**
```mermaid
flowchart TD
    subgraph Files ["Configuration Sources"]
        Sys["/etc/xdg/alsoft.conf"]
        User["$HOME/.config/alsoft.conf"]
        App["alsoft.conf (Local)"]
        EnvFile["ALSOFT_CONF (Env)"]
    end

    Sys -->|"ReadALConfig"| Loader["Config Loader"]
    User -->|"ReadALConfig"| Loader
    App -->|"ReadALConfig"| Loader
    EnvFile -->|"ReadALConfig"| Loader

    Loader -->|"Overrides"| FinalState["Internal Config Map"]
    
    subgraph Entities ["Code Entities"]
        FinalState -->|"alcOpenDevice"| DeviceBase["DeviceBase Class"]
        FinalState -->|"ConfigValueToType"| Backend["BackendFactory"]
    end

    classDef code font-family:monospace;
    class DeviceBase,Backend,Loader code;
```

Sources: [alsoftrc.sample:17-26](), [docs/env-vars.txt:21-24]()

## Core Configuration Options

The majority of configuration options are found in the `[general]` section and control fundamental audio behavior.

### Audio Format Options

| Option | Description | Values | Default |
|--------|-------------|--------|---------|
| `channels` | Output channel configuration | mono, stereo, quad, surround51, surround61, surround71, surround714, 3d71, ambi1-4 | System-detected |
| `sample-type` | Sample format for output | int8, uint8, int16, uint16, int32, uint32, float32 | float32 |
| `frequency` | Output frequency in Hz | 8000-192000 | 48000 |
| `stereo-mode` | Headphones or speakers detection | auto, speakers, headphones | auto |
| `stereo-encoding` | Method for stereo output encoding | basic, uhj, tsme, hrtf | basic |
| `ambi-format` | Format for ambisonic output | fuma, acn+fuma, ambix (acn+sn3d), acn+n3d | ambix |

### Buffer Settings

| Option | Description | Values | Default |
|--------|-------------|--------|---------|
| `period_size` | Update period size in sample frames | 64-8192 | 512 (~10.7ms) |
| `periods` | Number of update periods (mix ahead) | 2-16 | 3 |

### Resampler Settings

| Option | Description | Values |
|--------|-------------|--------|
| `resampler` | Default resampler for mixing sources | point, linear, spline, gaussian, bsinc12, fast_bsinc12, bsinc24, fast_bsinc24, bsinc48, fast_bsinc48 |

Sources: [alsoftrc.sample:36-262](), [utils/alsoft-config/mainwindow.cpp:88-152]()

## HRTF Configuration

Head-Related Transfer Function (HRTF) provides 3D positional audio over headphones. OpenAL Soft supports the `.mhr` format (versions 0-3) [docs/hrtf.txt:30-30]().

### HRTF Settings

| Option | Description | Values | Default |
|--------|-------------|--------|---------|
| `hrtf` | Enables/disables HRTF (deprecated) | auto, off, on | auto |
| `hrtf-mode` | HRTF rendering mode | full, ambi1, ambi2, ambi3, ambi4 | full |
| `hrtf-size` | Impulse response size in samples | 0 (full dataset size) or positive integer | 0 |
| `default-hrtf` | Preferred HRTF name from enumerated list | Name string | |
| `hrtf-paths` | Comma-separated list of paths with HRTF data sets | Directories | OS-dependent |

### The .mhr File Format
The `.mhr` file contains Minimum-Phase HRIRs and propagation delays [docs/hrtf.txt:73-81]().
- **Magic Header:** `MinPHR03` [docs/hrtf.txt:30-30]().
- **Data Layout:** Sample rate, channel type (mono/stereo), HRIR size, and field distance counts [docs/hrtf.txt:31-40]().
- **Coefficients:** Signed 24-bit samples (interleaved for stereo) [docs/hrtf.txt:73-75]().

Sources: [alsoftrc.sample:124-163](), [docs/hrtf.txt:1-82]()

## Ambisonic Decoder Configuration (.ambdec)

The `[decoder]` section allows specifying `.ambdec` files for custom speaker layouts [alsoftrc.sample:293-293](). These files define a matrix to transform ambisonic channels into speaker feeds [docs/ambdec.txt:7-8]().

### AmbDec Format Summary
- **/version 3**: Currently supported version [docs/ambdec.txt:34-34]().
- **/dec/chan_mask**: Hexadecimal mask of ACN channels [docs/ambdec.txt:36-37]().
- **/dec/freq_bands**: 1 (single-band) or 2 (dual-band) [docs/ambdec.txt:43-45]().
- **/speakers/**: Defines speakers with ID (e.g., LF, RF, CE) and distance [docs/ambdec.txt:87-100]().
- **/matrix/** or **/lfmatrix/** / **/hfmatrix/**: Contains the actual decoding coefficients [docs/ambdec.txt:102-124]().

### Recognized Speaker IDs
OpenAL Soft matches `add_spkr` IDs to output channels: `LF`, `RF`, `LS`, `RS`, `LB`, `RB`, `CE`, `CB`, `LFT`, `RFT`, `LBT`, `RBT` [docs/ambdec.txt:150-161]().

Sources: [docs/ambdec.txt:1-162](), [presets/3D7.1.ambdec:18-64]()

## Game Compatibility and Environment Variables

The `[game_compat]` section and environment variables provide overrides for problematic applications.

| Environment Variable | Config Option | Description |
|----------------------|---------------|-------------|
| `ALSOFT_LOGLEVEL` | N/A | 0 (None) to 3 (Info) [docs/env-vars.txt:8-13]() |
| `ALSOFT_DRIVERS` | `drivers` | Backend priority list [docs/env-vars.txt:26-29]() |
| `__ALSOFT_REVERSE_Z` | `reverse-z` | Negates Z coordinate for flipped panning [docs/env-vars.txt:71-77]() |
| `__ALSOFT_VENDOR_OVERRIDE` | `vendor-override` | Overrides `AL_VENDOR` string [docs/env-vars.txt:85-87]() |

Sources: [docs/env-vars.txt:1-115](), [alsoftrc.sample:673-723]()

## GUI Configuration Tool Architecture

The `alsoft-config` utility (Qt-based) provides a visual interface for managing these files.

**GUI to Config Mapping**
```mermaid
flowchart LR
    subgraph UI ["MainWindow (Qt)"]
        CB["channelConfigCombo"]
        ST["sampleFormatCombo"]
        RE["resamplerList"]
        HB["addHrtfFile"]
    end

    subgraph Logic ["mainwindow.cpp"]
        LC["loadConfig(fname)"]
        SC["saveConfig(fname)"]
    end

    subgraph Disk ["File System"]
        INI["alsoft.ini / alsoft.conf"]
    end

    CB -->|"channels"| SC
    ST -->|"sample-type"| SC
    RE -->|"resampler"| SC
    HB -->|"hrtf-paths"| SC
    
    INI -->|"QSettings / Read"| LC
    SC -->|"QSettings / Write"| INI
    LC -->|"Update UI"| UI

    classDef code font-family:monospace;
    class CB,ST,RE,HB,LC,SC code;
```

Sources: [utils/alsoft-config/mainwindow.cpp:88-152](), [utils/alsoft-config/mainwindow.h:84-85](), [utils/alsoft-config/mainwindow.ui:58-125]()

---

# Page: Configuration Loading

# Configuration Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alconfig.cpp
- alsoftrc.sample
- core/ambdec.cpp
- core/ambdec.h
- core/helpers.cpp
- core/helpers.h
- utils/alsoft-config/main.cpp
- utils/alsoft-config/mainwindow.cpp
- utils/alsoft-config/mainwindow.h
- utils/alsoft-config/mainwindow.ui

</details>



This document describes how OpenAL Soft loads and processes configuration at runtime. The system is responsible for discovering configuration files, parsing their contents, and applying environment variable overrides to manage library behavior, backend selection, and audio rendering parameters.

## Overview

OpenAL Soft utilizes a hierarchical configuration system where settings are aggregated from multiple sources. The primary entry point for this system is `alc_initconfig`, which triggers the discovery and loading process via `ReadALConfig`.

### Configuration Data Flow

The configuration loading process follows a specific pipeline from raw source to typed value retrieval:

```mermaid
graph TD
    subgraph "Sources"
        EnvFile["ALSOFT_CONF (Env Var Path)"]
        StdFiles["Standard Config Files (alsoft.ini / .alsoftrc)"]
        EnvOverrides["Direct Env Vars (ALSOFT_DRIVERS, etc.)"]
    end

    subgraph "Processing [alconfig.cpp]"
        ReadALConfig["ReadALConfig()"]
        LoadFile["LoadConfigFromFile()"]
        ExpDup["expdup() (Env Var Expansion)"]
        Validate["validate_utf8()"]
    end

    subgraph "Storage"
        ConfOpts["ConfOpts (Global std::vector of ConfigEntry)"]
    end

    subgraph "Accessors"
        CVStr["ConfigValueStr()"]
        CVInt["ConfigValueInt()"]
        CVBool["ConfigValueBool()"]
    end

    EnvFile --> ReadALConfig
    StdFiles --> ReadALConfig
    ReadALConfig --> LoadFile
    LoadFile --> ExpDup
    ExpDup --> Validate
    Validate --> ConfOpts
    ConfOpts --> CVStr
    ConfOpts --> CVInt
    ConfOpts --> CVBool
    EnvOverrides -.-> CVStr
```
Sources: [alc/alconfig.cpp:85-86](), [alc/alconfig.cpp:333-335](), [alc/alconfig.cpp:489-491]()

## Precedence Order

OpenAL Soft applies configuration in a specific order. Later sources override values from earlier sources. The general order of precedence (from lowest to highest) is:

1.  **System-wide configuration** (e.g., `/etc/openal/alsoft.conf`).
2.  **User-specific configuration** (e.g., `~/.config/alsoft.conf` or `$AppData\alsoft.ini`).
3.  **Application-local configuration** (alsoft.ini/conf next to the executable).
4.  **Environment variable path** (`ALSOFT_CONF`).
5.  **Direct environment variable overrides** (e.g., `ALSOFT_DRIVERS`).

Sources: [alc/alconfig.cpp:333-486](), [alsoftrc.sample:1-31]()

## Implementation Details

### File Discovery Logic

The `ReadALConfig` function implements platform-specific search logic to locate configuration files.

#### Windows Search Paths
On Windows, the library uses `SHGetKnownFolderPath` with `FOLDERID_RoamingAppData` to find the user's configuration. It also checks the directory of the current process binary obtained via `GetProcBinary`.

| Step | Location | File Name |
| :--- | :--- | :--- |
| 1 | Roaming AppData | `alsoft.ini` |
| 2 | Executable Directory | `alsoft.ini` |
| 3 | Environment Variable | Path in `ALSOFT_CONF` |

Sources: [alc/alconfig.cpp:333-378](), [core/helpers.cpp:83-140]()

#### Unix/Linux Search Paths
On Unix-like systems, OpenAL Soft follows the XDG Base Directory Specification.

| Step | Location | File Name |
| :--- | :--- | :--- |
| 1 | `/etc/openal/alsoft.conf` | `alsoft.conf` |
| 2 | `XDG_CONFIG_DIRS` | `alsoft.conf` |
| 3 | Home Directory | `.alsoftrc` |
| 4 | `XDG_CONFIG_HOME` | `alsoft.conf` |
| 5 | Executable Directory | `alsoft.conf` |
| 6 | Environment Variable | Path in `ALSOFT_CONF` |

Sources: [alc/alconfig.cpp:382-486]()

### Parsing and Variable Expansion

Configuration files are parsed line-by-line in `LoadConfigFromFile`. The parser handles:
*   **Sections**: Denoted by `[section]`. Device-specific sections use `[Device Name/section]`.
*   **Comments**: Lines starting with `#`.
*   **Variable Expansion**: The `expdup` function searches for `$VAR` or `${VAR}` patterns and replaces them with system environment values using `al::getenv`.

```mermaid
sequenceDiagram
    participant P as LoadConfigFromFile
    participant E as expdup
    participant G as al::getenv
    
    P->>E: Pass value string (e.g. "$HOME/data")
    loop for each '$'
        E->>G: Request env var value
        G-->>E: Return string
    end
    E-->>P: Return expanded string
```
Sources: [alc/alconfig.cpp:143-189](), [alc/alconfig.cpp:191-292]()

## Data Storage and Retrieval

### The ConfOpts Vector
Parsed options are stored in `ConfOpts`, a global `std::vector` of `ConfigEntry` structures. Each `ConfigEntry` contains a `key` (formatted as `section/option`) and a `value`.

Sources: [alc/alconfig.cpp:77-85]()

### Value Lookup Logic
Retrieval functions like `ConfigValueStr` and `ConfigValueInt` use a fallback mechanism to support device-specific overrides.

```mermaid
flowchart TD
    Start["GetConfigValue(devName, blockName, keyName)"]
    CheckDev{"Is devName provided?"}
    
    CheckDev -- "Yes" --> TryDev["Search: 'devName/blockName/keyName'"]
    TryDev -- "Found" --> ReturnValue["Return Value"]
    TryDev -- "Not Found" --> TryGlobal["Search: 'blockName/keyName'"]
    
    CheckDev -- "No" --> TryGlobal
    TryGlobal -- "Found" --> ReturnValue
    TryGlobal -- "Not Found" --> ReturnEmpty["Return std::nullopt"]
```
Sources: [alc/alconfig.cpp:295-327]()

## Environment Variable Overrides

Certain critical settings can be overridden directly via environment variables without modifying configuration files. These are typically checked during device initialization or logging setup.

| Environment Variable | Description |
| :--- | :--- |
| `ALSOFT_DRIVERS` | Comma-separated list of backends to try. |
| `ALSOFT_LOGLEVEL` | Sets the verbosity of library logging (0-4). |
| `ALSOFT_CONF` | Specifies a specific configuration file to load. |
| `ALSOFT_LOCAL_PATH` | Overrides the search path for data files like HRTFs. |

Sources: [alsoftrc.sample:46-53](), [alc/alconfig.cpp:371-377](), [core/helpers.cpp:158-159]()

## Specialized Configuration: AmbDec

For Ambisonic decoding, OpenAL Soft supports `.ambdec` files. These are loaded via the `AmbDecConf::load` method, which parses a specific format defining speaker positions and matrix coefficients.

```mermaid
classDiagram
    class AmbDecConf {
        +string Description
        +uint ChanMask
        +AmbDecScale CoeffScale
        +vector~SpeakerConf~ Speakers
        +load(fname)
    }
    class SpeakerConf {
        +string Name
        +float Distance
        +float Azimuth
    }
    AmbDecConf *-- SpeakerConf
```
Sources: [core/ambdec.h:23-56](), [core/ambdec.cpp:61-291]()

## Configuration GUI Tool

The `alsoft-config` utility (located in `utils/alsoft-config/`) provides a Qt-based interface for managing these settings. It interacts with the same configuration files described above, using `loadConfig` and `saveConfig` to modify `alsoft.ini` or `alsoft.conf`.

*   **Backend Management**: Allows users to reorder or disable backends (PulseAudio, WASAPI, ALSA, etc.).
*   **HRTF Selection**: Manages the `hrtf-paths` and `default-hrtf` settings.
*   **SIMD Control**: Provides checkboxes to disable CPU extensions like SSE or NEON.

Sources: [utils/alsoft-config/mainwindow.cpp:37-82](), [utils/alsoft-config/mainwindow.cpp:712-740](), [utils/alsoft-config/mainwindow.ui:58-124]()

---

# Page: GUI Configuration Tool

# GUI Configuration Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alsoftrc.sample
- utils/alsoft-config/CMakeLists.txt
- utils/alsoft-config/main.cpp
- utils/alsoft-config/mainwindow.cpp
- utils/alsoft-config/mainwindow.h
- utils/alsoft-config/mainwindow.ui
- utils/alsoft-config/verstr.cpp
- utils/alsoft-config/verstr.h
- version.cmake

</details>



The OpenAL Soft Configuration Tool (`alsoft-config`) is a Qt-based graphical utility that allows users to configure OpenAL Soft settings without manually editing configuration files. This document explains the technical implementation of the tool, its data flow, and the configuration options it manages.

## Overview

The configuration tool provides a graphical interface to modify OpenAL's behavior, including audio playback settings, decoder configurations, HRTF (Head-Related Transfer Function) settings, and backend-specific options. Changes made through this tool are saved to configuration files that OpenAL Soft reads at initialization.

```mermaid
flowchart TD
    User["User"] --> |"Interacts with"| ConfigTool["alsoft-config GUI"]
    ConfigTool --> |"Reads/Writes"| ConfigFile["Configuration Files"]
    ConfigFile --> |"Read by"| OpenAL["OpenAL Soft Library"]
    OpenAL --> |"Affects behavior of"| Audio["Audio Processing"]
    
    subgraph "Configuration Locations"
        SystemConfig["System config\n(/etc/xdg/alsoft.conf)"]
        UserConfig["User config\n($HOME/.config/alsoft.conf\nor %AppData%\\alsoft.ini)"]
        AppConfig["App-specific config\n(alongside executable)"]
    end
    
    ConfigFile --- SystemConfig
    ConfigFile --- UserConfig
    ConfigFile --- AppConfig
```

Sources: [utils/alsoft-config/mainwindow.cpp:168-193](), [alsoftrc.sample:17-26]()

## Build and Installation

The tool is built using CMake and requires Qt6. It links against the internal `alsoft.common` library for shared utility functions.

```mermaid
flowchart LR
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        QtWrap["qt6_wrap_ui / qt6_wrap_cpp"]
        VerStr["verstr.cpp (ALSOFT_VERSION)"]
    end
    
    CMake --> |"Compiles"| Main["main.cpp"]
    CMake --> |"Links"| Common["alsoft.common"]
    QtWrap --> |"Generates"| MOC["Meta-Object Code"]
    VerStr --> |"Provides"| VersionInfo["GetVersionString()"]
    
    Main --> alsoftconfig["alsoft-config binary"]
```

Sources: [utils/alsoft-config/CMakeLists.txt:1-22](), [utils/alsoft-config/verstr.cpp:7-10]()

## Internal Architecture

The `MainWindow` class manages the application state and UI synchronization. It utilizes standard Qt signal/slot mechanisms to respond to user input and update the underlying configuration data.

### Key Classes and Data Structures

*   **`MainWindow`**: The primary class inheriting from `QMainWindow`. It manages the `Ui::MainWindow` pointer and handles file I/O operations for configuration files. [utils/alsoft-config/mainwindow.h:13-86]()
*   **`NameValuePair`**: A internal structure used to map user-friendly strings in the GUI to the actual string values used in the OpenAL Soft configuration file. [utils/alsoft-config/mainwindow.cpp:84-87]()
*   **`BackendNamePair`**: Maps internal backend identifiers (e.g., `wasapi`) to display names (e.g., `WASAPI`). [utils/alsoft-config/mainwindow.cpp:33-36]()

### Data Flow: Code Entity Mapping

The following diagram maps GUI components to the specific internal logic and configuration keys they manipulate.

```mermaid
flowchart TD
    subgraph "GUI Layer (mainwindow.ui)"
        UI_Channels["channelConfigCombo"]
        UI_SampleRate["sampleRateCombo"]
        UI_HRTFMode["hrtfModeSlider"]
        UI_BackendList["enabledBackendList"]
    end

    subgraph "Logic Layer (mainwindow.cpp)"
        loadConfig["loadConfig(fname)"]
        saveConfig["saveConfig(fname)"]
        collectHrtfs["collectHrtfs()"]
    end

    subgraph "Config Keys (alsoftrc.sample)"
        Key_Channels["channels"]
        Key_Freq["frequency"]
        Key_HRTFMode["hrtf-mode"]
        Key_Drivers["drivers"]
    end

    UI_Channels --> saveConfig
    UI_SampleRate --> saveConfig
    UI_HRTFMode --> saveConfig
    UI_BackendList --> saveConfig

    saveConfig --> Key_Channels
    saveConfig --> Key_Freq
    saveConfig --> Key_HRTFMode
    saveConfig --> Key_Drivers

    loadConfig --> UI_Channels
    loadConfig --> UI_SampleRate
```

Sources: [utils/alsoft-config/mainwindow.cpp:285-1100](), [utils/alsoft-config/mainwindow.ui:107-186](), [alsoftrc.sample:55-140]()

## Configuration Management

### Loading and Saving Logic

The tool performs deep parsing of the configuration file. It uses `QSettings` or manual file reading to populate the UI.

*   **Discovery**: On Windows, it looks for `alsoft.ini` in `%AppData%`. On Unix, it looks for `alsoft.conf` in `$XDG_CONFIG_HOME` or `$HOME/.config`. [utils/alsoft-config/mainwindow.cpp:168-203]()
*   **HRTF Discovery**: The `collectHrtfs()` function scans the provided paths to find valid HRTF datasets to populate the selection list. [utils/alsoft-config/mainwindow.cpp:635-661]()
*   **Backend Priority**: The tool allows users to reorder backends. This translates to the `drivers` key in the `[general]` section. If a list ends with a comma, it indicates that unlisted backends should still be considered after the preferred ones. [alsoftrc.sample:46-53]()

### SIMD and CPU Extensions

The tool includes logic to disable specific CPU extensions via the `disable-cpu-exts` global option. This is reflected in the UI through checkboxes for SSE, SSE2, SSE3, SSE4.1, and NEON. [alsoftrc.sample:38-44](), [utils/alsoft-config/mainwindow.cpp:4-5]()

## UI Component Reference

The `MainWindow` contains several tabs, each corresponding to sections in the configuration file:

| GUI Tab | Purpose | Relevant Config Section |
| :--- | :--- | :--- |
| **Playback** | Basic output settings (channels, frequency, sample type). | `[general]` |
| **Renderer** | Advanced mixing settings (resampler, HRTF mode, output limiters). | `[general]`, `[decoder]` |
| **HRTF** | Management of HRTF datasets and search paths. | `[general]` |
| **Effects** | Enabling/disabling specific EFX extensions. | `[general]`, `[reverb]` |
| **Backends** | Backend-specific settings (ALSA device, WASAPI exclusive, etc.). | `[alsa]`, `[pulse]`, `[wasapi]`, etc. |

### Advanced Logic Implementation

```mermaid
sequenceDiagram
    participant User
    participant MW as MainWindow
    participant UI as Ui::MainWindow
    participant FS as FileSystem

    User->>MW: Click "Apply"
    MW->>UI: Read sampleRateCombo->currentText()
    MW->>UI: Read channelConfigCombo->currentData()
    MW->>MW: collectHrtfs()
    MW->>FS: Write to alsoft.ini / alsoft.conf
    FS-->>MW: Success
    MW->>UI: Disable applyButton (mNeedsSave = false)
```

Sources: [utils/alsoft-config/mainwindow.cpp:1115-1150](), [utils/alsoft-config/mainwindow.h:85]()

## Configuration File Locations

The tool defaults to the following paths for the "Apply" operation:

*   **Windows**: `SHGetKnownFolderPath(FOLDERID_RoamingAppData)` + `\alsoft.ini` [utils/alsoft-config/mainwindow.cpp:170-182]()
*   **Unix/Linux**: `g_get_user_config_dir()` or `$HOME/.config/alsoft.conf` [utils/alsoft-config/mainwindow.cpp:184-203]()

System-wide settings (typically read-only for the GUI tool unless run with elevated privileges) are located at `/etc/xdg/alsoft.conf`. [alsoftrc.sample:17-20]()

Sources: [utils/alsoft-config/mainwindow.cpp:168-203](), [alsoftrc.sample:17-26]()

---

# Page: Utilities and Examples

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

# Page: HRTF Utilities

# HRTF Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/uhjfilter.cpp
- core/uhjfilter.h
- utils/CIAIR.def
- utils/IRC_1005.def
- utils/MIT_KEMAR.def
- utils/MIT_KEMAR_sofa.def
- utils/SCUT_KEMAR.def
- utils/makemhr/loaddef.cpp
- utils/makemhr/loaddef.h
- utils/makemhr/loadsofa.cpp
- utils/makemhr/loadsofa.h
- utils/makemhr/makemhr.cpp
- utils/makemhr/makemhr.h
- utils/openal-info.c
- utils/sofa-info.cpp
- utils/sofa-support.cpp
- utils/sofa-support.h
- utils/uhjdecoder.cpp
- utils/uhjencoder.cpp

</details>



This page documents the utilities provided with OpenAL Soft for creating, managing, and inspecting Head-Related Transfer Function (HRTF) and Ambisonic UHJ data. These utilities bridge the gap between various measurement formats (like SOFA or .def) and the optimized internal representations used by the OpenAL Soft engine.

## Overview of HRTF Utilities

OpenAL Soft provides a suite of tools for processing spatial audio data:

1.  **makemhr**: Converts HRTF measurements from SOFA or definition files into OpenAL Soft's native `.mhr` format.
2.  **sofa-info**: Inspects SOFA files to analyze measurement metrics and determine layout compatibility.
3.  **uhjencoder / uhjdecoder**: Utilities for encoding Ambisonic B-Format into UHJ stereo-compatible audio and decoding it back.
4.  **openal-info**: A diagnostic tool that reports supported extensions, devices, and available HRTF profiles.

```mermaid
flowchart TD
    subgraph "Input Formats"
        SOFA["SOFA Files (.sofa)"]
        DEF["Definition Files (.def)"]
        WAVE["WAVE IRs (.wav)"]
        UHJ_IN["B-Format Audio"]
    end

    subgraph "Utilities"
        MAKEMHR["makemhr.cpp"]
        SOFAINFO["sofa-info.cpp"]
        UHJENC["uhjencoder.cpp"]
        UHJDEC["uhjdecoder.cpp"]
    end

    subgraph "Output / Results"
        MHR["OpenAL Soft MHR (.mhr)"]
        COMPAT["Layout Compatibility"]
        UHJ_OUT["UHJ Stereo / B-Format"]
    end

    SOFA --> MAKEMHR
    DEF --> MAKEMHR
    WAVE --> MAKEMHR
    SOFA --> SOFAINFO
    UHJ_IN --> UHJENC
    UHJ_IN --> UHJDEC
    
    MAKEMHR --> MHR
    SOFAINFO --> COMPAT
    UHJENC --> UHJ_OUT
    UHJDEC --> UHJ_OUT
```
Sources: [utils/makemhr/makemhr.cpp:1-60](), [utils/sofa-info.cpp:1-22](), [utils/uhjencoder.cpp:1-23]()

## The makemhr Utility

The `makemhr` utility processes HRTF data to create files compatible with OpenAL Soft. It performs sophisticated signal processing, including diffuse-field equalization and minimum-phase reconstruction, to optimize HRIR (Head-Related Impulse Response) datasets.

### Data Flow and Implementation

The core logic resides in `makemhr.cpp`, utilizing `loaddef.cpp` for text definitions and `loadsofa.cpp` for SOFA files.

| Entity | Description | File |
| :--- | :--- | :--- |
| `HrirDataT` | Main structure holding HRIR metrics, distances, and raw samples. | [utils/makemhr/makemhr.h:88-106]() |
| `PrepareHrirData` | Initializes the `HrirDataT` hierarchy based on detected layout. | [utils/makemhr/makemhr.h:109-111]() |
| `LimitMagnitudeResponse` | Limits dB range of the diffuse-field average to stabilize equalization. | [utils/makemhr/makemhr.cpp:215-231]() |
| `MagnitudeResponse` | Calculates the magnitude of complex FFT results, discarding phase. | [utils/makemhr/makemhr.h:118-123]() |

### Processing Pipeline

```mermaid
flowchart TD
    Start["Load SOFA/DEF"] --> Resample["Polyphase Resampling to Target Rate"]
    Resample --> Magnitude["FFT & Magnitude Response Calculation"]
    Magnitude --> DFA["Weighted Diffuse-Field Power Average"]
    DFA --> Equalize["Inverse Diffuse-Field Equalization"]
    Equalize --> MinPhase["Minimum-Phase Reconstruction (Hilbert Transform)"]
    MinPhase --> Truncate["Truncate to Target IR Length"]
    Truncate --> Write["Write MHR (MinPHR03)"]

    subgraph "makemhr.cpp Entities"
        Resample --- Resampler["PolyphaseResampler"]
        MinPhase --- Hilbert["forward_fft / inverse_fft"]
        Write --- Marker["GetMHRMarker()"]
    end
```
Sources: [utils/makemhr/makemhr.cpp:25-44](), [utils/makemhr/makemhr.cpp:132-132](), [utils/makemhr/makemhr.cpp:715-827](), [utils/makemhr/makemhr.h:125-137]()

## SOFA Inspection and Compatibility

The `sofa-info` utility and the underlying `sofa-support.cpp` logic are used to determine if a dataset's measurement grid can be mapped to OpenAL Soft's internal HRTF model.

### Layout Requirements
OpenAL Soft requires a "maximally dense" uniform layout. `GetCompatibleLayout` performs the following:
1.  **Coordinate Conversion**: Converts SOFA Cartesian coordinates to Spherical (AER) via `mysofa_c2s` [utils/sofa-support.cpp:186-192]().
2.  **Uniqueness Detection**: Identifies unique radii (distances) and elevations [utils/sofa-support.cpp:194-200]().
3.  **Uniformity Check**: Uses `GetUniformAzimStep` and `GetUniformElevStep` to find the smallest step size that covers the measurements [utils/sofa-support.cpp:89-165]().

Sources: [utils/sofa-info.cpp:80-113](), [utils/sofa-support.cpp:184-216]()

## Ambisonic UHJ Utilities

The `uhjencoder` and `uhjdecoder` utilities provide command-line access to the UHJ processing logic defined in the core library.

### Encoding Process
`UhjEncoder::encode` transforms B-Format (W, X, Y, Z) into UHJ (Left, Right, and optionally T/Q channels). It uses a wide-band +90 degree phase shift (denoted as `j`) implemented via FIR filters [core/uhjfilter.cpp:54-80]().

```mermaid
flowchart LR
    W["W Channel"] --> S_Calc["S = 0.939*W + 0.185*X"]
    X["X Channel"] --> S_Calc
    W --> D_Calc["D = j(-0.342*W + 0.509*X) + 0.655*Y"]
    X --> D_Calc
    Y["Y Channel"] --> D_Calc
    
    S_Calc --> L["Left = (S+D)/2"]
    D_Calc --> L
    S_Calc --> R["Right = (S-D)/2"]
    D_Calc --> R
    
    subgraph "Code Entities"
        PShift["gPShifter / UhjEncoder::encode"]
    end
```
Sources: [utils/uhjencoder.cpp:101-113](), [core/uhjfilter.cpp:99-174]()

## The .def Format

The definition file (`.def`) is an ASCII format used by `makemhr` when SOFA files are unavailable. It describes the dataset structure and source file locations.

### Key .def Fields
-   **rate**: The sample rate of the source IRs.
-   **points**: The number of samples per IR.
-   **radius**: The listener's head radius (typically 0.09m).
-   **distances**: A list of field distances from the listener.
-   **azimuths**: A semi-colon separated list of azimuth counts per elevation.

Sources: [utils/makemhr/loaddef.cpp:90-111](), [utils/makemhr/loaddef.cpp:150-162]()

## OpenAL Diagnostics

`openal-info.c` is a standard utility to verify the runtime environment.

### Capabilities
-   **Device Enumeration**: Lists available playback and capture devices via `ALC_ENUMERATE_ALL_EXT` [utils/openal-info.c:138-142]().
-   **HRTF Profiles**: Queries `ALC_SOFT_HRTF` to list all loaded `.mhr` files available to the context [utils/openal-info.c:156-184]().
-   **Output Modes**: Reports if the current device is using `ALC_STEREO_HRTF_SOFT` or `ALC_STEREO_UHJ_SOFT` [utils/openal-info.c:203-218]().

Sources: [utils/openal-info.c:129-154](), [utils/openal-info.c:194-225]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- common/alformattypes.cppm
- common/alformattypes.hpp
- common/altypes.hpp
- core/hrtf_loader.cpp
- examples/alconvolve.c
- examples/aldebug.cpp
- examples/aldirect.cpp
- examples/alffplay.cpp
- examples/alhrtf.c
- examples/allafplay.cpp
- examples/allatency.c
- examples/alloopback.c
- examples/almultireverb.c
- examples/alplay.c
- examples/alrecord.c
- examples/alreverb.c
- examples/alstream.c
- examples/alstreamcb.cpp
- examples/altonegen.c
- examples/common/alhelpers.c
- examples/common/alhelpers.h
- examples/common/alhelpers.hpp

</details>



This document describes the example applications included with OpenAL Soft, explaining their purpose, usage, and the key technical implementations they demonstrate. These examples serve as practical references for the OpenAL Soft API, covering everything from basic tone generation to advanced synchronized AV playback and custom loopback rendering.

## Overview of Example Applications

OpenAL Soft includes several example applications that showcase different aspects of the API. These are located in the `examples/` directory and utilize a common set of utilities found in `examples/common/alhelpers.c`.

| Example | Description | Key Features Demonstrated |
|---------|-------------|---------------------------|
| `alffplay` | AV player using FFmpeg | AV sync, `AL_SOFT_events`, `AL_SOFT_source_latency` |
| `alstreamcb` | Callback-based streamer | `AL_SOFT_callback_buffer`, lock-free ring buffers |
| `alplay` | Simple file player | Standard buffer queuing, `libsndfile` integration |
| `alstream` | Streaming file player | Multi-buffer queuing (4 buffers @ 200ms) |
| `altonegen` | Waveform synthesizer | Additive synthesis, `AL_EXT_FLOAT32` |
| `alrecord` | Audio capture utility | `alcCaptureOpenDevice`, WAV file writing |
| `alreverb` | Reverb effect example | EFX extension, EAX Reverb vs. Standard Reverb |
| `almultireverb` | Multi-zone reverb | Smooth transitions using EAX panning vectors |
| `alloopback` | Custom output rendering | `ALC_SOFT_loopback`, SDL3 integration |
| `aldebug` | Debugging extension | `ALC_EXT_debug`, message callbacks, object labeling |
| `aldirect` | Direct Context API | `ALC_EXT_direct_context` for bypassing the router |
| `allafplay` | LAF format player | Limitless Audio Format, object-based spatial audio |
| `alconvolve` | Convolution effect | `AL_SOFT_convolution`, impulse response loading |
| `allatency` | Latency tester | `AL_SOFT_source_latency` precision measurement |
| `alhrtf` | HRTF demonstration | `ALC_SOFT_HRTF`, SOFA/MHR dataset selection |

Sources: [examples/alffplay.cpp:1-4](), [examples/alstreamcb.cpp:25-26](), [examples/alstream.c:25-26](), [examples/altonegen.c:25-32](), [examples/alreverb.c:25](), [examples/alloopback.c:25-27](), [examples/aldebug.cpp:25](), [examples/allafplay.cpp:25-26]()

## Audio/Video Playback (alffplay)

`alffplay` is a sophisticated example demonstrating how to synchronize OpenAL audio with video decoded via FFmpeg. It uses `SDL3` for video rendering and window management.

### Synchronization Logic
The application implements a master clock system. While it defaults to audio-master sync, it can also synchronize to video or an external clock. It uses `AL_SOFT_source_latency` to get high-precision timing of the audio currently hitting the speakers [examples/alffplay.cpp:928-940]().

### Key Entities Mapping
```mermaid
graph TD
    subgraph "FFmpeg Space"
        AVF["AVFormatContext"]
        AVC["AVCodecContext"]
        AVP["AVPacket"]
        FRM["AVFrame"]
    end

    subgraph "OpenAL Space"
        SRC["AL Source"]
        BUF["AL Buffers (Queue)"]
        LAT["AL_SOFT_source_latency"]
        EVT["AL_SOFT_events"]
    end

    subgraph "alffplay Logic"
        main["main()"]
        audio_thread["audio_thread()"]
        video_thread["video_thread()"]
        sync["update_video_pts()"]
    end

    main --> AVF
    audio_thread --> AVC
    audio_thread --> SRC
    audio_thread --> LAT
    video_thread --> FRM
    sync --> LAT
```
Sources: [examples/alffplay.cpp:164-181](), [examples/alffplay.cpp:1134-1150](), [examples/alffplay.cpp:1310-1320]()

## Callback-Based Streaming (alstreamcb)

`alstreamcb` demonstrates the `AL_SOFT_callback_buffer` extension. Unlike standard queuing, the driver calls back into the application when it needs more data.

### Implementation Details
- **StreamPlayer**: Manages a `std::variant` buffer (short, float, or byte) and an atomic `mReadPos`/`mWritePos` for lock-free synchronization [examples/alstreamcb.cpp:74-99]().
- **Callback**: The function `bufferCallback` is registered via `alBufferCallbackSOFT` [examples/alstreamcb.cpp:124-125](). It pulls data from the internal ring buffer to satisfy the OpenAL mixer.

Sources: [examples/alstreamcb.cpp:100-127](), [examples/alstreamcb.cpp:286-300]()

## Custom Rendering (alloopback)

`alloopback` shows how to use a loopback device to render OpenAL audio into a memory buffer, which is then passed to another system (in this case, SDL3's audio callback).

### Data Flow
```mermaid
sequenceDiagram
    participant App as alloopback.c
    participant AL as OpenAL Loopback
    participant SDL as SDL3 Audio Stream

    App->>AL: alcLoopbackOpenDeviceSOFT()
    App->>SDL: SDL_OpenAudioDeviceStream(RenderSDLSamples)
    Note over SDL: Callback Triggered
    SDL->>App: RenderSDLSamples()
    App->>AL: alcRenderSamplesSOFT(buffer)
    AL-->>App: (Mixed Audio Data)
    App->>SDL: SDL_PutAudioStreamData(buffer)
```
Sources: [examples/alloopback.c:65-85](), [examples/alloopback.c:170-174]()

## Reverb and Effects (alreverb, almultireverb)

These examples demonstrate the EFX extension (`ALC_EXT_EFX`).

- **alreverb**: Loads EFX presets (like `AL_EFFECT_EAXREVERB`) and attaches them to an `AL_AUXILIARY_EFFECT_SLOT` [examples/alreverb.c:48-123]().
- **almultireverb**: A more advanced example that uses multiple reverb slots. It calculates panning vectors for reflections and late reverb to simulate moving between different environments [examples/almultireverb.c:25-30]().

Sources: [examples/alreverb.c:48-50](), [examples/almultireverb.c:61-112]()

## Debugging and Direct API (aldebug, aldirect)

### aldebug
Demonstrates `ALC_EXT_debug`. It registers a callback via `alDebugMessageCallbackEXT` to receive notifications about errors, performance warnings, and deprecated behavior (e.g., calling `alDopplerVelocity`) [examples/aldebug.cpp:167-197]().

### aldirect
Showcases the Direct Context API (`ALC_EXT_direct_context`). This allows calling functions like `alGenBuffersDirect` which take an explicit context pointer, bypassing the global "current context" state and the OpenAL router on Windows [examples/aldirect.cpp:344-360]().

Sources: [examples/aldebug.cpp:72-112](), [examples/aldirect.cpp:65-81]()

## Helper Utilities (alhelpers)

Most examples rely on `examples/common/alhelpers.c` for boilerplate tasks:
- **InitAL**: Opens a device and creates a context [examples/common/alhelpers.c:215-255]().
- **CloseAL**: Properly tears down the context and device [examples/common/alhelpers.c:257-268]().
- **LoadALExtensions**: Dynamically loads function pointers for extensions like EFX, Debug, and Source Latency [examples/common/alhelpers.c:111-155]().

Sources: [examples/common/alhelpers.c:31-110](), [examples/common/alhelpers.h:35-60]()

---

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/eax/api.cpp
- al/eax/api.h
- al/eax/call.cpp
- al/eax/call.h
- al/eax/fx_slot_index.cpp
- al/eax/fx_slot_index.h
- alc/events.cpp
- alc/events.h
- alc/export_list.h
- alc/inprogext.h
- include/AL/al.h
- include/AL/alc.h
- include/AL/alext.h
- include/AL/efx.h
- modules/al.cppm
- modules/alc.cppm
- modules/alext.cppm
- modules/efx.cppm
- registry/scripts/genheaders.py
- registry/xml/al.xml

</details>



The OpenAL Soft public API surface provides a comprehensive interface for 3D spatial audio, environmental effects, and device management. While it maintains strict compatibility with the OpenAL 1.1 specification, it extends the standard with numerous "SOFT" extensions, EFX (Effects Extension), and a compatibility layer for EAX.

The API is exposed primarily through C-style headers, though modern C++20 module interfaces are also provided for streamlined integration in modern toolchains.

### API Surface Overview

The public surface is divided into three primary categories:
1.  **Core AL (Audio Library)**: Handles sound sources, buffers, and listener properties [include/AL/al.h:33-35]().
2.  **Core ALC (Audio Library Context)**: Manages device enumeration, context creation, and error state [include/AL/alc.h:33-35]().
3.  **Extensions**: Includes EFX for environmental audio [include/AL/efx.h:33-35](), and `alext.h` for OpenAL Soft-specific features like HRTF control and multi-channel formats [include/AL/alext.h:33-35]().

### Header Generation and Registry
The headers `al.h`, `alc.h`, `alext.h`, and `efx.h` are auto-generated from an XML registry [registry/xml/al.xml:1-10]() using a Python-based generation script [registry/scripts/genheaders.py:1-10](). This ensures consistency between the internal implementation and the public definitions.

For details on the core functions and the registry system, see **[AL and ALC Core API](#7.1)**.

### Extension System and EAX
OpenAL Soft utilizes a robust extension mechanism to provide features beyond the 1.1 specification. Extensions are typically accessed via `alGetProcAddress` or `alcGetProcAddress` [alc/export_list.h:35-80]().

*   **SOFT Extensions**: Defined in `alext.h`, these cover modern requirements like float32 formats, deferred updates, and device event notifications [include/AL/alext.h:84-200]().
*   **EAX Compatibility**: A specialized layer that emulates Creative EAX 2.0 through 5.0 by mapping EAX calls to equivalent EFX parameters [al/eax/api.h:48-118]().

For details on specific extensions and the EAX emulation layer, see **[Extensions and EAX](#7.2)**.

### Modern C++20 Interface
OpenAL Soft provides a C++20 module interface, allowing developers to `import` the API rather than using `#include`. These modules wrap the standard C declarations into named modules.

| Module Name | Corresponding Header | Purpose |
| :--- | :--- | :--- |
| `openal.al` | `al.h` | Core Audio Library [modules/al.cppm:98]() |
| `openal.alc` | `alc.h` | Context/Device Management [modules/alc.cppm:98]() |
| `openal.ext` | `alext.h` | Public Extensions [modules/alext.cppm:68]() |
| `openal.efx` | `efx.h` | Environmental Effects [modules/efx.cppm:62]() |

### API Entry Point Mapping
The following diagram illustrates how public API calls are routed through the export layer to the internal implementation.

**API Export Architecture**
```mermaid
graph TD
    subgraph "Public API Space"
        A["alSourcePlay"]
        B["alcOpenDevice"]
        C["alBufferDataStatic"]
    end

    subgraph "Export Layer (alc/export_list.h)"
        D["DeclareFuncAlias(alSourcePlay)"]
        E["DeclareFuncAlias(alcOpenDevice)"]
        F["DeclareFuncAlias(alBufferDataStatic)"]
    end

    subgraph "Implementation Space"
        G["al::Source::play"]
        H["alc::OpenDevice"]
        I["alBufferDataStatic (inprogext.h)"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```
Sources: [alc/export_list.h:31-212](), [alc/inprogext.h:81-100]()

### Event System
OpenAL Soft includes an asynchronous event system (via `ALC_SOFT_events`) that allows applications to receive callbacks for device changes, such as when a device is disconnected or a new default device is available [alc/events.cpp:33-67]().

**Event Dispatch Logic**
```mermaid
graph LR
    subgraph "Code Entities"
        EC["alcEventControlSOFT"]
        ECB["alcEventCallbackSOFT"]
        GE["gEventsEnabled"]
        EV["alc::Event"]
    end

    EC -->|"Sets bits in"| GE
    ECB -->|"Registers"| EV
    EV -->|"Checks"| GE
    EV -->|"Invokes"| AppCallback["Application Callback"]
```
Sources: [alc/events.cpp:31-122](), [alc/events.h:1-20]()

---

### Related Pages
*   **[AL and ALC Core API](#7.1)**: Deep dive into standard headers and the XML registry.
*   **[Extensions and EAX](#7.2)**: Detailed reference for `alext.h` and EAX 2-5 compatibility.

Sources: [include/AL/al.h:1-100](), [include/AL/alc.h:1-100](), [include/AL/alext.h:1-150](), [include/AL/efx.h:1-100](), [modules/al.cppm:1-100](), [modules/alc.cppm:1-100](), [al/eax/api.h:1-120]()

---

# Page: AL and ALC Core API

# AL and ALC Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/debug.cpp
- al/debug.h
- al/effect.cpp
- al/effect.h
- al/error.cpp
- al/event.cpp
- al/event.h
- al/extension.cpp
- al/filter.cpp
- al/filter.h
- al/listener.cpp
- al/listener.h
- al/state.cpp
- alc/context.cpp
- include/AL/al.h
- include/AL/alc.h
- include/AL/efx.h
- registry/scripts/genheaders.py
- registry/xml/al.xml

</details>



The AL (Audio Library) and ALC (Audio Library Context) Core API represents the primary interface for applications to interact with OpenAL Soft. This system manages the lifecycle of audio devices, the state of the listener, the configuration of audio sources and buffers, and the routing of audio through effects via the EFX extension.

## API Architecture Overview

The API is structured into two main layers: the **ALC layer**, which handles hardware enumeration and context management, and the **AL layer**, which manages the 3D audio scene. OpenAL Soft extends these with the **EFX extension** for advanced environmental audio.

### Code-to-System Mapping: API Entry Points
The following diagram maps the public API headers and symbols to their internal implementation entities.

**Diagram: API Entry Point Mapping**
```mermaid
graph TD
    subgraph "Public API Space (Headers)"
        ALH["AL/al.h"]
        ALCH["AL/alc.h"]
        EFXH["AL/efx.h"]
    end

    subgraph "Implementation Space (Code Entities)"
        AL_State["al/state.cpp"]
        ALC_Context["alc/context.cpp"]
        AL_Error["al/error.cpp"]
        AL_Debug["al/debug.cpp"]
        AL_Event["al/event.cpp"]
    end

    ALCH -- "alcCreateContext" --> ALC_Context
    ALCH -- "alcOpenDevice" --> ALC_Context
    ALH -- "alGetError" --> AL_Error
    ALH -- "alListenerf" --> AL_State
    EFXH -- "alGenFilters" --> AL_State
    ALH -- "alDebugMessageCallbackEXT" --> AL_Debug
    ALH -- "alEventCallbackSOFT" --> AL_Event

    style ALH stroke-dasharray: 5 5
    style ALCH stroke-dasharray: 5 5
    style EFXH stroke-dasharray: 5 5
```
Sources: [include/AL/al.h:33-87](), [include/AL/alc.h:33-87](), [alc/context.cpp:155-161](), [al/error.cpp:105-141]().

---

## ALC: Device and Context Management

The ALC layer is responsible for discovering audio backends and creating an execution environment (context) for the AL layer.

### Context Lifecycle
- **Creation**: `alcCreateContext` initializes an `al::Context` object, which inherits from `ContextBase` [alc/context.cpp:155-161]().
- **Thread Locality**: OpenAL Soft uses `thread_local` storage via the `ThreadCtx` class to manage the "current" context for each thread [alc/context.cpp:115-139]().
- **Extension Exposure**: The context populates a list of supported extensions, including `AL_EXT_debug` and `AL_SOFT_events`, during initialization [alc/context.cpp:63-110]().

### Error Handling
Errors are tracked per-context and per-thread.
- `alGetError` retrieves the last error from `mLastThreadError` [al/error.cpp:59-65]().
- If a null context is queried, it returns a default error value defined by the `__ALSOFT_DEFAULT_ERROR` environment variable or the `default-error` config option [al/error.cpp:110-141]().

Sources: [alc/context.cpp:115-161](), [al/error.cpp:59-141]().

---

## AL: Listener and Global State

The AL layer manages the listener's position, orientation, and gain, which define the viewpoint for the 3D audio rendering.

### Listener Management
Listener properties are stored in `al::Context::mListener`. Updates to these properties (e.g., `AL_POSITION`, `AL_ORIENTATION`) trigger a property update via `UpdateContextProps` [al/listener.cpp:52-78]().

| Parameter | Type | Internal Member |
| :--- | :--- | :--- |
| `AL_GAIN` | `ALfloat` | `listener.mGain` |
| `AL_POSITION` | `ALfloat[3]` | `listener.mPosition` |
| `AL_VELOCITY` | `ALfloat[3]` | `listener.mVelocity` |
| `AL_ORIENTATION` | `ALfloat[6]` | `listener.mOrientAt`, `listener.mOrientUp` |

Sources: [al/listener.cpp:81-186](), [al/listener.h:49-68]().

---

## EFX: Effects and Filters

The Environmental Audio Extensions (EFX) allow for sophisticated signal processing using filter and effect objects.

### Filter Objects
Filters (Lowpass, Highpass, Bandpass) are managed through `al::Filter` structures. They are allocated in sub-lists to minimize memory fragmentation [al/filter.h:72-85]().
- **Implementation**: The `FilterTable` template provides specialized handlers for different filter types (e.g., `LowpassFilterTable`) [al/filter.cpp:83-132]().
- **Parameters**: `AL_LOWPASS_GAIN` and `AL_LOWPASS_GAINHF` are the primary controls for the standard EFX low-pass filter [al/filter.cpp:94-104]().

### Effect Objects
Effects are managed similarly to filters but contain complex state variants in `mPropsVariant` [al/effect.cpp:115-145]().
- **Supported Types**: Includes `AL_EFFECT_EAXREVERB`, `AL_EFFECT_CHORUS`, `AL_EFFECT_ECHO`, and `AL_EFFECT_CONVOLUTION_SOFT` [al/effect.cpp:64-81]().

Sources: [al/filter.cpp:57-132](), [al/filter.h:49-85](), [al/effect.cpp:64-145]().

---

## Debug and Event Systems

OpenAL Soft implements modern extensions for introspection and asynchronous notifications.

### Debug Extension (`AL_EXT_debug`)
This system allows the application to receive messages regarding performance, portability, or errors.
- **Callback**: Registered via `alDebugMessageCallbackEXT` [al/debug.cpp:196-202]().
- **Severity Levels**: Messages are categorized as `High`, `Medium`, `Low`, or `Notification` [al/debug.cpp:94-104]().

### Event System (`AL_SOFT_events`)
Asynchronous events are handled by a dedicated `EventThread` [al/event.cpp:52-134]().
- **Data Flow**: Events like `AL_EVENT_TYPE_BUFFER_COMPLETED_SOFT` are pushed into a `RingBuffer` (`mAsyncEvents`) and consumed by the event thread to trigger user callbacks [al/event.cpp:54-132]().

**Diagram: Event and Debug Data Flow**
```mermaid
sequenceDiagram
    participant API as "API Thread"
    participant Core as "Core/Mixer"
    participant Ring as "Async Event RingBuffer"
    participant EvtThrd as "EventThread [al/event.cpp]"
    participant User as "User Callback"

    Core->>Ring: Push AsyncBufferCompleteEvent
    Core->>EvtThrd: atomic_notify_one (mEventsPending)
    EvtThrd->>Ring: getReadVector()
    Ring-->>EvtThrd: Event Data
    EvtThrd->>User: mEventCb(AL_EVENT_TYPE_BUFFER_COMPLETED_SOFT)
    API->>User: alDebugMessageInsertEXT (Direct Call)
```
Sources: [al/event.cpp:52-134](), [al/debug.cpp:205-225]().

---

## Registry and Header Generation

The public headers `al.h`, `alc.h`, and `efx.h` are not edited manually. They are generated from an XML-based registry to ensure consistency and ease of extension.

- **Registry**: `registry/xml/al.xml` contains the formal definition of all functions, enums, and types.
- **Generator**: `registry/scripts/genheaders.py` parses the XML and produces the C-compatible headers found in `include/AL/`.
- **Metadata**: Headers include a timestamp and a warning indicating they are auto-generated [include/AL/al.h:27-31]().

Sources: [include/AL/al.h:27-31](), [include/AL/alc.h:27-31]().

---

# Page: Extensions and EAX

# Extensions and EAX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/eax.cpp
- al/eax/api.cpp
- al/eax/api.h
- al/eax/call.cpp
- al/eax/call.h
- al/eax/exception.cpp
- al/eax/exception.h
- al/eax/fx_slot_index.cpp
- al/eax/fx_slot_index.h
- al/eax/utils.cpp
- al/eax/utils.h
- al/eax/x_ram.h
- alc/events.cpp
- alc/events.h
- alc/export_list.h
- alc/inprogext.h
- core/except.cpp
- core/except.h
- include/AL/alext.h

</details>



OpenAL Soft provides a robust extension system that allows it to expose features beyond the core OpenAL 1.1 specification. This includes proprietary `SOFT` extensions for modern audio techniques and a comprehensive compatibility layer for Creative's Environmental Audio Extensions (EAX) versions 1.0 through 5.0.

## Extension System Architecture

The extension system is designed to provide safe access to non-standard functions and constants. While core OpenAL functions are exported directly by the library, extension functions are typically retrieved at runtime.

### alGetProcAddress and Export List
The primary mechanism for accessing extensions is `alGetProcAddress` (for context-specific functions) and `alcGetProcAddress` (for device-specific functions). OpenAL Soft maintains an internal list of all available functions in `alc/export_list.h`.

- **Function Resolution**: When an application calls `alGetProcAddress`, the library searches the `export_list` for a matching name and returns the corresponding function pointer [alc/export_list.h:1-222]().
- **Static vs. Dynamic**: While many functions are defined in `alc/export_list.h`, they are often wrapped or aliased to internal implementations to maintain binary compatibility across different platforms [alc/export_list.h:20-44]().

### Extension Headers
1.  **aleat.h**: The primary header for public OpenAL Soft extensions. It is auto-generated from `al.xml` using `genheaders.py` [include/AL/alext.h:27-31](). It contains definitions for multi-channel formats (e.g., `AL_FORMAT_71CHN16`), high-precision formats (Float32, Double), and specific `SOFT` extensions like `ALC_SOFT_loopback` [include/AL/alext.h:115-157]().
2.  **inprogext.h**: Contains "in-progress" or internal extensions that are not yet part of the public `alext.h` but are available for development or legacy compatibility. This includes functions like `alBufferStorageSOFT` and `alMapBufferSOFT` [alc/inprogext.h:13-38]().

### Data Flow: Function Pointer Retrieval
The following diagram illustrates how an application retrieves an extension function pointer.

**Extension Function Discovery**
```mermaid
graph TD
    App["Application"] -- "alGetProcAddress('alBufferStorageSOFT')" --> Router["OpenAL Soft Entry Point"]
    Router --> ExportList["alc/export_list.h"]
    ExportList --> Match{"Found Name?"}
    Match -- "Yes" --> FuncPtr["Return Internal Function Address"]
    Match -- "No" --> NullPtr["Return NULL"]
    FuncPtr --> App
```
Sources: [alc/export_list.h:192-195](), [alc/inprogext.h:29-36]()

---

## EAX Compatibility Layer

OpenAL Soft includes a sophisticated emulation of the EAX 1.0, 2.0, 3.0, 4.0, and 5.0 APIs. This is implemented as a translation layer that maps EAX calls to OpenAL EFX (Effects Extension) properties.

### Key Components
- **EaxCall**: Encapsulates a single EAX `Get` or `Set` request. it parses the `AL_GUID` and property ID to determine which part of the audio engine is being targeted (Context, Source, or FX Slot) [al/eax/call.h:26-84]().
- **EaxCommitter**: Manages the "deferred" update state. EAX allows properties to be set with a deferred flag, which are then applied all at once to minimize processing overhead [al/eax/call.cpp:11-12]().
- **FX Slots**: EAX 4.0 and 5.0 introduced multiple effect slots. OpenAL Soft maps these to internal `AuxiliaryEffectSlot` objects [al/eax/call.cpp:60-107]().
- **X-RAM**: Emulates the X-RAM extension used on Creative hardware, allowing applications to "allocate" buffers in high-performance memory (though in OpenAL Soft, this is purely a software abstraction for compatibility) [alc/export_list.h:17-18]().

### EAX GUID and Property Mapping
EAX uses GUIDs to identify property sets. OpenAL Soft defines these in `al/eax/api.cpp`.

| EAX Version | GUID Variable Name | Purpose |
| :--- | :--- | :--- |
| EAX 1.0 | `DSPROPSETID_EAX_ReverbProperties` | Global Reverb [al/eax/api.cpp:18-24]() |
| EAX 2.0 | `DSPROPSETID_EAX20_ListenerProperties` | Listener/Environment [al/eax/api.cpp:34-40]() |
| EAX 4.0 | `EAXPROPERTYID_EAX40_Context` | Global Context Management [al/eax/api.cpp:82-88]() |
| EAX 5.0 | `EAXPROPERTYID_EAX50_Source` | Advanced Source Properties [al/eax/api.cpp:170-176]() |

### Implementation Detail: EAX Call Handling
When an application calls `EAXSet` or `EAXGet`, the library performs the following steps:
1.  **Context Locking**: The context's property lock (`mPropLock`) is acquired to ensure thread safety [al/eax.cpp:28-30]().
2.  **Call Creation**: An `EaxCall` object is instantiated to validate the buffer size and GUID [al/eax/call.cpp:22-140]().
3.  **Dispatch**: The call is passed to `context->eax_eax_set` or `context->eax_eax_get`, which performs the actual state changes [al/eax.cpp:29-30]().

**EAX Call Logic Space**
```mermaid
graph LR
    subgraph "API Space"
        EAXSet["EAXSet()"]
        EAXGet["EAXGet()"]
    end

    subgraph "Logic Space (al/eax.cpp)"
        EAXSet_["EAXSet_"]
        EAXGet_["EAXGet_"]
        EaxCallObj["class EaxCall"]
    end

    subgraph "Entity Space (alc/context.hpp)"
        Ctx["al::Context"]
        PropLock["mPropLock"]
        EaxExec["eax_eax_set()"]
    end

    EAXSet --> EAXSet_
    EAXGet --> EAXGet_
    EAXSet_ --> PropLock
    EAXSet_ --> EaxCallObj
    EaxCallObj --> EaxExec
    EaxExec --> Ctx
```
Sources: [al/eax.cpp:23-50](), [al/eax/call.h:26-42](), [alc/context.hpp:18]()

---

## Event System (ALC_SOFT_events)

The `ALC_SOFT_events` extension provides a way for the library to notify the application of asynchronous events, such as device disconnection or addition.

- **Event Types**: Managed via `alc::EventType`, covering `DefaultDeviceChanged`, `DeviceAdded`, and `DeviceRemoved` [alc/events.cpp:33-42]().
- **Callback Mechanism**: Applications register a callback via `alcEventCallbackSOFT` [alc/events.cpp:116-122]().
- **Internal Dispatch**: When a backend detects a change, it calls `alc::Event()`, which locks the `EventMutex` and executes the user-provided callback if the specific event type is enabled in `gEventsEnabled` [alc/events.cpp:59-67]().

**Event Notification Flow**
```mermaid
sequenceDiagram
    participant B as Backend (e.g., WASAPI)
    participant E as alc/events.cpp
    participant A as Application Callback

    B->>E: alc::Event(DeviceRemoved, ...)
    Note over E: Lock EventMutex
    E->>E: Check gEventsEnabled bitset
    alt Event Enabled
        E->>A: Invoke EventCallback(...)
    else Event Disabled
        E->>E: Drop Event
    end
    Note over E: Unlock EventMutex
```
Sources: [alc/events.cpp:31-31](), [alc/events.cpp:59-69](), [alc/events.cpp:109-113]()

## Error Handling and Exceptions
OpenAL Soft uses a custom exception hierarchy for internal EAX and core errors.
- **al::base_exception**: The root exception class [core/except.h:14-30]().
- **EaxException**: Specialized for EAX-related failures, ensuring that EAX-specific error codes are returned to the application instead of crashing [al/eax/call.cpp:14-18]().
- **Validation**: The `eax_validate_range` utility is used extensively to check incoming EAX parameters against their legal architectural limits [al/eax/utils.h:11-21]().

Sources: [core/except.h:1-35](), [al/eax/utils.h:1-24](), [al/eax/call.cpp:194-203]()

---

# Page: Common Utilities and Infrastructure

# Common Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE-pffft
- common/alformat.hpp
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/almalloc.cpp
- common/almalloc.h
- common/altypes.hpp
- common/pffft.cpp
- common/pffft.h
- common/polyphase_resampler.cpp
- common/polyphase_resampler.h
- core/hrtf_loader.cpp
- examples/allafplay.cpp

</details>



OpenAL Soft maintains a robust internal utility layer designed to ensure type safety, high-performance digital signal processing (DSP), and cross-platform memory management. This infrastructure is shared across the core library, backends, and utility tools to provide a consistent environment for audio rendering.

The infrastructure is broadly categorized into numeric safety systems, mathematical abstractions, and specialized DSP primitives such as FFT and high-quality resampling.

### Infrastructure Overview

The following diagram illustrates the relationship between the shared utility components and the rest of the library.

**Infrastructure Component Relationships**
```mermaid
graph TD
    subgraph "Common Utilities"
        [altypes.hpp] --> [al::number_base]
        [almalloc.h] --> [al::allocator]
        [alformat.hpp] --> [al::format]
    end

    subgraph "DSP Infrastructure"
        [pffft.h] --> [PFFFT_Setup]
        [polyphase_resampler.h] --> [PPhaseResampler]
    end

    [Common Utilities] --> [Core Audio Pipeline]
    [DSP Infrastructure] --> [Core Audio Pipeline]
    [Common Utilities] --> [Platform Backends]
```
Sources: [common/altypes.hpp:31-116](), [common/almalloc.h:46-79](), [common/pffft.h:89-110](), [common/polyphase_resampler.h:35-44]()

---

## Numeric and Math Utilities

OpenAL Soft employs a strict numeric type system to prevent common C++ pitfalls such as implicit narrowing conversions, unexpected type promotions, and signed/unsigned mismatches. This is particularly critical in audio processing where bit-depth transitions (e.g., 16-bit PCM to 32-bit float) must be handled explicitly.

### Strict Type System
The library defines a set of strict numeric types (e.g., `i8`, `u16`, `f32`) using a CRTP (Curiously Recurring Template Pattern) base class `al::number_base`. These types require explicit conversion via `al::convert_to` when a narrowing or potentially lossy operation is performed.

*   **Type Safety**: Prevents `int` to `short` assignments without explicit casting [common/altypes.hpp:141-167]().
*   **Math Support**: Includes `alcomplex` for complex number arithmetic and `vecmat.h` for SIMD-optimized vector and matrix operations used in 3D spatialization.
*   **Bit Manipulation**: `albit.h` provides modern bit-twiddling utilities, while `opthelpers.h` contains compiler-specific optimization hints like `force_inline` [common/altypes.hpp:15]().

For details, see [Numeric and Math Utilities](#8.1).

**Sources**: [common/altypes.hpp:18-30](), [common/altypes.hpp:127-136](), [common/altypes.hpp:174-190]()

---

## FFT, Resampling, and DSP Primitives

The DSP layer provides the heavy-lifting algorithms for frequency-domain processing and sample rate conversion. These utilities are optimized for various CPU architectures (SSE, NEON, Altivec) to ensure low-latency audio rendering.

### FFT and Resampling Logic
*   **PFFFT (Pretty Fast FFT)**: A SIMD-accelerated Fast Fourier Transform implementation used for convolution effects and frequency-domain analysis. It supports real and complex transforms with lengths of the form $2^a \cdot 3^b \cdot 5^c$ [common/pffft.h:48-77]().
*   **Polyphase Resampler**: A high-quality sinc-filtered resampler used for offline processing or high-fidelity sample rate conversion. It utilizes Kaiser-windowed sinc filters to achieve high rejection in the stop-band [common/polyphase_resampler.h:8-33]().

### DSP Primitives to Code Map
The following diagram maps high-level DSP concepts to their specific implementation entities in the codebase.

**DSP Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        FFT["Fourier Transform"]
        Resample["Sample Rate Conversion"]
        Window["Kaiser Windowing"]
    end

    subgraph "Code Entity Space"
        FFT --- pffft_transform["pffft_transform()"]
        pffft_transform --- PFFFT_Setup["struct PFFFT_Setup"]
        Resample --- PPhaseResampler["struct PPhaseResampler"]
        PPhaseResampler --- init["PPhaseResampler::init()"]
        Window --- Kaiser["Kaiser() function"]
    end
```
Sources: [common/pffft.h:128-140](), [common/polyphase_resampler.cpp:84-89](), [common/polyphase_resampler.h:35-44]()

For details, see [FFT, Resampling, and DSP Primitives](#8.2).

---

## Memory and String Infrastructure

### Memory Management
OpenAL Soft uses custom allocation wrappers to ensure proper alignment for SIMD operations.
*   **`al::allocator`**: A C++ standard-compliant allocator that enforces alignment requirements [common/almalloc.h:48-79]().
*   **FAM (Flexible Array Member) Support**: Macros like `DEF_FAM_NEWDEL` simplify the management of structures with trailing dynamic arrays, common in HRTF and buffer structures [common/almalloc.h:23-43]().
*   **Smart Pointer Utilities**: `al::out_ptr` and `al::inout_ptr` facilitate interfacing between C++ smart pointers and C-style "pointer-to-pointer" APIs [common/almalloc.h:88-121]().

### String and Formatting
The library provides a unified formatting interface via `al::format`, which wraps `std::format` (C++20) or the `fmt` library depending on platform availability. It includes custom formatters for the strict numeric types to ensure they can be logged or displayed easily [common/alformat.hpp:11-25](), [common/alformattypes.hpp:9-15]().

**Sources**: [common/almalloc.h:1-18](), [common/alformat.hpp:29-41](), [common/alformattypes.cppm:21-32]()

---

# Page: Numeric and Math Utilities

# Numeric and Math Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- common/albit.h
- common/alcomplex.cpp
- common/alcomplex.h
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/alnumeric.h
- common/altypes.hpp
- common/opthelpers.h
- common/vecmat.h
- core/hrtf_loader.cpp
- examples/allafplay.cpp

</details>



OpenAL Soft employs a robust numeric type safety system and a suite of math utilities designed for high-performance audio processing. The system focuses on preventing common programming errors such as implicit narrowing conversions, signed/unsigned mismatches, and precision loss, while providing optimized primitives for DSP operations.

## Numeric Type Safety System

The core of OpenAL Soft's numeric infrastructure is a strict type system implemented via the Curiously Recurring Template Pattern (CRTP). This system replaces standard C++ primitive types with wrappers that enforce explicit conversions and prevent dangerous implicit promotions [common/altypes.hpp:170-189]().

### Strict Types
The library defines several strict types corresponding to standard fixed-width integers and floating-point numbers:
*   **Signed Integers**: `i8`, `i16`, `i32`, `i64`, `isize` [common/altypes.hpp:18-28]().
*   **Unsigned Integers**: `u8`, `u16`, `u32`, `u64`, `usize` [common/altypes.hpp:19-29]().
*   **Floating Point**: `f32` (float), `f64` (double) [common/altypes.hpp:26-27]().

These types are governed by the `al::number_base` template. They allow operations between strict types of the same underlying type but require explicit usage of `al::convert_to` or `.from()` for narrowing or cross-type operations [common/altypes.hpp:141-167]().

### Error Handling
When a conversion is performed that would result in data loss (narrowing), the system throws an `al::narrowing_error` [common/altypes.hpp:33-45](). This is particularly used in the `convert_to` utility, which checks limits at runtime if the conversion is not proven safe at compile-time [common/altypes.hpp:141-167]().

### Type Safety Mapping
The following diagram illustrates how the system bridges standard C++ "Weak" numbers to OpenAL Soft "Strict" numbers.

**Numeric Type Mapping**
```mermaid
graph TD
    subgraph "Standard C++ (Weak Numbers)"
        W_INT["int / int32_t"]
        W_UINT["unsigned / uint32_t"]
        W_FLOAT["float"]
        W_DOUBLE["double"]
    end

    subgraph "Strict Type System (altypes.hpp)"
        S_I32["struct i32"]
        S_U32["struct u32"]
        S_F32["struct f32"]
        S_F64["struct f64"]
        
        CRTP["al::number_base<Self, T>"]
    end

    W_INT -->|al::make_strict_t| S_I32
    W_UINT -->|al::make_strict_t| S_U32
    W_FLOAT -->|al::make_strict_t| S_F32
    W_DOUBLE -->|al::make_strict_t| S_F64

    S_I32 --> CRTP
    S_U32 --> CRTP
    S_F32 --> CRTP
    S_F64 --> CRTP

    S_I32 -.->|al::convert_to| W_INT
```
Sources: [common/altypes.hpp:102-115](), [common/altypes.hpp:170-189]()

## Bit Manipulation and Saturation

The `alnumeric.h` and `albit.h` headers provide low-level bitwise and arithmetic utilities optimized for audio data.

### Saturated Arithmetic
To prevent audio clipping artifacts from integer wrap-around, `al::add_sat` and `al::saturate_cast` are used:
*   **`add_sat`**: Performs addition and clamps the result to the type's maximum or minimum value upon overflow [common/alnumeric.h:29-68](). It utilizes `__builtin_add_overflow` where available [common/alnumeric.h:28]().
*   **`saturate_cast`**: Safely casts a larger numeric type to a smaller one, clamping the value to the destination range [common/alnumeric.h:70-89]().

### Bit Utilities
*   **`NextPowerOf2`**: Calculates the next power-of-two for a given integer, essential for FFT buffer sizing [common/alnumeric.h:120-133]().
*   **`al::byteswap`**: A constexpr implementation of byte swapping for endianness conversion, used in file loaders like HRTF and LAF [common/albit.h:14-21]().
*   **`RoundToZero` / `RoundFromZero`**: Utilities to align values to specific multiples [common/alnumeric.h:139-153]().

Sources: [common/alnumeric.h:26-89](), [common/albit.h:12-23](), [common/alnumeric.h:120-153]()

## Complex Number Arithmetic

Complex number operations are primarily used for Frequency Domain processing (FFT). The `alcomplex.cpp` file implements a Radix-2 In-place FFT algorithm [common/alcomplex.h:8-12]().

### Key Functions
*   **`complex_fft`**: The core iterative implementation of the Danielson-Lanczos lemma [common/alcomplex.cpp:110-150]().
*   **`forward_fft` / `inverse_fft`**: Wrappers for `complex_fft` with signs `-1.0` and `1.0` respectively [common/alcomplex.h:18-26]().
*   **`complex_hilbert`**: Calculates the discrete-time analytical signal using the Hilbert transform [common/alcomplex.h:35]().

The implementation uses pre-calculated bit-reversal tables for indices up to 11-bit (2048 elements) to accelerate the permutation step of the FFT [common/alcomplex.cpp:68-90]().

Sources: [common/alcomplex.h:1-38](), [common/alcomplex.cpp:110-150](), [common/alcomplex.cpp:68-90]()

## Vector and Matrix Math

OpenAL Soft includes a lightweight 3D math library in `vecmat.h` tailored for spatial audio calculations (e.g., listener/source transformations).

### `al::Vector`
A 4-element float vector (aligned to 16 bytes for SIMD friendliness) [common/vecmat.h:15-16]().
*   **`normalize()`**: Normalizes the first three components (X, Y, Z) and returns the original length [common/vecmat.h:51-65]().
*   **`cross_product()`**: Standard 3D cross product [common/vecmat.h:67-74]().
*   **`dot_product()`**: Standard 3D dot product [common/vecmat.h:76-77]().

### `al::Matrix`
A 4x4 float matrix used for coordinate space transformations [common/vecmat.h:80-81]().
*   **`Identity()`**: Returns a 4x4 identity matrix [common/vecmat.h:103-110]().
*   **`operator*`**: Multiplies a Matrix by a Vector, producing a transformed Vector [common/vecmat.h:112-121]().

Sources: [common/vecmat.h:13-123]()

## Optimization Helpers

The `opthelpers.h` header defines macros and inline functions to assist the compiler in generating optimal machine code.

| Macro / Function | Purpose |
| :--- | :--- |
| `force_inline` | Forces the compiler to inline a function across translation units [common/opthelpers.h:22-30](). |
| `ASSUME(x)` | Informs the compiler that condition `x` is always true, enabling aggressive optimization [common/opthelpers.h:37-47](). |
| `LIFETIMEBOUND` | Clang/MSVC attribute to catch use-after-free of returned references [common/opthelpers.h:55-63](). |
| `NONBLOCKING` | Marks functions that must not block, used for real-time mixer safety [common/opthelpers.h:65-69](). |
| `al::get_not_null` | Safely retrieves a raw pointer from a `gsl::not_null` smart pointer while providing an `ASSUME` hint [common/opthelpers.h:81-87](). |

Sources: [common/opthelpers.h:1-91]()

## Numeric Conversion and Formatting

The system integrates with `fmt` (and C++20 `std::format`) to allow strict types to be printed seamlessly.

**Data Flow: Strict Type Formatting**
```mermaid
graph LR
    subgraph "Input Space"
        VAL["i32(42)"]
    end

    subgraph "Formatting Pipeline (alformattypes.hpp)"
        SF["al::strict_formatter"]
        CONV["al::convert_to<T>"]
        BASE["fmt::formatter<T>"]
    end

    subgraph "Output Space"
        STR["'42'"]
    end

    VAL --> SF
    SF --> CONV
    CONV --> BASE
    BASE --> STR
```

The `strict_formatter` template specializes the `formatter` for all strict types, automatically converting the internal `c_val` to its underlying type during string generation [common/alformattypes.hpp:9-15]().

Sources: [common/alformattypes.hpp:1-32](), [common/altypes.hpp:141-167]()

---

# Page: FFT, Resampling, and DSP Primitives

# FFT, Resampling, and DSP Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE-pffft
- al/eax/fx_slots.cpp
- al/eax/fx_slots.h
- alsoft-modules/hann_window.cppm
- common/bitset.hpp
- common/hann_window.hpp
- common/pffft.cpp
- common/pffft.h
- common/polyphase_resampler.cpp
- common/polyphase_resampler.h
- core/bs2b.cpp
- core/bs2b.h
- core/bsinc_defs.h
- core/bsinc_tables.cpp
- core/bsinc_tables.h
- core/cubic_tables.cpp
- core/cubic_tables.h
- core/filters/biquad.cpp
- core/filters/biquad.h
- core/filters/nfc.cpp
- core/filters/nfc.h
- core/filters/splitter.cpp
- core/filters/splitter.h
- core/mastering.cpp
- core/mastering.h

</details>



This page details the fundamental digital signal processing (DSP) building blocks used throughout OpenAL Soft. These primitives include high-performance Fourier transforms, sophisticated resampling algorithms using polyphase filters and Sinc interpolation, and a suite of standard filters (Biquad, NFC, Band-splitters) used for effects and spatial audio processing.

## Fast Fourier Transform (PFFFT)

OpenAL Soft utilizes **PFFFT** (Pretty Fast FFT), a high-performance 1D FFT implementation based on FFTPACKv4, heavily optimized for SIMD instructions (SSE, Altivec, NEON) `[common/pffft.cpp:52-56]()`.

### Implementation Details
*   **Transform Types**: Supports real and complex transforms `[common/pffft.h:98]()`.
*   **Performance**: Optimized for lengths $N = (2^a) \cdot (3^b) \cdot (5^c)$, where $a \ge 5$ `[common/pffft.h:61-63]()`.
*   **SIMD Support**: Provides specialized kernels for x86 (SSE), ARM (NEON), and PowerPC (Altivec) `[common/pffft.cpp:102-152]()`.
*   **Memory Alignment**: Requires 16-byte alignment for input/output buffers to facilitate SIMD operations `[common/pffft.h:65-68]()`.

### Key Functions
| Function | Description |
| :--- | :--- |
| `pffft_new_setup` | Precomputes twiddle factors and bit-reversal tables for a given $N$ `[common/pffft.h:110]()`. |
| `pffft_transform` | Performs the FFT in an internal "SIMD-friendly" order for maximum speed `[common/pffft.h:128]()`. |
| `pffft_transform_ordered` | Performs the FFT and reorders to canonical interleaved complex format `[common/pffft.h:140]()`. |
| `pffft_zconvolve_accumulate` | Directly multiplies and accumulates in the frequency domain without reordering `[common/pffft.h:174]()`. |

**Sources:** `[common/pffft.cpp:1-56]()`, `[common/pffft.h:48-174]()`

---

## Resampling and Interpolation

OpenAL Soft provides several resampling strategies depending on the required quality and performance profile.

### Polyphase Resampler
The `PPhaseResampler` implements an upsample-filter-downsample operation using a polyphase filterbank `[common/polyphase_resampler.cpp:167-168]()`.

*   **Filter Design**: Uses a Kaiser-windowed Sinc filter `[common/polyphase_resampler.cpp:138-140]()`.
*   **Stop-band Rejection**: Configured for -180 dB rejection `[common/polyphase_resampler.cpp:154]()`.
*   **GCD Reduction**: Calculates the resampling ratio $P/Q$ using the greatest common divisor of source and destination rates `[common/polyphase_resampler.cpp:142-144]()`.

### BSinc (Band-limited Sinc) Interpolation
BSinc is the highest quality resampler used in the mixer. It uses precomputed tables of Kaiser-windowed Sinc coefficients `[core/bsinc_tables.cpp:172-175]()`.

*   **Variants**:
    *   **bsinc12**: 11th order (12-point) with 60dB rejection `[core/bsinc_tables.cpp:150]()`.
    *   **bsinc24**: 23rd order (24-point) with 60dB rejection `[core/bsinc_tables.cpp:151]()`.
    *   **bsinc48**: 47th order (48-point) with 80dB rejection `[core/bsinc_tables.cpp:155]()`.
*   **Dynamic Scaling**: When downsampling, the filter order can scale up to double its size (e.g., 24-point becomes 48-point) to maintain consistent frequency response `[core/bsinc_tables.cpp:188-191]()`.

### Cubic Interpolation
For lower CPU overhead, `CubicFilter` provides interpolation using either Catmull-Rom splines or Gaussian-like filters (inspired by the SNES DSP) `[core/cubic_tables.cpp:14-23]()`.

*   **SplineTable**: Retains more high-frequency content but increases aliasing harmonics `[core/cubic_tables.cpp:78-80]()`.
*   **GaussianTable**: Smoother response with phase adjustment for better preservation `[core/cubic_tables.cpp:21-23]()`.

**Sources:** `[common/polyphase_resampler.cpp:138-164]()`, `[core/bsinc_tables.cpp:115-156]()`, `[core/cubic_tables.cpp:39-106]()`

---

## DSP Filter Primitives

### Biquad Filters
The `BiquadFilter` class implements a Transposed Direct Form II biquad `[core/filters/biquad.cpp:182-186]()`. This form is preferred for floating-point processing as it minimizes overflow and favors summing similar-sized values.

*   **Supported Types**: HighShelf, LowShelf, Peaking, LowPass, HighPass, and BandPass `[core/filters/biquad.h:24-38]()`.
*   **Interpolation**: `BiquadInterpFilter` supports smooth parameter transitions over `InterpSteps` (default 8) to prevent audio pops during property updates `[core/filters/biquad.cpp:21-30]()`.

### Near-Field Control (NFC) Filters
NFC filters compensate for the proximity effect (bass boost) in Ambisonics `[core/filters/nfc.cpp:11-17]()`.
*   **Function**: Applies a low-shelf filter combining a bass-boost for source distance and a bass-cut for speaker distance `[core/filters/nfc.cpp:23-26]()`.
*   **Stability**: Always requires a finite control distance to avoid infinite DC gain `[core/filters/nfc.cpp:31-34]()`.

### Band Splitter
`BandSplitter` divides a signal into two phase-matching frequency bands (Low and High) `[core/filters/splitter.h:8-9]()`. It is used in effects like Reverb and the Mastering Limiter to apply different gains or processing to different frequency ranges.

**Sources:** `[core/filters/biquad.h:40-50]()`, `[core/filters/nfc.cpp:11-47]()`, `[core/filters/splitter.cpp:15-26]()`

---

## Mastering Limiter

The `Compressor` class implements a feed-forward dynamic range compressor/limiter operating in the log domain `[core/mastering.cpp:164-168]()`.

### Processing Pipeline
1.  **Side-chain Detection**: Calculates Peak and RMS levels of the input `[core/mastering.h:58-59]()`.
2.  **Sliding Hold**: A sliding window maximum implementation (descending maxima) used to hold peak levels for a specific duration `[core/mastering.cpp:39-44]()`.
3.  **Gain Calculation**: Computes the required gain reduction based on threshold, ratio (slope), and knee width `[core/mastering.cpp:170-185]()`.
4.  **Automation**: Can automatically adjust Knee width, Attack/Release times, and Post-Gain (Make-up gain) `[core/mastering.h:88-95]()`.

**Resampling and DSP Logic Flow**
The following diagram illustrates how these primitives interact during a typical voice rendering cycle.

```mermaid
graph TD
    subgraph "Voice Rendering [Voice::mix]"
        A["Source Samples"] --> B["Resampler [BSinc/Cubic]"]
        B --> C["Distance Comp / NFC [NfcFilter]"]
        C --> D["Panning / Ambisonics"]
    end

    subgraph "Mastering [DeviceBase::renderSamples]"
        D --> E["Post-Processing (HRTF/UHJ)"]
        E --> F["Mastering Limiter [Compressor]"]
        F --> G["Dithering / Output"]
    end

    subgraph "Filter Entities"
        H["BiquadFilter"]
        I["BandSplitter"]
        J["PFFFT_Setup"]
    end
```
**Sources:** `[core/mastering.cpp:24-86]()`, `[core/mastering.h:26-66]()`

---

## BS2B Cross-feed Filter
OpenAL Soft includes the Bauer Stereophonic-to-Binaural (BS2B) library to improve headphone listening of stereo content. It emulates the acoustic cross-feed that occurs when listening to loudspeakers.

*   **Implementation**: Consists of two low-pass filters and two high-feed filters per channel to simulate the delay and frequency attenuation of sound traveling to the opposite ear.

**Sources:** `[core/bs2b.cpp]()`, `[core/bs2b.h]()`

---

## DSP Primitive Mapping

This table maps natural language DSP concepts to the specific code entities implementing them.

| DSP Concept | Code Entity | Implementation File |
| :--- | :--- | :--- |
| **Fourier Transform** | `PFFFT_Setup` / `pffft_transform` | `[common/pffft.cpp]()` |
| **High-Quality Resampling** | `BSincFilterArray` / `bsinc_hdr` | `[core/bsinc_tables.cpp]()` |
| **IIR Filter** | `BiquadFilter` | `[core/filters/biquad.cpp]()` |
| **Ambisonic Proximity** | `NfcFilter` | `[core/filters/nfc.cpp]()` |
| **Crossover / Band Split** | `BandSplitter` | `[core/filters/splitter.cpp]()` |
| **Dynamic Range Control** | `Compressor` | `[core/mastering.cpp]()` |

**Sources:** `[common/pffft.h:92-110]()`, `[core/bsinc_tables.cpp:150-155]()`, `[core/filters/biquad.h:40]()`, `[core/filters/nfc.h]()`, `[core/filters/splitter.h:9]()`, `[core/mastering.h:26]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- al/auxeffectslot.cpp
- al/auxeffectslot.h
- al/buffer.cpp
- al/buffer.h
- al/eax/effect.h
- al/source.cpp
- al/source.h
- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/backends/coreaudio.cpp
- alc/backends/dsound.cpp
- alc/backends/opensl.cpp
- alc/backends/pipewire.cpp
- alc/backends/pulseaudio.cpp
- alc/backends/wasapi.cpp
- alc/backends/winmm.cpp
- alc/effects/autowah.cpp
- alc/effects/compressor.cpp
- alc/effects/convolution.cpp
- alc/effects/equalizer.cpp
- alc/effects/modulator.cpp
- alc/effects/reverb.cpp
- alc/effects/vmorpher.cpp
- alc/panning.cpp
- appveyor.yml
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/altypes.hpp
- config.h.in
- core/ambidefs.cpp
- core/ambidefs.h
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/hrtf_loader.cpp
- core/uhjfilter.cpp
- core/uhjfilter.h
- core/voice.cpp
- core/voice.h
- examples/allafplay.cpp
- utils/uhjdecoder.cpp
- utils/uhjencoder.cpp

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within OpenAL Soft. It serves as a technical reference for engineers to understand the implementation details and data structures associated with audio processing and management.

## Core Domain Concepts

### Device and Context
In OpenAL Soft, the **Device** represents the hardware or software audio output/input target, while the **Context** represents a specific instance of the OpenAL state machine (sources, buffers, effects) associated with a device.

*   **DeviceBase**: The internal representation of an audio device. It manages the mixer state, HRTF data, and the backend interface.
    *   Defined in: `[core/device.h:118-294]()`
    *   Implementation: `[alc/alc.cpp:2534-2782]()` (alcOpenDevice)
*   **ContextBase**: The internal representation of an OpenAL context. It holds the lists of sources, effect slots, and handles the property update pipeline.
    *   Defined in: `[core/context.h:103-214]()`
    *   Implementation: `[alc/alc.cpp:3225-3511]()` (alcCreateContext)

### Objects and Management
*   **Source**: An object that produces sound. In code, `al::Source` holds the API-side state, while `Voice` represents the mixer-side active sound.
    *   `al::Source` defined in: `[al/source.h:120-194]()`
    *   `Voice` defined in: `[core/voice.h:134-219]()`
*   **Buffer**: A container for PCM audio data.
    *   `al::Buffer` defined in: `[al/buffer.h:35-78]()`
*   **Auxiliary Effect Slot**: A destination for source sends where effects (like reverb) are applied.
    *   `al::EffectSlot` defined in: `[al/auxeffectslot.h:54-94]()`

## Codebase Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ALC** | Audio Library Context. The API layer for device and context management. | `[alc/alc.cpp:1-100]()` |
| **EFX** | Effects Extension. The framework for environmental audio and effects. | `[AL/efx.h:1-20]()` |
| **HRTF** | Head-Related Transfer Function. Used for spatializing audio over headphones. | `[core/hrtf.h:43-85]()` |
| **B-Format** | The standard format for Ambisonics (W, X, Y, Z channels). | `[core/ambidefs.h:31-62]()` |
| **NFC** | Near-Field Compensation. Filters used to account for source proximity. | `[core/filters/nfc.h:10-35]()` |
| **UHJ** | A hierarchy of stereo-compatible Ambisonic encoding (2-channel, 3-channel). | `[core/uhjfilter.h:12-45]()` |
| **BSinc** | Band-limited Sinc interpolation. A high-quality resampling method. | `[core/bsinc_defs.h:10-40]()` |

## Data Flow & Architecture Diagrams

### From API Thread to Mixer Thread
OpenAL Soft uses a lock-free property update pipeline to move state changes from the application thread (API) to the real-time mixer thread.

**System Entity Mapping: Property Updates**
```mermaid
graph TD
    subgraph "API Thread (Natural Language Space)"
        A["alSourcef(AL_GAIN)"] --> B["al::Source"]
        B --> C["UpdateSourceProps"]
    end

    subgraph "Code Entity Space"
        C --> D["ContextBase::mFreeVoiceProps"]
        D -- "Atomic Exchange" --> E["VoicePropsItem"]
        E --> F["Voice::mUpdate"]
    end

    subgraph "Mixer Thread (Real-Time)"
        F --> G["Voice::mix"]
        G --> H["Apply Gain/Panning"]
    end
```
*Sources: `[al/source.cpp:206-255]()`, `[core/voice.cpp:179-183]()`*

### Audio Rendering Pipeline
The following diagram illustrates how audio samples move through the system, from source buffers to the hardware backend.

**System Entity Mapping: Rendering Pipeline**
```mermaid
graph LR
    subgraph "Voice Processing"
        V["Voice::mix"] --> R["Resampler (SelectResampler)"]
        R --> F["Filters (NFC/Biquad)"]
        F --> P["Panning (MixDirectHrtf / MixSamplesOut)"]
    end

    subgraph "Global Mixing"
        P --> DB["DeviceBase::MixBuffer"]
        DB --> E["EffectSlot::Process"]
        E --> M["Mastering (Limiter/Dither)"]
    end

    subgraph "Backend Output"
        M --> B["BackendBase::renderSamples"]
        B --> HW["WASAPI / PipeWire / Pulse"]
    end
```
*Sources: `[core/voice.cpp:129-183]()`, `[alc/alu.cpp:167-238]()`, `[alc/alc.cpp:112-166]()`*

## Technical Terms Detail

### Sub-List Allocation
To maintain performance and cache locality, OpenAL Soft uses a "sub-list" allocator for objects like Sources and Buffers. Instead of allocating one at a time, it allocates blocks (typically 64 objects).

*   **Implementation**: `SubListAllocator` is a typedef for `al::allocator<std::array<T, 64>>`.
*   **Usage**: Seen in `al/source.cpp` for managing `al::Source` objects.
*   **Citations**: `[al/source.cpp:93-95]()`, `[al/buffer.cpp:78-80]()`

### SIMD Dispatch
OpenAL Soft detects CPU capabilities at runtime and dispatches performance-critical functions (mixing, resampling, HRTF) to SIMD-optimized versions (SSE, NEON).

*   **Function Selection**: `SelectResampler`, `SelectHrtfMixer`, and `SelectMixer`.
*   **Implementation**: `[alc/alu.cpp:125-138]()` (Hrtf Mixer selection), `[alc/alu.cpp:167-238]()` (Resampler selection).

### Ambisonics Scaling and Layout
OpenAL Soft supports multiple Ambisonic standards for input and output.
*   **Layouts**: `FuMa` (Traditional) and `ACN` (Ambisonic Channel Numbering).
*   **Scaling**: `FuMa`, `SN3D`, and `N3D` (MaxN).
*   **Citations**: `[alc/panning.cpp:135-156]()`, `[core/ambidefs.h:31-62]()`

### EAX Compatibility
OpenAL Soft includes a compatibility layer for EAX (Environmental Audio Extensions).
*   **EaxCall**: Encapsulates an EAX property request.
*   **EaxCommitter**: Manages the batching and application of EAX state changes.
*   **Citations**: `[al/source.cpp:73-78]()`, `[al/auxeffectslot.cpp:58-63]()`

## Math and Numeric Types
OpenAL Soft uses strict numeric types to prevent accidental narrowing and sign errors.
*   **al::number_base**: A CRTP base for strict types like `i32`, `u32`, `f32`.
*   **narrowing_error**: Exception thrown when a conversion would lose data.
*   **Citations**: `[common/altypes.hpp:18-46]()`, `[common/altypes.hpp:170-190]()`

Sources: `[core/device.h:118-294]()`, `[alc/alc.cpp:2534-2782]()`, `[al/source.h:120-194]()`, `[core/voice.h:134-219]()`, `[al/source.cpp:206-255]()`, `[alc/alu.cpp:167-238]()`, `[common/altypes.hpp:18-190]()`.