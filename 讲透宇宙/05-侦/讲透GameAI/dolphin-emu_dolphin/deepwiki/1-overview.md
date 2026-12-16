<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AndroidSetup.md
- BuildMacOSUniversalBinary.py
- CMake/DolphinInjectVersionInfo.cmake
- CMake/ScmRevGen.cmake
- CMakeLists.txt
- Contributing.md
- Languages/Languages.vcxproj
- Readme.md
- Source/.clang-format
- Source/Android/app/.gitignore
- Source/Android/code-style-java.xml
- Source/Core/AudioCommon/CMakeLists.txt
- Source/Core/Common/Analytics.cpp
- Source/Core/Common/Analytics.h
- Source/Core/Common/CMakeLists.txt
- Source/Core/Common/Common.h
- Source/Core/Common/SCMRevGen.vcxproj
- Source/Core/Common/Version.cpp
- Source/Core/Common/Version.h
- Source/Core/Common/make_scmrev.h.js
- Source/Core/Common/scmrev.h.in
- Source/Core/Core/CMakeLists.txt
- Source/Core/DiscIO/CMakeLists.txt
- Source/Core/DolphinLib.props
- Source/Core/MacUpdater/AppDelegate.h
- Source/Core/MacUpdater/CMakeLists.txt
- Source/Core/MacUpdater/Info.plist.in
- Source/Core/MacUpdater/Main.storyboard
- Source/Core/MacUpdater/ViewController.h
- Source/Core/MacUpdater/ViewController.m
- Source/Core/UICommon/CMakeLists.txt
- Source/Core/VersionInfo.plist.in
- Source/Core/VideoCommon/CMakeLists.txt
- Source/PCH/pch.h
- Source/VSProps/Base.Macros.props
- Source/VSProps/Configuration.Base.props
- Tools/lint.sh
- Tools/mac-codesign.sh

</details>



## Purpose and Scope

Dolphin is a cross-platform emulator for the Nintendo GameCube and Wii consoles. This document provides an architectural overview of the Dolphin codebase, covering its major subsystems, library structure, and how components interact during emulation. For detailed information on specific subsystems, refer to:

- Architecture details: [Architecture Overview](#1.1)
- Build system specifics: [Build System](#1.2)
- Core emulation internals: [Core Emulation System](#2)
- Graphics pipeline: [Graphics System](#3)
- Platform-specific implementations: See individual subsystem pages

## High-Level Architecture

Dolphin is organized as a modular system with clear separation between platform-independent emulation logic, platform-specific UI implementations, and pluggable backend systems. The architecture follows a layered approach where the core emulation engine remains isolated from UI and platform concerns.

```mermaid
graph TB
    subgraph "User Interface Layer"
        QtUI["Qt Desktop UI<br/>Source/Core/DolphinQt"]
        AndroidUI["Android UI<br/>Source/Android"]
        NoGUI["NoGUI/CLI<br/>DolphinNoGUI"]
    end
    
    subgraph "Core Emulation"
        Core["libcore<br/>Core emulation engine"]
        System["Core::System<br/>System state container"]
        Boot["BootManager<br/>Game initialization"]
    end
    
    subgraph "Hardware Emulation"
        PowerPC["PowerPC CPU<br/>HW/CPU.cpp"]
        JIT["JIT Compilers<br/>Jit64, JitArm64"]
        IOS["IOS::HLE::Kernel<br/>Wii OS emulation"]
        HW["Hardware Components<br/>DVD, EXI, SI, Memory"]
    end
    
    subgraph "Graphics & Audio"
        VideoCommon["libvideocommon<br/>AbstractGfx interface"]
        Backends["Video Backends<br/>Vulkan, OpenGL, D3D, Metal"]
        AudioCommon["libaudiocommon<br/>Mixer, sound streams"]
    end
    
    subgraph "Supporting Libraries"
        Common["libcommon<br/>Utilities, Config system"]
        DiscIO["libdiscio<br/>Disc format handling"]
        InputCommon["libinputcommon<br/>Controller management"]
    end
    
    QtUI --> Core
    AndroidUI --> Core
    NoGUI --> Core
    
    Core --> System
    Core --> Boot
    System --> PowerPC
    System --> IOS
    System --> HW
    PowerPC --> JIT
    
    Core --> VideoCommon
    Core --> AudioCommon
    VideoCommon --> Backends
    
    Core --> Common
    Core --> DiscIO
    Core --> InputCommon
```

**Sources:** [CMakeLists.txt:1-158](), [Source/Core/Core/CMakeLists.txt:1-20](), [Source/Core/Core/Core.h:1-50]()

## Library Structure

The codebase is divided into several core libraries, each with specific responsibilities. The libraries are designed to minimize dependencies and allow independent compilation.

### Core Libraries

```mermaid
graph LR
    subgraph "Foundation"
        Common["libcommon<br/>Common utilities"]
    end
    
    subgraph "Data Access"
        DiscIO["libdiscio<br/>Volume, Blob, formats"]
    end
    
    subgraph "Emulation Core"
        Core["libcore<br/>CPU, HW, IOS, Boot"]
        AudioCommon["libaudiocommon<br/>Mixer, streams"]
        VideoCommon["libvideocommon<br/>Graphics abstraction"]
    end
    
    subgraph "Video Backends"
        VideoOGL["libvideoogl<br/>OpenGL"]
        VideoVulkan["libvideovulkan<br/>Vulkan"]
        VideoD3D["libvideod3d<br/>Direct3D 11"]
        VideoD3D12["libvideod3d12<br/>Direct3D 12"]
        VideoMetal["libvideometal<br/>Metal (macOS)"]
    end
    
    subgraph "User Interface"
        UICommon["libuicommon<br/>Shared UI logic"]
    end
    
    Core --> Common
    Core --> DiscIO
    Core --> AudioCommon
    Core --> VideoCommon
    
    VideoCommon --> VideoOGL
    VideoCommon --> VideoVulkan
    VideoCommon --> VideoD3D
    VideoCommon --> VideoD3D12
    VideoCommon --> VideoMetal
    
    UICommon --> Core
```

**Sources:** [Source/Core/Core/CMakeLists.txt:1-272](), [Source/Core/VideoCommon/CMakeLists.txt:1-237](), [Source/Core/Common/CMakeLists.txt:1-169]()

### Library Dependencies

| Library | Purpose | Key Dependencies |
|---------|---------|------------------|
| `libcommon` | Cross-platform utilities, configuration system, networking | enet, fmt, mbedtls, minizip-ng [Source/Core/Common/CMakeLists.txt:180-195]() |
| `libcore` | CPU emulation, hardware emulation, IOS, boot management | libcommon, libdiscio, libaudiocommon [Source/Core/Core/CMakeLists.txt:273-276]() |
| `libvideocommon` | Graphics abstraction layer, shader generation | libcore, glslang, xxhash [Source/Core/VideoCommon/CMakeLists.txt:239-251]() |
| `libaudiocommon` | Audio mixing, stream management | libcommon, cubeb (optional) [Source/Core/AudioCommon/CMakeLists.txt:86-95]() |
| `libdiscio` | Disc image parsing, volume abstraction | libcore, bzip2, lzma, zstd [Source/Core/DiscIO/CMakeLists.txt:71-83]() |

## Major Subsystems

### Core Emulation System

The core emulation system is centered around the `Core` namespace, which manages the emulation state and lifecycle.

**Key Components:**
- `Core::Init()` - Initializes emulation state [Source/Core/Core/Core.cpp:59]()
- `BootManager` - Manages the transition from UI to emulated code [Source/Core/Core/BootManager.h:20]()
- `CPU::Run()` - Main execution loop for the PowerPC CPU [Source/Core/Core/HW/CPU.h:149]()
- `MemoryInterface` - Handles GameCube/Wii memory mapping [Source/Core/Core/HW/MemoryInterface.h:269]()

### Configuration System

Configuration uses a layered priority system. Higher-priority layers override lower ones, enabling per-game settings and NetPlay overrides.

**Sources:** [Source/Core/Core/ConfigManager.h:58](), [Source/Core/Common/Config/Layer.h:37](), [Source/Core/Core/ConfigLoaders/BaseConfigLoader.h:48]()

### Graphics Pipeline

The graphics system uses an abstract interface (`AbstractGfx`) to support multiple rendering backends. Each backend implements the same interface, allowing runtime backend switching.

**Key Classes:**
- `AbstractGfx` - Base graphics interface [Source/Core/VideoCommon/AbstractGfx.h:5]()
- `ShaderCache` - Compiles and caches shaders [Source/Core/VideoCommon/ShaderCache.h:168]()
- `TextureCacheBase` - Manages texture caching [Source/Core/VideoCommon/TextureCacheBase.h:178]()
- `VideoConfig` - Holds the current graphics settings [Source/Core/VideoCommon/VideoConfig.h:226]()

### NetPlay and Determinism

NetPlay uses a client-server architecture where the server enforces determinism by synchronizing configuration and input timing.

**Sources:** [Source/Core/Core/Config/NetplaySettings.h:38](), [Source/Core/Common/ENet.h:60]()

## Platform Support

Dolphin supports multiple platforms through conditional compilation and platform-specific implementations:

| Platform | Build System | Video Backends | Audio Backends |
|----------|-------------|----------------|----------------|
| Windows (x64) | MSVC, CMake | D3D11, D3D12, Vulkan, OpenGL | WASAPI, Cubeb |
| Linux | GCC/Clang, CMake | Vulkan, OpenGL | ALSA, Pulse, Cubeb |
| macOS | Clang, CMake | Metal, Vulkan, OpenGL | Cubeb |
| Android | NDK, CMake | Vulkan, OpenGL | OpenSLES, Cubeb |

**Sources:** [CMakeLists.txt:26-148](), [Source/Core/AudioCommon/CMakeLists.txt:16-84](), [Source/Core/Common/CMakeLists.txt:229-280]()

## Build System

The build system is based on CMake, providing a unified way to configure the project across different operating systems and compilers.

### Key Build Options

- `USE_SYSTEM_LIBS`: Toggle between bundled and system libraries [CMakeLists.txt:80]().
- `ENABLE_QT`: Enable the Qt-based desktop user interface [CMakeLists.txt:86]().
- `ENABLE_VULKAN`: Include the Vulkan video backend [CMakeLists.txt:95]().
- `USE_RETRO_ACHIEVEMENTS`: Enable RetroAchievements integration [CMakeLists.txt:99]().

For more information, see [Build System](#1.2).

**Sources:** [CMakeLists.txt:4-158](), [Readme.md:57-124]()

---

