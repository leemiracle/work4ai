# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Data/dolphin-emu-nogui.6
- Data/dolphin-emu.6
- Installer/dolphin-emu.spec
- Languages/po/qt-strings.pot
- Languages/update-source-strings.sh
- Languages/update-translated-strings.sh
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/viewholder/SwitchSettingViewHolder.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/utils/ActivityTracker.kt
- Source/Android/jni/ActivityTracker.cpp
- Source/Core/AudioCommon/CMakeLists.txt
- Source/Core/AudioCommon/CubebStream.cpp
- Source/Core/AudioCommon/CubebStream.h
- Source/Core/AudioCommon/CubebUtils.cpp
- Source/Core/AudioCommon/CubebUtils.h
- Source/Core/Common/Assert.h
- Source/Core/Common/CMakeLists.txt
- Source/Core/Common/CommonPaths.h
- Source/Core/Common/FileUtil.cpp
- Source/Core/Common/FileUtil.h
- Source/Core/Common/FormatUtil.h
- Source/Core/Common/Logging/Log.h
- Source/Core/Common/Logging/LogManager.cpp
- Source/Core/Common/Logging/LogManager.h
- Source/Core/Common/MsgHandler.cpp
- Source/Core/Common/MsgHandler.h
- Source/Core/Core/CMakeLists.txt
- Source/Core/Core/HW/EXI/EXI_DeviceMic.cpp
- Source/Core/Core/HW/EXI/EXI_DeviceMic.h
- Source/Core/DiscIO/CMakeLists.txt
- Source/Core/DolphinLib.props
- Source/Core/DolphinQt/Config/LogConfigWidget.cpp
- Source/Core/DolphinQt/Config/LogConfigWidget.h
- Source/Core/DolphinQt/Translation.cpp
- Source/Core/UICommon/CMakeLists.txt
- Source/Core/UICommon/UICommon.cpp
- Source/Core/UICommon/UICommon.h
- Source/Core/VideoCommon/CMakeLists.txt
- Source/Core/VideoCommon/VideoCommon.h

</details>



Dolphin Emulator is a GameCube and Wii emulator with a modular architecture supporting multiple platforms (Windows, Linux, macOS, Android) and CPU architectures (x86-64, ARM64). The codebase is organized into core libraries that provide clear separation of concerns.

## Library Structure

Dolphin is structured as a collection of specialized libraries, each handling a distinct aspect of emulation:

| Library | Location | Purpose |
|---------|----------|---------|
| `common` | [Source/Core/Common/]() | Platform abstraction, utilities, logging, and base configuration |
| `core` | [Source/Core/Core/]() | Emulation core, CPU/hardware emulation, IOS, and NetPlay |
| `videocommon` | [Source/Core/VideoCommon/]() | Graphics pipeline abstraction, shader generation, and texture management |
| `audiocommon` | [Source/Core/AudioCommon/]() | Audio pipeline abstraction, mixing, and backends |
| `discio` | [Source/Core/DiscIO/]() | Disc image formats, volume abstraction, and blob reading |
| `inputcommon` | [Source/Core/InputCommon/]() | Controller interface, input handling, and backend abstraction |
| `uicommon` | [Source/Core/UICommon/]() | Shared UI logic and configuration initialization |

Platform-specific code is separated into distinct modules:
- Qt Desktop UI: [Source/Core/DolphinQt/]()
- Android UI: [Source/Android/]()
- Video backends: [Source/Core/VideoBackends/]()

Sources: [Source/Core/Common/CMakeLists.txt:1-169](), [Source/Core/Core/CMakeLists.txt:1-574](), [Source/Core/VideoCommon/CMakeLists.txt:1-237](), [Source/Core/AudioCommon/CMakeLists.txt:1-14]()

## High-Level Component Architecture

The following diagram shows how the major components interact during emulation:

**Diagram: Core Component Interaction**
```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        QtUI["DolphinQt::MainWindow"]
        AndroidUI["org.dolphinemu.dolphinemu"]
    end
    
    subgraph Core["Core Emulation (libcore)"]
        CoreSystem["Core::System"]
        CoreState["Core::State<br/>(Uninitialized/Running/Paused/Stopping)"]
        PowerPC["PowerPC::PowerPC"]
        JitInterface["PowerPC::JitInterface"]
        MMU["PowerPC::MMU"]
        HW["HW::Init/Shutdown"]
        IOS["IOS::HLE::Kernel"]
    end
    
    subgraph Video["Graphics (libvideocommon + backends)"]
        VideoCommon["VideoCommon::AbstractGfx"]
        Fifo["VideoCommon::Fifo"]
        VideoBackends["g_video_backend<br/>(OGL/Vulkan/D3D11/D3D12/Metal)"]
    end
    
    subgraph Audio["Audio (libaudiocommon)"]
        DSPEmulator["DSPEmulator<br/>(HLE/LLE)"]
        AudioCommon["AudioCommon::Mixer"]
    end
    
    subgraph Input["Input (libinputcommon)"]
        ControllerInterface["ciface::ControllerInterface"]
        GCPad["Pad::GetStatus"]
        Wiimote["Wiimote::GetState"]
    end
    
    subgraph Disc["Disc I/O (libdiscio)"]
        Volume["DiscIO::Volume"]
        BlobReader["DiscIO::BlobReader"]
    end
    
    QtUI --> CoreSystem
    AndroidUI --> CoreSystem
    
    CoreSystem --> CoreState
    CoreSystem --> PowerPC
    CoreSystem --> HW
    CoreSystem --> IOS
    
    PowerPC --> JitInterface
    PowerPC --> MMU
    
    CoreSystem --> Fifo
    Fifo --> VideoCommon
    VideoCommon --> VideoBackends
    
    CoreSystem --> DSPEmulator
    DSPEmulator --> AudioCommon
    
    CoreSystem --> ControllerInterface
    ControllerInterface --> GCPad
    ControllerInterface --> Wiimote
    
    CoreSystem --> Volume
    Volume --> BlobReader
```

Sources: [Source/Core/Core/Core.cpp:59-62](), [Source/Core/Core/BootManager.h:19-20](), [Source/Core/UICommon/UICommon.cpp:126-145]()

## Core Emulation System

The `core` library ([Source/Core/Core/]()) manages the emulation lifecycle and coordinates all subsystems. The `Core::System` class is the central singleton that owns all emulation state.

**Diagram: Core Execution and Threading Model**
```mermaid
graph TB
    subgraph HostThread["Host Thread (UI)"]
        Init["Core::Init()"]
        Stop["Core::Stop()"]
        HostDispatch["Core::HostDispatchJobs()"]
    end
    
    subgraph EmuThread["Emulation Thread (s_emu_thread)"]
        EmuThreadFunc["EmuThread()"]
        BootUp["CBoot::BootUp()"]
        CpuThreadFunc["CpuThread()"]
        VideoGuard["GetInitializedVideoGuard()"]
    end
    
    subgraph CPUThread["CPU Thread (Dual-Core) or Same Thread (Single-Core)"]
        CPURun["CPU::Run()"]
        PowerPCRun["PowerPC::SingleStep() or JIT"]
        MMUAccess["MMU::Read/Write"]
    end
    
    subgraph GPUThread["GPU Thread (Dual-Core Only)"]
        FifoRunGpuLoop["Fifo::RunGpuLoop()"]
        VideoBackendRender["g_video_backend->Video_GatherPipeBursted()"]
    end
    
    Init --> EmuThreadFunc
    EmuThreadFunc --> BootUp
    EmuThreadFunc --> VideoGuard
    EmuThreadFunc --> CpuThreadFunc
    
    CpuThreadFunc --> CPURun
    CPURun --> PowerPCRun
    PowerPCRun --> MMUAccess
    
    VideoGuard --> FifoRunGpuLoop
    FifoRunGpuLoop --> VideoBackendRender
    
    Stop --> CPURun
```

**State Management**: The core uses `Core::State` enum to track whether the emulator is `Running`, `Paused`, or `Stopping`. Transitions are managed in [Source/Core/Core/Core.cpp]().

**Logging Subsystem**: Defined in `common`, the `LogManager` coordinates multiple `LogListener` implementations (Console, File, Window).
- `LogType` categorizes logs (e.g., `LogType::CORE`, `LogType::VIDEO`, `LogType::POWERPC`).
- `LogLevel` defines verbosity from `LNOTICE` to `LDEBUG`.

Sources: [Source/Core/Core/Core.h:59-60](), [Source/Core/Common/Logging/Log.h:12-86](), [Source/Core/Common/Logging/LogManager.cpp:95-156]()

## CPU Emulation Architecture

The PowerPC CPU emulation uses a pluggable backend system supporting Interpreter and JIT (platform-specific).

**Diagram: CPU Execution Backends**
```mermaid
graph TB
    subgraph PowerPCCore["PowerPC::PowerPC"]
        SetMode["SetMode(CoreMode)"]
        CoreMode["CoreMode enum:<br/>Interpreter, JIT"]
        SingleStep["SingleStep()"]
        CPURun["Run() loop"]
    end
    
    subgraph Backends["CPU Backends"]
        Interpreter["Interpreter::Instruction()"]
        Jit64["Jit64 (x86-64)"]
        JitArm64["JitArm64 (ARM64)"]
    end
    
    subgraph JitCommon["JIT Common Components"]
        JitBase["JitBase"]
        BlockCache["JitBlockCache"]
        PPCAnalyst["PPCAnalyst::Analyze()"]
    end
    
    subgraph Memory["Memory Subsystem"]
        MMU["MMU::Read/Write<br/>(Physical/Virtual)"]
        Fastmem["Fastmem with backpatching"]
    end
    
    SetMode --> Interpreter
    SetMode --> Jit64
    SetMode --> JitArm64
    
    Jit64 --> JitBase
    JitArm64 --> JitBase
    JitBase --> BlockCache
    JitBase --> PPCAnalyst
    
    CPURun --> SingleStep
    SingleStep --> MMU
    
    Jit64 --> Fastmem
    JitArm64 --> Fastmem
```

**CPU Core Selection**:
- `_M_X86_64`: Uses `x64Emitter` and `x64ABI` [Source/Core/Common/CMakeLists.txt:263-272]().
- `_M_ARM_64`: Uses `Arm64Emitter` [Source/Core/Common/CMakeLists.txt:254-261]().

Sources: [Source/Core/Core/HW/CPU.h:148-149](), [Source/Core/Common/CMakeLists.txt:254-279]()

## Platform-Specific Components

Different platforms require platform-specific implementations for UI, input, and system integration.

**Desktop (Qt) UI**:
- Main application logic: [Source/Core/DolphinQt/]()
- Settings widgets: [Source/Core/DolphinQt/Config/LogConfigWidget.cpp]()

**Android UI**:
- Native bridge: [Source/Android/jni/]()
- Activity tracking: `ActivityTracker.kt` and `ActivityTracker.cpp` [Source/Android/jni/ActivityTracker.cpp:1-21]()

**Platform Abstractions**:
- File I/O: `File::` namespace provides cross-platform file operations [Source/Core/Common/FileUtil.cpp:64-245]().
- User Paths: `GetUserPath` uses indices like `D_USER_IDX`, `D_WIIROOT_IDX`, and `D_CONFIG_IDX` [Source/Core/Common/FileUtil.h:25-102]().
- Memory Arena: Platform-specific implementations for Windows (`MemArenaWin.cpp`), Unix (`MemArenaUnix.cpp`), and Darwin (`MemArenaDarwin.cpp`) [Source/Core/Common/CMakeLists.txt:234-252]().

Sources: [Source/Core/Common/FileUtil.cpp:133-242](), [Source/Core/Common/FileUtil.h:25-102](), [Source/Core/Common/CMakeLists.txt:234-252]()

## Graphics Architecture

The graphics system uses an abstract interface (`AbstractGfx`) with multiple platform-specific backends. The `libvideocommon` library contains shared graphics logic.

**Diagram: Video Backend Architecture**
```mermaid
graph TB
    subgraph VideoCommon["libvideocommon"]
        AbstractGfx["AbstractGfx<br/>(pure virtual interface)"]
        Fifo["Fifo::RunGpuLoop()"]
        BPStructs["BPStructs (BP memory writes)"]
        VertexShaderGen["VertexShaderGen"]
        PixelShaderGen["PixelShaderGen"]
        TextureCacheBase["TextureCacheBase"]
        ShaderCache["ShaderCache"]
    end
    
    subgraph Backends["Video Backends (libvideo*)"]
        VideoBackendBase["g_video_backend<br/>(VideoBackendBase*)"]
        OGL["OGLGfx"]
        Vulkan["VKGfx"]
        D3D["D3D11/D3D12 Gfx"]
    end
    
    subgraph CustomAssets["Asset System"]
        CustomAssetCache["CustomAssetCache"]
        DirectFilesystemAssetLibrary["DirectFilesystemAssetLibrary"]
        GraphicsModManager["GraphicsModManager"]
    end
    
    Fifo --> AbstractGfx
    AbstractGfx --> VideoBackendBase
    
    BPStructs --> PixelShaderGen
    BPStructs --> TextureCacheBase
    
    TextureCacheBase --> CustomAssetCache
    CustomAssetCache --> DirectFilesystemAssetLibrary
    VideoCommon --> GraphicsModManager
```

**Shader and Asset Management**:
- `ShaderCache` handles persistence and compilation of shaders [Source/Core/VideoCommon/CMakeLists.txt:167-168]().
- `CustomAssetCache` and `CustomAssetLoader` manage high-resolution textures and custom assets [Source/Core/VideoCommon/CMakeLists.txt:12-18]().
- `GraphicsModManager` handles runtime graphics modifications and custom pipelines [Source/Core/VideoCommon/CMakeLists.txt:110-111]().

Sources: [Source/Core/VideoCommon/CMakeLists.txt:1-237](), [Source/Core/VideoCommon/AbstractGfx.h:4-5](), [Source/Core/VideoCommon/VideoBackendBase.h:221-222]()

## Audio System

Dolphin emulates the Digital Signal Processor (DSP) and Audio Interface (AI) hardware.

**Diagram: Audio Pipeline**
```mermaid
graph TD
    subgraph "Hardware Emulation"
        AI["AudioInterface (HW/AudioInterface.cpp)"]
        DSP["DSP (HW/DSP.cpp)"]
    end
    
    subgraph "libaudiocommon"
        Mixer["Mixer"]
        SoundStream["SoundStream (Base)"]
    end
    
    subgraph "Backends"
        Cubeb["CubebStream"]
        OpenAL["OpenALStream"]
        WASAPI["WASAPIStream"]
        ALSA["AlsaSoundStream"]
    end
    
    AI --> Mixer
    DSP --> Mixer
    Mixer --> SoundStream
    SoundStream --> Cubeb
    SoundStream --> OpenAL
    SoundStream --> WASAPI
    SoundStream --> ALSA
```

**Backends**: Supported backends include Cubeb, ALSA, PulseAudio, OpenAL, and WASAPI [Source/Core/AudioCommon/CMakeLists.txt:16-84]().

Sources: [Source/Core/AudioCommon/CMakeLists.txt:1-14](), [Source/Core/Core/CMakeLists.txt:146-151]()

## Build System and Configuration

Dolphin uses CMake for cross-platform builds, requiring modern compilers (GCC 12, Clang 15, MSVC 19.32) [CMakeLists.txt:41-59]().

**Configuration System**:
- `UICommon::Init()` initializes the configuration layers [Source/Core/UICommon/UICommon.cpp:126-145]().
- `Config::AddLayer` is used to inject base, game-specific, or session settings [Source/Core/UICommon/UICommon.cpp:136-137]().
- `File::SetUserPath` defines the directory structure for user data (Dumps, Load, ResourcePacks) [Source/Core/UICommon/UICommon.cpp:65-118]().

Sources: [CMakeLists.txt:1-100](), [Source/Core/UICommon/UICommon.cpp:65-159](), [Source/Core/Common/FileUtil.h:25-102]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMake/DolphinDisableWarningsMSVC.cmake
- CMakeLists.txt
- CMakeSettings.json
- Externals/Bochs_disasm/CMakeLists.txt
- Externals/LZO/CMakeLists.txt
- Externals/SDL/CMakeLists.txt
- Externals/SDL/SDL3.vcxproj
- Externals/SDL/exports.props
- Externals/SFML/CMakeLists.txt
- Externals/SFML/SFML.vcxproj
- Externals/SFML/exports.props
- Externals/ed25519/CMakeLists.txt
- Externals/libspng/CMakeLists.txt
- Externals/libusb/CMakeLists.txt
- Externals/libusb/config.h.in
- Externals/licenses.md
- Externals/mbedtls/library/CMakeLists.txt
- Flatpak/dolphin-emu-wrapper
- Flatpak/org.DolphinEmu.dolphin-emu.metainfo.xml.in
- Flatpak/org.DolphinEmu.dolphin-emu.yml
- Source/CMakeLists.txt
- Source/Core/AudioCommon/CMakeLists.txt
- Source/Core/Common/CMakeLists.txt
- Source/Core/Core/CMakeLists.txt
- Source/Core/Core/HW/EXI/BBA/IPC.cpp
- Source/Core/DiscIO/CMakeLists.txt
- Source/Core/DolphinLib.props
- Source/Core/DolphinLib.vcxproj
- Source/Core/UICommon/CMakeLists.txt
- Source/Core/VideoCommon/CMakeLists.txt
- Source/DSPTool/CMakeLists.txt
- Source/UnitTests/CMakeLists.txt
- Source/UnitTests/Common/CMakeLists.txt
- Source/UnitTests/Common/WorkQueueThreadTest.cpp
- Source/UnitTests/Core/CMakeLists.txt
- Source/UnitTests/Core/PowerPC/Jit64Common/ConvertDoubleToSingle.cpp
- Source/UnitTests/Core/PowerPC/Jit64Common/Frsqrte.cpp
- Source/UnitTests/Core/PowerPC/JitArm64/ConvertSingleDouble.cpp
- Source/UnitTests/Core/PowerPC/JitArm64/FPRF.cpp
- Source/UnitTests/Core/PowerPC/JitArm64/Fres.cpp
- Source/UnitTests/Core/PowerPC/JitArm64/Frsqrte.cpp
- Source/UnitTests/UnitTests.vcxproj
- Source/UnitTests/VideoCommon/CMakeLists.txt
- Source/VSProps/Base.Dolphin.props
- Source/VSProps/Base.props
- Source/VSProps/QtCompile.props
- Source/dolphin-emu.sln

</details>



This document describes Dolphin's build system, including its library structure, dependency management strategy, platform-specific configurations, and compilation options. Dolphin primarily uses CMake as its cross-platform build generator, while maintaining MSVC solution files for Windows-specific development.

## Overview

Dolphin uses CMake (minimum version 3.20) to produce native build files for multiple platforms and toolchains. The build system supports:

- **Compilers**: GCC 12+, Clang 15+, AppleClang 14.0.3+, MSVC 19.32+ [CMakeLists.txt:41-47]()
- **Target platforms**: Windows (x64, ARM64), Linux, macOS, Android, Haiku [CMakeLists.txt:14-34](), [CMakeLists.txt:129-147]()
- **Build configurations**: Debug, Release, RelWithDebInfo, MinSizeRel
- **Standards**: C++23 (required), C99/C11 [CMakeLists.txt:31-34](), [Source/CMakeLists.txt:18-22]()

The root `CMakeLists.txt` orchestrates the entire build process, setting compiler flags, detecting dependencies, and configuring sub-projects.

**Sources**: [CMakeLists.txt:4-60](), [Source/CMakeLists.txt:1-22]()

## Build System Architecture

The build system is modular, dividing the emulator into logical libraries that are eventually linked into frontend executables.

```mermaid
graph TB
    subgraph "Build Configuration"
        RootCMake["CMakeLists.txt<br/>(Root Configuration)"]
        CMakeModules["CMake/*.cmake<br/>(Helper Modules)"]
        SCMRev["dolphin_scmrev<br/>(Version Info)"]
    end
    
    subgraph "Core Libraries"
        Common["libcommon<br/>Source/Core/Common"]
        Core["libcore<br/>Source/Core/Core"]
        DiscIO["libdiscio<br/>Source/Core/DiscIO"]
        AudioCommon["libaudiocommon<br/>Source/Core/AudioCommon"]
        VideoCommon["libvideocommon<br/>Source/Core/VideoCommon"]
    end
    
    subgraph "Platform Targets"
        DolphinQt["dolphin-emu<br/>(Qt Frontend)"]
        DolphinNoGUI["dolphin-emu-nogui"]
        DolphinTool["dolphin-tool<br/>(CLI)"]
        UnitTests["tests<br/>(GTest)"]
    end
    
    RootCMake --> CMakeModules
    RootCMake --> SCMRev
    
    SCMRev -.-> Common
    Common --> Core
    Core --> DiscIO
    Core --> AudioCommon
    Core --> VideoCommon
    
    Core --> DolphinQt
    Core --> DolphinNoGUI
    DiscIO --> DolphinTool
    Core --> UnitTests
```

**Sources**: [Source/Core/Common/CMakeLists.txt:1](), [Source/Core/Core/CMakeLists.txt:1](), [Source/Core/VideoCommon/CMakeLists.txt:1](), [Source/Core/AudioCommon/CMakeLists.txt:1](), [Source/Core/DiscIO/CMakeLists.txt:1]()

## Library Structure

### Core Library Targets

Each major subsystem is compiled as a separate library target. This separation allows for cleaner dependency management and faster incremental builds.

| Library | Code Entity | Primary Dependencies | Purpose |
| :--- | :--- | :--- | :--- |
| `common` | `add_library(common ...)` | enet, fmt, mbedtls, minizip-ng | Foundation utilities, crypto, and logging [Source/Core/Common/CMakeLists.txt:1-188]() |
| `core` | `add_library(core ...)` | common, discio, audiocommon | Main emulation logic, CPU, and HW [Source/Core/Core/CMakeLists.txt:1]() |
| `videocommon` | `add_library(videocommon ...)` | core, glslang, spng, imgui | Graphics abstraction and shader gen [Source/Core/VideoCommon/CMakeLists.txt:1-251]() |
| `audiocommon` | `add_library(audiocommon ...)` | common, cubeb, FreeSurround | Audio mixing and backend streams [Source/Core/AudioCommon/CMakeLists.txt:1-91]() |
| `discio` | `add_library(discio ...)` | core, zstd, liblzma, bzip2 | Disc image formats and Volume parsing [Source/Core/DiscIO/CMakeLists.txt:1-83]() |

**Sources**: [Source/Core/Common/CMakeLists.txt:1-195](), [Source/Core/VideoCommon/CMakeLists.txt:1-251](), [Source/Core/AudioCommon/CMakeLists.txt:1-91](), [Source/Core/DiscIO/CMakeLists.txt:1-83]()

### Platform-Specific Source Management

The build system conditionally includes source files based on the target OS and architecture. This is handled via `if()` blocks in the respective `CMakeLists.txt`.

| Platform | Code Entity / Condition | Included Files (Examples) |
| :--- | :--- | :--- |
| **Windows** | `if(WIN32)` | `MemArenaWin.cpp`, `LdrWatcher.cpp`, `WGL.cpp` [Source/Core/Common/CMakeLists.txt:234-240](), [Source/Core/Common/311-319]() |
| **Android** | `elseif(ANDROID)` | `MemArenaAndroid.cpp`, `ConsoleListenerDroid.cpp` [Source/Core/Common/CMakeLists.txt:229-233]() |
| **macOS** | `elseif(APPLE)` | `MemArenaDarwin.cpp`, `CommonFuncsObjC.mm` [Source/Core/Common/CMakeLists.txt:241-246]() |
| **Linux** | `else()` | `MemArenaUnix.cpp`, `ConsoleListenerNix.cpp` [Source/Core/Common/CMakeLists.txt:247-252]() |

**Sources**: [Source/Core/Common/CMakeLists.txt:229-252](), [Source/Core/Common/CMakeLists.txt:311-335]()

## Dependency Management

### System vs. Bundled Libraries

Dolphin implements a flexible dependency strategy controlled by the `USE_SYSTEM_LIBS` cache variable [CMakeLists.txt:80]().

- **ON**: Force use of system-provided libraries.
- **OFF**: Force use of bundled libraries in the `Externals/` directory.
- **AUTO**: Use system libraries if found, otherwise fallback to bundled.

For Windows development using MSVC, dependencies are typically managed via the bundled `Externals/` projects included in the `dolphin-emu.sln` solution [Source/dolphin-emu.sln:20-95]().

### External Dependency Mapping

The build system maps internal targets to external requirements:

```mermaid
graph LR
    subgraph "Internal Target"
        common["common"]
        videocommon["videocommon"]
        discio["discio"]
    end

    subgraph "External Requirement"
        enet["enet::enet"]
        mbedtls["MbedTLS::mbedtls"]
        fmt["fmt::fmt"]
        glslang["glslang::glslang"]
        zstd["zstd::zstd"]
        minizip["MINIZIP::minizip-ng"]
    end

    common --> enet
    common --> mbedtls
    common --> fmt
    videocommon --> glslang
    discio --> zstd
    discio --> minizip
```

**Sources**: [Source/Core/Common/CMakeLists.txt:180-195](), [Source/Core/VideoCommon/CMakeLists.txt:239-251](), [Source/Core/DiscIO/CMakeLists.txt:71-83]()

## Compilation Options

### Global Feature Flags

CMake options allow developers to toggle major features at configuration time:

| Option | Description | Default |
| :--- | :--- | :--- |
| `ENABLE_QT` | Enable Qt Desktop UI | `ON` [CMakeLists.txt:86]() |
| `ENABLE_VULKAN` | Enable Vulkan Video Backend | `ON` [CMakeLists.txt:95]() |
| `ENABLE_LTO` | Enable Link Time Optimization | `OFF` [CMakeLists.txt:87]() |
| `ENABLE_TESTS` | Build GTest Unit Tests | `ON` [CMakeLists.txt:94]() |
| `USE_RETRO_ACHIEVEMENTS` | Enable RetroAchievements integration | `ON` [CMakeLists.txt:99]() |
| `ENABLE_CUBEB` | Enable Cubeb audio backend | `ON` [CMakeLists.txt:92]() |

**Sources**: [CMakeLists.txt:80-127]()

### Architecture-Specific Optimizations

The build system detects the host processor and enables specific JIT components and SIMD optimizations:

- **x86_64**: Enables `x64Emitter.cpp`, `x64ABI.cpp`, and `TextureDecoder_x64.cpp` [Source/Core/Common/CMakeLists.txt:263-272](), [Source/Core/VideoCommon/CMakeLists.txt:253-258]().
- **ARM64**: Enables `Arm64Emitter.cpp` and `VertexLoaderARM64.cpp` [Source/Core/Common/CMakeLists.txt:254-261](), [Source/Core/VideoCommon/CMakeLists.txt:259-263]().

**Sources**: [Source/Core/Common/CMakeLists.txt:254-279](), [Source/Core/VideoCommon/CMakeLists.txt:253-269]()

## Windows-Specific Configuration (MSVC)

While CMake is the primary system, Dolphin maintains a comprehensive Visual Studio setup using `.props` files for property inheritance.

### Property Sheet Hierarchy

1. **`Base.props`**: Sets global compiler settings like `/utf-8`, `/std:c++latest`, and deterministic build flags `/experimental:deterministic` [Source/VSProps/Base.props:1-101]().
2. **`Base.Macros.props`**: Defines path macros like `$(DolphinRootDir)` and `$(ExternalsDir)`.
3. **`DolphinLib.props`**: Contains shared file includes for the `DolphinLib` project, which acts as the static library container for most core code [Source/Core/DolphinLib.props:1-130]().

### Deterministic Builds

On MSVC, Dolphin uses several flags to ensure build reproducibility:
- `/experimental:deterministic`: Enables compiler-level determinism [Source/VSProps/Base.props:51]().
- `/pathmap`: Replaces absolute source paths with hardcoded prefixes (e.g., `d:\` for the root) to prevent local path leakage into binaries [Source/VSProps/Base.props:58-60]().

**Sources**: [Source/VSProps/Base.props:1-101](), [Source/Core/DolphinLib.props:1-130]()

## Testing System

Dolphin uses Google Test (GTest) for unit testing. The test infrastructure is defined in `Source/UnitTests/CMakeLists.txt` [Source/UnitTests/CMakeLists.txt:1-26]().

- **Target**: `tests` (Executable) [Source/UnitTests/CMakeLists.txt:7]()
- **Command**: `unittests` (Custom target to run tests post-build) [Source/UnitTests/CMakeLists.txt:2-3]()
- **Data Dependency**: The `Sys` directory is automatically copied to the test runtime directory to ensure emulated system files are available for tests [Source/UnitTests/CMakeLists.txt:11-14]().

**Sources**: [Source/UnitTests/CMakeLists.txt:1-26](), [Source/UnitTests/UnitTests.vcxproj:1-128]()

---

# Page: Core Emulation System

# Core Emulation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Core/BootManager.cpp
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/HW/DVD/DVDInterface.cpp
- Source/Core/Core/HW/DVD/DVDInterface.h
- Source/Core/Core/HW/DVD/DVDThread.cpp
- Source/Core/Core/HW/DVD/DVDThread.h
- Source/Core/Core/HW/HW.cpp
- Source/Core/Core/HW/Memmap.cpp
- Source/Core/Core/HW/Memmap.h
- Source/Core/Core/HW/VideoInterface.cpp
- Source/Core/Core/HW/VideoInterface.h
- Source/Core/Core/IOS/DI/DI.cpp
- Source/Core/Core/IOS/DI/DI.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/Core/PowerPC/MMU.cpp
- Source/Core/Core/PowerPC/MMU.h
- Source/Core/Core/System.cpp
- Source/Core/Core/System.h

</details>



The Core Emulation System is the central component of Dolphin that manages the overall emulation process, coordinating various subsystems to accurately reproduce the behavior of GameCube and Wii consoles. It handles initialization, execution control, synchronization, and state management of the emulator.

For details on game loading and hardware initialization, see [Boot Process](#2.1). For information about the CPU emulation specifically, see [CPU Emulation](#2.2). For timing details, see [Configuration System](#2.4). For save state functionality, see [State Management](#2.3).

## Architecture Overview

The Core Emulation System serves as the central hub that coordinates all emulation activities and ensures proper interaction between different components such as CPU emulation, hardware emulation, audio processing, and video rendering.

```mermaid
graph TD
    subgraph "Core Emulation System"
        Core["Core::System"]
        CoreInit["Core::Init()"]
        CoreRun["Core::EmuThread()"]
        CoreState["Core::State"]
        CoreStop["Core::Stop()"]
    end

    [Core::System] --> CoreInit
    [Core::System] --> CoreRun
    [Core::System] --> CoreState
    [Core::System] --> CoreStop

    CoreInit --> |"Initializes"| HW["Core::HW"]
    CoreInit --> |"Initializes"| PowerPC["Core::PowerPC"]
    CoreInit --> |"Initializes"| VideoBackend["VideoBackendBase"]
    CoreInit --> |"Initializes"| DSP["Core::DSP"]

    CoreRun --> |"Starts"| CPUThread["tls_is_cpu_thread"]
    CoreRun --> |"Optionally starts"| GPUThread["tls_is_gpu_thread"]

    CPUThread --> |"Executes"| PowerPC
    GPUThread --> |"Executes"| VideoBackend

    CoreState --> |"Reports to"| Host["Core::Host"]
    CoreStop --> |"Stops"| CPUThread
    CoreStop --> |"Stops"| GPUThread

    PowerPC --> |"Accesses"| MemMap["Memory::MemoryManager"]
    HW --> |"Manages"| DVD["DVD::DVDInterface"]
    HW --> |"Manages"| SI["SerialInterface::CSIDevice"]
    HW --> |"Manages"| EXI["ExpansionInterface::CEXI"]
```

Sources: [Source/Core/Core/Core.cpp:94-135](), [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/System.h:35-100]()

## Initialization Process

The initialization process begins with `Core::Init()`, which sets up all necessary subsystems for emulation. It is typically called by the `BootManager::BootCore()` function when a game is started.

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Boot as BootManager::BootCore
    participant Core as Core::Init
    participant HW as Core::HW
    participant PowerPC as PowerPC::PowerPCManager
    participant Video as VideoBackendBase

    UI->>Boot: Start Game
    Boot->>Core: Core::Init(system, boot, wsi)
    Core->>Video: PopulateBackendInfo(wsi)
    Core->>Video: PrepareWindow(prepared_wsi)
    
    Note over Core: s_state.store(State::Starting)
    Core->>Core: std::thread(EmuThread)
    
    Note over Core: EmuThread starts
    Core->>HW: system.Initialize()
    Core->>Boot: CBoot::BootUp()
    
    alt Dual Core Mode
        Core->>Core: s_emu_thread (GPU role)
        Core->>Core: s_cpu_thread (CPU role)
    else Single Core Mode
        Core->>PowerPC: Run()
    end
```

Sources: [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/BootManager.cpp:48-159](), [Source/Core/Core/BootManager.cpp:188-200]()

## State Management System

The Core Emulation System maintains the current state of the emulator, which can be queried and modified through the `Core::GetState()` and `Core::SetState()` functions. The system supports the following states:

| State | Description |
|-------|-------------|
| `Uninitialized` | The emulator is not initialized |
| `Paused` | Emulation is paused (Running state + CPU stepping) |
| `Running` | Emulation is running |
| `Stopping` | Emulation is in the process of stopping |
| `Starting` | Emulation is in the process of starting |

The state is internally stored in the `s_state` atomic variable. For more details, see [State Management](#2.3).

Sources: [Source/Core/Core/Core.cpp:111-114](), [Source/Core/Core/Core.cpp:185-199]()

## Threading Model

The Core Emulation System supports two threading models, determined by the `MAIN_CPU_THREAD` setting:

1. **Single Core Mode**: CPU and GPU emulation run on the same thread sequentially.
2. **Dual Core Mode**: CPU and GPU emulation run on separate threads. The `EmuThread` typically takes the role of the GPU thread, while a separate thread is spawned for the CPU.

```mermaid
graph TD
    subgraph "Dual Core Mode [tls_is_cpu_thread]"
        CPU_T["CPU Thread"]
        FIFO_B["Fifo::Buffer"]
        GPU_T["GPU Thread [tls_is_gpu_thread]"]
        
        CPU_T -->|"Push Commands"| FIFO_B
        FIFO_B -->|"Pop Commands"| GPU_T
    end
```

Sources: [Source/Core/Core/Core.cpp:129-133](), [Source/Core/Core/Core.cpp:237-239](), [Source/Core/Core/Config/MainSettings.cpp:65-66]()

## Configuration Management

The Core Emulation System uses a layered configuration system managed by the `SConfig` singleton. Settings can be loaded from and saved to disk using `SConfig::LoadSettings()` and `SConfig::SaveSettings()`.

```mermaid
graph TD
    subgraph "Configuration System [SConfig]"
        Base["Base Layer"]
        GameINI["Game INI Layer"]
        User["User Layer"]
        MovieL["Movie Layer"]
        NetplayL["NetPlay Layer"]
    end
    
    SConfig --> Base
    SConfig --> GameINI
    SConfig --> User
    SConfig --> MovieL
    SConfig --> NetplayL
```

The system uses `Config::LayerType` to define the search order and priority of settings. For details, see [Configuration System](#2.4).

Sources: [Source/Core/Core/ConfigManager.cpp:61-95](), [Source/Core/Core/ConfigManager.h:42-133](), [Source/Core/Core/BootManager.cpp:80-88]()

## Memory and Hardware Integration

The core coordinates interaction between the emulated PowerPC CPU and the hardware components via the Memory Management Unit (MMU) and Memory-Mapped I/O (MMIO).

* **Memory Management**: Handled by `Memory::MemoryManager`, which manages physical RAM regions (MEM1, MEM2) and provides "fastmem" optimizations.
* **MMIO**: Hardware registers are mapped into the address space via `Memory::MemoryManager::InitMMIO()`.
* **Hardware Components**: Subsystems like `DVD::DVDInterface` and `VideoInterface::VideoInterfaceManager` register their MMIO ranges during initialization.

Sources: [Source/Core/Core/HW/Memmap.cpp:64-86](), [Source/Core/Core/HW/Memmap.cpp:88-118](), [Source/Core/Core/PowerPC/MMU.cpp:192-231](), [Source/Core/Core/HW/VideoInterface.cpp:201-228]()

## Determinism and NetPlay

The core supports deterministic execution modes required for NetPlay and TAS (Tool-Assisted Speedruns). This is toggled via `Core::UpdateWantDeterminism()`. When active, certain optimizations (like some JIT behaviors) are disabled to ensure every client or playback instance produces the same result.

For more details, see [NetPlay and Determinism](#2.5).

Sources: [Source/Core/Core/Core.cpp:211-215](), [Source/Core/Core/BootManager.cpp:161-163](), [Source/Core/Core/Movie.cpp:226-234]()

---

# Page: Boot Process

# Boot Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/jni/Config/NativeConfig.cpp
- Source/Core/Common/Config/Config.cpp
- Source/Core/Common/Config/Config.h
- Source/Core/Common/Config/ConfigInfo.cpp
- Source/Core/Common/Config/ConfigInfo.h
- Source/Core/Common/Config/Enums.h
- Source/Core/Common/Config/Layer.cpp
- Source/Core/Common/Config/Layer.h
- Source/Core/Common/SettingsHandler.cpp
- Source/Core/Common/SettingsHandler.h
- Source/Core/Core/Boot/Boot.cpp
- Source/Core/Core/Boot/Boot.h
- Source/Core/Core/Boot/Boot_BS2Emu.cpp
- Source/Core/Core/Boot/Boot_WiiWAD.cpp
- Source/Core/Core/Boot/DolReader.cpp
- Source/Core/Core/Boot/DolReader.h
- Source/Core/Core/Boot/ElfReader.cpp
- Source/Core/Core/Boot/ElfReader.h
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/CPUThreadConfigCallback.cpp
- Source/Core/Core/CPUThreadConfigCallback.h
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.h
- Source/Core/Core/ConfigLoaders/GameConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/GameConfigLoader.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/IOS/DolphinDevice.cpp
- Source/Core/Core/IOS/DolphinDevice.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/UICommon/CommandLineParse.cpp
- Source/Core/UICommon/CommandLineParse.h
- Source/UnitTests/Common/SettingsHandlerTest.cpp

</details>



This document describes how Dolphin loads and initializes games, from the moment a user selects a game to when gameplay begins. It covers the initialization sequence, parameter handling, and system bootstrapping that occurs before control is handed to the emulated game code.

## Overview of the Boot Sequence

The boot process in Dolphin consists of several key stages that transition from game selection to active emulation:

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant BM as "BootManager"
    participant Core as "Core System"
    participant Boot as "CBoot"
    participant HW as "Hardware Systems"
    
    User->>BM: "BootCore(parameters)"
    BM->>BM: "SetPathsAndGameMetadata"
    BM->>BM: "Configure region settings"
    BM->>Core: "Init(boot_parameters)"
    Core->>Core: "Create emulation thread"
    Core->>Core: "EmuThread function"
    Core->>HW: "Initialize hardware components"
    Core->>Boot: "BootUp"
    Boot->>Boot: "Load GameCube/Wii IPL or BS2 emulation"
    Boot->>Boot: "Run Apploader (for disc games)"
    Boot->>Boot: "Setup system memory/registers"
    Boot->>Core: "Set CPU to Running state"
    Core->>User: "Update UI (game running)"
```

Sources: [Source/Core/Core/BootManager.cpp:48-200](), [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/Boot/Boot.cpp:1221-1351](), [Source/Core/Core/Boot/Boot_BS2Emu.cpp:141-232]()

## Boot Parameters

Every game boot operation begins with the creation of a `BootParameters` object that contains all the information needed to boot a game. These parameters encapsulate how the game should be loaded and any special conditions for the boot process.

### Parameter Types

The `BootParameters` class contains a variant of different possible boot sources:

```mermaid
classDiagram
    class BootParameters {
        +Parameters parameters
        +BootSessionData boot_session_data
    }
    
    class Parameters {
        <<variant>>
    }
    
    Parameters <|-- Disc
    Parameters <|-- Executable
    Parameters <|-- NANDTitle
    Parameters <|-- IPL
    
    class Disc {
        +std::string path
        +std::unique_ptr~VolumeDisc~ volume
        +std::vector~std::string~ auto_disc_change_paths
    }
    
    class Executable {
        +std::string path
        +std::unique_ptr~BootExecutableReader~ reader
    }
    
    class NANDTitle {
        +u64 id
    }
    
    class IPL {
        +DiscIO::Region region
        +std::optional~Disc~ disc
    }
    
    class BootSessionData {
        +optional~string~ savestate_path
        +DeleteSavestateAfterBoot delete_savestate
        +NetPlay::NetSettings netplay_settings
    }
```

Sources: [Source/Core/Core/Boot/Boot.h:120-146](), [Source/Core/Core/Boot/Boot.cpp:179-182]()

### BootParameters Generation

The system creates `BootParameters` through the `BootParameters::GenerateFromFile` factory method, which handles different input types:

- **Disc images** (.gcm, .iso, .wbfs, .rvz, etc.) - Creates a `Disc` parameter [Source/Core/Core/Boot/Boot.cpp:263-281]().
- **Executable files** (.elf, .dol) - Creates an `Executable` parameter [Source/Core/Core/Boot/Boot.cpp:247-261]().
- **WAD files** (.wad) - Creates a parameter with `DiscIO::VolumeWAD` [Source/Core/Core/Boot/Boot.cpp:283-294]().
- **M3U playlists** (.m3u, .m3u8) - Expands to multiple disc paths [Source/Core/Core/Boot/Boot.cpp:212-223]().

## Boot Flow

The primary boot flow is coordinated through several systems working together:

### 1. BootManager::BootCore

This is the entry point for the boot process. The `BootManager::BootCore` function:
1. Validates the boot parameters [Source/Core/Core/BootManager.cpp:51-52]().
2. Sets paths and game metadata via `SConfig::SetPathsAndGameMetadata` [Source/Core/Core/BootManager.cpp:56-57]().
3. Configures region settings, overriding out-of-region languages to prevent crashes [Source/Core/Core/BootManager.cpp:91-126]().
4. Sets up NetPlay layers if `NetPlay::IsNetPlayRunning()` is true [Source/Core/Core/BootManager.cpp:80-88]().
5. Calls `Core::Init` to start the emu thread [Source/Core/Core/BootManager.cpp:192-200]().

### 2. Core::Init and Thread Creation

`Core::Init` initializes the core system state to `State::Starting` and spawns the `EmuThread` [Source/Core/Core/Core.cpp:248-249](). This thread is responsible for the heavy lifting of initialization, including hardware subsystem setup and calling the bootloader [Source/Core/Core/Core.cpp:467-673]().

### 3. Game Booting via CBoot

`CBoot::BootUp` handles the actual game loading based on the parameter type:

```mermaid
flowchart TD
    A["CBoot::BootUp"] --> B{Parameter type?}
    B -->|Disc| C["BootGameCubeDisc / BootWiiDisc"]
    B -->|Executable| D["Load ELF / DOL"]
    B -->|NANDTitle| E["BootNANDTitle"]
    B -->|IPL| F["Load_BS2"]
    
    C --> H["RunApploader"]
    C --> I["EmulatedBS2"]
    
    subgraph "Disc Boot Process"
    H --> K["Load disc content to memory"]
    K --> I
    I --> L["Initialize hardware registers"]
    L --> M["Set entry point"]
    end
```

Sources: [Source/Core/Core/Boot/Boot.cpp:1221-1351](), [Source/Core/Core/Boot/Boot_BS2Emu.cpp:141-232]()

## Hardware and Memory Setup

The boot process configures the hardware state to match what a real GameCube or Wii would have after its internal boot sequence (BS1/BS2).

### CPU and Memory Configuration
- **MSR (Machine State Register)**: Configured for retail units with `RI`, `DR`, `IR`, and `FP` bits set [Source/Core/Core/Boot/Boot_BS2Emu.cpp:72-81]().
- **HID (Hardware Implementation Registers)**: Configures caches and branch prediction. `HID0` enables instruction and data caches [Source/Core/Core/Boot/Boot_BS2Emu.cpp:83-114]().
- **BAT (Block Address Translation)**: Sets up memory mapping for physical RAM and MMIO ranges [Source/Core/Core/Boot/Boot_BS2Emu.cpp:116-139]().
- **Time Base**: The Time Base registers are preset based on the emulated RTC time [Source/Core/Core/Boot/Boot_BS2Emu.cpp:49-57]().

## Disc vs. Executable Loading

The boot process differs significantly depending on whether a full disc image or a standalone executable is loaded.

| Feature | Disc Boot (GC/Wii) | Executable Boot (DOL/ELF) |
|---------|-------------------|--------------------------|
| **Apploader** | Executed from disc to load game [Source/Core/Core/Boot/Boot_BS2Emu.cpp:141]() | Skipped |
| **FST Setup** | Filesystem Table loaded from disc | Skipped |
| **DVD Interface** | Fully initialized for game access | Minimal initialization |
| **Entry Point** | Defined by Apploader or Disc Header | Defined by ELF/DOL Header |
| **Memory Map** | Set by Apploader logic | Direct mapping from file headers |

### Apploader Execution
For disc-based games, the Apploader is a small program located at offset `0x2440` on the disc [Source/Core/Core/Boot/Boot_BS2Emu.cpp:149](). Dolphin executes it through `RunApploader`, which repeatedly calls `iAppLoaderMain` to copy game sections from the disc into emulated RAM [Source/Core/Core/Boot/Boot_BS2Emu.cpp:191-210]().

## Configuration Loading During Boot

Dolphin uses a layered configuration system during boot:
1. **Base**: Default settings [Source/Core/Core/ConfigManager.cpp:65]().
2. **Global Game**: Settings from the `GameSettings/` directory for the specific GameID [Source/Core/Core/ConfigManager.h:91]().
3. **Local Game**: User-specific overrides for that game [Source/Core/Core/ConfigManager.h:90]().
4. **Movie/NetPlay**: Volatile overrides for the current session [Source/Core/Core/BootManager.cpp:86]().

Sources: [Source/Core/Core/ConfigManager.cpp:61-125](), [Source/Core/Core/BootManager.cpp:80-126]()

## State Management During Boot

The Core's state transitions are managed by `Core::SetState` [Source/Core/Core/Core.h:147]():

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Starting: "Core::Init called"
    Starting --> Running: "BootUp completes"
    Running --> Paused: "CPU::SetStepping(true)"
    Paused --> Running: "CPU::SetStepping(false)"
    Running --> Stopping: "Core::Stop called"
    Stopping --> Uninitialized: "EmuThread joins"
```

Sources: [Source/Core/Core/Core.h:33-40](), [Source/Core/Core/Core.cpp:248-251](), [Source/Core/Core/HW/CPU.cpp:156-206]()

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/ArmCPUDetect.cpp
- Source/Core/Common/ArmFPURoundMode.cpp
- Source/Core/Common/CPUDetect.h
- Source/Core/Common/FPURoundMode.h
- Source/Core/Common/GenericFPURoundMode.cpp
- Source/Core/Common/x64CPUDetect.cpp
- Source/Core/Common/x64FPURoundMode.cpp
- Source/Core/Core/MachineContext.h
- Source/Core/Core/MemTools.cpp
- Source/Core/Core/MemTools.h
- Source/Core/Core/PowerPC/GDBStub.cpp
- Source/Core/Core/PowerPC/GDBStub.h
- Source/Core/Core/PowerPC/Gekko.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Branch.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_FPUtils.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter_FloatingPoint.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Integer.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStore.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Paired.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_SystemRegisters.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Tables.cpp
- Source/Core/Core/PowerPC/PPCAnalyst.cpp
- Source/Core/Core/PowerPC/PPCAnalyst.h
- Source/Core/Core/PowerPC/PPCTables.cpp
- Source/Core/Core/PowerPC/PPCTables.h
- Source/Core/Core/PowerPC/PowerPC.cpp
- Source/Core/Core/PowerPC/PowerPC.h
- Source/Core/DolphinLib.ARM64.props

</details>



This page provides an overview of how Dolphin emulates the PowerPC CPU architecture used in GameCube and Wii consoles. It describes the CPU emulation backends (Interpreter, Jit64, and JitArm64) and how PowerPC instructions are executed on host systems.

For detailed information about JIT compilation mechanics, see [JIT Compilation](#2.2.1). For memory access patterns and the MMU implementation, see [Memory Management](#2.2.2).

## CPU Emulation Backends

Dolphin supports three CPU emulation backends, selected at runtime based on host architecture and configuration:

| Backend | Host Architecture | Implementation | Performance |
|---------|------------------|----------------|-------------|
| Interpreter | All platforms | Direct instruction-by-instruction execution | Slow but accurate |
| Jit64 | x86-64 | Dynamic recompilation to x86-64 | Fast |
| JitArm64 | ARM64/AArch64 | Dynamic recompilation to ARM64 | Fast |

The `PowerPCManager` initializes the selected core via `InitializeCPUCore` [Source/Core/Core/PowerPC/PowerPC.cpp:201-226](). The interpreter [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:64-69]() executes PowerPC instructions sequentially. The JIT backends translate PowerPC code blocks to native machine code for execution.

**Diagram: CPU Emulation Backend Selection**

```mermaid
flowchart TD
    ["PowerPCManager::InitializeCPUCore(cpu_core)"] --> SelectBackend{"cpu_core type?"}
    
    SelectBackend -->|Interpreter| UseInterp["m_cpu_core_base = &interpreter"]
    SelectBackend -->|JIT64/JITARM64| InitJit["m_system.GetJitInterface().InitJitCore(cpu_core)"]
    
    InitJit --> JitInterface["JitInterface"]
    UseInterp --> CoreLoop["Core::CPULoop()"]
    JitInterface --> CoreLoop
    
    CoreLoop --> SingleStep["Interpreter::SingleStep() or JitBase::DoJit()"]
```

Sources:
- [Source/Core/Core/PowerPC/PowerPC.cpp:201-226]()
- [Source/Core/Core/PowerPC/PowerPC.h:35-41]()

## PowerPC State Management

All CPU backends operate on a shared `PowerPCState` structure [Source/Core/Core/PowerPC/PowerPC.h:120-234]() that maintains the complete architectural state of the emulated PowerPC processor.

**Diagram: PowerPCState Structure**

```mermaid
classDiagram
    class PowerPCState {
        +u32 pc
        +u32 npc
        +u32 gpr[32]
        +PairedSingle ps[32]
        +ConditionRegister cr
        +UReg_MSR msr
        +UReg_FPSCR fpscr
        +u32 spr[1024]
        +u32 sr[16]
        +InstructionCache iCache
        +Cache dCache
    }
    
    class PairedSingle {
        +u64 ps0
        +u64 ps1
    }
    
    PowerPCState --> PairedSingle
```

Sources:
- [Source/Core/Core/PowerPC/PowerPC.h:120-234]()
- [Source/Core/Core/PowerPC/PowerPC.h:71-104]()

The state includes general-purpose registers (`gpr`), paired-single floating point registers (`ps`), special-purpose registers (`spr`), and segment registers (`sr`). The processor version register (`SPR_PVR`) is initialized based on whether the system is a Wii or GameCube [Source/Core/Core/PowerPC/PowerPC.cpp:156-163]().

## Instruction Dispatch

### Interpreter Dispatch
The interpreter fetches instructions using `m_mmu.Read_Opcode(m_ppc_state.pc)` [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:130](). It decodes them via `PPCTables::GetOpInfo` [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:132]() and executes the corresponding handler using `RunInterpreterOp` [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:159]().

### JIT Dispatch
Compiled code blocks are managed by a `JitInterface`. The JIT analyzes code blocks using `PPCAnalyst::Analyze` [Source/Core/Core/PowerPC/PPCAnalyst.h:184]() to identify instruction properties and optimization opportunities.

**Diagram: Interpreter Instruction Execution**

```mermaid
flowchart TD
    ["Interpreter::SingleStepInner()"] --> Fetch["m_mmu.Read_Opcode(pc)"]
    Fetch --> GetInfo["PPCTables::GetOpInfo(inst)"]
    GetInfo --> CheckPaired["Interpreter::IsInvalidPairedSingleExecution(inst)"]
    CheckPaired -->|Valid| RunOp["RunInterpreterOp(*this, inst)"]
    CheckPaired -->|Invalid| GenExc["GenerateProgramException(IllegalInstruction)"]
    RunOp --> UpdatePC["UpdatePC()"]
```

Sources:
- [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:118-194]()
- [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:49-56]()

## Register Management

Dolphin emulates the PowerPC's 32 GPRs and 32 FPRs (as Paired Singles).
- **GPRs**: Standard 32-bit registers [Source/Core/Core/PowerPC/PowerPC.h:132]().
- **FPRs**: Implemented as `PairedSingle` structures [Source/Core/Core/PowerPC/PowerPC.h:71-104](). On GameCube/Wii, these can operate as two 32-bit floats or one 64-bit double.
- **XER**: Reformatted into byte fields (`xer_ca`, `xer_so_ov`, `xer_stringctrl`) for faster access [Source/Core/Core/PowerPC/PowerPC.h:157-161]().

Sources:
- [Source/Core/Core/PowerPC/PowerPC.h:71-104]()
- [Source/Core/Core/PowerPC/PowerPC.h:132]()
- [Source/Core/Core/PowerPC/PowerPC.h:157-161]()

## Instruction Translation

Instructions are categorized and handled by specialized modules.

| Category | Description | Key Functions |
|---|---|---|
| **Integer** | Arithmetic and logical ops | `addi`, `addic`, `rlwinmx` [Source/Core/Core/PowerPC/Interpreter/Interpreter_Integer.cpp]() |
| **Floating Point** | Double and single precision | `fcmpo`, `fctiwx`, `fadd` [Source/Core/Core/PowerPC/Interpreter/Interpreter_FloatingPoint.cpp]() |
| **Load/Store** | Memory access | `lbz`, `lfd`, `stw` [Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStore.cpp]() |
| **System** | SPR and MSR management | `mfspr`, `mtspr`, `mtmsr` [Source/Core/Core/PowerPC/Interpreter/Interpreter_SystemRegisters.cpp]() |

### Paired Single Quantization
Gekko CPUs support quantized loads/stores which convert between floating point and integer formats (U8, U16, S8, S16) using scales defined in Graphics Quantization Registers (`GQR`) [Source/Core/Core/PowerPC/Gekko.h:327-351](). The interpreter checks `HID2.PSE` and `HID2.LSQE` bits to validate these instructions [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:49-56]().

Sources:
- [Source/Core/Core/PowerPC/Interpreter/Interpreter_Integer.cpp:38-45]()
- [Source/Core/Core/PowerPC/Interpreter/Interpreter_FloatingPoint.cpp:224-246]()
- [Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStore.cpp:41-48]()
- [Source/Core/Core/PowerPC/Gekko.h:327-351]()

## PPC Analyst and Optimization

The `PPCAnalyst` namespace provides tools for static analysis of PowerPC code.
- **Function Analysis**: `AnalyzeFunction` scans for `blr` or `rfi` to determine function boundaries and build call graphs [Source/Core/Core/PowerPC/PPCAnalyst.cpp:77-174]().
- **Block Analysis**: `PPCAnalyzer::Analyze` populates `CodeOp` structures with register usage metadata (`regsIn`, `regsOut`, `fregsIn`) used for JIT register allocation [Source/Core/Core/PowerPC/PPCAnalyst.h:29-86]().
- **Instruction Reordering**: The analyzer can swap adjacent operations if there are no data dependencies, enabling better instruction scheduling in the JIT [Source/Core/Core/PowerPC/PPCAnalyst.cpp:225-230]().

Sources:
- [Source/Core/Core/PowerPC/PPCAnalyst.cpp:77-174]()
- [Source/Core/Core/PowerPC/PPCAnalyst.h:29-86]()
- [Source/Core/Core/PowerPC/PPCAnalyst.h:135-208]()

## GDB Stub and Debugging

Dolphin includes a GDB stub [Source/Core/Core/PowerPC/GDBStub.cpp]() for remote debugging of emulated code. It supports:
- **Breakpoints**: Managing execution and memory breakpoints (`ExecuteSoft`, `Write`, `Read`) [Source/Core/Core/PowerPC/GDBStub.cpp:51-58]().
- **Register Access**: Reading and writing PowerPC registers over a socket context [Source/Core/Core/PowerPC/GDBStub.cpp:132-144]().
- **Memory Inspection**: Hex-encoded memory transfers between the stub and GDB client [Source/Core/Core/PowerPC/GDBStub.cpp:106-123]().

Sources:
- [Source/Core/Core/PowerPC/GDBStub.cpp:39-60]()
- [Source/Core/Core/PowerPC/GDBStub.cpp:158-180]()

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/Arm64Emitter.cpp
- Source/Core/Common/Arm64Emitter.h
- Source/Core/Common/x64ABI.cpp
- Source/Core/Common/x64ABI.h
- Source/Core/Common/x64Emitter.cpp
- Source/Core/Common/x64Emitter.h
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.cpp
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.h
- Source/Core/Core/PowerPC/Jit64/Jit.cpp
- Source/Core/Core/PowerPC/Jit64/Jit.h
- Source/Core/Core/PowerPC/Jit64/Jit64_Tables.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.h
- Source/Core/Core/PowerPC/Jit64/Jit_Branch.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Paired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_SystemRegisters.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/CachedReg.h
- Source/Core/Core/PowerPC/Jit64/RegCache/FPURegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/FPURegCache.h
- Source/Core/Core/PowerPC/Jit64/RegCache/GPRRegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/GPRRegCache.h
- Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.h
- Source/Core/Core/PowerPC/Jit64Common/ConstantPool.cpp
- Source/Core/Core/PowerPC/Jit64Common/ConstantPool.h
- Source/Core/Core/PowerPC/Jit64Common/EmuCodeBlock.cpp
- Source/Core/Core/PowerPC/Jit64Common/EmuCodeBlock.h
- Source/Core/Core/PowerPC/Jit64Common/Jit64AsmCommon.cpp
- Source/Core/Core/PowerPC/Jit64Common/Jit64AsmCommon.h
- Source/Core/Core/PowerPC/JitArm64/Jit.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_BackPatch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Branch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_FloatingPoint.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Integer.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStore.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Paired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_SystemRegisters.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Tables.cpp
- Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.h
- Source/Core/Core/PowerPC/JitArmCommon/BackPatch.h
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.cpp
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.h
- Source/Core/Core/PowerPC/JitCommon/JitAsmCommon.cpp
- Source/Core/Core/PowerPC/JitCommon/JitAsmCommon.h
- Source/Core/Core/PowerPC/JitCommon/JitBase.cpp
- Source/Core/Core/PowerPC/JitCommon/JitBase.h
- Source/Core/Core/PowerPC/JitCommon/JitCache.cpp
- Source/Core/Core/PowerPC/JitCommon/JitCache.h
- Source/Core/Core/PowerPC/JitInterface.cpp
- Source/Core/Core/PowerPC/JitInterface.h
- Source/UnitTests/Common/x64EmitterTest.cpp
- Source/UnitTests/Core/PageFaultTest.cpp

</details>



This page explains Dolphin's Just-In-Time (JIT) compilation system, which translates PowerPC instructions used by GameCube and Wii into native code for the host CPU (x86-64 or ARM64). This translation process happens at runtime and is crucial for achieving high emulation performance.

For information on the overall CPU emulation architecture, see [CPU Emulation](#2.2).

## Overview of JIT Compilation

JIT compilation accelerates emulation by translating blocks of PowerPC code into native host instructions that can run directly on the CPU, avoiding the overhead of instruction-by-instruction interpretation. Dolphin has two JIT implementations:

1.  **Jit64**: For x86-64 hosts (Windows, macOS on Intel, Linux on x86-64). It uses `XEmitter` for code generation [Source/Core/Core/PowerPC/Jit64/Jit.h:24]().
2.  **JitArm64**: For ARM64 hosts (macOS on Apple Silicon, Android, iOS). It uses `ARM64XEmitter` for code generation [Source/Core/Core/PowerPC/JitArm64/Jit.h:10]().

Both JIT implementations share the same high-level architecture but generate different native code.

### JIT Data Flow and Code Entities

The following diagram maps the logical flow of JIT compilation to specific code entities within the Dolphin codebase.

```mermaid
graph TD
    subgraph "Translation Space"
        PPC_INST["UGeckoInstruction"] --> ANALYST["PPCAnalyst::CodeBlock"]
        ANALYST --> COMPILER["JitBase::Jit()"]
    end

    subgraph "Code Generation Space"
        COMPILER -->|x64| X64_EMIT["Gen::XEmitter"]
        COMPILER -->|ARM64| ARM_EMIT["Arm64Gen::ARM64XEmitter"]
        X64_EMIT -->|Writes to| NEAR_CODE["EmuCodeBlock (Near)"]
        ARM_EMIT -->|Writes to| NEAR_CODE_ARM["ARM64CodeBlock (Near)"]
    end

    subgraph "Storage Space"
        NEAR_CODE --> BLOCK_CACHE["JitBaseBlockCache"]
        NEAR_CODE_ARM --> BLOCK_CACHE
        BLOCK_CACHE -->|Lookup| DISPATCHER["JitBase::Dispatch()"]
    end
```

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.h:24-43](), [Source/Core/Core/PowerPC/JitArm64/Jit.h:23-50](), [Source/Core/Core/PowerPC/JitCommon/JitBase.h:35-100]()

## JIT Compilation Process

### 1. Code Analysis
Before compilation, the `PPCAnalyst` analyzes the PowerPC instruction stream. It identifies basic block boundaries and determines register usage to inform the register allocator [Source/Core/Core/PowerPC/PPCAnalyst.h](). Key options include `OPTION_CONDITIONAL_CONTINUE`, `OPTION_CARRY_MERGE`, and `OPTION_BRANCH_FOLLOW` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:103-105]().

### 2. Code Generation with Emitters
Dolphin uses custom emitters to generate machine code.
*   **XEmitter (x64)**: Provides methods like `ADD`, `MOV`, and `TEST` that write x86-64 opcodes directly into a buffer [Source/Core/Common/x64Emitter.cpp:22-38]().
*   **ARM64XEmitter (ARM64)**: Provides methods like `ADDI2R`, `LDR`, and `STR` for AArch64 [Source/Core/Common/Arm64Emitter.cpp:112-123]().

### 3. Register Management
Register allocation is handled by `JitRegCache` (x64) and `JitArm64_RegCache` (ARM64). These classes track which PowerPC registers are currently mapped to host registers and handle "spilling" (writing a host register back to the `PPCState` structure) when a host register is needed for another purpose [Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp]().

Sources: [Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.h](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.h]()

## JIT Implementation Details

### Jit64 (x86-64)
The `Jit64` class inherits from `JitBase` and `QuantizedMemoryRoutines` [Source/Core/Core/PowerPC/Jit64/Jit.h:43](). It manages several memory regions for generated code:
*   **Near Code**: The primary buffer for compiled blocks.
*   **Far Code**: Used for "slow paths" (e.g., complex memory accesses or exception handling) to keep the primary execution path compact and cache-friendly [Source/Core/Core/PowerPC/Jit64Common/FarCodeCache.h]().

#### Integer and Floating Point Translation
Integer operations often use `regimmop` to handle combinations of registers and immediates [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp:270-272](). Floating point operations utilize `SetFPRFIfNeeded` to update the PowerPC Floating-Point Result Flags only when required by the guest program [Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp:33-38]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.cpp](), [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp](), [Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp]()

### JitArm64 (ARM64)
The `JitArm64` class manages a total code space divided into `m_far_code_0`, `m_near_code_0`, `m_near_code_1`, and `m_far_code_1` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:66-73]().

#### ARM64 Register Mapping
ARM64's large register set allows Dolphin to pin specific host registers for critical state:
*   `PPC_REG` (X19): Points to the `m_ppc_state` structure [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp:48]().
*   `DISPATCHER_PC` (W20): Holds the current emulated PC during dispatch [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp:111-117]().

Sources: [Source/Core/Core/PowerPC/JitArm64/Jit.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp]()

## Instruction Translation Examples

### Integer Addition (addx)
The translation of a PowerPC `add` instruction involves checking for overflow (`OE` bit) and updating the condition register (`Rc` bit).

```mermaid
graph TD
    START["Jit64::addx(inst)"] --> BIND["GPRRegCache::Bind registers"]
    BIND --> OP["XEmitter::ADD(32, Rd, Ra)"]
    OP --> OE_CHECK{inst.OE set?}
    OE_CHECK -->|Yes| GEN_OV["GenerateOverflow()"]
    GEN_OV --> RC_CHECK{inst.Rc set?}
    OE_CHECK -->|No| RC_CHECK
    RC_CHECK -->|Yes| COMP_RC["ComputeRC(inst.RD)"]
    COMP_RC --> END["Finish Instruction"]
    RC_CHECK -->|No| END
```

Sources: [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp:445-485](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_Integer.cpp:522-558]()

### Memory Access (lXXx)
Memory instructions like `lwz` (Load Word and Zero) use `SafeLoadToReg`. This function attempts a "fastmem" access (direct host memory access) and relies on the `HandleFault` mechanism if the access hits an invalid or MMIO address [Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp:225](), [Source/Core/Core/PowerPC/Jit64/Jit.cpp:130-161]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp:31-233](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStore.cpp:30-125]()

## Optimization Strategies

### 1. Block Linking
To avoid the overhead of the `Dispatch()` function, the JIT can patch the end of a compiled block to jump directly to the next compiled block. This is enabled via `jo.enableBlocklink` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:96]().

### 2. Constant Propagation
The `ConstantPropagation` class tracks registers that contain known immediate values. If an instruction's operands are all constants, the JIT can perform the operation at compile-time and simply emit a `MOV` of the result [Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.cpp]().

### 3. Fastmem and Backpatching
Fastmem allows the JIT to emit a single host load/store instruction for guest memory access. If the address is an MMIO register, a segmentation fault/access violation occurs. The JIT's `HandleFault` function catches this, identifies the instruction, and "backpatches" it to a slow-path call that handles the I/O [Source/Core/Core/PowerPC/Jit64/Jit.cpp:166-181](), [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:115-167]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.h:57-60](), [Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.h](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_BackPatch.cpp]()

## Block Caching

Compiled blocks are stored in a `JitBlockCache`. Blocks are indexed by their guest starting address and a hash of relevant CPU state (e.g., MSR bits) [Source/Core/Core/PowerPC/JitCommon/JitCache.h]().

| Feature | Jit64 Implementation | JitArm64 Implementation |
| :--- | :--- | :--- |
| **Cache Class** | `JitBlockCache` [Source/Core/Core/PowerPC/Jit64Common/BlockCache.h]() | `JitArm64Cache` [Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.h]() |
| **Invalidation** | `ClearCache()` [Source/Core/Core/PowerPC/Jit64/Jit.cpp:218]() | `ClearCache()` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:169]() |
| **Lookup** | `JitBlockCache::GetBlock()` | `JitArm64Cache::GetBlock()` |

Sources: [Source/Core/Core/PowerPC/JitCommon/JitCache.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.cpp]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/CodeBlock.h
- Source/Core/Common/MemArena.h
- Source/Core/Common/MemArenaAndroid.cpp
- Source/Core/Common/MemArenaDarwin.cpp
- Source/Core/Common/MemArenaUnix.cpp
- Source/Core/Common/MemArenaWin.cpp
- Source/Core/Common/MemoryUtil.cpp
- Source/Core/Common/MemoryUtil.h
- Source/Core/Common/Profiler.cpp
- Source/Core/Common/Profiler.h
- Source/Core/Common/Thread.cpp
- Source/Core/Core/HW/DVD/DVDInterface.cpp
- Source/Core/Core/HW/DVD/DVDInterface.h
- Source/Core/Core/HW/DVD/DVDThread.cpp
- Source/Core/Core/HW/DVD/DVDThread.h
- Source/Core/Core/HW/HW.cpp
- Source/Core/Core/HW/Memmap.cpp
- Source/Core/Core/HW/Memmap.h
- Source/Core/Core/HW/VideoInterface.cpp
- Source/Core/Core/HW/VideoInterface.h
- Source/Core/Core/IOS/DI/DI.cpp
- Source/Core/Core/IOS/DI/DI.h
- Source/Core/Core/PowerPC/MMU.cpp
- Source/Core/Core/PowerPC/MMU.h
- Source/Core/Core/System.cpp
- Source/Core/Core/System.h

</details>



Memory management in Dolphin encompasses efficient memory access code generation, fastmem optimization for direct memory mapping, backpatching for MMIO/exceptions, and the PowerPC Memory Management Unit (MMU) implementation. The system bridges the emulated PowerPC address space with the host process memory.

## Overview

Memory access involves multiple layers of abstraction and optimization to balance emulation accuracy with performance.

1.  **Fastmem**: Direct host memory mapping for emulated RAM, allowing native loads/stores without translation overhead.
2.  **Backpatching**: Runtime code modification that converts failed fastmem accesses into slow-path calls.
3.  **MMU Implementation**: Logic for address translation (BAT, Page Tables) and exception generation (DSI/ISI).
4.  **MMIO Mapping**: A centralized registry for hardware register access.

**Memory Access Flow and Code Entities**

```mermaid
graph TD
    subgraph "JIT Runtime Space"
        JIT_Block["JIT Compiled Block"]
        MEM_REG["MEM_REG (Host Base Pointer)"]
    end

    subgraph "Memory Subsystem (Core Space)"
        MM["Memory::MemoryManager"]
        MMU["PowerPC::MMU"]
        MMIO["MMIO::Mapping"]
    end

    JIT_Block -- "Direct Access" --> MEM_REG
    MEM_REG -- "Segfault" --> Handler["Fault Handler"]
    Handler -- "Backpatch" --> Trampoline["Jit64::BackPatch / JitArm64::HandleFastmemFault"]
    Trampoline -- "Slow Path Call" --> MMU

    MMU -- "Physical Access" --> MM
    MMU -- "MMIO Access" --> MMIO
    MMU -- "Translate" --> PageTable["PowerPC::TranslateAddress"]
```

Sources:
- [Source/Core/Core/HW/Memmap.h:61-80]()
- [Source/Core/Core/PowerPC/MMU.h:118-127]()
- [Source/Core/Core/HW/Memmap.cpp:179-188]()

## Fastmem: Direct Memory Mapping

Fastmem reserves a large virtual memory arena (typically 4 GiB) to mirror the emulated system's address space. This allows the JIT to translate a PPC address to a host address by simply adding a base pointer.

### Initialization and Layout
The `Memory::MemoryManager` initializes the fastmem arena and physical memory regions.

- **MEM1 (RAM)**: 24MB retail, up to 64MB for GDEV [Source/Core/Core/HW/Memmap.h:33-36]().
- **MEM2 (EXRAM)**: 64MB retail (Wii only) [Source/Core/Core/HW/Memmap.h:37-38]().
- **L1 Cache**: 256KB locked cache at `0xE0000000` [Source/Core/Core/HW/Memmap.cpp:113-114]().

**Memory Manager Initialization Logic**
```mermaid
graph TD
    Init["MemoryManager::Init()"] --> Arena["MemArena::GrabSHMSegment()"]
    Arena --> View["MemArena::CreateView()"]
    View --> PhysMap["m_physical_page_mappings"]
    PhysMap --> Fastmem["MemoryManager::InitFastmemArena()"]
    
    subgraph "Memory::PhysicalMemoryRegion"
        RAM["m_ram (MEM1)"]
        EXRAM["m_exram (MEM2)"]
        L1["m_l1_cache"]
    end
```

Sources:
- [Source/Core/Core/HW/Memmap.cpp:88-140]()
- [Source/Core/Core/HW/Memmap.cpp:179-200]()
- [Source/Core/Core/HW/Memmap.h:181-195]()

## Backpatching for MMIO and Exceptions

Backpatching handles memory accesses that cannot be completed via fastmem (e.g., MMIO registers or unmapped memory).

### Fault Handling
When a JIT-compiled instruction accesses an invalid address in the fastmem arena, a host-level segmentation fault occurs. Dolphin's exception handler catches this:

1.  **Jit64**: Uses `TrampolineInfo` [Source/Core/Core/PowerPC/Jit64Common/TrampolineCache.h:16-37]() to describe the faulting instruction's state (registers, PC, operand). It generates a trampoline at runtime and patches the original code with a `JMP` [Source/Core/Core/PowerPC/MMU.cpp:166-254]().
2.  **JitArm64**: Uses a pre-generated slow path and a fault map to redirect execution [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:115-167]().

### MMIO Integration
MMIO registers are registered with the `MMIO::Mapping` object during system initialization.

- **Registration**: Components like `CommandProcessor`, `VideoInterface`, and `DVDInterface` register their address ranges [Source/Core/Core/HW/Memmap.cpp:64-86]().
- **Access**: The MMU's `ReadFromHardware` and `WriteToHardware` templates check if an address falls within the MMIO range and call the registered handler [Source/Core/Core/PowerPC/MMU.cpp:192-230]().

Sources:
- [Source/Core/Core/HW/Memmap.cpp:64-86]()
- [Source/Core/Core/PowerPC/MMU.cpp:192-230]()
- [Source/Core/Core/PowerPC/MMU.cpp:380-450]()

## Memory Management Unit (MMU) Implementation

The `PowerPC::MMU` class implements the architectural memory translation of the Gekko/Broadway CPUs.

### Address Translation
Address translation is governed by the Machine State Register (MSR) bits `IR` (Instruction Relocation) and `DR` (Data Relocation).

- **BAT (Block Address Translation)**: High-speed translation for large contiguous blocks. Dolphin maintains a `BatTable` [Source/Core/Core/PowerPC/MMU.h:75]().
- **Page Table**: A hashed page table structure used when BAT translation fails.
- **TLB (Translation Lookaside Buffer)**: Caches recent translations in a 2-way associative structure [Source/Core/Core/PowerPC/PowerPC.h:50-69]().

**MMU Translation Functionality**
| Function | Description | Source |
| :--- | :--- | :--- |
| `TranslateAddress<flag>` | Main translation entry point; handles BAT, TLB, and Page Table. | [Source/Core/Core/PowerPC/MMU.cpp:472-540]() |
| `ReadFromHardware` | Performs translation (if enabled) and routes to RAM or MMIO. | [Source/Core/Core/PowerPC/MMU.cpp:192-260]() |
| `GenerateDSIException` | Triggers a Data Storage Interrupt for invalid data access. | [Source/Core/Core/PowerPC/MMU.cpp:226]() |

### EFB Access
The MMU includes special logic for "Peek" and "Poke" operations to the Embedded Frame Buffer (EFB). Addresses in the `0x08000000` range are converted to X/Y coordinates for the video backend [Source/Core/Core/PowerPC/MMU.cpp:143-190]().

Sources:
- [Source/Core/Core/PowerPC/MMU.cpp:472-540]()
- [Source/Core/Core/PowerPC/MMU.cpp:143-190]()
- [Source/Core/Core/PowerPC/PowerPC.h:50-69]()

## Data Flow: Host to Guest Access

Hardware devices (DVD, SI, EXI) often need to access guest memory directly. The `MemoryManager` provides routines for these "Device" accesses.

- **Read/Write**: `Read_U32`, `Write_U32`, etc., provide access to physical RAM [Source/Core/Core/HW/Memmap.h:129-138]().
- **Copying**: `CopyToEmu` and `CopyFromEmu` handle bulk data transfers, such as DMA from the DVD interface [Source/Core/Core/HW/Memmap.h:126-127]().
- **Endianness**: Templates like `CopyToEmuSwapped` handle the Big-Endian nature of the PowerPC guest on Little-Endian hosts [Source/Core/Core/HW/Memmap.h:142-164]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "Core::System"
        DVD["DVD::DVDInterface"]
        VI["VideoInterface::VideoInterfaceManager"]
        MM["Memory::MemoryManager"]
    end

    DVD -- "DMA Write" --> MM
    VI -- "XFB Read" --> MM
    MM -- "Physical Mapping" --> RAM["m_ram"]
```

Sources:
- [Source/Core/Core/HW/Memmap.h:114-140]()
- [Source/Core/Core/HW/DVD/DVDInterface.cpp:73-82]()
- [Source/Core/Core/HW/VideoInterface.cpp:209-227]()
- [Source/Core/Core/System.cpp:88-102]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/NativeLibrary.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/activities/EmulationActivity.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/dialogs/AlertMessage.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/EmulationFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/utils/RateLimiter.kt
- Source/Core/Common/ChunkFile.h
- Source/Core/Common/LinearDiskCache.h
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/CoreTiming.cpp
- Source/Core/Core/CoreTiming.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/HW/MMIO.cpp
- Source/Core/Core/HW/MMIO.h
- Source/Core/Core/HW/MMIOHandlers.h
- Source/Core/Core/HW/SystemTimers.cpp
- Source/Core/Core/HW/SystemTimers.h
- Source/Core/Core/IOS/FS/FileSystem.h
- Source/Core/Core/IOS/FS/FileSystemCommon.cpp
- Source/Core/Core/IOS/FS/HostBackend/FS.cpp
- Source/Core/Core/IOS/FS/HostBackend/FS.h
- Source/Core/Core/IOS/FS/HostBackend/File.cpp
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/Core/State.cpp
- Source/Core/Core/State.h
- Source/Core/Core/WiiRoot.cpp
- Source/Core/Core/WiiRoot.h
- Source/Core/DolphinQt/Config/GamecubeControllersWidget.cpp
- Source/Core/DolphinQt/Config/GamecubeControllersWidget.h
- Source/Core/DolphinQt/Config/Mapping/GCPadWiiUConfigDialog.cpp
- Source/Core/DolphinQt/Config/Mapping/GCPadWiiUConfigDialog.h
- Source/Core/DolphinTool/ExtractCommand.cpp
- Source/Core/InputCommon/GCAdapter.cpp
- Source/Core/InputCommon/GCAdapter.h
- Source/UnitTests/Core/CoreTimingTest.cpp
- Source/UnitTests/Core/IOS/ES/TestBinaryData.h
- Source/UnitTests/Core/IOS/FS/FileSystemTest.cpp
- Source/UnitTests/Core/MMIOTest.cpp

</details>



## Purpose and Scope

This document describes the emulation state management system in Dolphin's core, including the state machine that governs emulation lifecycle (Running, Paused, Stopping, etc.), thread architecture and synchronization, and mechanisms for controlling execution flow. For boot-time initialization and hardware setup, see [Boot Process](#2.1). For configuration management across different layers, see [Configuration System](#2.4). For determinism enforcement in NetPlay and TAS, see [NetPlay and Determinism](#2.5).

---

## State Definitions

Dolphin maintains two distinct but related state systems: the core emulation state and the CPU thread state.

### Core State Enumeration

The `Core::State` enum defines the high-level emulation state:

| State | Description |
|-------|-------------|
| `Uninitialized` | Emulation has not started or has been shut down |
| `Starting` | Emulation is initializing (transient state) |
| `Running` | Emulation is actively running |
| `Paused` | Emulation is paused (CPU is stepping) |
| `Stopping` | Emulation is shutting down (transient state) |

The core state is stored in `s_state`, an atomic variable that can be safely queried from any thread. However, the `Paused` state is special: it is never directly stored in `s_state`. Instead, the core is considered paused when `s_state` is `Running` and the CPU reports that it is in stepping mode.

**Sources:** [Source/Core/Core/Core.h:33-40](), [Source/Core/Core/Core.cpp:113](), [Source/Core/Core/Core.cpp:726-733]()

### CPU State Enumeration

The `CPU::State` enum in `CPUManager` controls the CPU execution thread:

| State | Description |
|-------|-------------|
| `Running` | CPU thread is executing instructions |
| `Stepping` | CPU thread is paused, waiting for single-step commands |
| `PowerDown` | CPU thread is terminating |

The CPU state directly controls whether the PowerPC emulation loop continues executing or waits for external commands.

**Sources:** [Source/Core/Core/HW/CPU.h:28-33](), [Source/Core/Core/HW/CPU.cpp:85-104]()

### State Relationship

```mermaid
graph TB
    subgraph "Core::State (s_state)"
        Uninit["Uninitialized"]
        Starting["Starting"]
        Running["Running"]
        Paused["Paused<br/>(virtual state)"]
        Stopping["Stopping"]
    end
    
    subgraph "CPU::State (m_state)"
        CPURunning["Running"]
        CPUStepping["Stepping"]
        CPUPowerDown["PowerDown"]
    end
    
    Uninit -.->|"Init()"| Starting
    Starting -->|"s_state.store(Running)"| Running
    Running -->|"CPU.SetStepping(true)"| Paused
    Paused -->|"CPU.SetStepping(false)"| Running
    Running -->|"Stop()"| Stopping
    Paused -->|"Stop()"| Stopping
    Stopping -->|"s_state.store(Uninitialized)"| Uninit
    
    Running -.->|"when CPU stepping=false"| CPURunning
    Paused -.->|"when CPU stepping=true"| CPUStepping
    Stopping -.->|"CPU shutdown"| CPUPowerDown
```

**Diagram: Core State and CPU State Relationship**

The `GetState()` function implements this relationship by checking if the CPU is stepping when the core state is Running.

**Sources:** [Source/Core/Core/Core.cpp:726-733](), [Source/Core/Core/Core.cpp:682-724]()

---

## Thread Architecture

Dolphin's state management operates across multiple threads with specific roles and synchronization requirements.

### Thread Types

| Thread | Role | Identifier |
|--------|------|------------|
| **Host Thread** | UI operations, host job execution | N/A (main application thread) |
| **Emu Thread** | Created by `Init()`, becomes the CPU thread | `s_emu_thread` |
| **CPU Thread** | Executes PowerPC code, owns emulation state | `tls_is_cpu_thread` flag |
| **GPU Thread** | Runs graphics FIFO loop in dual-core mode | `tls_is_gpu_thread` flag |

In single-core mode, the CPU thread also executes GPU commands. In dual-core mode, a separate GPU thread handles the FIFO loop concurrently.

**Sources:** [Source/Core/Core/Core.cpp:99](), [Source/Core/Core/Core.cpp:129-130](), [Source/Core/Core/Core.cpp:512-678]()

### Thread Lifecycle

```mermaid
sequenceDiagram
    participant Host as "Host Thread"
    participant Emu as "Emu Thread"
    participant CPU as "CPU Role"
    participant GPU as "GPU Thread<br/>(dual-core)"
    
    Host->>+Emu: Init() spawns s_emu_thread
    Emu->>Emu: DeclareAsCPUThread()
    Note over Emu,CPU: Emu thread becomes CPU thread
    
    alt Dual-Core Mode
        Emu->>+GPU: Spawn GPU thread
        GPU->>GPU: DeclareAsGPUThread()
        GPU->>GPU: g_video_backend->Initialize()
        GPU->>Emu: Signal initialization complete
    else Single-Core Mode
        Emu->>Emu: g_video_backend->Initialize()
        Note over Emu: CPU thread also handles GPU
    end
    
    Emu->>Emu: s_state = Running
    Emu->>CPU: CPU.Run()
    Note over CPU: PowerPC execution loop
    
    Host->>Emu: Stop()
    Emu->>Emu: s_state = Stopping
    Emu->>CPU: CPU.Stop()
    CPU-->>Emu: Execution loop exits
    
    alt Dual-Core Mode
        Emu->>GPU: Fifo.ExitGpuLoop()
        GPU-->>-Emu: GPU thread exits
    end
    
    Emu->>Emu: s_state = Uninitialized
    Emu-->>-Host: Thread terminates
```

**Diagram: Thread Lifecycle During Emulation**

**Sources:** [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/Core.cpp:467-507](), [Source/Core/Core/Core.cpp:512-678]()

### Thread Synchronization Primitives

| Primitive | Purpose | Location |
|-----------|---------|----------|
| `s_core_mutex` | Protects state transitions and core operations | [Source/Core/Core/Core.cpp:109]() |
| `m_state_change_lock` | Protects CPU state changes | [Source/Core/Core/HW/CPU.cpp:45-67]() |
| `m_state_cpu_cvar` | Wakes CPU thread when state changes | [Source/Core/Core/HW/CPU.cpp:121]() |
| `s_state_changed_event` | Notifies external callbacks of state changes | [Source/Core/Core/Core.cpp:100]() |

Threads other than the CPU thread must acquire `s_core_mutex` before taking on the CPU thread role. The CPU thread itself only needs this mutex when writing to `s_state`.

**Sources:** [Source/Core/Core/Core.cpp:109](), [Source/Core/Core/Core.cpp:786-807]()

---

## State Transitions

### State Machine

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> Starting : Core::Init()
    Starting --> Running : EmuThread sets s_state
    Starting --> Uninitialized : Init failure
    
    Running --> Paused : SetState(Paused)<br/>CPU.SetStepping(true)
    Paused --> Running : SetState(Running)<br/>CPU.SetStepping(false)
    
    Running --> Stopping : Core::Stop()
    Paused --> Stopping : Core::Stop()
    Starting --> Stopping : Core::Stop()
    
    Stopping --> Uninitialized : Cleanup complete
    Uninitialized --> [*]
    
    note right of Paused
        Virtual state:
        s_state=Running AND
        CPU.IsStepping()=true
    end note
```

**Diagram: Core Emulation State Machine**

**Sources:** [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/Core.cpp:265-291](), [Source/Core/Core/Core.cpp:682-724]()

### Initialization Sequence

1. **Host Thread**: Calls `Core::Init()` with boot parameters and window info
2. **Host Thread**: Acquires `s_core_mutex`, sets `s_state = Starting`
3. **Host Thread**: Spawns `s_emu_thread` executing `EmuThread()`
4. **Emu Thread**: Declares itself as CPU thread via `DeclareAsCPUThread()`
5. **Emu Thread**: Initializes video backend (spawns GPU thread in dual-core mode)
6. **Emu Thread**: Initializes hardware, DSP, audio
7. **Emu Thread**: Atomically transitions `s_state` from `Starting` to `Running`
8. **Emu Thread**: Calls `CPUSetInitialExecutionState()` to set pause/run
9. **Emu Thread**: Enters `CPU.Run()` loop

**Sources:** [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/Core.cpp:512-678](), [Source/Core/Core/Core.cpp:314-320]()

### Pause/Resume Flow

The pause mechanism uses CPU stepping rather than a separate pause state:

```mermaid
sequenceDiagram
    participant App as "Application<br/>(Any Thread)"
    participant Core as "Core"
    participant CPU as "CPUManager"
    participant PowerPC as "PowerPC Loop"
    
    App->>Core: SetState(Paused)
    Core->>Core: Acquire s_core_mutex
    Note over Core: Check s_state == Running
    Core->>CPU: SetStepping(true)
    CPU->>CPU: m_state = Stepping
    CPU->>CPU: Wake m_state_cpu_cvar
    Note over PowerPC: Execution loop checks<br/>m_state, enters wait
    Core->>Core: Wiimote::Pause()
    Core->>Core: ResetRumble()
    Core->>Core: Release s_core_mutex
    Core->>Core: NotifyStateChanged(Paused)
    
    Note over App: User resumes
    App->>Core: SetState(Running)
    Core->>Core: Acquire s_core_mutex
    Core->>CPU: SetStepping(false)
    CPU->>CPU: m_state = Running
    CPU->>CPU: Wake m_state_cpu_cvar
    Note over PowerPC: Execution loop resumes
    Core->>Core: Wiimote::Resume()
    Core->>Core: Release s_core_mutex
    Core->>Core: NotifyStateChanged(Running)
```

**Diagram: Pause and Resume Execution Flow**

**Sources:** [Source/Core/Core/Core.cpp:682-724](), [Source/Core/Core/HW/CPU.cpp:147-186]()

### Shutdown Sequence

1. **Host Thread**: Calls `Core::Stop()`
2. **Core**: Acquires `s_core_mutex`, sets `s_state = Stopping`
3. **Core**: Calls `NotifyStateChanged(Stopping)`
4. **Core**: Calls `CPU.Stop()` to signal CPU thread to exit
5. **CPU Thread**: Exits `Run()` loop when it detects stopping state
6. **Emu Thread**: Cleanup executes via `ScopeGuard` destructors:
   - Video backend shutdown (GPU thread joined in dual-core)
   - Hardware shutdown
   - Configuration restoration
7. **Emu Thread**: Sets `s_state = Uninitialized`
8. **Emu Thread**: Calls `NotifyStateChanged(Uninitialized)`
9. **Emu Thread**: Terminates
10. **Host Thread**: `Shutdown()` joins `s_emu_thread`

**Sources:** [Source/Core/Core/Core.cpp:265-291](), [Source/Core/Core/Core.cpp:512-678](), [Source/Core/Core/Core.cpp:912-925]()

---

## Synchronization Mechanisms

### Core Mutex and PauseAndLock

The `PauseAndLock()` pattern allows non-CPU threads to temporarily assume the CPU thread role for synchronized operations:

```cpp
// Pattern usage from non-CPU thread:
bool was_running = PauseAndLock(system);
// ... perform CPU-thread-only operation ...
RestoreStateAndUnlock(system, was_running);
```

**Implementation:**
1. Acquires `s_core_mutex`
2. Calls `CPU.PauseAndLock()` to pause CPU and acquire wrapper mutex
3. Pauses DSP and FIFO (order important: CPU → Audio → Video)
4. Returns whether CPU was running before pause

This mechanism ensures the non-CPU thread has exclusive access to emulation state. The `CPUThreadGuard` class provides an RAII wrapper for this pattern.

**Sources:** [Source/Core/Core/Core.cpp:786-826](), [Source/Core/Core/Core.h:102-119](), [Source/Core/Core/Core.cpp:1040-1051]()

### CPUThreadGuard

```mermaid
graph TB
    subgraph "CPUThreadGuard Lifecycle"
        Create["CPUThreadGuard(system)"]
        CheckThread{"IsCPUThread()?"}
        Pause["PauseAndLock(system)"]
        Operation["Perform operation<br/>requiring CPU thread"]
        Destroy["~CPUThreadGuard()"]
        Restore["RestoreStateAndUnlock()"]
        NoOp["No-op"]
        
        Create --> CheckThread
        CheckThread -->|No| Pause
        CheckThread -->|Yes| NoOp
        Pause --> Operation
        NoOp --> Operation
        Operation --> Destroy
        Destroy --> CheckThread2{"was_cpu_thread?"}
        CheckThread2 -->|No| Restore
        CheckThread2 -->|Yes| NoOp2["No-op"]
    end
```

**Diagram: CPUThreadGuard RAII Pattern**

The guard automatically handles the pause/restore cycle, ensuring proper cleanup even if exceptions occur.

**Sources:** [Source/Core/Core/Core.h:102-119](), [Source/Core/Core/Core.cpp:1040-1051]()

### RunOnCPUThread

For asynchronous operations that must execute on the CPU thread, `RunOnCPUThread()` queues a callback:

1. If already on CPU thread: execute immediately
2. Otherwise: pause CPU, queue job, restore state
3. CPU thread executes job from `m_pending_jobs` queue

**Sources:** [Source/Core/Core/Core.cpp:828-852](), [Source/Core/Core/HW/CPU.cpp:58-67]()

---

## Frame Stepping

Frame stepping allows advancing emulation by exactly one frame while in paused state, useful for debugging and TAS creation.

### Frame Step Mechanism

```mermaid
sequenceDiagram
    participant User
    participant Core
    participant CPU
    participant VI as "VideoInterface"
    participant Renderer
    
    Note over Core: Initial state: Paused
    User->>Core: DoFrameStep()
    Core->>Core: s_frame_step = true
    Core->>Core: s_stop_frame_step = false
    Core->>Core: SetState(Running)
    Note over CPU: CPU resumes execution
    
    loop Frame execution
        CPU->>CPU: Execute instructions
    end
    
    Renderer->>Core: Callback_FramePresented()
    Core->>Core: s_stop_frame_step = true
    
    VI->>Core: Callback_NewField()
    Note over Core: Check s_frame_step flag
    Core->>Core: Wait for GPU queue empty
    alt s_stop_frame_step == true
        Core->>Core: s_frame_step = false
        Core->>CPU: Break()
        Core->>Core: NotifyStateChanged()
        Note over Core: Returns to Paused
    end
```

**Diagram: Frame Stepping Execution Flow**

The frame step mechanism coordinates between the CPU thread and GPU thread (in dual-core mode) using two flags:
- `s_frame_step`: Indicates frame stepping is active
- `s_stop_frame_step`: Set when a new frame has been presented

The `Callback_NewField()` function waits for the GPU queue to empty before checking the flags, ensuring the frame has actually been displayed before pausing.

**Sources:** [Source/Core/Core/Core.cpp:103-104](), [Source/Core/Core/Core.cpp:1004-1026](), [Source/Core/Core/Core.cpp:856-892]()

---

## Determinism Mode

Determinism mode enforces strict synchronization for NetPlay and TAS (Tool-Assisted Speedrun) recording/playback.

### Determinism Flag

The global `s_wants_determinism` flag controls whether the emulator operates in deterministic mode:

```cpp
bool Core::WantsDeterminism()
{
  return s_wants_determinism;
}
```

Determinism is automatically enabled when:
- A movie (TAS recording) is active
- NetPlay is running

**Sources:** [Source/Core/Core/Core.cpp:96](), [Source/Core/Core/Core.cpp:211-214](), [Source/Core/Core/Core.cpp:938-961]()

### Impact on Subsystems

When determinism mode changes, several systems must adapt:

| Subsystem | Adaptation |
|-----------|------------|
| **JIT Compiler** | Cache cleared (some optimizations like FMA depend on determinism) |
| **IOS** | Timing behavior adjusted for consistent execution |
| **FIFO** | Command processing synchronized for deterministic GPU state |
| **RTC** | Time source fixed to ensure reproducible timing |

The `UpdateWantDeterminism()` function coordinates these changes:

```mermaid
graph LR
    Movie["Movie System<br/>IsMovieActive()"]
    NetPlay["NetPlay<br/>IsNetPlayRunning()"]
    Wants["s_wants_determinism"]
    
    Movie -->|"Active"| Wants
    NetPlay -->|"Active"| Wants
    
    Wants --> IOS["IOS::UpdateWantDeterminism()"]
    Wants --> FIFO["Fifo::UpdateWantDeterminism()"]
    Wants --> JIT["JitInterface::ClearCache()"]
    
    style Wants fill:#f9f9f9
```

**Diagram: Determinism Mode Propagation**

**Sources:** [Source/Core/Core/Core.cpp:938-961](), [Source/Core/Core/BootManager.cpp:161]()

---

## Savestate Management

Savestates allow capturing and restoring the entire emulated system state. The implementation is handled by the `State` namespace.

### Savestate Implementation

Dolphin uses a versioned chunk-based system for savestates. Each component (CPU, Memory, Video Backend, etc.) implements a `DoState` function that uses a `PointerWrap` object to read or write its state.

| Entity | Function | Purpose |
|--------|----------|---------|
| `State::Save` | `State::Save()` | Captures current state and writes to disk |
| `State::Load` | `State::Load()` | Reads state from disk and restores system |
| `DoState` | `State::DoState()` | Orchestrates state serialization across subsystems |

**Sources:** [Source/Core/Core/State.cpp:136-235](), [Source/Core/Core/State.h:50-51]()

### Serialization Order

To ensure consistency, components are serialized in a specific order:
1. **Video Backend**: Flushes caches and EFB copies to RAM.
2. **Movie**: Updates frame counts for TAS.
3. **CoreTiming**: Restores the event scheduler.
4. **Hardware (HW)**: Restores peripheral states.
5. **CPU**: Restores registers and execution state.
6. **Memory**: Restores RAM contents.

**Sources:** [Source/Core/Core/State.cpp:169-188]()

### Async Savestates

Saving states can be slow due to compression (LZ4/LZO) and disk I/O. Dolphin uses a dedicated worker thread, `s_compress_and_dump_thread`, to handle these operations asynchronously without blocking the CPU thread.

| Primitive | Role |
|-----------|------|
| `s_state_saves_in_progress` | A `TransferableSharedMutex` that prevents concurrent saves and ensures ordering. |
| `s_compress_and_dump_thread` | A `WorkQueueThread` that processes compression and disk writes. |

**Sources:** [Source/Core/Core/State.cpp:84-95](), [Source/Core/Core/State.cpp:129-132]()

---

## State Query and Modification

### State Query Functions

| Function | Purpose | Thread-Safe |
|----------|---------|-------------|
| `GetState(system)` | Returns current state (virtual Paused state included) | Yes |
| `IsRunning(system)` | Checks if state is Running | Yes |
| `IsRunningOrStarting(system)` | Checks if state is Running or Starting | Yes |
| `IsUninitialized(system)` | Checks if state is Uninitialized | Yes |
| `IsCPUThread()` | Checks if current thread is the CPU thread | Yes (thread-local) |
| `IsGPUThread()` | Checks if current thread is the GPU thread | Yes (thread-local) |

All query functions are thread-safe because they either read from atomic variables or thread-local storage.

**Sources:** [Source/Core/Core/Core.cpp:185-209](), [Source/Core/Core/Core.cpp:726-733]()

### State Modification

The `SetState()` function is the primary mechanism for changing emulation state:

```cpp
void SetState(Core::System& system, State state, 
              bool report_state_change = true,
              bool override_achievement_restrictions = false)
```

**Parameters:**
- `state`: Target state (only `Paused` and `Running` are valid to set directly)
- `report_state_change`: Whether to invoke state change callbacks
- `override_achievement_restrictions`: Bypass achievement hardcore mode restrictions

**Behavior:**
- Acquires `s_core_mutex`
- Validates that `s_state == Running` (cannot control state until emulation is running)
- For `Paused`: Calls `CPU.SetStepping(true)`, pauses Wiimotes, resets rumble
- For `Running`: Calls `CPU.SetStepping(false)`, resumes Wiimotes
- Optionally calls `NotifyStateChanged()` to trigger callbacks

**Sources:** [Source/Core/Core/Core.cpp:682-724]()

### State Change Notifications

External systems can register callbacks for state changes via `AddOnStateChangedCallback()`:

```cpp
Common::EventHook hook = Core::AddOnStateChangedCallback(
    [](Core::State new_state) {
        // React to state change
    }
);
// Hook automatically unregisters when destroyed
```

This uses the `HookableEvent` pattern to allow multiple subscribers without tight coupling. Callbacks receive the new state and execute on the thread that triggered the state change.

**Sources:** [Source/Core/Core/Core.cpp:927-936](), [Source/Core/Core/Core.cpp:100]()

---

## Summary

Dolphin's state management system coordinates multiple threads and subsystems through a well-defined state machine. The core emulation state (`Running`, `Paused`, `Stopping`, etc.) works in tandem with CPU thread state to control execution flow. Synchronization mechanisms like `s_core_mutex`, `PauseAndLock()`, and `CPUThreadGuard` ensure thread-safe operations, while frame stepping and determinism mode provide precise control for debugging and reproducible execution. Savestate functionality provides a robust way to persist the entire emulated environment using asynchronous serialization.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/jni/Config/NativeConfig.cpp
- Source/Core/Common/Config/Config.cpp
- Source/Core/Common/Config/Config.h
- Source/Core/Common/Config/ConfigInfo.cpp
- Source/Core/Common/Config/ConfigInfo.h
- Source/Core/Common/Config/Enums.h
- Source/Core/Common/Config/Layer.cpp
- Source/Core/Common/Config/Layer.h
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/CPUThreadConfigCallback.cpp
- Source/Core/Core/CPUThreadConfigCallback.h
- Source/Core/Core/Config/GraphicsSettings.cpp
- Source/Core/Core/Config/GraphicsSettings.h
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.h
- Source/Core/Core/ConfigLoaders/GameConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/GameConfigLoader.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.h
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.h
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.h
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.h
- Source/Core/UICommon/CommandLineParse.cpp
- Source/Core/UICommon/CommandLineParse.h
- Source/Core/VideoCommon/VideoConfig.cpp
- Source/Core/VideoCommon/VideoConfig.h

</details>



The Configuration System manages all settings and configuration data in Dolphin, from user preferences to game-specific overrides. It provides a layered architecture that allows different sources (user settings, game INIs, NetPlay servers, movie files) to override configuration values with well-defined priorities. This system ensures deterministic behavior for NetPlay and TAS (Tool-Assisted Speedrun) playback while maintaining user customization flexibility.

For information about the Boot Process where configuration is loaded and applied, see Boot Process. For information about NetPlay's determinism enforcement, see NetPlay and Determinism.

## Architecture Overview

The Configuration System consists of three primary components: a layered configuration mechanism managed by `Config::Layer`, core configuration singletons (`SConfig`, `VideoConfig`, etc.), and configuration loaders that populate these layers from various sources.

### Configuration System Components

```mermaid
graph TB
    subgraph "Configuration Sources"
        INI["Dolphin.ini<br/>(User Settings)"]
        GameINI["GameSettings INI<br/>(Per-Game)"]
        NetPlayPkt["NetPlay Packets<br/>(Server Mandated)"]
        MovieDTM["DTM Files<br/>(Movie Header)"]
    end
    
    subgraph "Config Loaders"
        BaseLoader["ConfigLoaders::GenerateBaseConfigLoader"]
        GameLoader["ConfigLoaders::GenerateGameConfigLoader"]
        NetPlayLoader["ConfigLoaders::GenerateNetPlayConfigLoader"]
        MovieLoader["ConfigLoaders::GenerateMovieConfigLoader"]
    end
    
    subgraph "Layer System"
        BaseLyr["Config::Layer<br/>Base"]
        GlobalGameLyr["Config::Layer<br/>GlobalGame"]
        LocalGameLyr["Config::Layer<br/>LocalGame"]
        NetPlayLyr["Config::Layer<br/>NetPlay"]
        MovieLyr["Config::Layer<br/>Movie"]
        CurrentLyr["Config::Layer<br/>CurrentRun"]
    end
    
    subgraph "Config Access"
        ConfigInfo["Config::Info[T]<br/>Typed Setting"]
        ConfigGet["Config::Get()"]
        ConfigSet["Config::Set()"]
    end
    
    subgraph "Core Structures"
        SConfig["SConfig<br/>Game Metadata"]
        VideoConfig["VideoConfig<br/>g_Config/g_ActiveConfig"]
    end
    
    INI --> BaseLoader
    GameINI --> GameLoader
    NetPlayPkt --> NetPlayLoader
    MovieDTM --> MovieLoader
    
    BaseLoader --> BaseLyr
    GameLoader --> GlobalGameLyr
    GameLoader --> LocalGameLyr
    NetPlayLoader --> NetPlayLyr
    MovieLoader --> MovieLyr
    
    BaseLyr --> ConfigGet
    GlobalGameLyr --> ConfigGet
    LocalGameLyr --> ConfigGet
    NetPlayLyr --> ConfigGet
    MovieLyr --> ConfigGet
    CurrentLyr --> ConfigGet
    
    ConfigInfo --> ConfigGet
    ConfigInfo --> ConfigSet
    
    ConfigGet --> SConfig
    ConfigGet --> VideoConfig
```

Sources: [Source/Core/Core/ConfigManager.cpp:1-120](), [Source/Core/Core/Config/MainSettings.cpp:42-157](), [Source/Core/VideoCommon/VideoConfig.cpp:50-155](), [Source/Core/Core/BootManager.cpp:48-159]()

## Configuration Layers

The layer system implements a priority-based override mechanism where higher-priority layers take precedence over lower-priority layers. This enables deterministic configuration for NetPlay and movie playback while preserving user settings.

### Layer Priority Hierarchy

| Layer | Priority | Purpose | Controlled By |
|-------|----------|---------|---------------|
| CurrentRun | Highest | Runtime temporary overrides | `Config::SetCurrent()` |
| Movie | High | TAS playback determinism | DTM file header |
| NetPlay | High | Multiplayer synchronization | NetPlay server |
| LocalGame | Medium | User per-game settings | Local GameSettings INI |
| GlobalGame | Medium | Default per-game settings | Sys/GameSettings INI |
| Base | Lowest | User global defaults | Dolphin.ini |

Sources: [Source/Core/Common/Config/Config.h:1-100](), [Source/Core/Core/ConfigManager.cpp:110-119]()

### Layer Lifecycle

The `BootManager` manages the lifecycle of these layers during the game startup process.

```mermaid
sequenceDiagram
    participant Boot as BootManager::BootCore
    participant SConfig as SConfig
    participant ConfigSys as Config System
    participant Layers as Config::Layers
    
    Boot->>SConfig: SetPathsAndGameMetadata()
    SConfig->>SConfig: SetRunningGameMetadata()
    SConfig->>ConfigSys: AddLayer(GlobalGameConfigLoader)
    ConfigSys->>Layers: Insert GlobalGame layer
    SConfig->>ConfigSys: AddLayer(LocalGameConfigLoader)
    ConfigSys->>Layers: Insert LocalGame layer
    
    alt NetPlay Active
        Boot->>ConfigSys: AddLayer(NetPlayConfigLoader)
        ConfigSys->>Layers: Insert NetPlay layer
    end
    
    alt Movie Playback
        Boot->>ConfigSys: AddLayer(MovieConfigLoader)
        ConfigSys->>Layers: Insert Movie layer
    end
    
    Note over Boot,Layers: Emulation runs with layers active
```

Sources: [Source/Core/Core/BootManager.cpp:48-88](), [Source/Core/Core/ConfigManager.cpp:157-232](), [Source/Core/Core/Movie.cpp:191-235]()

## Core Configuration Structures

### SConfig Singleton

`SConfig` is the primary configuration singleton managing game-specific metadata and some emulation settings. It exists as a single global instance accessed via `SConfig::GetInstance()`.

**Key Responsibilities:**
- Game metadata: game ID, title, revision, region [Source/Core/Core/ConfigManager.h:62-67]()
- Path management: boot ROM, SRAM, memory card paths [Source/Core/Core/ConfigManager.h:55-56]()
- Title metadata management: Setting IDs and descriptions [Source/Core/Core/ConfigManager.cpp:121-156]()

**Thread Safety:** `SConfig` uses `m_metadata_lock` (a `std::recursive_mutex`) to protect game metadata access from multiple threads [Source/Core/Core/ConfigManager.h:125]().

Sources: [Source/Core/Core/ConfigManager.h:42-133](), [Source/Core/Core/ConfigManager.cpp:61-84]()

### VideoConfig Dual-Configuration Pattern

`VideoConfig` uses a unique dual-instance pattern to handle mid-frame configuration changes safely.

```mermaid
graph LR
    subgraph "Configuration Instances"
        gConfig["g_Config<br/>(Pending Settings)"]
        gActiveConfig["g_ActiveConfig<br/>(Active Settings)"]
    end
    
    subgraph "Update Process"
        UIThread["UI/CPU Thread<br/>Config::Set()"]
        CPUCallback["CPUThreadConfigCallback"]
        GPUThread["GPU Thread<br/>UpdateActiveConfig()"]
    end
    
    UIThread -->|"Writes to"| gConfig
    UIThread -->|"Triggers"| CPUCallback
    CPUCallback -->|"PauseAndLock"| GPUThread
    GPUThread -->|"Refresh()"| gConfig
    GPUThread -->|"Copy to"| gActiveConfig
```

**Pattern Details:**
- `g_Config`: Modified by UI and configuration system, reflects pending changes [Source/Core/VideoCommon/VideoConfig.cpp:36]().
- `g_ActiveConfig`: Copied from `g_Config` at safe points, used by rendering code [Source/Core/VideoCommon/VideoConfig.cpp:37]().
- `UpdateActiveConfig()`: Performs the copy and calculates derived states like `bVSyncActive` [Source/Core/VideoCommon/VideoConfig.cpp:50-54]().

**Safety Mechanism:** To prevent race conditions, the `Refresh()` method often triggers a `CPUThreadConfigCallback` which pauses the GPU thread using `system.GetFifo().PauseAndLock()` before applying changes [Source/Core/VideoCommon/VideoConfig.cpp:56-81]().

Sources: [Source/Core/VideoCommon/VideoConfig.h:189-286](), [Source/Core/VideoCommon/VideoConfig.cpp:50-155]()

### Configuration Info Objects

The `Config::Info<T>` template defines typed configuration settings with metadata.

```cpp
// From MainSettings.cpp
const Info<bool> MAIN_SKIP_IPL{{System::Main, "Core", "SkipIPL"}, true};
const Info<PowerPC::CPUCore> MAIN_CPU_CORE{{System::Main, "Core", "CPUCore"},
                                           PowerPC::DefaultCPUCore()};
```

**Structure:**
- **Location:** Identifies the system, section, and key [Source/Core/Core/Config/MainSettings.cpp:42-43]().
- **Default:** Value used when no layer provides the setting [Source/Core/Core/Config/MainSettings.cpp:42]().

Sources: [Source/Core/Core/Config/MainSettings.cpp:42-157](), [Source/Core/Core/Config/GraphicsSettings.cpp:16-112]()

## Configuration Loading and Application

### Boot-Time Configuration Flow

The `BootManager::BootCore` function orchestrates configuration loading during game startup.

1. **Metadata Initialization**: `SConfig::SetPathsAndGameMetadata` identifies the game [Source/Core/Core/BootManager.cpp:56]().
2. **Layer Injection**: 
   - NetPlay settings are added via `ConfigLoaders::GenerateNetPlayConfigLoader` [Source/Core/Core/BootManager.cpp:86]().
   - Region settings are overridden based on game region [Source/Core/Core/BootManager.cpp:91-126]().
3. **Hardware Initialization**: The system is initialized with the final configuration [Source/Core/Core/BootManager.cpp:159]().
4. **Determinism Check**: `Core::UpdateWantDeterminism` is called to enforce settings required for synchronization [Source/Core/Core/BootManager.cpp:161]().

Sources: [Source/Core/Core/BootManager.cpp:48-201](), [Source/Core/Core/ConfigManager.cpp:157-179]()

### Validation and Constraints

Configuration values are validated to ensure they are within hardware or emulator limits.
- `VideoConfig::VerifyValidity()`: Corrects invalid graphics settings [Source/Core/VideoCommon/VideoConfig.cpp:73]().
- `IsSettingSaveable()`: Determines if a setting should be persisted to disk, filtering out volatile settings like controller sources [Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp:14-33]().

Sources: [Source/Core/VideoCommon/VideoConfig.cpp:73](), [Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp:14-33]()

## Movie (TAS) Configuration

Movie files (`.dtm`) store a snapshot of configuration in their header to ensure exact playback determinism.

**Stored Configuration:**
- During `MovieManager::Init`, the system checks if the recorded game ID matches the current game [Source/Core/Core/Movie.cpp:203-211]().
- MD5 checks are performed asynchronously to verify game integrity [Source/Core/Core/Movie.cpp:203, 216]().
- Input display and RTC display are managed to reflect the movie's recorded state [Source/Core/Core/Movie.cpp:115-162]().

Sources: [Source/Core/Core/Movie.cpp:191-235](), [Source/Core/Core/Movie.h:1-100]()

## Summary of Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `SConfig::Init()` | `ConfigManager.cpp:70` | Initializes the global configuration singleton. |
| `SConfig::SaveSettings()` | `ConfigManager.cpp:86` | Persists configuration to `Dolphin.ini`. |
| `VideoConfig::Refresh()` | `VideoConfig.cpp:56` | Reloads graphics settings from the configuration system. |
| `UpdateWantDeterminism()` | `Core.cpp:938` | Updates the global `s_wants_determinism` flag based on NetPlay/Movie state. |
| `BootCore()` | `BootManager.cpp:48` | Main entry point for setting up the environment for a new game run. |

Sources: [Source/Core/Core/ConfigManager.cpp:70-90](), [Source/Core/VideoCommon/VideoConfig.cpp:56-155](), [Source/Core/Core/Core.cpp:938-961](), [Source/Core/Core/BootManager.cpp:48-201]()

---

# Page: NetPlay and Determinism

# NetPlay and Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/ENet.cpp
- Source/Core/Common/ENet.h
- Source/Core/Common/HttpRequest.cpp
- Source/Core/Common/HttpRequest.h
- Source/Core/Common/TraversalClient.cpp
- Source/Core/Common/TraversalClient.h
- Source/Core/Common/TraversalProto.h
- Source/Core/Common/TraversalServer.cpp
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/Config/NetplaySettings.cpp
- Source/Core/Core/Config/NetplaySettings.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigLoaders/NetPlayConfigLoader.cpp
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/Core/NetPlayClient.cpp
- Source/Core/Core/NetPlayClient.h
- Source/Core/Core/NetPlayProto.h
- Source/Core/Core/NetPlayServer.cpp
- Source/Core/Core/NetPlayServer.h
- Source/Core/DolphinQt/NetPlay/GameListDialog.cpp
- Source/Core/DolphinQt/NetPlay/GameListDialog.h
- Source/Core/DolphinQt/NetPlay/NetPlayBrowser.cpp
- Source/Core/DolphinQt/NetPlay/NetPlayBrowser.h
- Source/Core/DolphinQt/NetPlay/NetPlayDialog.cpp
- Source/Core/DolphinQt/NetPlay/NetPlayDialog.h
- Source/Core/DolphinQt/NetPlay/NetPlaySetupDialog.cpp
- Source/Core/DolphinQt/NetPlay/NetPlaySetupDialog.h
- Source/Core/DolphinQt/NetPlay/PadMappingDialog.cpp
- Source/Core/UICommon/NetPlayIndex.cpp
- Source/Core/UICommon/NetPlayIndex.h

</details>



## Purpose and Scope

This document describes Dolphin's NetPlay and determinism systems, which enable synchronized multiplayer gameplay and reproducible input recording/playback. NetPlay allows multiple Dolphin instances to play together over a network, while the Movie system records inputs for tool-assisted speedruns (TAS). Both systems share common determinism infrastructure to ensure identical emulation across instances.

## Architecture Overview

The NetPlay and determinism systems consist of several interconnected components that work together to ensure synchronized gameplay and reproducible execution.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Client Components"
        NetPlayClient["NetPlayClient<br/>(Core/NetPlayClient.h)"]
        ClientUI["NetPlayUI Interface<br/>(Core/NetPlayClient.h)"]
        ClientBuffer["m_pad_buffer / m_wiimote_buffer<br/>(Core/NetPlayClient.h)"]
    end
    
    subgraph "Server Components"
        NetPlayServer["NetPlayServer<br/>(Core/NetPlayServer.h)"]
        ServerSync["SyncIdentifier<br/>(Core/SyncIdentifier.h)"]
        PlayerMgmt["Player List<br/>(Core/NetPlayServer.h)"]
    end
    
    subgraph "Traversal System"
        TraversalClient["TraversalClient<br/>(Common/TraversalClient.h)"]
        TraversalServer["TraversalServer<br/>(Common/TraversalServer.cpp)"]
        ENetLib["ENet Library<br/>(Common/ENet.h)"]
    end
    
    subgraph "Determinism Core"
        WantsDeterminism["Core::WantsDeterminism()<br/>(Core/Core.cpp)"]
        ConfigLayer["NetPlayConfigLoader<br/>(Core/ConfigLoaders/NetPlayConfigLoader.cpp)"]
        TimeBaseSync["SendTimeBase()<br/>(Core/NetPlayClient.cpp)"]
    end
    
    subgraph "Movie System"
        MovieManager["MovieManager<br/>(Core/Movie.h)"]
        DTMFormat["DTMHeader<br/>(Core/Movie.h)"]
    end
    
    NetPlayClient --> ServerSync
    NetPlayClient --> ClientBuffer
    ClientUI --> NetPlayClient
    
    NetPlayServer --> PlayerMgmt
    NetPlayServer --> ServerSync
    NetPlayServer --> ConfigLayer
    
    TraversalClient --> TraversalServer
    TraversalClient --> ENetLib
    NetPlayClient --> TraversalClient
    
    ServerSync --> WantsDeterminism
    ConfigLayer --> WantsDeterminism
    WantsDeterminism --> TimeBaseSync
    
    MovieManager --> DTMFormat
    MovieManager --> WantsDeterminism
```

**Sources:** [Source/Core/Core/NetPlayClient.h:110-220](), [Source/Core/Core/NetPlayServer.h:91-179](), [Source/Core/Core/Movie.h:79-177](), [Source/Core/Core/Core.cpp:96,211-214]()

## NetPlay Client-Server Architecture

NetPlay uses a client-server model where one player hosts a server and others connect as clients. The server acts as the authoritative source for game state and input distribution.

### Key Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `NetPlayClient` | [Source/Core/Core/NetPlayClient.cpp:126-239]() | Client-side network communication, input buffering, and game state tracking. |
| `NetPlayServer` | [Source/Core/Core/NetPlayServer.cpp:121-179]() | Server hosting, player management, and enforcement of synchronized settings. |
| `NetPlayUI` | [Source/Core/Core/NetPlayClient.h:46-96]() | Abstract interface for the UI to receive NetPlay events (e.g., chat, desync, player join). |
| `NetPlayDialog` | [Source/Core/DolphinQt/NetPlay/NetPlayDialog.cpp:94-117]() | Qt-based implementation of `NetPlayUI` for the desktop frontend. |

### Connection Flow

```mermaid
sequenceDiagram
    participant GUI as "NetPlayDialog (Qt)"
    participant Server as "NetPlayServer"
    participant Client as "NetPlayClient"
    participant Traversal as "TraversalClient"
    
    Note over GUI: Direct or Traversal?
    
    alt Direct Connection
        GUI->>Server: Constructor(port)
        Server->>Server: enet_host_create()
        Client->>Server: Connect to IP:port
        Server->>Client: MessageID::ConnectionSuccessful
    else Traversal (NAT Punch)
        GUI->>Traversal: EnsureTraversalClient()
        Traversal->>Traversal: Connect to Traversal Server
        Client->>Traversal: Request Host ID connection
        Traversal->>Server: OnConnectReady(addr)
        Traversal->>Client: OnConnectReady(addr)
        Server-->>Client: Direct UDP via ENet
    end
    
    Server->>Client: MessageID::ChangeGame
    Server->>Client: MessageID::PadMapping
    Client->>Server: Ready status
```

**Sources:** [Source/Core/Core/NetPlayClient.cpp:126-239](), [Source/Core/Core/NetPlayServer.cpp:121-179](), [Source/Common/TraversalClient.cpp:17-67]()

### Message Protocol

The protocol uses typed packets defined in `MessageID`. Data is serialized using SFML `sf::Packet`.

| Message Type | ID | Direction | Purpose |
|-------------|----|-----------|---------|
| `PadData` | 0x01 | Client↔Server | Transmits GameCube controller state. |
| `WiimoteData` | 0x02 | Client↔Server | Transmits Wii Remote state. |
| `SyncSaveData` | 0x0d | Server→Client | Distributes host save data to clients. |
| `DesyncDetected` | 0x0e | Server→Client | Alerts clients of a state divergence. |
| `TimeBase` | 0x10 | Client→Server | Sends CPU tick count for desync checking. |

**Sources:** [Source/Core/Core/NetPlayProto.h:135-172](), [Source/Core/Core/NetPlayClient.cpp:337-479]()

## Determinism Requirements

Deterministic execution is critical for NetPlay and Movie recording. The `Core::WantsDeterminism()` flag activates when either NetPlay or Movie playback is active.

### Non-Deterministic Elements Disabled

When `s_wants_determinism` is true, the emulator disables features that could cause divergence:

1. **JIT FMA Instructions**: Fused Multiply-Add can vary across CPU architectures. It is disabled to ensure bit-perfect floating point results. [Source/Core/Core/Core.cpp:957-959]()
2. **CPU Threading**: While NetPlay supports Dual Core mode, it forces synchronization on specific idle skips. [Source/Core/Core/Config/MainSettings.cpp:67]()
3. **RTC Values**: Real-time clock values are synchronized. The host sends the initial RTC value to all clients. [Source/Core/Core/NetPlayClient.cpp:146-147]()

**Sources:** [Source/Core/Core/Core.cpp:938-961](), [Source/Core/Core/Movie.cpp:191-235]()

## Configuration Layer System

NetPlay enforces identical settings across all clients using a dedicated configuration layer that overrides local settings.

```mermaid
graph LR
    subgraph "Configuration Layers"
        NetPlayLayer["NetPlay Layer<br/>(NetPlayConfigLoader.cpp)"]
        LocalGame["LocalGame Layer<br/>(GameINI)"]
        Base["Base Layer<br/>(Dolphin.ini)"]
    end
    
    Server["NetPlayServer<br/>OnStartGame()"]
    Client["NetPlayClient<br/>Receives NetSettings"]
    
    Server --> Client
    Client --> NetPlayLayer
    NetPlayLayer -- "Overrides" --> LocalGame
    LocalGame -- "Overrides" --> Base
```

The `NetSettings` structure contains over 100 synchronized settings, including CPU core type, memory sizes (MEM1/MEM2), and graphics accuracy settings (EFB access, bbox).

**Sources:** [Source/Core/Core/NetPlayProto.h:32-117](), [Source/Core/ConfigLoaders/NetPlayConfigLoader.cpp:23-169]()

## Input Synchronization

NetPlay supports two input authority modes with different synchronization strategies.

### Client Input Authority (Fair Input Delay)
Each client sends their inputs to the server, which broadcasts them. All clients wait until they have inputs for all players before advancing the frame.

### Host Input Authority
The server polls inputs and distributes them. The host has zero latency, while other players' latency depends on their ping to the host.

### Buffering
`NetPlayClient` maintains internal buffers for incoming input data:
- `m_pad_buffer`: `array<SPSCQueue<GCPadStatus>, 4>` [Source/Core/Core/NetPlayClient.h:200]()
- `m_wiimote_buffer`: `array<SPSCQueue<SerializedWiimoteState>, 4>` [Source/Core/Core/NetPlayClient.h:201]()

**Sources:** [Source/Core/Core/NetPlayClient.cpp:673-762](), [Source/Core/Core/NetPlayServer.cpp:801-925]()

## Save Data Synchronization

NetPlay can synchronize save data from the host to all clients before starting a game. This is handled via the `ChunkedData` protocol.

### Save Data Modes
- **No Save Data**: Discards all saves after session.
- **Load Host's Save Data Only**: Clients use host's save, but changes are not persisted.
- **Load and Write Host's Save Data**: Changes made by clients are sent back and written to the host's saves.

**Sources:** [Source/Core/Core/NetPlayClient.cpp:1001-1195](), [Source/Core/Core/NetPlayServer.cpp:1161-1654]()

## Desync Detection

Desyncs occur when clients' emulation states diverge. The primary detection method is comparing CPU tick counts.

### TimeBase Synchronization
`NetPlayClient::SendTimeBase()` is called every frame. It sends the current value of `CoreTiming::GetTicks()` to the server. The server compares these values across all players; if they differ, it broadcasts a `DesyncDetected` message.

**Sources:** [Source/Core/Core/Core.cpp:145-149](), [Source/Core/Core/NetPlayClient.cpp:2315-2341](), [Source/Core/Core/NetPlayServer.cpp:1910-1986]()

## Movie (TAS) Recording System

The Movie system shares NetPlay's determinism infrastructure but records to Dolphin TAS Movie (DTM) files.

### DTM Header and Data
The `DTMHeader` structure stores the recording configuration, including Game ID, starting RTC, and emulator settings.
- `DTMHeader` definition: [Source/Core/Core/Movie.h:79-177]()
- Input data is recorded frame-by-frame into a byte stream.

### Movie Management
`MovieManager` handles the state transitions between `Recording`, `Playing`, and `None`. When a movie is active, it enforces determinism via `Core::UpdateWantDeterminism()`.

**Sources:** [Source/Core/Core/Movie.cpp:487-569](), [Source/Core/Core/Movie.cpp:1044-1231]()

### Code Entity Relationship Diagram

```mermaid
classDiagram
    class NetPlayClient {
        +ThreadFunc()
        +SendTimeBase()
        +GetNetPads()
        -m_pad_buffer
        -m_server
    }
    class NetPlayServer {
        +ThreadFunc()
        +OnStartGame()
        -m_players
        -m_net_settings
    }
    class MovieManager {
        +Init()
        +InputUpdate()
        +BeginRecordingInput()
        -m_play_mode
    }
    class Core {
        +UpdateWantDeterminism()
        +WantsDeterminism()
        +FrameUpdateOnCPUThread()
    }
    
    NetPlayClient ..> Core : Calls SendTimeBase
    MovieManager ..> Core : Triggers UpdateWantDeterminism
    NetPlayServer ..> NetPlayClient : Syncs NetSettings
```

**Sources:** [Source/Core/Core/NetPlayClient.h](), [Source/Core/Core/NetPlayServer.h](), [Source/Core/Core/Movie.h](), [Source/Core/Core/Core.cpp]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/BlockingLoop.h
- Source/Core/Core/Config/GraphicsSettings.cpp
- Source/Core/Core/Config/GraphicsSettings.h
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.h
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.h
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.h
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.h
- Source/Core/VideoBackends/D3D/D3DMain.cpp
- Source/Core/VideoBackends/D3D/VideoBackend.h
- Source/Core/VideoBackends/D3D12/VideoBackend.cpp
- Source/Core/VideoBackends/D3D12/VideoBackend.h
- Source/Core/VideoBackends/Metal/MTLMain.mm
- Source/Core/VideoBackends/Metal/VideoBackend.h
- Source/Core/VideoBackends/Null/NullBackend.cpp
- Source/Core/VideoBackends/Null/VideoBackend.h
- Source/Core/VideoBackends/OGL/OGLMain.cpp
- Source/Core/VideoBackends/OGL/VideoBackend.h
- Source/Core/VideoBackends/Software/SWmain.cpp
- Source/Core/VideoBackends/Software/VideoBackend.h
- Source/Core/VideoBackends/Vulkan/VideoBackend.h
- Source/Core/VideoCommon/AsyncRequests.cpp
- Source/Core/VideoCommon/AsyncRequests.h
- Source/Core/VideoCommon/BoundingBox.cpp
- Source/Core/VideoCommon/BoundingBox.h
- Source/Core/VideoCommon/CommandProcessor.cpp
- Source/Core/VideoCommon/CommandProcessor.h
- Source/Core/VideoCommon/Fifo.cpp
- Source/Core/VideoCommon/Fifo.h
- Source/Core/VideoCommon/OpcodeDecoding.cpp
- Source/Core/VideoCommon/OpcodeDecoding.h
- Source/Core/VideoCommon/PixelEngine.cpp
- Source/Core/VideoCommon/PixelEngine.h
- Source/Core/VideoCommon/VideoBackendBase.cpp
- Source/Core/VideoCommon/VideoBackendBase.h
- Source/Core/VideoCommon/VideoConfig.cpp
- Source/Core/VideoCommon/VideoConfig.h
- Source/Core/VideoCommon/VideoState.cpp

</details>



## Purpose and Scope

The Graphics System is responsible for emulating the GameCube and Wii GPU by translating the console's graphics commands into modern graphics API calls. This involves generating shaders on-the-fly based on GPU state, managing shader compilation and caching, and abstracting multiple graphics backends (OpenGL, Vulkan, Direct3D, Metal, Software).

For information about individual video backends, see [Video Backends](#3.1). For details on texture management and EFB/XFB operations, see [Texture System](#3.3). For shader-specific implementation details, see [Shader System](#3.2). For configuration and the presentation pipeline, see [Video Configuration](#3.4).

---

## Architecture Overview

The graphics system is structured in three main layers:

1.  **VideoCommon** - Platform-independent abstraction layer that manages the command processor, FIFO, and shared graphics logic.
2.  **Video Backends** - API-specific implementations (OpenGL, Vulkan, D3D11, D3D12, Metal, Software) that implement the `AbstractGfx` interface.
3.  **Shader Generation** - Dynamic shader creation based on emulated GPU state (BP, XF, and CP registers).

### Graphics System Component Map

The following diagram maps high-level graphics concepts to their primary implementing classes and structures.

```mermaid
graph TB
    subgraph "Command Processing"
        Fifo["FifoManager<br/>(Fifo.cpp)"]
        CP["CommandProcessorManager<br/>(CommandProcessor.cpp)"]
        Opcode["OpcodeDecoder<br/>(OpcodeDecoding.cpp)"]
    end
    
    subgraph "State Management"
        BPMem["BPMemory<br/>(BPMemory.h)"]
        XFMem["XFMemory<br/>(XFMemory.h)"]
        CPState["CPState<br/>(CPMemory.h)"]
        VideoConfig["VideoConfig<br/>(VideoConfig.h)"]
    end
    
    subgraph "Abstraction Layer"
        BackendBase["VideoBackendBase<br/>(VideoBackendBase.cpp)"]
        AbstractGfx["AbstractGfx Interface<br/>(AbstractGfx.h)"]
    end

    Fifo --> CP
    CP --> Opcode
    Opcode --> BPMem
    Opcode --> XFMem
    Opcode --> CPState
    
    BPMem --> BackendBase
    XFMem --> BackendBase
    VideoConfig --> BackendBase
    BackendBase --> AbstractGfx
```

**Sources:** [Source/Core/VideoCommon/Fifo.cpp:35-41](), [Source/Core/VideoCommon/CommandProcessor.cpp:103-107](), [Source/Core/VideoCommon/VideoBackendBase.cpp:72-127](), [Source/Core/VideoCommon/VideoConfig.h:189-195]()

---

## Command and FIFO Pipeline

The Graphics System receives data from the emulated CPU via the **FIFO (First-In-First-Out)** buffer. This system supports both single-core and dual-core (asynchronous GPU thread) modes.

*   **FifoManager**: Manages the video buffer, synchronization between CPU and GPU threads, and deterministic playback [Source/Core/VideoCommon/Fifo.cpp:35-100]().
*   **CommandProcessor (CP)**: Emulates the hardware Command Processor. It handles MMIO register access for FIFO pointers (Base, End, Write, Read) and triggers interrupts [Source/Core/VideoCommon/CommandProcessor.cpp:128-180]().
*   **OpcodeDecoder**: Parses the raw byte stream from the FIFO into actionable graphics commands, such as `OnXF` (transform loads), `OnBP` (pixel pipeline state), and `OnPrimitiveCommand` (geometry draw calls) [Source/Core/VideoCommon/OpcodeDecoding.cpp:41-140]().

**Sources:** [Source/Core/VideoCommon/Fifo.cpp:147-183](), [Source/Core/VideoCommon/CommandProcessor.cpp:35-57](), [Source/Core/VideoCommon/OpcodeDecoding.cpp:15-35]()

---

## Shader Generation System

The shader generation system dynamically creates GPU shaders based on the current state of the emulated GPU. Rather than pre-writing shaders for every possible configuration, Dolphin generates shader code at runtime.

### Shader UID Generation

Each unique combination of GPU state produces a unique shader UID (Unique Identifier). The UID is a compact binary representation of all state that affects shader generation.

```mermaid
graph LR
    subgraph "GPU State Sources"
        BP["bpmem<br/>(BP Memory)"]
        XF["xfmem<br/>(XF Memory)"]
        CP["g_main_cp_state<br/>(CP State)"]
        Config["g_ActiveConfig<br/>(Video Config)"]
    end
    
    subgraph "UID Generation"
        GetPixelShaderUid["GetPixelShaderUid()"]
        GetVertexShaderUid["GetVertexShaderUid()"]
        GetGeometryShaderUid["GetGeometryShaderUid()"]
    end
    
    BP --> GetPixelShaderUid
    XF --> GetVertexShaderUid
    CP --> GetVertexShaderUid
    Config --> GetPixelShaderUid
```

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:43-49](), [Source/Core/VideoCommon/VideoConfig.cpp:50-54](), [Source/Core/VideoCommon/OpcodeDecoding.cpp:58-81]()

---

## Specialized vs Ubershaders

Dolphin supports different shader compilation modes to balance performance and stutter reduction.

| Mode | Enum Value | Description |
| :--- | :--- | :--- |
| **Synchronous** | `Synchronous` | Compiles specialized shaders on the main thread; causes "shader stutter" [Source/Core/VideoCommon/VideoConfig.h:45](). |
| **Synchronous Ubershaders** | `SynchronousUberShaders` | Uses ubershaders (large, complex shaders) to avoid compilation during gameplay [Source/Core/VideoCommon/VideoConfig.h:46](). |
| **Asynchronous Ubershaders** | `AsynchronousUberShaders` | Uses ubershaders as a fallback while specialized shaders compile in the background [Source/Core/VideoCommon/VideoConfig.h:47](). |
| **Asynchronous Skip Rendering** | `AsynchronousSkipRendering` | Skips drawing until specialized shaders are ready [Source/Core/VideoCommon/VideoConfig.h:48](). |

For more details on the generation and caching logic, see [Shader System](#3.2).

---

## Video Configuration and State

The system maintains two global configuration structures to prevent race conditions between the UI/Host thread and the Video thread.

*   **g_Config**: Modified by the UI and configuration system [Source/Core/VideoCommon/VideoConfig.cpp:36]().
*   **g_ActiveConfig**: A copy of `g_Config` taken at the start of a frame, used exclusively by the graphics subsystem for rendering [Source/Core/VideoCommon/VideoConfig.cpp:37]().

### Configuration Syncing
When settings change, the system uses a callback mechanism (`CPUThreadConfigCallback`) to pause the FIFO, apply the changes, and resume, ensuring the GPU thread never reads inconsistent state [Source/Core/VideoCommon/VideoConfig.cpp:65-81]().

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:4-9](), [Source/Core/VideoCommon/VideoConfig.cpp:50-54]()

---

## Video Backends

The system supports multiple pluggable backends. Each backend must provide a `VideoBackend` class that inherits from `VideoBackendBase` and implements the `Initialize` and `Shutdown` methods.

| Backend | Implementation File | Key Features |
| :--- | :--- | :--- |
| **Vulkan** | `Vulkan/VideoBackend.h` | High performance, cross-platform [Source/Core/VideoCommon/VideoBackendBase.cpp:39](). |
| **OpenGL** | `OGL/VideoBackend.h` | Legacy support, widely available [Source/Core/VideoCommon/VideoBackendBase.cpp:35](). |
| **D3D11/12** | `D3D/VideoBackend.h` | Windows-specific optimizations [Source/Core/VideoCommon/VideoBackendBase.cpp:30-31](). |
| **Metal** | `Metal/VideoBackend.h` | Optimized for Apple platforms [Source/Core/VideoCommon/VideoBackendBase.cpp:42](). |
| **Software** | `Software/VideoBackend.h` | Pixel-accurate CPU rendering for debugging [Source/Core/VideoBackends/Software/SWmain.cpp:40-48](). |

For implementation details of the abstraction layer, see [Video Backends](#3.1).

---

## Texture and Framebuffer Management

The graphics system manages several types of memory buffers:
*   **EFB (Embedded Framebuffer)**: The GameCube/Wii's on-chip memory for rendering. Dolphin emulates this using host textures, often at higher resolutions (Internal Resolution/EFB Scale) [Source/Core/VideoCommon/VideoConfig.h:215]().
*   **XFB (External Framebuffer)**: Main memory buffers used for the final video output. The system handles "EFB to RAM" and "XFB to RAM" copies to support effects that read back the framebuffer [Source/Core/VideoCommon/VideoBackendBase.cpp:95-127]().

For more information on texture caching and custom texture support, see [Texture System](#3.3).

**Sources:** [Source/Core/VideoCommon/VideoBackendBase.cpp:95-112](), [Source/Core/VideoCommon/VideoConfig.h:215-225]()

---

# Page: Video Backends

# Video Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/GL/GLContext.cpp
- Source/Core/Common/GL/GLContext.h
- Source/Core/Common/GL/GLExtensions/KHR_shader_subgroup.h
- Source/Core/Common/GL/GLInterface/AGL.h
- Source/Core/Common/GL/GLInterface/AGL.mm
- Source/Core/Common/GL/GLInterface/EGL.cpp
- Source/Core/Common/GL/GLInterface/EGL.h
- Source/Core/Common/GL/GLInterface/EGLX11.cpp
- Source/Core/Common/GL/GLInterface/WGL.cpp
- Source/Core/Common/GL/GLInterface/WGL.h
- Source/Core/VideoBackends/D3D/D3DBase.cpp
- Source/Core/VideoBackends/D3D/D3DBase.h
- Source/Core/VideoBackends/D3D/D3DMain.cpp
- Source/Core/VideoBackends/D3D/D3DState.cpp
- Source/Core/VideoBackends/D3D/D3DState.h
- Source/Core/VideoBackends/D3D/DXShader.cpp
- Source/Core/VideoBackends/D3D/DXShader.h
- Source/Core/VideoBackends/D3D/DXTexture.cpp
- Source/Core/VideoBackends/D3D/DXTexture.h
- Source/Core/VideoBackends/D3D/VideoBackend.h
- Source/Core/VideoBackends/D3D12/VideoBackend.cpp
- Source/Core/VideoBackends/D3D12/VideoBackend.h
- Source/Core/VideoBackends/Metal/MTLBoundingBox.h
- Source/Core/VideoBackends/Metal/MTLBoundingBox.mm
- Source/Core/VideoBackends/Metal/MTLMain.mm
- Source/Core/VideoBackends/Metal/MTLPerfQuery.h
- Source/Core/VideoBackends/Metal/MTLPerfQuery.mm
- Source/Core/VideoBackends/Metal/MTLStateTracker.h
- Source/Core/VideoBackends/Metal/MTLStateTracker.mm
- Source/Core/VideoBackends/Metal/MTLTexture.h
- Source/Core/VideoBackends/Metal/MTLTexture.mm
- Source/Core/VideoBackends/Metal/MTLUtil.h
- Source/Core/VideoBackends/Metal/MTLUtil.mm
- Source/Core/VideoBackends/Metal/MTLVertexManager.h
- Source/Core/VideoBackends/Metal/MTLVertexManager.mm
- Source/Core/VideoBackends/Metal/VideoBackend.h
- Source/Core/VideoBackends/Null/NullBackend.cpp
- Source/Core/VideoBackends/Null/NullTexture.cpp
- Source/Core/VideoBackends/Null/NullTexture.h
- Source/Core/VideoBackends/Null/VideoBackend.h
- Source/Core/VideoBackends/OGL/OGLConfig.cpp
- Source/Core/VideoBackends/OGL/OGLConfig.h
- Source/Core/VideoBackends/OGL/OGLMain.cpp
- Source/Core/VideoBackends/OGL/OGLShader.cpp
- Source/Core/VideoBackends/OGL/OGLShader.h
- Source/Core/VideoBackends/OGL/OGLTexture.cpp
- Source/Core/VideoBackends/OGL/OGLTexture.h
- Source/Core/VideoBackends/OGL/VideoBackend.h
- Source/Core/VideoBackends/Software/CopyRegion.h
- Source/Core/VideoBackends/Software/SWTexture.cpp
- Source/Core/VideoBackends/Software/SWTexture.h
- Source/Core/VideoBackends/Software/SWmain.cpp
- Source/Core/VideoBackends/Software/TextureEncoder.h
- Source/Core/VideoBackends/Software/VideoBackend.h
- Source/Core/VideoBackends/Vulkan/CommandBufferManager.cpp
- Source/Core/VideoBackends/Vulkan/CommandBufferManager.h
- Source/Core/VideoBackends/Vulkan/Constants.h
- Source/Core/VideoBackends/Vulkan/ObjectCache.cpp
- Source/Core/VideoBackends/Vulkan/ObjectCache.h
- Source/Core/VideoBackends/Vulkan/ShaderCompiler.cpp
- Source/Core/VideoBackends/Vulkan/ShaderCompiler.h
- Source/Core/VideoBackends/Vulkan/StateTracker.cpp
- Source/Core/VideoBackends/Vulkan/StateTracker.h
- Source/Core/VideoBackends/Vulkan/VKMain.cpp
- Source/Core/VideoBackends/Vulkan/VKShader.cpp
- Source/Core/VideoBackends/Vulkan/VKShader.h
- Source/Core/VideoBackends/Vulkan/VKSwapChain.h
- Source/Core/VideoBackends/Vulkan/VKTexture.cpp
- Source/Core/VideoBackends/Vulkan/VKTexture.h
- Source/Core/VideoBackends/Vulkan/VideoBackend.h
- Source/Core/VideoBackends/Vulkan/VulkanContext.cpp
- Source/Core/VideoBackends/Vulkan/VulkanContext.h
- Source/Core/VideoBackends/Vulkan/VulkanEntryPoints.inl
- Source/Core/VideoBackends/Vulkan/VulkanLoader.cpp
- Source/Core/VideoBackends/Vulkan/VulkanLoader.h
- Source/Core/VideoCommon/AbstractShader.h
- Source/Core/VideoCommon/AbstractTexture.cpp
- Source/Core/VideoCommon/AbstractTexture.h
- Source/Core/VideoCommon/DriverDetails.cpp
- Source/Core/VideoCommon/DriverDetails.h
- Source/Core/VideoCommon/TextureConfig.h
- Source/Core/VideoCommon/VideoBackendBase.cpp
- Source/Core/VideoCommon/VideoBackendBase.h
- Source/Core/VideoCommon/VideoState.cpp

</details>



The video backend system in Dolphin is a pluggable architecture that abstracts various host graphics APIs (Vulkan, DirectX, OpenGL, Metal) into a unified interface used by the emulator core. This system is responsible for translating GameCube/Wii graphics commands into modern API calls, managing GPU resources, and presenting the final rendered image to the user.

## Pluggable Architecture

Dolphin supports multiple backends to ensure compatibility across different operating systems and hardware vendors. The `VideoBackendBase` class defines the interface that all backends must implement.

### Supported Backends
| Backend | API Type | Platform | Implementation Class |
| :--- | :--- | :--- | :--- |
| **Vulkan** | `APIType::Vulkan` | Cross-platform | `Vulkan::VideoBackend` |
| **D3D11** | `APIType::D3D11` | Windows | `DX11::VideoBackend` |
| **D3D12** | `APIType::D3D12` | Windows | `DX12::VideoBackend` |
| **OpenGL** | `APIType::OpenGL` | Cross-platform | `OGL::VideoBackend` |
| **Metal** | `APIType::Metal` | macOS/iOS | `Metal::VideoBackend` |
| **Software** | `APIType::Nothing` | Cross-platform | `SW::VideoSoftware` |
| **Null** | `APIType::Nothing` | Debugging | `Null::VideoBackend` |

Sources: [Source/Core/VideoCommon/VideoBackendBase.h:33-84](), [Source/Core/VideoCommon/VideoBackendBase.cpp:202-230](), [Source/Core/VideoBackends/Software/SWmain.cpp:40-55]()

### Backend Lifecycle and Initialization

The global `g_video_backend` pointer holds the active backend instance [Source/Core/VideoCommon/VideoBackendBase.cpp:72-72](). Initialization occurs through `VideoBackendBase::Initialize`, which sets up the specific API context and the `AbstractGfx` abstraction layer.

```mermaid
graph TD
    subgraph "Backend Selection & Init"
        A["Core::Boot"] --> B["VideoBackendBase::ActivateBackend(name)"]
        B --> C["Instantiate Backend (e.g., Vulkan::VideoBackend)"]
        C --> D["g_video_backend->Initialize(wsi)"]
        D --> E["InitializeShared(...)"]
    end

    subgraph "Hardware Backend Components"
        E --> F["AbstractGfx (API Abstraction)"]
        E --> G["VertexManagerBase"]
        E --> H["PerfQueryBase"]
        E --> I["BoundingBox"]
    end
```

Sources: [Source/Core/VideoCommon/VideoBackendBase.cpp:182-201](), [Source/Core/VideoCommon/VideoBackendBase.cpp:68-81](), [Source/Core/VideoCommon/VideoBackendBase.h:68-81]()

## AbstractGfx Abstraction Layer

`AbstractGfx` is the primary interface used by `VideoCommon` to perform rendering operations without knowledge of the underlying API. It abstracts resources like textures, buffers, and pipeline states.

### Key Classes in the Abstraction
*   **`AbstractGfx`**: Main interface for command submission, swapchain management, and resource creation.
*   **`AbstractTexture`**: Represents GPU textures (EFB, XFB, or cached textures).
*   **`AbstractPipeline`**: Encapsulates shaders, blend state, rasterizer state, and depth-stencil state.
*   **`AbstractStagingTexture`**: Used for CPU-GPU data transfers (readbacks/uploads).

Sources: [Source/Core/VideoCommon/AbstractGfx.h](), [Source/Core/VideoCommon/AbstractTexture.h:18-80]()

## Implementation Details: Vulkan Backend

The Vulkan backend is the most complex and modern implementation in Dolphin. It uses a `StateTracker` to minimize redundant API calls and a `CommandBufferManager` for efficient command submission.

### Vulkan Component Interaction
```mermaid
sequenceDiagram
    participant VC as VulkanContext
    participant ST as StateTracker
    participant CBM as CommandBufferManager
    participant OC as ObjectCache

    VC->>OC: Initialize()
    OC->>OC: CreateDescriptorSetLayouts()
    OC->>OC: CreatePipelineLayouts()
    
    Note over ST: Tracking CPU-side state
    ST->>ST: SetPipeline(pipeline)
    ST->>ST: SetTexture(index, view)
    
    Note over CBM: Managing GPU submission
    CBM->>CBM: BeginCommandBuffer()
    CBM->>CBM: AllocateDescriptorSet(layout)
    CBM->>CBM: Execute(cmd)
```

Sources: [Source/Core/VideoBackends/Vulkan/VulkanContext.cpp:128-145](), [Source/Core/VideoBackends/Vulkan/StateTracker.cpp:21-57](), [Source/Core/VideoBackends/Vulkan/CommandBufferManager.cpp:35-44](), [Source/Core/VideoBackends/Vulkan/ObjectCache.cpp:36-67]()

### State Tracking
The `StateTracker` class manages the current GPU state (Vertex Buffers, Index Buffers, Descriptor Sets, Pipelines) to avoid expensive Vulkan state transitions. It uses `m_dirty_flags` to track what needs updating before the next draw call [Source/Core/VideoBackends/Vulkan/StateTracker.cpp:136-149]().

## Driver Details and Bug Handling

Dolphin maintains an extensive database of GPU driver bugs in `DriverDetails.cpp`. This system detects specific vendor/OS/API combinations and applies workarounds or disables features to prevent crashes and rendering artifacts.

### Bug Categories
*   **`BUG_BROKEN_UBO`**: Workaround for broken Uniform Buffer Object offsets on Mesa drivers [Source/Core/VideoCommon/DriverDetails.h:86-93]().
*   **`BUG_BROKEN_BUFFER_STORAGE`**: Disables `ARB_buffer_storage` on specific NVIDIA drivers [Source/Core/VideoCommon/DriverDetails.h:116-123]().
*   **`BUG_BROKEN_NEGATED_BOOLEAN`**: Fixes shader compiler issues on Qualcomm Adreno GPUs [Source/Core/VideoCommon/DriverDetails.h:155-178]().

Sources: [Source/Core/VideoCommon/DriverDetails.cpp:57-147](), [Source/Core/VideoCommon/DriverDetails.h:14-84]()

## Data Flow: XFB Output

The Video Backend receives frame data from the `VideoInterface` (VI) through the `Video_OutputXFB` function. This initiates the presentation pipeline.

```mermaid
graph LR
    subgraph "Core Space"
        VI["VideoInterface"] -- "ticks, addr" --> VB["VideoBackendBase::Video_OutputXFB"]
    end
    
    subgraph "Backend Space"
        VB -- "PushEvent" --> AR["AsyncRequests"]
        AR -- "Execute" --> PRES["Presenter::ViSwap"]
        PRES -- "API Call" --> SWAP["vkQueuePresentKHR / IDXGISwapChain::Present"]
    end
```

Sources: [Source/Core/VideoCommon/VideoBackendBase.cpp:95-127](), [Source/Core/VideoCommon/VideoBackendBase.h:51-51]()

## Performance Queries and Bounding Box

The backends implement GameCube-specific hardware features that are difficult to map to modern APIs:
*   **Performance Queries**: Emulates the pixel clock and occlusion query hardware using `PerfQueryBase` [Source/Core/VideoCommon/VideoBackendBase.cpp:129-145]().
*   **Bounding Box**: Emulates the `BBox` feature used by games like *Paper Mario: The Thousand-Year Door* for CPU-side collision detection based on GPU rendering results [Source/Core/VideoCommon/VideoBackendBase.cpp:147-180]().

Sources: [Source/Core/VideoCommon/VideoBackendBase.cpp:129-180](), [Source/Core/VideoBackends/Software/SWmain.cpp:27-38]()

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoCommon/AsyncShaderCompiler.cpp
- Source/Core/VideoCommon/AsyncShaderCompiler.h
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/GXPipelineTypes.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.cpp
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderCache.cpp
- Source/Core/VideoCommon/ShaderCache.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h

</details>



## Purpose and Scope

The Shader System is responsible for dynamically generating, compiling, and managing GPU shaders that emulate the GameCube and Wii graphics hardware on modern graphics APIs. This system translates the console's unique rendering pipeline—particularly the Texture Environment (TEV) unit—into pixel shaders, vertex shaders, and geometry shaders compatible with OpenGL, Vulkan, Direct3D, and Metal backends.

This document covers shader generation, the UID (unique identifier) system, shader compilation and caching, and constant buffer management. For information about the shader cache persistence and asynchronous compilation infrastructure, see [Shader Cache](#3.2.2). For backend-specific shader compilation, see [Video Backends](#3.1).

---

## System Architecture

The shader system operates in several stages: GPU state is captured into shader UIDs, shader code is generated from these UIDs, compiled shaders are cached for reuse, and constant buffers provide runtime configuration.

**Shader System Architecture**

```mermaid
graph TB
    subgraph "GPU State Sources"
        BPMem["BPMemory<br/>(BP registers)"]
        XFMem["XFMemory<br/>(XF registers)"]
        CPMem["CPMemory<br/>(CP state)"]
        VertexFormat["NativeVertexFormat<br/>(vertex declaration)"]
    end
    
    subgraph "UID Generation"
        GetPixelShaderUid["GetPixelShaderUid()"]
        GetVertexShaderUid["GetVertexShaderUid()"]
        GetGeometryShaderUid["GetGeometryShaderUid()"]
        PixelShaderUid["PixelShaderUid<br/>pixel_shader_uid_data"]
        VertexShaderUid["VertexShaderUid<br/>vertex_shader_uid_data"]
        GeometryShaderUid["GeometryShaderUid<br/>geometry_shader_uid_data"]
    end
    
    subgraph "Shader Generation"
        GenPixelShader["GeneratePixelShaderCode()"]
        GenVertexShader["GenerateVertexShaderCode()"]
        GenGeometryShader["GenerateGeometryShaderCode()"]
        ShaderCode["ShaderCode<br/>(GLSL/HLSL/MSL string)"]
    end
    
    subgraph "Compilation & Caching"
        ShaderCache["ShaderCache"]
        CompileShader["Backend Compiler"]
        PipelineCache["Pipeline Cache"]
        AbstractShader["AbstractShader"]
        AbstractPipeline["AbstractPipeline"]
    end
    
    subgraph "Runtime Constants"
        PixelShaderManager["PixelShaderManager"]
        VertexShaderManager["VertexShaderManager"]
        PixelShaderConstants["PixelShaderConstants<br/>(UBO)"]
        VertexShaderConstants["VertexShaderConstants<br/>(UBO)"]
    end
    
    BPMem --> GetPixelShaderUid
    XFMem --> GetPixelShaderUid
    XFMem --> GetVertexShaderUid
    BPMem --> GetVertexShaderUid
    CPMem --> GetGeometryShaderUid
    VertexFormat --> GetPixelShaderUid
    
    GetPixelShaderUid --> PixelShaderUid
    GetVertexShaderUid --> VertexShaderUid
    GetGeometryShaderUid --> GeometryShaderUid
    
    PixelShaderUid --> GenPixelShader
    VertexShaderUid --> GenVertexShader
    GeometryShaderUid --> GenGeometryShader
    
    GenPixelShader --> ShaderCode
    GenVertexShader --> ShaderCode
    GenGeometryShader --> ShaderCode
    
    ShaderCode --> ShaderCache
    ShaderCache --> CompileShader
    CompileShader --> AbstractShader
    AbstractShader --> PipelineCache
    PipelineCache --> AbstractPipeline
    
    BPMem --> PixelShaderManager
    XFMem --> VertexShaderManager
    PixelShaderManager --> PixelShaderConstants
    VertexShaderManager --> VertexShaderConstants
```

**Sources:** [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304](), [Source/Core/VideoCommon/VertexShaderGen.cpp:17-75](), [Source/Core/VideoCommon/ShaderCache.cpp:123-137]()

---

## Shader UID System

Shader UIDs (Unique Identifiers) are compact data structures that uniquely identify a shader configuration based on GPU state. The UID acts as a hash key for shader caching.

### UID Data Structures

Each shader type has a corresponding UID data structure defined as a template specialization of `ShaderUid` [Source/Core/VideoCommon/ShaderGenCommon.h:69-103]().

| Shader Type | UID Structure | Key Fields |
|------------|---------------|------------|
| Pixel | `pixel_shader_uid_data` | `numtevstages`, `genMode_numtexgens`, `stagehash[]`, `alpha_test_comp0`, `fog_fsel`, `ztest` |
| Vertex | `vertex_shader_uid_data` | `numTexGens`, `components`, `numColorChans`, `texMtxInfo[]`, `lighting` |
| Geometry | `geometry_shader_uid_data` | `primitive_type`, `numTexGens` |
| Pixel Uber | `pixel_ubershader_uid_data` | `num_texgens`, `early_depth`, `per_pixel_depth`, `uint_output` |
| Vertex Uber | `vertex_ubershader_uid_data` | `num_texgens` |

The UID data is packed into bitfields to minimize memory footprint and enable fast comparison via `memcmp` [Source/Core/VideoCommon/ShaderGenCommon.h:78-87]().

**Sources:** [Source/Core/VideoCommon/PixelShaderGen.h:24-156](), [Source/Core/VideoCommon/VertexShaderGen.h:42-95](), [Source/Core/VideoCommon/GeometryShaderGen.cpp:37-46](), [Source/Core/VideoCommon/UberShaderPixel.h:21-33]()

### UID Generation Process

**Pixel Shader UID Generation Flow**

```mermaid
graph LR
    GetPixelShaderUid["GetPixelShaderUid()"]
    ReadBPMem["Read bpmem state:<br/>genMode, dstalpha, blendmode,<br/>zcontrol, alpha_test, fog"]
    ReadXFMem["Read xfmem state:<br/>numTexGen, texMtxInfo,<br/>projection"]
    ReadTevStages["Read TEV stages:<br/>combiners[], tevorders[],<br/>tevind[], tevksel"]
    PixelShaderUid["PixelShaderUid<br/>{uid_data}"]
    
    GetPixelShaderUid --> ReadBPMem
    GetPixelShaderUid --> ReadXFMem
    GetPixelShaderUid --> ReadTevStages
    ReadBPMem --> PixelShaderUid
    ReadXFMem --> PixelShaderUid
    ReadTevStages --> PixelShaderUid
```

The `GetPixelShaderUid()` function at [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304]() reads the current GPU state from `bpmem` and `xfmem`, extracting:
- Number of TEV stages and texture generators
- TEV combiner configurations for each stage
- Alpha test settings
- Fog parameters
- Depth test configuration (`bpmem.GetEmulatedZ()`)
- Per-stage texture coordinate mappings and swizzle tables

**Sources:** [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304](), [Source/Core/VideoCommon/VertexShaderGen.cpp:17-75]()

---

## Shader Generation

Shader generation translates GPU state encoded in UIDs into shader source code (GLSL, HLSL, or MSL) that can be compiled by the backend.

### Specialized Shaders vs Ubershaders

Dolphin supports two shader generation strategies:

| Type | Description | Compilation | Performance |
|------|-------------|-------------|-------------|
| **Specialized** | One shader per unique GPU state | On-demand or precompiled | Optimal (state baked in) |
| **Ubershader** | Generic shader with runtime branches | Precompiled | Good (branch overhead) |

Specialized shaders generate optimized code for a specific configuration. Ubershaders use uniform buffers (like `PSBlock` and `VSBlock`) and dynamic branching to handle all configurations in a single shader, avoiding compilation stuttering.

**Sources:** [Source/Core/VideoCommon/UberShaderPixel.cpp:19-36](), [Source/Core/VideoCommon/ShaderCache.cpp:69-70]()

### Pixel Shader Generation

Pixel shaders emulate the GameCube/Wii TEV (Texture Environment) unit. The main generation function `GeneratePixelShaderCode()` at [Source/Core/VideoCommon/PixelShaderGen.cpp:748-1040]() constructs the shader in several phases:

1. **Header**: Declares samplers, uniform buffers, and common helper functions via `WritePixelShaderCommonHeader()` [Source/Core/VideoCommon/PixelShaderGen.cpp:322-441]().
2. **TEV Stages**: For each active stage, generates texture sampling and color/alpha combiner logic via `WriteStage()` [Source/Core/VideoCommon/PixelShaderGen.cpp:1042-1497]().
3. **Alpha Test**: Emulates `bpmem.alpha_test` logic.
4. **Fog**: Applies fog calculation if enabled.
5. **Output**: Writes final color, handling logic ops and blending.

**Sources:** [Source/Core/VideoCommon/PixelShaderGen.cpp:748-1040](), [Source/Core/VideoCommon/PixelShaderGen.cpp:322-727]()

### Vertex Shader Generation

Vertex shaders transform vertex positions, compute lighting, and generate texture coordinates. The vertex shader generation at [Source/Core/VideoCommon/VertexShaderGen.cpp:346-817]() includes:

1. **Position Transformation**: Applies model-view matrix via `dolphin_position_matrix()` [Source/Core/VideoCommon/VertexShaderGen.cpp:102-126]().
2. **Normal Transformation**: For lighting via `dolphin_normal_matrix()` [Source/Core/VideoCommon/VertexShaderGen.cpp:133-158]().
3. **Texture Coordinate Generation**: Handles projection and matrix multiplication via `dolphin_transform_texcoord()` [Source/Core/VideoCommon/VertexShaderGen.cpp:161-233]().
4. **Lighting**: Computes per-vertex lighting.
5. **Depth Range Handling**: Software emulation for oversized depth ranges.

**Sources:** [Source/Core/VideoCommon/VertexShaderGen.cpp:346-817](), [Source/Core/VideoCommon/VertexShaderGen.cpp:99-233]()

### Geometry Shader Generation

Geometry shaders are handled by `GenerateGeometryShaderCode()` [Source/Core/VideoCommon/GeometryShaderGen.cpp:55-312](). They handle:
- **Primitive Expansion**: Expanding points and lines into quads.
- **Stereo Instancing**: Duplicating geometry for VR/3D modes.
- **Wireframe**: Rendering lines for triangle primitives.

**Sources:** [Source/Core/VideoCommon/GeometryShaderGen.cpp:55-312]()

---

## Shader Constants and Uniform Buffers

Shader constants (uniforms) provide runtime configuration without recompiling shaders. They are organized into Uniform Buffer Objects (UBOs).

### Constant Buffer Structures

The constant structures are defined in [Source/Core/VideoCommon/ConstantManager.h:20-119]():

- **PixelShaderConstants (PSBlock)**: TEV colors, fog parameters, texture dimensions, and ubershader control flags.
- **VertexShaderConstants (VSBlock)**: Transformation matrices, lights, viewport settings, and vertex stride/offsets for ubershaders.
- **GeometryShaderConstants (GSBlock)**: Stereo parameters and line/point expansion settings.

All fields are aligned to 16-byte boundaries (using `float4`, `int4`, `uint4`) for GPU compatibility.

**Sources:** [Source/Core/VideoCommon/ConstantManager.h:20-119]()

### Constant Management

**PixelShaderManager** and **VertexShaderManager** track GPU state changes and update constant buffers.

```mermaid
graph TB
    BPMemWrite["BP Register Write<br/>(e.g., tevorder change)"]
    XFMemWrite["XF Register Write<br/>(e.g., projection change)"]
    
    PSManager["PixelShaderManager"]
    VSManager["VertexShaderManager"]
    
    PSManager_SetConstants["SetConstants()"]
    VSManager_SetConstants["SetConstants()"]
    
    DirtyFlag["dirty = true"]
    UploadConstants["UploadConstants()<br/>(per backend)"]
    
    PSConstants["PixelShaderConstants"]
    VSConstants["VertexShaderConstants"]
    
    GPU_UBO["GPU Uniform Buffer"]
    
    BPMemWrite --> PSManager
    XFMemWrite --> VSManager
    PSManager --> PSManager_SetConstants
    VSManager --> VSManager_SetConstants
    PSManager_SetConstants --> DirtyFlag
    VSManager_SetConstants --> DirtyFlag
    DirtyFlag --> UploadConstants
    UploadConstants --> PSConstants
    UploadConstants --> VSConstants
    PSConstants --> GPU_UBO
    VSConstants --> GPU_UBO
```

The `SetConstants()` functions at [Source/Core/VideoCommon/PixelShaderManager.cpp:84-272]() and [Source/Core/VideoCommon/VertexShaderManager.cpp:164-456]() check for state changes and update only the modified portions of the constant buffers.

**Sources:** [Source/Core/VideoCommon/PixelShaderManager.cpp:84-272](), [Source/Core/VideoCommon/VertexShaderManager.cpp:164-456]()

---

## Backend Integration

Each video backend (OpenGL, Vulkan, D3D11, D3D12, Metal) implements shader compilation through the `AbstractGfx` interface.

### OpenGL Backend Example

The OpenGL backend's `ProgramShaderCache` manages shader programs and pipelines.

```mermaid
graph TB
    ShaderCode["ShaderCode<br/>(GLSL string)"]
    CompileSingleShader["CompileSingleShader()<br/>glCreateShader, glCompileShader"]
    GLShader["GLuint shader_id"]
    
    CreateProgram["glCreateProgram()"]
    AttachShaders["glAttachShader(vs, gs, ps)"]
    LinkProgram["glLinkProgram()"]
    
    SetBindings["SetProgramBindings()<br/>attribute locations"]
    SetVariables["SetProgramVariables()<br/>uniform block bindings"]
    
    SHADER["SHADER<br/>{glprogid, vsid, gsid, psid}"]
    PipelineProgram["PipelineProgram"]
    
    ShaderCode --> CompileSingleShader
    CompileSingleShader --> GLShader
    GLShader --> CreateProgram
    CreateProgram --> AttachShaders
    AttachShaders --> SetBindings
    SetBindings --> LinkProgram
    LinkProgram --> SetVariables
    SetVariables --> SHADER
    SHADER --> PipelineProgram
```

The `GetPipelineProgram()` function at [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:551-661]() handles the lifecycle of an OpenGL program, including linking and variable binding [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:89-125]().

**Sources:** [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:551-661](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:329-354]()

---

## Summary

The Shader System provides a sophisticated abstraction layer between GameCube/Wii GPU state and modern graphics APIs. For details on how these shaders are persisted and compiled asynchronously, see [Shader Cache](#3.2.2). For the specifics of how the GPU state is translated into code, see [Shader Generation](#3.2.1).

**Sources:** [Source/Core/VideoCommon/ShaderCache.cpp:1-121](), [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304](), [Source/Core/VideoCommon/VertexShaderGen.cpp:17-75]()

---

# Page: Shader Generation

# Shader Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoBackends/Software/Clipper.cpp
- Source/Core/VideoBackends/Software/Clipper.h
- Source/Core/VideoBackends/Software/EfbCopy.h
- Source/Core/VideoBackends/Software/NativeVertexFormat.h
- Source/Core/VideoBackends/Software/Rasterizer.cpp
- Source/Core/VideoBackends/Software/Rasterizer.h
- Source/Core/VideoBackends/Software/SetupUnit.cpp
- Source/Core/VideoBackends/Software/SetupUnit.h
- Source/Core/VideoBackends/Software/Tev.cpp
- Source/Core/VideoBackends/Software/Tev.h
- Source/Core/VideoBackends/Software/TransformUnit.cpp
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/FramebufferShaderGen.cpp
- Source/Core/VideoCommon/FramebufferShaderGen.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/IndexGenerator.cpp
- Source/Core/VideoCommon/IndexGenerator.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/Statistics.cpp
- Source/Core/VideoCommon/Statistics.h
- Source/Core/VideoCommon/TextureConversionShader.cpp
- Source/Core/VideoCommon/TextureConversionShader.h
- Source/Core/VideoCommon/TextureConverterShaderGen.cpp
- Source/Core/VideoCommon/TextureConverterShaderGen.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h
- Source/Core/VideoCommon/XFMemory.h
- Source/Core/VideoCommon/XFStructs.cpp

</details>



The shader generation system dynamically creates GPU shaders to emulate the GameCube/Wii graphics processor's programmable pipeline. This system translates the console's GPU state into modern shader code (GLSL/HLSL/MSL) that can execute on the host graphics API. Shader generation produces vertex shaders, pixel/fragment shaders, and geometry shaders based on the current configuration of the emulated GPU's register state.

For information about shader caching and compilation, see [Shader Cache](#3.2.2). For the overall graphics pipeline architecture, see [Graphics System](#3).

## Overview

The GameCube and Wii use a fixed-function pipeline with programmable elements controlled through register state rather than explicit shader programs. Dolphin emulates this by generating shader source code dynamically based on GPU register configurations. Each unique combination of relevant GPU state produces a distinct shader variant, identified by a Unique ID (UID).

The system supports two shader generation approaches:

- **Specialized Shaders**: Generate one optimized shader per unique GPU state configuration.
- **Ubershaders**: Generate generic shaders with runtime branching that handle multiple states, primarily used to avoid "shader stutter" by providing a fallback while specialized shaders compile asynchronously.

## Shader UID System

### UID Structure

Each shader type uses a UID structure that captures all GPU state affecting that shader's behavior. The UID serves as both a cache key and a complete specification of the shader to generate.

```mermaid
graph TB
    subgraph "GPU State Sources"
        BPMem["bpmem (BPMemory.h)<br/>Blending, TEV, EFB"]
        XFMem["xfmem (XFMemory.h)<br/>Transform, Lighting"]
        CPMem["VertexLoaderManager::g_current_components<br/>Vertex Format"]
    end
    
    subgraph "UID Generation"
        GetPixelShaderUid["GetPixelShaderUid()"]
        GetVertexShaderUid["GetVertexShaderUid()"]
        GetGeometryShaderUid["GetGeometryShaderUid()"]
    end
    
    subgraph "UID Structures"
        PixelUID["pixel_shader_uid_data<br/>- genMode_numtevstages<br/>- genMode_numtexgens<br/>- alpha_test<br/>- fog settings<br/>- stagehash[16]"]
        VertexUID["vertex_shader_uid_data<br/>- numTexGens<br/>- components<br/>- lighting config<br/>- texMtxInfo"]
        GeometryUID["geometry_shader_uid_data<br/>- primitive_type<br/>- numTexGens"]
    end
    
    BPMem --> GetPixelShaderUid
    XFMem --> GetVertexShaderUid
    XFMem --> GetGeometryShaderUid
    CPMem --> GetVertexShaderUid
    
    GetPixelShaderUid --> PixelUID
    GetVertexShaderUid --> VertexUID
    GetGeometryShaderUid --> GeometryUID
```

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304](), [Source/Core/VideoCommon/VertexShaderGen.cpp:17-75](), [Source/Core/VideoCommon/GeometryShaderGen.cpp:37-46]()

### UID Data Structures

| Shader Type | UID Structure | Key Fields |
|------------|---------------|------------|
| Pixel | `pixel_shader_uid_data` | `genMode_numtevstages`, `genMode_numtexgens`, `alpha_test_comp0/comp1`, `fog_fsel`, `ztest`, `stagehash[16]` (TEV stage configs) |
| Vertex | `vertex_shader_uid_data` | `numTexGens`, `components` (vertex attributes), `lighting` (per-vertex lighting), `texMtxInfo` |
| Geometry | `geometry_shader_uid_data` | `primitive_type`, `numTexGens` |
| Pixel Uber | `pixel_ubershader_uid_data` | `num_texgens`, `early_depth`, `per_pixel_depth`, `uint_output` |
| Vertex Uber | `vertex_ubershader_uid_data` | `num_texgens` |

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.h:24-159](), [Source/Core/VideoCommon/VertexShaderGen.h:43-98](), [Source/Core/VideoCommon/GeometryShaderGen.h:17-35](), [Source/Core/VideoCommon/UberShaderPixel.cpp:19-36]()

## Shader Generation Pipeline

```mermaid
graph LR
    subgraph "State Capture"
        ReadState["Read GPU State<br/>bpmem / xfmem"]
    end
    
    subgraph "UID Creation"
        GenUID["Generate UID<br/>GetPixelShaderUid()<br/>GetVertexShaderUid()"]
        ClearBits["ClearUnusedPixelShaderUidBits()"]
    end
    
    subgraph "Code Generation"
        GenCode["GeneratePixelShaderCode()<br/>GenerateVertexShaderCode()<br/>GenerateGeometryShaderCode()"]
        ShaderCode["ShaderCode class<br/>(string buffer)"]
    end
    
    subgraph "Backend Compilation"
        OGL_Cache["ProgramShaderCache (OGL)<br/>CompileShader()"]
        CompiledShader["AbstractShader"]
    end
    
    ReadState --> GenUID
    GenUID --> ClearBits
    ClearBits --> GenCode
    GenCode --> ShaderCode
    ShaderCode --> OGL_Cache
    OGL_Cache --> CompiledShader
```

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:748-928](), [Source/Core/VideoCommon/VertexShaderGen.cpp:346-818](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:89-174]()

### Generation Functions

The primary shader generation functions follow this pattern:

1. **UID Generation**: Functions like `GetPixelShaderUid()` at [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304]() read current `bpmem` and `xfmem` state and pack it into a `ShaderUid` structure.
2. **Code Generation**: Functions like `GeneratePixelShaderCode()` at [Source/Core/VideoCommon/PixelShaderGen.cpp:748-1566]() generate shader source code by writing to a `ShaderCode` object.
3. **Backend Compilation**: The generated code is passed to backend-specific caches (e.g., `ProgramShaderCache` in OpenGL) to be compiled into an `AbstractShader`.

## Pixel Shader Generation

Pixel shaders emulate the GameCube/Wii's Texture Environment (TEV) unit, which combines textures, rasterized colors, and constant colors through multiple programmable stages (up to 16).

### TEV Stage Configuration

The TEV stage processing is emulated by mapping GameCube registers to shader inputs using lookup tables:

- `tev_ksel_table_c/a`: Maps constant color selections (K0-K3, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:38-106]().
- `tev_c_input_table`: Maps color inputs (CPREV, TEXC, RASC, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:108-125]().
- `tev_a_input_table`: Maps alpha inputs (APREV, TEXA, RASA, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:127-136]().

### Key Pixel Shader Components

| Component | Function | Implementation Detail |
|-----------|----------|-----------------------|
| TEV Stage Loop | `WriteStage()` | Iterates through `genMode_numtevstages` to generate combiner logic [Source/Core/VideoCommon/PixelShaderGen.cpp:1192-1566](). |
| Texture Sampling | `sampleTexture()` | Handles texture lookups, including coordinate wrapping and indirect offsets [Source/Core/VideoCommon/PixelShaderGen.cpp:547-727](). |
| Alpha Test | `WriteAlphaTest()` | Emulates `alpha_test` register logic (Greater, Less, Equal, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:1622-1731](). |
| Fog | `WriteFog()` | Implements hardware fog types (Linear, Exp, Exp2, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:1733-1814](). |
| Depth | Per-pixel depth | Handles `ztex_op` and depth range calculations [Source/Core/VideoCommon/PixelShaderGen.cpp:1057-1095](). |

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:1192-1814]()

## Vertex Shader Generation

Vertex shaders handle coordinate transformations, texture coordinate generation (TexGen), and per-vertex lighting calculations.

### Transform and Matrix Management

The vertex shader generator creates helper functions for common transformations based on `xfmem` matrices:

- `dolphin_position_matrix()`: Selects between shared or per-vertex matrices using `I_TRANSFORMMATRICES` [Source/Core/VideoCommon/VertexShaderGen.cpp:102-126]().
- `dolphin_normal_matrix()`: Handles normal transformation matrices [Source/Core/VideoCommon/VertexShaderGen.cpp:133-158]().
- `dolphin_transform_texcoord{i}()`: Implements texture coordinate generation types like `Regular`, `EmbossMap`, and `Color` [Source/Core/VideoCommon/VertexShaderGen.cpp:167-232]().

### Vertex Shader Manager

The `VertexShaderManager` class coordinates the constant buffers used by vertex shaders:
- `LoadProjectionMatrix()`: Converts `xfmem.projection` state into a `Matrix44` [Source/Core/VideoCommon/VertexShaderManager.cpp:41-120]().
- `SetConstants()`: Syncs `xfmem` matrices (position and normal) to the `constants` buffer [Source/Core/VideoCommon/VertexShaderManager.cpp:164-210]().

**Sources**: [Source/Core/VideoCommon/VertexShaderGen.cpp:102-232](), [Source/Core/VideoCommon/VertexShaderManager.cpp:41-210]()

## Geometry Shader Generation

Geometry shaders are used for primitive expansion (points/lines to triangles), stereoscopic rendering, and wireframe visualization.

- **Primitive Types**: Supports `Points`, `Lines`, `Triangles`, and `TriangleStrip` [Source/Core/VideoCommon/GeometryShaderGen.cpp:14-28]().
- **Expansion**: Points and lines are expanded into quads or line strips using `GenerateLineOffset` [Source/Core/VideoCommon/GeometryShaderGen.cpp:158-190]().
- **Stereo**: When stereo is enabled, the geometry shader can duplicate primitives for the left/right eyes using `InstanceID` or explicit loops [Source/Core/VideoCommon/GeometryShaderGen.cpp:192-220]().

**Sources**: [Source/Core/VideoCommon/GeometryShaderGen.cpp:55-312]()

## Ubershader System

Ubershaders provide a fallback for asynchronous compilation by using runtime branching instead of compile-time specialization.

### Ubershader Implementation

- **Pixel Ubershader**: The `GenPixelShader` function generates a massive shader that reads TEV configuration from uniforms (`UBERBlock`) rather than hardcoding them [Source/Core/VideoCommon/UberShaderPixel.cpp:57-926]().
- **Dynamic Selection**: Helper functions like `selectTexCoord` use `switch` statements to pick the correct coordinate at runtime [Source/Core/VideoCommon/UberShaderPixel.cpp:172-324]().
- **Depth Emulation**: Handles early/late depth testing dynamically based on `uid_data->early_depth` [Source/Core/VideoCommon/UberShaderPixel.cpp:66-67]().

**Sources**: [Source/Core/VideoCommon/UberShaderPixel.cpp:57-926]()

## Software Renderer TEV Emulation

In the software backend, TEV logic is implemented in C++ rather than generated shader code:
- `Tev::Draw()`: The main entry point for software pixel processing [Source/Core/VideoBackends/Software/Tev.cpp:381-482]().
- `DrawColorRegular()` / `DrawAlphaRegular()`: Implements the standard TEV combiner equation `d + lerp(a, b, c)` [Source/Core/VideoBackends/Software/Tev.cpp:80-155]().
- `DrawColorCompare()` / `DrawAlphaCompare()`: Implements TEV comparison modes [Source/Core/VideoBackends/Software/Tev.cpp:101-191]().

**Sources**: [Source/Core/VideoBackends/Software/Tev.cpp:80-482]()

## Texture Conversion Shaders

Specialized shaders are generated for EFB (Embedded Framebuffer) to RAM copies and format conversions:
- `TextureConversionShaderTiled`: Generates shaders to convert EFB formats (RGBA8, RGB565, etc.) to texture formats [Source/Core/VideoCommon/TextureConversionShader.cpp:19-100]().
- `SampleEFB()`: Implements the copy filter, gamma correction, and YUV conversion during EFB copies [Source/Core/VideoCommon/TextureConversionShader.cpp:142-184]().

**Sources**: [Source/Core/VideoCommon/TextureConversionShader.cpp:19-184]()

---

# Page: Shader Cache

# Shader Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoCommon/AsyncShaderCompiler.cpp
- Source/Core/VideoCommon/AsyncShaderCompiler.h
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/GXPipelineTypes.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.cpp
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderCache.cpp
- Source/Core/VideoCommon/ShaderCache.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h

</details>



The Shader Cache system in Dolphin is responsible for managing the lifecycle of compiled GPU programs. It provides persistence across emulation sessions, handles asynchronous compilation to prevent "shader stutter," and maintains the mapping between emulated GameCube/Wii GPU states (represented by UIDs) and host graphics pipelines.

## System Architecture

The shader cache is a multi-layered system that sits between the high-level shader generation logic and the low-level graphics backends.

```mermaid
graph TD
    subgraph "Core Cache Layer"
        SC["ShaderCache Class"]
        GXPC["m_gx_pipeline_cache"]
        UBPC["m_gx_uber_pipeline_cache"]
    end

    subgraph "Persistence Layer"
        LDC["LinearDiskCache"]
        UIDC["Pipeline UID Cache (.uid)"]
    end

    subgraph "Execution Layer"
        ASC["AsyncShaderCompiler"]
        WT["Worker Threads"]
        AGFX["AbstractGfx / Backend"]
    end

    SC --> GXPC
    SC --> UBPC
    SC --> LDC
    SC --> ASC
    ASC --> WT
    WT --> AGFX
    LDC -.->|Load/Save| UIDC
```

Sources: [Source/Core/VideoCommon/ShaderCache.h:31-118](), [Source/Core/VideoCommon/ShaderCache.cpp:30-55]()

## Pipeline Caching Logic

Dolphin caches full graphics pipelines (represented by `AbstractPipeline`), which include vertex, geometry, and pixel shaders, as well as blending and depth state.

### Unique Identifier (UID) Mapping
Shaders are identified by UIDs that encapsulate all hardware state affecting the generated code.
- **PixelShaderUid**: Contains TEV configurations, alpha test, fog, and blending [Source/Core/VideoCommon/PixelShaderGen.h:24-156]().
- **VertexShaderUid**: Contains texture coordinate generation and lighting state [Source/Core/VideoCommon/VertexShaderGen.h:55-116]().
- **GXPipelineUid**: A composite structure containing the vertex format, vertex shader UID, pixel shader UID, and geometry shader UID [Source/Core/VideoCommon/GXPipelineTypes.h:23-45]().

### Cache Retrieval Flow
The `ShaderCache` class provides two primary methods for pipeline acquisition:

1.  **`GetPipelineForUid`**: A synchronous call that returns a compiled pipeline immediately. If the pipeline is missing, it triggers an on-demand compilation [Source/Core/VideoCommon/ShaderCache.cpp:123-137]().
2.  **`GetPipelineForUidAsync`**: Returns the pipeline if it exists and is compiled. If not, it queues the pipeline for background compilation and returns `std::nullopt`. This allows the renderer to use a fallback (like an UberShader) instead of stalling [Source/Core/VideoCommon/ShaderCache.cpp:139-154]().

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:123-154](), [Source/Core/VideoCommon/GXPipelineTypes.h:23-45]()

## Asynchronous Compilation

To avoid frame drops caused by synchronous driver compilation, Dolphin utilizes the `AsyncShaderCompiler`.

### Worker Thread Management
- **Precompilation Phase**: During startup, Dolphin uses `GetShaderPrecompilerThreads()` to maximize CPU usage and finish the initial cache load quickly [Source/Core/VideoCommon/ShaderCache.cpp:59-79]().
- **Runtime Phase**: During gameplay, it switches to `GetShaderCompilerThreads()` to balance compilation speed with emulation performance [Source/Core/VideoCommon/ShaderCache.cpp:78-79]().

### Compilation Priorities
Work items are queued with different priorities:
- `COMPILE_PRIORITY_ONDEMAND_PIPELINE`: Highest priority for shaders needed immediately [Source/Core/VideoCommon/ShaderCache.cpp:152]().
- `COMPILE_PRIORITY_PRECOMPILER`: Lower priority for shaders being warmed up from the disk cache.

```mermaid
sequenceDiagram
    participant GPU as GPU Thread
    participant SC as ShaderCache
    participant ASC as AsyncShaderCompiler
    participant WT as Worker Thread
    participant Backend as Video Backend

    GPU->>SC: GetPipelineForUidAsync(uid)
    SC-->>GPU: std::nullopt (Not Ready)
    SC->>ASC: QueuePipelineCompile(uid, PRIORITY)
    ASC->>WT: Assign WorkItem
    WT->>Backend: CreatePipeline(config)
    Backend-->>WT: AbstractPipeline*
    WT->>ASC: Mark WorkItem Completed
    GPU->>SC: RetrieveAsyncShaders() (Frame End)
    SC->>ASC: RetrieveWorkItems()
    ASC-->>SC: Move compiled pipelines to m_gx_pipeline_cache
```

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:105-108](), [Source/Core/VideoCommon/ShaderCache.cpp:139-154](), [Source/Core/VideoCommon/AsyncShaderCompiler.cpp:15-100]()

## Persistence and LinearDiskCache

Dolphin persists UIDs and compiled binaries to disk to avoid re-compilation in future sessions.

### Disk Cache Files
- **Pipeline UID Cache**: Stores the `GXPipelineUid` structures. This allows Dolphin to know which shaders a game uses before they are even triggered during gameplay [Source/Core/VideoCommon/ShaderCache.cpp:65-73]().
- **Binary Cache**: Some backends (like OpenGL) use `LinearDiskCache` to store the actual compiled driver binaries [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:102-103]().

### Cache Invalidation
The cache is automatically invalidated if:
1.  The Dolphin version or Git revision changes [Source/Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:22]().
2.  The host's graphics configuration (`ShaderHostConfig`) changes (e.g., toggling MSAA or Per-Pixel Lighting), as these settings change the generated code [Source/Core/VideoCommon/ShaderGenCommon.h:187-188]().
3.  The backend API is changed [Source/Core/VideoCommon/ShaderCache.cpp:45-46]().

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:61-79](), [Source/Core/VideoCommon/ShaderGenCommon.h:187-188](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:102-103]()

## Backend-Specific Implementations

### OpenGL Program Cache
In the OpenGL backend, `ProgramShaderCache` manages `PipelineProgram` objects. Because OpenGL uses a single "Program" object for multiple shader stages, Dolphin must link them together.

Key functions in `OGL::ProgramShaderCache`:
- `GetPipelineProgram`: Retrieves or creates a linked GL program [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:337-434]().
- `UploadConstants`: Handles the UBO (Uniform Buffer Object) updates for the currently bound program [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:224-270]().

### Shared Contexts
For asynchronous compilation in OpenGL, Dolphin creates a `SharedContextAsyncShaderCompiler`. This uses a secondary GL context shared with the main one so that shaders compiled in background threads are visible to the main rendering thread [Source/Core/VideoBackends/OGL/ProgramShaderCache.h:124-131]().

Sources: [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:337-434](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.h:124-131]()

---

# Page: Texture System

# Texture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/VideoBackends/Software/TextureEncoder.cpp
- Source/Core/VideoBackends/Software/TextureSampler.cpp
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/TextureDecoder.h
- Source/Core/VideoCommon/TextureDecoder_Common.cpp
- Source/Core/VideoCommon/TextureDecoder_Generic.cpp
- Source/Core/VideoCommon/TextureDecoder_x64.cpp
- Source/Core/VideoCommon/TextureInfo.cpp
- Source/Core/VideoCommon/TextureInfo.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h
- Source/Core/VideoCommon/sfont.inc

</details>



The Texture System manages how game textures are loaded, cached, converted, and rendered in Dolphin. This system handles textures from emulated GameCube/Wii memory, EFB/XFB copy operations, format conversion between different texture formats, and custom high-resolution texture loading. The texture system is a critical performance component that balances memory usage with rendering quality.

This page provides an overview of the texture system components. For detailed information on caching strategies and eviction policies, see [Texture Cache](#3.3.1). For custom texture loading and asset management, see [Hi-Res Textures and Custom Assets](#3.3.2).

## System Architecture

The texture system is centered around `TextureCacheBase`, which coordinates texture loading, caching, format conversion, and custom texture replacement. Video backends extend this base class to provide platform-specific implementations.

**Architecture Diagram: Major Texture System Components**

```mermaid
graph TB
    subgraph "TextureCacheBase (g_texture_cache)"
        TCache["TextureCacheBase"]
        TCache --> AddrMap["m_textures_by_address\n(TexAddrCache)"]
        TCache --> HashMap["m_textures_by_hash\n(TexHashCache)"]
        TCache --> BoundTex["m_bound_textures\n(array<RcTcacheEntry,8>)"]
        TCache --> Pool["m_texture_pool\n(TexPool)"]
    end
    
    subgraph "Texture Entry (TCacheEntry)"
        Entry["TCacheEntry"]
        Entry --> AbsTex["texture\n(AbstractTexture*)"]
        Entry --> AbsFB["framebuffer\n(AbstractFramebuffer*)"]
        Entry --> Meta["addr, size_in_bytes, hash,\nformat, is_efb_copy,\nis_custom_tex"]
    end
    
    subgraph "Custom Texture System"
        HiRes["HiresTexture"]
        AssetLib["DirectFilesystemAssetLibrary"]
    end
    
    subgraph "Format Conversion"
        TexConv["TextureConversionShaderTiled"]
        TexConvGen["TextureConversionShaderGen"]
    end
    
    TCache --> Entry
    TCache --> HiRes
    TCache --> TexConv
    HiRes --> AssetLib
```

Sources: [Source/Core/VideoCommon/TextureCacheBase.h:342-468](), [Source/Core/VideoCommon/TextureCacheBase.h:121-240](), [Source/Core/VideoCommon/HiresTextures.h:23-40](), [Source/Core/VideoCommon/TextureCacheBase.cpp:68-105]()

### Core Components

| Component | Class/Type | Purpose |
|-----------|------------|---------|
| Texture Cache | `TextureCacheBase` | Central manager for all texture operations defined in `TextureCacheBase.cpp` [Source/Core/VideoCommon/TextureCacheBase.cpp:94-122]() |
| Cache Entry | `TCacheEntry` | Represents individual texture with metadata and GPU resource [Source/Core/VideoCommon/TextureCacheBase.h:121-240]() |
| Address Map | `TexAddrCache` | Fast lookup by emulated memory address [Source/Core/VideoCommon/TextureCacheBase.h:342]() |
| Hash Map | `TexHashCache` | Fast lookup by content hash [Source/Core/VideoCommon/TextureCacheBase.h:343]() |
| Texture Pool | `TexPool` | Reusable texture allocations [Source/Core/VideoCommon/TextureCacheBase.h:345]() |
| Custom Textures | `HiresTexture` | Custom high-resolution texture loading logic [Source/Core/VideoCommon/HiresTextures.h:23-40]() |

Sources: [Source/Core/VideoCommon/TextureCacheBase.h:342-345](), [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]()

## Texture Cache Overview

The texture cache implements a dual-map caching strategy to efficiently locate textures by either memory address or content hash. When the graphics processor needs a texture, `TextureCacheBase::Load()` first searches the cache, and if not found, decodes the texture from emulated memory.

**Texture Loading Flow**

```mermaid
flowchart TB
    Load["TextureCacheBase::Load(stage)"] --> GetInfo["Extract TextureInfo\nfrom BP memory"]
    GetInfo --> SearchHiRes["HiresTexture::Search(texture_info)"]
    SearchHiRes --> CheckCache{"In m_textures_by_address\nor m_textures_by_hash?"}
    CheckCache -->|"Hit"| CheckDirty{"DidLinkedAssetsChange() or\nhash mismatch?"}
    CheckDirty -->|"No"| Return["Return TCacheEntry*"]
    CheckDirty -->|"Yes"| InvalidateTex["InvalidateTexture()"]
    InvalidateTex --> Decode
    CheckCache -->|"Miss"| Decode["CreateTextureEntry()"]
    Decode --> DecodeGPU["DecodeTextureOnGPU() or\nload custom texture"]
    DecodeGPU --> InsertCache["Insert into m_textures_by_address\nand m_textures_by_hash"]
    InsertCache --> Return
```

Sources: [Source/Core/VideoCommon/TextureCacheBase.cpp:1073-1369]()

### Cache Organization

The cache uses two complementary indexing structures:

- **`m_textures_by_address`**: `std::multimap<u32, std::shared_ptr<TCacheEntry>>` - Maps emulated memory addresses to entries. Allows quick lookup when the game accesses textures at known addresses [Source/Core/VideoCommon/TextureCacheBase.h:342]().
- **`m_textures_by_hash`**: `std::multimap<u64, std::shared_ptr<TCacheEntry>>` - Maps content hashes to entries. Allows detecting when different memory addresses contain the same texture data [Source/Core/VideoCommon/TextureCacheBase.h:343]().
- **`m_bound_textures`**: `std::array<std::shared_ptr<TCacheEntry>, 8>` - Currently bound textures for the 8 texture units [Source/Core/VideoCommon/TextureCacheBase.h:351]().
- **`m_texture_pool`**: `std::unordered_multimap<TextureConfig, TexPoolEntry>` - Pool of unbound textures ready for reuse [Source/Core/VideoCommon/TextureCacheBase.h:345]().

The cache implements aging-based eviction: `Cleanup()` runs each frame and removes entries unused for more than `TEXTURE_KILL_THRESHOLD` (64) frames [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234](). When configuration changes, `Invalidate()` clears all caches [Source/Core/VideoCommon/TextureCacheBase.cpp:135-146]().

For details, see [Texture Cache](#3.3.1).

## EFB and XFB Copy Operations

The Embedded Frame Buffer (EFB) and eXternal Frame Buffer (XFB) are frequently copied to texture memory by games. The texture system handles these copies with deferred flushing and format conversion.

**EFB Copy Pipeline**

```mermaid
flowchart TB
    Request["Game issues EFB copy command"] --> CopyRTT["CopyRenderTargetToTexture(\ndstAddr, dstFormat, ...)"]
    CopyRTT --> CheckVRAM{"g_ActiveConfig.bDisableCopyToVRAM?"}
    CheckVRAM -->|"Copy to RAM"| AllocEntry["AllocateCacheEntry(config)"]
    AllocEntry --> CopyEFB["CopyEFB(\nAbstractStagingTexture* dst, ...)"]
    CopyEFB --> StorePending["Store in m_pending_efb_copies"]
    
    CheckVRAM -->|"Copy to VRAM"| CreateEntry["AllocateCacheEntry(config)"]
    CreateEntry --> MarkEFB["entry->is_efb_copy = true"]
    MarkEFB --> InsertAddr["Insert into m_textures_by_address"]
    
    StorePending --> FlushCall["FlushEFBCopies()"]
    FlushCall --> WriteRAM["WriteEFBCopyToRAM(\ndst_ptr, staging_texture)"]
```

Sources: [Source/Core/VideoCommon/TextureCacheBase.cpp:1407-1670](), [Source/Core/VideoCommon/TextureCacheBase.cpp:186-210]()

### EFB/XFB Copy Features

- **RAM vs VRAM Copies**: Games can copy EFB to either emulated RAM or directly to VRAM. RAM copies support deferred flushing via `m_pending_efb_copies` [Source/Core/VideoCommon/TextureCacheBase.cpp:110]().
- **Format Conversion**: `EFBCopyParams` specifies the destination format (`EFBCopyFormat`), which may differ from the EFB format. Conversion shaders handle formats like RGB565, RGB5A3, and RGBA8 [Source/Core/VideoCommon/TextureCacheBase.h:72-99]().
- **XFB Copies**: XFB (eXternal Frame Buffer) copies represent the final output for display. `GetXFBTexture()` retrieves XFB data, and `GetXFBFromCache()` checks for existing copies [Source/Core/VideoCommon/TextureCacheBase.cpp:2150-2286]().

For details, see [Texture Cache](#3.3.1).

## Custom Texture Support

The texture system supports loading custom high-resolution textures to replace original game textures. Custom textures are discovered through `HiresTexture` and managed by the asset library.

**Custom Texture Loading Flow**

```mermaid
flowchart TB
    Init["Game Start"] --> Update["HiresTexture::Update()"]
    Update --> Scan["Scan for .png/.dds files\nwith 'tex1_' prefix"]
    Scan --> BuildMap["Build s_hires_texture_id_to_arbmipmap\nSet up DirectFilesystemAssetLibrary"]
    
    TexLoad["Texture Load Time"] --> Search["HiresTexture::Search(texture_info)"]
    Search --> CalcName["CalculateTextureName()"]
    CalcName --> Lookup["Lookup in s_hires_texture_id_to_arbmipmap"]
    Lookup -->|"Found"| LoadTex["LoadTexture() via\nCustomResourceManager"]
```

Sources: [Source/Core/VideoCommon/HiresTextures.cpp:74-154](), [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()

### Custom Texture Features

- **Discovery and Naming**: Custom textures use a naming convention `tex1_<base>_<texture_hash>_<tlut_hash>_<format>`. Wildcards like `$` can replace hash components [Source/Core/VideoCommon/HiresTextures.cpp:41-71]().
- **File Watching**: The `DirectFilesystemAssetLibrary` watches custom texture directories for hot-reloading [Source/Core/VideoCommon/HiresTextures.cpp:95]().
- **Arbitrary Mipmaps**: The `has_arbitrary_mips` flag indicates custom mipmaps that don't follow standard downscaling, used for special effects [Source/Core/VideoCommon/TextureCacheBase.h:136]().

For details, see [Hi-Res Textures and Custom Assets](#3.3.2).

## Format Conversion

The texture system performs format conversion in three scenarios: EFB encoding to RAM, GPU texture decoding from RAM, and texture reinterpretation.

**Format Conversion Paths**

```mermaid
flowchart TB
    subgraph "EFB Encoding (EFB to RAM)"
        EFBSrc["EFB (RGBA8/RGB8)"] --> EncShader["Shader converts to\nEFBCopyFormat"]
        EncShader --> CopyEFB["CopyEFB()"]
    end
    
    subgraph "GPU Texture Decoding (RAM to GPU)"
        RAMSrc["Emulated RAM\n(tiled formats)"] --> GenDec["GenerateDecodingShader(\nformat, palette_format)"]
        GenDec --> DecShader["Compute shader for\nI4, IA4, IA8, CMPR, etc."]
        DecShader --> DecodeGPU["DecodeTextureOnGPU()"]
    end
```

Sources: [Source/Core/VideoCommon/TextureCacheBase.cpp:274-341](), [Source/Core/VideoCommon/TextureCacheBase.cpp:343-387](), [Source/Core/VideoCommon/TextureDecoder_Common.cpp:26-58]()

### Conversion Systems

- **EFB Encoding**: `TextureConversionShaderTiled` generates pixel shaders that convert from the EFB format to the destination `EFBCopyFormat`, handling tiling to match GameCube memory layout [Source/Core/VideoCommon/TextureCacheBase.cpp:1407-1670]().
- **GPU Texture Decoding**: `DecodeTextureOnGPU()` uses compute shaders to decode directly on the GPU, avoiding slow CPU decoding for formats like CMPR (DXT1) and paletted textures [Source/Core/VideoCommon/TextureCacheBase.cpp:318-340]().
- **Palette Conversion**: `ApplyPaletteToEntry()` uses a shader pipeline that samples an indexed texture and looks up colors in a palette buffer (IA8, RGB565, or RGB5A3) [Source/Core/VideoCommon/TextureCacheBase.cpp:343-387]().

Sources: [Source/Core/VideoCommon/TextureCacheBase.cpp:318-340](), [Source/Core/VideoCommon/TextureDecoder_Common.cpp:202-215]()

## State Serialization

The texture system implements save state support through `DoState()`, which serializes texture cache contents and relationships.

- **Selective Saving**: Only EFB/XFB copies (`IsCopy()`) and invalidated textures are saved by default [Source/Core/VideoCommon/TextureCacheBase.cpp:562-678]().
- **Texture Data**: `SerializeTexture()` reads texture data from GPU to staging textures to write to the save state [Source/Core/VideoCommon/TextureCacheBase.cpp:442-547]().
- **References**: Bidirectional links between overlapping textures are saved to maintain the dependency graph for partial updates [Source/Core/VideoCommon/TextureCacheBase.cpp:640-660]().

Sources: [Source/Core/VideoCommon/TextureCacheBase.cpp:549-772]()

---

# Page: Texture Cache

# Texture Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/VideoBackends/Software/TextureEncoder.cpp
- Source/Core/VideoBackends/Software/TextureSampler.cpp
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/FramebufferManager.cpp
- Source/Core/VideoCommon/FramebufferManager.h
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/TextureDecoder.h
- Source/Core/VideoCommon/TextureDecoder_Common.cpp
- Source/Core/VideoCommon/TextureDecoder_Generic.cpp
- Source/Core/VideoCommon/TextureDecoder_x64.cpp
- Source/Core/VideoCommon/TextureInfo.cpp
- Source/Core/VideoCommon/TextureInfo.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h
- Source/Core/VideoCommon/sfont.inc

</details>



## Purpose and Scope

The texture cache system manages all texture resources used during GameCube and Wii emulation. It handles loading textures from emulated memory, caching them on the host GPU, managing EFB (Embedded Frame Buffer) and XFB (External Frame Buffer) copies, supporting custom hi-res texture replacements, and performing format conversions. The texture cache uses a dual-map caching strategy to efficiently locate textures by both memory address and content hash, while implementing memory management policies to prevent unbounded growth.

For information about shader generation for texture operations, see [3.2](). For details on video backend implementations, see [3.1](). For custom texture asset management, see [3.3.2]().

## Architecture Overview

The texture cache is centered around the `TextureCacheBase` class, which maintains multiple data structures for efficient texture lookup and management. The system uses a dual-map approach where textures can be located either by their memory address or by their content hash.

### Dual-Map Caching System

```mermaid
graph TB
    subgraph "Cache Data Structures"
        AddrMap["m_textures_by_address<br/>TexAddrCache (std::multimap&lt;u32, std::shared_ptr&lt;TCacheEntry&gt;&gt;)<br/>Address → Entry"]
        HashMap["m_textures_by_hash<br/>TexHashCache (std::multimap&lt;u64, std::shared_ptr&lt;TCacheEntry&gt;&gt;)<br/>Hash → Entry"]
        BoundTex["m_bound_textures<br/>std::array&lt;std::shared_ptr&lt;TCacheEntry&gt;, 8&gt;<br/>Active Textures"]
        TexPool["m_texture_pool<br/>TexPool (std::unordered_multimap)<br/>Reusable Textures"]
    end
    
    subgraph "TCacheEntry"
        Entry["TCacheEntry<br/>texture: AbstractTexture<br/>framebuffer: AbstractFramebuffer"]
        EntryData["addr: u32<br/>size_in_bytes: u32<br/>hash: u64<br/>base_hash: u64<br/>format: TextureAndTLUTFormat"]
        EntryState["is_efb_copy: bool<br/>is_xfb_copy: bool<br/>frameCount: int<br/>references: unordered_set"]
    end
    
    subgraph "Lookup Operations"
        AddrLookup["FindOverlappingTextures()<br/>Address Range Query"]
        HashLookup["GetTexture()<br/>Hash-Based Lookup"]
        LoadOp["Load(u32 stage)<br/>Bind Texture"]
    end
    
    AddrLookup --> AddrMap
    HashLookup --> HashMap
    LoadOp --> AddrMap
    LoadOp --> HashMap
    
    AddrMap --> Entry
    HashMap --> Entry
    BoundTex --> Entry
    Entry --> EntryData
    Entry --> EntryState
    
    Entry -->|"Released"| TexPool
    TexPool -->|"Reused"| Entry
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.h:121-240](), [Source/Core/VideoCommon/TextureCacheBase.h:410-457]()

The texture cache maintains:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `m_textures_by_address` | `TexAddrCache` | Primary lookup by GameCube memory address [Source/Core/VideoCommon/TextureCacheBase.h:448]() |
| `m_textures_by_hash` | `TexHashCache` | Secondary lookup by content hash [Source/Core/VideoCommon/TextureCacheBase.h:451]() |
| `m_bound_textures` | `std::array<std::shared_ptr<TCacheEntry>, 8>` | Currently bound textures for the active draw [Source/Core/VideoCommon/TextureCacheBase.h:412]() |
| `m_texture_pool` | `TexPool` | Pool of reusable texture objects [Source/Core/VideoCommon/TextureCacheBase.h:454]() |
| `m_pending_efb_copies` | `std::vector<std::shared_ptr<TCacheEntry>>` | EFB copies awaiting flush to RAM [Source/Core/VideoCommon/TextureCacheBase.h:457]() |

## Texture Lookup and Loading

The texture cache uses a multi-stage lookup process to find or create textures as needed by the emulated GPU.

### Texture Load Pipeline

```mermaid
graph TB
    Start["Load(u32 stage)"]
    GetInfo["Extract TextureInfo<br/>from BP/XF Memory"]
    CalcHash["Calculate Hashes<br/>base_hash, full_hash"]
    
    CheckAddr{"Address<br/>Lookup"}
    CheckHash{"Hash<br/>Match?"}
    
    CheckCustom{"Custom<br/>Texture?"}
    LoadCustom["HiresTexture::Search()<br/>Load Custom Asset"]
    
    Decode{"GPU<br/>Decode?"}
    DecodeGPU["DecodeTextureOnGPU()"]
    DecodeCPU["CPU Decode<br/>TexDecoder"]
    
    CreateEntry["CreateTextureEntry()<br/>Allocate Texture"]
    ApplyPalette{"Palette<br/>Format?"}
    PaletteConv["ApplyPaletteToEntry()"]
    
    PartialUpdate["DoPartialTextureUpdates()<br/>Check EFB Overlaps"]
    
    BindTexture["Bind to Stage<br/>m_bound_textures[stage]"]
    Return["Return TCacheEntry"]
    
    Start --> GetInfo
    GetInfo --> CalcHash
    CalcHash --> CheckAddr
    
    CheckAddr -->|"Found"| CheckHash
    CheckAddr -->|"Not Found"| CheckCustom
    
    CheckHash -->|"Match"| PartialUpdate
    CheckHash -->|"Mismatch"| CheckCustom
    
    CheckCustom -->|"Yes"| LoadCustom
    CheckCustom -->|"No"| Decode
    LoadCustom --> CreateEntry
    
    Decode -->|"Yes"| DecodeGPU
    Decode -->|"No"| DecodeCPU
    DecodeGPU --> CreateEntry
    DecodeCPU --> CreateEntry
    
    CreateEntry --> ApplyPalette
    ApplyPalette -->|"Yes"| PaletteConv
    ApplyPalette -->|"No"| PartialUpdate
    PaletteConv --> PartialUpdate
    
    PartialUpdate --> BindTexture
    BindTexture --> Return
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:1197-1485]() (Note: Reference from truncated file content logic)

The `Load()` function performs the following steps:
1. **Extract parameters** from BP memory (e.g., `bpmem.tex_image0`). [Source/Core/VideoCommon/BPMemory.h:84-95]()
2. **Calculate hashes** - A `base_hash` for the raw data and a combined `hash` including palette state. [Source/Core/VideoCommon/TextureCacheBase.h:198-202]()
3. **Address lookup** - Search `m_textures_by_address` for the memory range. [Source/Core/VideoCommon/TextureCacheBase.cpp:179]()
4. **Custom texture check** - Call `HiresTexture::Search(texture_info)`. [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
5. **Partial updates** - Apply overlapping EFB copies via `DoPartialTextureUpdates()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:808]()

## EFB and XFB Copy Operations

EFB copies are triggered by writes to the `BPMEM_TRIGGER_EFB_COPY` register. [Source/Core/VideoCommon/BPStructs.cpp:180-190]()

### EFB Copy Pipeline

```mermaid
graph TB
    Trigger["BPWritten(BPMEM_TRIGGER_EFB_COPY)"]
    FlushP["FlushPipeline()"]
    CacheEFB["g_texture_cache-&gt;FlushEFBCopies()"]
    
    subgraph "TextureCacheBase::CopyRenderTargetToTexture"
        Params["EFBCopyParams<br/>Format, Dimensions, Filters"]
        CheckVRAM{"Copy to<br/>VRAM?"}
        
        AllocEntry["AllocateCacheEntry()<br/>Create TCacheEntry"]
        MarkEFB["SetEfbCopy()<br/>is_efb_copy = true"]
        
        AllocStaging["GetEFBCopyStagingTexture()"]
        AddPending["Add to<br/>m_pending_efb_copies"]
    end
    
    Trigger --> FlushP
    FlushP --> CacheEFB
    CacheEFB --> Params
    Params --> CheckVRAM
    
    CheckVRAM -->|"Yes"| AllocEntry
    AllocEntry --> MarkEFB
    
    CheckVRAM -->|"No"| AllocStaging
    AllocStaging --> AddPending
```

**Sources:** [Source/Core/VideoCommon/BPStructs.cpp:180-190](), [Source/Core/VideoCommon/TextureCacheBase.cpp:619-771]()

### Deferred EFB Copy Flushing

EFB copies to RAM are deferred and batched. The `m_pending_efb_copies` list is processed during `FlushEFBCopies()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:137]()

## Partial Texture Updates

This system handles cases where a game draws to the EFB and then uses that memory region as a texture.

### Partial Update Logic

```mermaid
graph TB
    Start["DoPartialTextureUpdates()"]
    FindOverlap["FindOverlappingTextures()"]
    Iterate["Iterate Overlapping TCacheEntry"]
    
    CheckStride{"memory_stride Match?"}
    CheckHash{"CalculateHash() Valid?"}
    
    CopyRect["CopyRectangleFromTexture()"]
    CreateRef["CreateReference()"]
    
    Start --> FindOverlap
    FindOverlap --> Iterate
    Iterate --> CheckStride
    CheckStride -->|"Yes"| CheckHash
    CheckHash -->|"Match"| CopyRect
    CopyRect --> CreateRef
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:808-988](), [Source/Core/VideoCommon/TextureCacheBase.h:205-210]()

## Memory Management and Eviction

The cache uses a frame-counting mechanism to evict unused textures.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `TEXTURE_KILL_THRESHOLD` | 64 | Frames before a texture is considered for eviction [Source/Core/VideoCommon/TextureCacheBase.cpp:63]() |
| `TEXTURE_POOL_KILL_THRESHOLD` | 3 | Frames before a pooled texture is destroyed [Source/Core/VideoCommon/TextureCacheBase.cpp:64]() |

### Eviction Policy (`Cleanup`)

The `Cleanup(int _frameCount)` function iterates through `m_textures_by_address`.
1. If an entry's `frameCount` is `FRAMECOUNT_INVALID`, it is set to the current frame. [Source/Core/VideoCommon/TextureCacheBase.cpp:183-187]()
2. If the age exceeds `TEXTURE_KILL_THRESHOLD`:
    - Standard textures are removed via `InvalidateTexture()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:208]()
    - EFB copies are only removed if their hash has changed (indicating the RAM content was modified). [Source/Core/VideoCommon/TextureCacheBase.cpp:197-199]()

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]()

## Custom Texture Support

The `HiresTexture` class manages high-resolution texture replacements.

### HiresTexture Lifecycle

```mermaid
graph LR
    Update["HiresTexture::Update()"]
    SearchFS["DoFileSearch()<br/>.png, .dds"]
    Library["DirectFilesystemAssetLibrary<br/>Watch()"]
    CacheHT["s_hires_texture_cache"]
    
    Update --> SearchFS
    SearchFS --> Library
    Library --> CacheHT
```

**Sources:** [Source/Core/VideoCommon/HiresTextures.cpp:79-154]()

- **Search**: When a texture is loaded, `HiresTexture::Search(texture_info)` is called to find a matching custom asset by name (e.g., `tex1_...`). [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
- **Arbitrary Mipmaps**: If a texture filename contains `_arb`, `has_arbitrary_mipmaps` is set to true, preventing the emulator from generating standard mip levels. [Source/Core/VideoCommon/HiresTextures.cpp:108-111]()

## Format Conversion

The system handles conversion from GameCube-specific formats (e.g., CMPR, RGB565, I4) to host formats (RGBA8).

### Decoding Pipeline

- **CPU Decoding**: Uses `TextureDecoder.h` utilities (e.g., `DecodePixel_IA8`, `DecodePixel_RGB565`). [Source/Core/VideoCommon/TextureDecoder_x64.cpp:24-40]()
- **GPU Decoding**: If `bEnableGPUTextureDecoding` is set, specialized shaders perform the conversion. [Source/Core/VideoCommon/TextureCacheBase.cpp:164]()
- **Palette Conversion**: Color-indexed formats (C4, C8, C14X2) use a TLUT (Texture Lookup Table) from TMEM. [Source/Core/VideoCommon/TextureDecoder_x64.cpp:215-240]()

**Sources:** [Source/Core/VideoCommon/TextureDecoder_x64.cpp:1-240](), [Source/Core/VideoCommon/TextureCacheBase.cpp:160-170]()

---

# Page: Hi-Res Textures and Custom Assets

# Hi-Res Textures and Custom Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/Common/JsonUtil.cpp
- Source/Core/Common/JsonUtil.h
- Source/Core/VideoCommon/Assets/CustomAsset.cpp
- Source/Core/VideoCommon/Assets/CustomAsset.h
- Source/Core/VideoCommon/Assets/CustomAssetLibrary.h
- Source/Core/VideoCommon/Assets/CustomAssetLoader.cpp
- Source/Core/VideoCommon/Assets/CustomAssetLoader.h
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.h
- Source/Core/VideoCommon/Assets/MeshAsset.cpp
- Source/Core/VideoCommon/Assets/MeshAsset.h
- Source/Core/VideoCommon/Assets/ShaderAsset.cpp
- Source/Core/VideoCommon/Assets/ShaderAsset.h
- Source/Core/VideoCommon/Assets/TextureAsset.cpp
- Source/Core/VideoCommon/Assets/TextureAsset.h
- Source/Core/VideoCommon/Assets/TextureAssetUtils.cpp
- Source/Core/VideoCommon/Assets/TextureAssetUtils.h
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h

</details>



## Overview

This document describes Dolphin's system for loading and managing custom textures and other visual assets that replace the original GameCube and Wii textures with higher-resolution alternatives. The system supports automatic discovery of custom texture packs, memory-aware asset loading with priority queuing, and hot-reloading when files change on disk.

For information about the base texture cache system that manages emulated textures, see [Texture Cache](#3.3.1).

## Architecture Overview

The custom asset system consists of several cooperating subsystems: asset discovery and file watching, memory-managed loading with priority queuing, and integration with the texture cache.

```mermaid
graph TB
    subgraph "Discovery & File Watching"
        HiresUpdate["HiresTexture::Update()"]
        FileLib["DirectFilesystemAssetLibrary<br/>s_file_library"]
        FileWatch["File System Watching"]
    end
    
    subgraph "Asset Management"
        AssetCache["CustomAssetCache"]
        PriorityQueue["AssetPriorityQueue<br/>m_active_assets<br/>m_pending_assets"]
        AssetLoader["CustomAssetLoader<br/>m_asset_loader"]
        AssetData["AssetData<br/>m_asset_handle_to_data"]
    end
    
    subgraph "Texture Cache Integration"
        TCacheEntry["TCacheEntry<br/>hires_texture<br/>last_load_time"]
        TexCache["TextureCacheBase"]
        DidChange["DidLinkedAssetsChange()"]
    end
    
    subgraph "Resource Loading"
        CustomResMgr["CustomResourceManager"]
        TexDataRes["TextureDataResource"]
    end
    
    HiresUpdate --> FileLib
    FileLib --> FileWatch
    FileWatch --> AssetCache
    
    AssetCache --> PriorityQueue
    AssetCache --> AssetLoader
    AssetCache --> AssetData
    
    TexCache --> TCacheEntry
    TexCache --> DidChange
    DidChange --> TCacheEntry
    
    TCacheEntry --> AssetCache
    AssetCache --> CustomResMgr
    CustomResMgr --> TexDataRes
    
    AssetLoader --> TexDataRes
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.h:23-40]()
- [Source/Core/VideoCommon/Assets/CustomAssetCache.h:26-48]()
- [Source/Core/VideoCommon/TextureCacheBase.h:120-173]()

## Texture Directory Structure and Discovery

Custom textures are organized in directories under the user's `Load/Textures/` folder, with subdirectories named by game ID. The `HiresTexture` class scans these directories on initialization and when configuration changes.

### Directory Resolution

The system searches for textures in the following priority order:

| Priority | Directory Pattern | Example |
|----------|------------------|---------|
| 1 | Game-specific (6-char ID) | `Load/Textures/GALE01/` |
| 2 | Region-free (3-char ID) | `Load/Textures/GAL/` |

The `GetTextureDirectoriesWithGameId` function [Source/Core/VideoCommon/HiresTextures.cpp:196-216]() implements this logic, first checking for the full ID and falling back to the 3-character prefix if the specific directory does not exist.

### Texture Naming Convention

Custom textures follow a specific naming scheme to match game textures:

```
tex1_<width>x<height>_<texturehash>_<tluthash>_<format>[_arb].png
```

- `tex1_` - Required prefix constant [Source/Core/VideoCommon/HiresTextures.cpp:27]()
- `<texturehash>` - Hash of the texture data, or `$` for wildcard
- `<tluthash>` - Hash of palette data (for indexed formats), or `$` for wildcard
- `<format>` - Texture format identifier
- `_arb` - Optional suffix indicating arbitrary mipmaps (non-downscaled) [Source/Core/VideoCommon/HiresTextures.cpp:108-111]()

```mermaid
graph LR
    Scan["HiresTexture::Update()"]
    GetDirs["GetTextureDirectoriesWithGameId()"]
    DoFileSearch["Common::DoFileSearch()<br/>.png, .dds files"]
    ParseName["Parse 'tex1_' prefix<br/>Extract _arb suffix"]
    MapStore["s_hires_texture_id_to_arbmipmap<br/>&lt;filename, has_arb&gt;"]
    FileLibMap["s_file_library-&gt;SetAssetIDMapData()<br/>filename → filepath"]
    
    Scan --> GetDirs
    GetDirs --> DoFileSearch
    DoFileSearch --> ParseName
    ParseName --> MapStore
    ParseName --> FileLibMap
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.cpp:79-154]()
- [Source/Core/VideoCommon/HiresTextures.cpp:196-216]()
- [Source/Core/VideoCommon/HiresTextures.cpp:27]()

## Graphics Mod Pipeline

Dolphin supports a graphics mod system that allows for custom shaders, materials, and meshes in addition to textures.

### Asset Library and Loading
The `DirectFilesystemAssetLibrary` [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.h:17-38]() provides the interface for loading these complex assets from the filesystem. It handles:
- **Raster Surface Shaders**: Loading vertex/pixel source and JSON metadata [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:43-160]().
- **Materials**: Parsing JSON material definitions [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:162-218]().
- **Meshes**: Loading custom geometry data [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:220-234]().

### Shader Property Parsing
Custom shaders can define properties (uniforms) in their JSON metadata. The `ShaderAsset.cpp` [Source/Core/VideoCommon/Assets/ShaderAsset.cpp:78-142]() file contains the logic for parsing these properties into types like `int`, `float`, `rgb`, and `rgba`.

```mermaid
graph TD
    JSON["JSON Metadata"]
    Parse["ParseShaderProperties"]
    Val["ParseShaderValue"]
    
    JSON --> Parse
    Parse --> Val
    Val --> TypeInt["int/int2/int3/int4"]
    Val --> TypeFloat["float/float2/float3/float4"]
    Val --> TypeColor["rgb/rgba"]
    Val --> TypeBool["bool"]
```
**Sources:**
- [Source/Core/VideoCommon/Assets/ShaderAsset.cpp:78-142]()
- [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:129-151]()

## Custom Asset Cache System

The `CustomAssetCache` manages asset lifecycle, memory usage, and loading priorities using a priority queue system.

### Asset Priority Queue
The `AssetPriorityQueue` uses a doubly-linked list with iterator lookup for O(1) priority updates. This is used to maintain LRU (Least Recently Used) ordering for eviction.

**Sources:**
- [Source/Core/VideoCommon/Assets/CustomAssetCache.h:106-174]()

## Integration with Texture Cache

The texture cache queries for custom textures during texture loading and checks for changes to invalidate stale entries.

### Custom Texture Lookup
When the `TextureCacheBase` identifies a texture that needs to be loaded, it calls `HiresTexture::Search()` [Source/Core/VideoCommon/HiresTextures.cpp:163-182]().

```mermaid
sequenceDiagram
    participant TC as TextureCacheBase
    participant HT as HiresTexture
    participant Lib as DirectFilesystemAssetLibrary
    participant Res as CustomResourceManager
    
    TC->>HT: Search(texture_info)
    HT->>HT: GetNameArbPair()
    HT-->>TC: Return HiresTexture Object
    
    TC->>HT: LoadTexture()
    HT->>Res: GetTextureDataFromAsset(id, s_file_library)
    Res->>Lib: Load asset data
    Res-->>TC: Return TextureDataResource
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
- [Source/Core/VideoCommon/HiresTextures.cpp:189-194]()
- [Source/Core/VideoCommon/TextureCacheBase.h:171-173]()

### Change Detection
The `TextureCacheBase` periodically checks if custom assets have changed on disk. If `DidLinkedAssetsChange()` returns true, the texture is invalidated.

```cpp
// Source/Core/VideoCommon/TextureCacheBase.cpp:264-272
bool TextureCacheBase::DidLinkedAssetsChange(const TCacheEntry* entry) const
{
  if (!entry->hires_texture)
    return false;

  const VideoCommon::TextureDataResource* resource = entry->hires_texture->LoadTexture();
  return resource && resource->GetLoadTime() > entry->last_load_time;
}
```

**Sources:**
- [Source/Core/VideoCommon/TextureCacheBase.cpp:264-272]()

## Configuration and Lifecycle

The system reacts to changes in `VideoConfig`. If `bHiresTextures` or `bCacheHiresTextures` are toggled, `HiresTexture::Update()` is called to re-scan directories [Source/Core/VideoCommon/TextureCacheBase.cpp:148-154]().

### Cleanup
The `TextureCacheBase::Cleanup()` function [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]() runs every frame to remove textures that haven't been used for `TEXTURE_KILL_THRESHOLD` (64 frames). This prevents memory bloat from custom textures that are no longer active.

**Sources:**
- [Source/Core/VideoCommon/TextureCacheBase.cpp:62-64]()
- [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]()
- [Source/Core/VideoCommon/HiresTextures.cpp:74-77]()

---

# Page: Video Configuration

# Video Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Data/Sys/Resources/OSD_Font.ttf
- Data/Sys/Resources/OSD_Font_VeraMono_Copyright.txt
- Source/Core/Common/EnumFormatter.h
- Source/Core/Common/EnumMap.h
- Source/Core/Common/SPSCQueue.h
- Source/Core/Common/SmallVector.h
- Source/Core/Common/TypeUtils.h
- Source/Core/Core/Config/GraphicsSettings.cpp
- Source/Core/Core/Config/GraphicsSettings.h
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.h
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.h
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.h
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.h
- Source/Core/DolphinQt/Config/Graphics/PostProcessingConfigWindow.cpp
- Source/Core/DolphinQt/Config/Graphics/PostProcessingConfigWindow.h
- Source/Core/DolphinQt/Settings/OnScreenDisplayPane.cpp
- Source/Core/DolphinQt/Settings/OnScreenDisplayPane.h
- Source/Core/VideoCommon/FrameDumpFFMpeg.cpp
- Source/Core/VideoCommon/FrameDumpFFMpeg.h
- Source/Core/VideoCommon/FrameDumper.cpp
- Source/Core/VideoCommon/FrameDumper.h
- Source/Core/VideoCommon/OnScreenUI.cpp
- Source/Core/VideoCommon/OnScreenUI.h
- Source/Core/VideoCommon/PerformanceMetrics.cpp
- Source/Core/VideoCommon/PerformanceMetrics.h
- Source/Core/VideoCommon/PerformanceTracker.cpp
- Source/Core/VideoCommon/PerformanceTracker.h
- Source/Core/VideoCommon/PostProcessing.cpp
- Source/Core/VideoCommon/PostProcessing.h
- Source/Core/VideoCommon/Present.cpp
- Source/Core/VideoCommon/Present.h
- Source/Core/VideoCommon/VideoConfig.cpp
- Source/Core/VideoCommon/VideoConfig.h
- Source/UnitTests/Common/EnumFormatterTest.cpp
- Source/UnitTests/Common/SPSCQueueTest.cpp

</details>



## Purpose and Scope

The Video Configuration system manages all graphics-related settings in Dolphin, including rendering options, enhancements, hacks, and backend-specific parameters. This system utilizes a dual-configuration pattern to prevent race conditions between the UI and video threads, validates settings against backend capabilities via `BackendInfo`, and handles the propagation of configuration changes to the rendering pipeline.

---

## Core Data Structures

### VideoConfig Structure

The `VideoConfig` structure defined in [Source/Core/VideoCommon/VideoConfig.h:189-395]() is the central repository for all graphics settings. It is a `final` struct containing over 100 individual fields organized into logical categories.

**Category Breakdown:**

| Category | Example Fields | Purpose |
|----------|---------------|---------|
| **General** | `bVSync`, `aspect_mode`, `iAdapter` | Core display and backend selection settings. |
| **Enhancements** | `iMultisamples`, `iEFBScale`, `texture_filtering_mode` | Visual quality improvements beyond original hardware. |
| **Hacks** | `bSkipEFBCopyToRam`, `bFastDepthCalc`, `bVertexRounding` | Performance and compatibility optimizations. |
| **Information Display** | `bShowFPS`, `bShowVPS`, `bOverlayStats` | Performance metrics and debugging overlays. |
| **Utility** | `bDumpTextures`, `bHiresTextures`, `bHDR` | Texture dumping/loading and modern display features. |
| **Stereoscopy** | `stereo_mode`, `stereo_depth`, `stereo_convergence` | Configuration for 3D display modes. |
| **Shader Compilation** | `iShaderCompilationMode`, `iShaderCompilerThreads` | Control over shader generation and caching behavior. |

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:189-395]()

### BackendInfo Structure

The `BackendInfo` structure ([Source/Core/VideoCommon/VideoConfig.h:127-184]()) describes the hardware capabilities and limitations of the currently active video backend (e.g., Vulkan, D3D12, Metal).

```cpp
struct BackendInfo {
  APIType api_type = APIType::Nothing;
  std::string DisplayName;
  std::vector<std::string> Adapters;  // GPU selection
  std::vector<u32> AAModes;           // Supported MSAA sample counts
  u32 MaxTextureSize = 16384;
  bool bSupportsGeometryShaders = false;
  bool bSupportsComputeShaders = false;
  bool bSupportsBBox = false;         // Bounding Box support
  bool bSupportsHDROutput = false;
  // ... over 50 additional capability flags
};
```

This information is populated by the backend during initialization and is used by `VideoConfig::VerifyValidity()` to ensure user settings are hardware-compatible.

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:127-184]()

---

## Dual Configuration Pattern

Dolphin employs a dual-configuration pattern to resolve race conditions where the UI thread modifies a setting while the video thread is mid-frame.

- **`g_Config`**: The "working" configuration. Modified by the UI thread and the configuration system.
- **`g_ActiveConfig`**: The "rendering" configuration. A read-only snapshot used by the video thread during frame execution.

As specified in [Source/Core/VideoCommon/VideoConfig.h:4-8](), `g_Config` is copied to `g_ActiveConfig` at the start of every frame via `UpdateActiveConfig()`.

### Configuration Flow

```mermaid
graph TB
    subgraph "Modification Space (Host Thread)"
        UI["Qt UI / Android UI"]
        INI["Game INI / Global Config"]
        g_Config["g_Config (Mutable)"]
    end

    subgraph "Synchronization"
        UpdateActive["UpdateActiveConfig()"]
        Refresh["VideoConfig::Refresh()"]
    end

    subgraph "Execution Space (Video Thread)"
        g_ActiveConfig["g_ActiveConfig (Snapshot)"]
        Renderer["AbstractGfx / Renderer"]
        Presenter["VideoCommon::Presenter"]
    end

    UI -->|Config::Set| INI
    INI -->|Config::Get| Refresh
    Refresh --> g_Config
    g_Config -->|Copy at Frame Start| UpdateActive
    UpdateActive --> g_ActiveConfig
    g_ActiveConfig --> Renderer
    g_ActiveConfig --> Presenter
```

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:4-8](), [Source/Core/VideoCommon/VideoConfig.cpp:36-37](), [Source/Core/VideoCommon/VideoConfig.cpp:50-54]()

---

## Configuration Lifecycle and Validation

### Initialization and Refresh

When graphics settings are updated, `VideoConfig::Refresh()` ([Source/Core/VideoCommon/VideoConfig.cpp:56-199]()) pulls values from the global `Config` system. This method also registers a callback that pauses the GPU thread via `system.GetFifo().PauseAndLock()` to safely update configuration mid-execution.

### Validation Logic

`VideoConfig::VerifyValidity()` ([Source/Core/VideoCommon/VideoConfig.cpp:201-220]()) reconciles user desires with backend reality:
1. **MSAA**: If the requested `iMultisamples` is not in `g_backend_info.AAModes`, it resets to 1 (None).
2. **BBox**: Disables bounding box emulation if `g_backend_info.bSupportsBBox` is false.
3. **Stereoscopy**: Disables 3D modes if the backend lacks geometry shader support.

**Sources:** [Source/Core/VideoCommon/VideoConfig.cpp:56-199](), [Source/Core/VideoCommon/VideoConfig.cpp:201-220]()

---

## Settings Change Propagation

Dolphin uses a bitmask system (`ConfigChangeBits`) to track which settings have changed between frames. This allows the backend to perform surgical updates (like resetting a viewport) instead of full reinitializations.

| Bit Flag | Trigger Setting | Consequence |
|----------|-----------------|-------------|
| `CONFIG_CHANGE_BIT_MULTISAMPLES` | `iMultisamples` | Recreate EFB framebuffers and reload shaders. |
| `CONFIG_CHANGE_BIT_TARGET_SIZE` | `iEFBScale` | Recreate EFB, update viewport/scissor. |
| `CONFIG_CHANGE_BIT_STEREO_MODE` | `stereo_mode` | Recreate framebuffers and adjust projection. |
| `CONFIG_CHANGE_BIT_VSYNC` | `bVSync` | Update swap chain presentation mode. |

### Presentation Pipeline Integration

The `Presenter` class ([Source/Core/VideoCommon/Present.cpp:96-137]()) listens for these changes. When `CONFIG_CHANGE_BIT_POST_PROCESSING_SHADER` is set, the `PostProcessing` system reloads GLSL shaders from the `Sys/Shaders` directory ([Source/Core/VideoCommon/PostProcessing.cpp:67-103]()).

```mermaid
graph TD
    [VideoConfig::Refresh] --> [CheckForConfigChanges]
    [CheckForConfigChanges] -->|Bitmask| [Presenter::ConfigChanged]
    [Presenter::ConfigChanged] -->|CONFIG_CHANGE_BIT_TARGET_SIZE| [Presenter::UpdateDrawRectangle]
    [Presenter::ConfigChanged] -->|CONFIG_CHANGE_BIT_POST_PROCESSING_SHADER| [PostProcessing::LoadShader]
    [PostProcessing::LoadShader] --> [AbstractGfx::CreateShaderFromSource]
```

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:111-124](), [Source/Core/VideoCommon/Present.cpp:100-101](), [Source/Core/VideoCommon/PostProcessing.cpp:67-103]()

---

## Post-Processing and Presentation

The final stage of the video pipeline involves presenting the rendered frame to the user's screen. This is managed by the `Presenter` and `OnScreenUI` components.

### Post-Processing Configuration
The `PostProcessingConfiguration` class ([Source/Core/VideoCommon/PostProcessing.cpp:63-112]()) handles the parsing of `.glsl` files. It supports custom UI options defined within the shader files using `[configuration]` blocks.

### On-Screen Display (OSD) and Performance Metrics
Dolphin renders performance statistics (FPS, VPS, Speed) using an ImGui-based overlay.
- **PerformanceMetrics**: Tracks frame times and calculates averages ([Source/Core/VideoCommon/PerformanceMetrics.cpp:16-109]()).
- **OnScreenUI**: Initializes the ImGui context and manages the rendering of overlays and the NetPlay chat UI ([Source/Core/VideoCommon/OnScreenUI.cpp:42-110]()).

**Sources:** [Source/Core/VideoCommon/PostProcessing.cpp:113-181](), [Source/Core/VideoCommon/PerformanceMetrics.cpp:16-109](), [Source/Core/VideoCommon/OnScreenUI.cpp:42-110]()

---

# Page: I/O Systems

# I/O Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/Crypto/bn.cpp
- Source/Core/Common/Crypto/bn.h
- Source/Core/Common/Crypto/ec.cpp
- Source/Core/Common/Crypto/ec.h
- Source/Core/Core/IOS/ES/ES.cpp
- Source/Core/Core/IOS/ES/ES.h
- Source/Core/Core/IOS/ES/Formats.cpp
- Source/Core/Core/IOS/ES/Formats.h
- Source/Core/Core/IOS/ES/Identity.cpp
- Source/Core/Core/IOS/ES/NandUtils.cpp
- Source/Core/Core/IOS/ES/TitleContents.cpp
- Source/Core/Core/IOS/ES/TitleInformation.cpp
- Source/Core/Core/IOS/ES/TitleManagement.cpp
- Source/Core/Core/IOS/ES/Views.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.h
- Source/Core/Core/IOS/IOS.cpp
- Source/Core/Core/IOS/IOS.h
- Source/Core/Core/IOS/IOSC.cpp
- Source/Core/Core/IOS/IOSC.h
- Source/Core/Core/IOS/MIOS.cpp
- Source/Core/DiscIO/Volume.cpp
- Source/Core/DiscIO/Volume.h
- Source/Core/DiscIO/VolumeGC.cpp
- Source/Core/DiscIO/VolumeGC.h
- Source/Core/DiscIO/VolumeWad.cpp
- Source/Core/DiscIO/VolumeWad.h
- Source/Core/DiscIO/VolumeWii.cpp
- Source/Core/DiscIO/VolumeWii.h
- Source/UnitTests/Common/Crypto/EcTest.cpp

</details>



This page documents the input/output systems in Dolphin that emulate the hardware and operating system layer of the Nintendo Wii and GameCube. It covers IOS (Wii's Input/Output System), the device emulation layer, content management systems, and the hardware emulation components that enable Dolphin to interact with game media and peripherals.

## Overview of I/O Systems in Dolphin

Dolphin emulates several key I/O systems from both the Wii and GameCube:

1.  **IOS (Input/Output System)** - The Wii's operating system that runs on the ARM processor.
2.  **Device Emulation Layer** - Virtual devices like ES (Electronic Shop), FS (File System), and DI (Disc Interface).
3.  **Content Management** - Handling game titles, tickets, TMDs, and other content formats.
4.  **Disc I/O** - Interfaces for reading game media (discs, WAD files, etc.).
5.  **Cryptography** - Security systems for decrypting and verifying content.

These systems work together to provide the necessary infrastructure for games to run in the emulator environment.

## IOS Architecture

On a real Wii, IOS is a custom operating system that runs on the Starlet (ARM) coprocessor, providing hardware abstraction and system services for the main PowerPC processor. Dolphin emulates IOS through a high-level emulation (HLE) approach.

### Kernel and Device Management
The kernel is the core of IOS emulation, represented by `IOS::HLE::Kernel` and `IOS::HLE::EmulationKernel` classes. It manages the device map, which associates device paths (like `/dev/es`, `/dev/fs`) with device instances.

For details, see [IOS Emulation](#4.2).

```mermaid
graph TD
    subgraph "Code Entity Space"
        EK["IOS::HLE::EmulationKernel"]
        ED["IOS::HLE::EmulationDevice"]
        ES_D["IOS::HLE::ESDevice"]
        FS_D["IOS::HLE::FSDevice"]
        DI_D["IOS::HLE::DIDevice"]
    end

    subgraph "Natural Language Space"
        PPC["PowerPC CPU (Games)"]
        IPC["IPC Interface"]
        Devices["Device System"]
    end

    PPC -->|"IPC Commands"| IPC
    IPC --> EK
    EK -->|"Manages"| Devices
    Devices --> ED
    ED <|-- ES_D
    ED <|-- FS_D
    ED <|-- DI_D
    
    ES_D -->|"Path"| P1["/dev/es"]
    FS_D -->|"Path"| P2["/dev/fs"]
    DI_D -->|"Path"| P3["/dev/di"]
```
Sources:
- [Source/Core/Core/IOS/IOS.h:303-426]()
- [Source/Core/Core/IOS/IOS.cpp:542-624]()
- [Source/Core/Core/IOS/Device.h:20-50]()

## Content Management

Dolphin emulates the Wii's content management system, handling titles, tickets, TMDs (Title Metadata), and content files.

### Key Data Structures
- **TMD (Title Metadata)**: Contains information about the title, including its ID, required IOS version, and content records with SHA1 hashes.
- **Ticket**: Contains the encrypted Title Key and access rights.
- **Content**: The actual data files (e.g., apploader, main DOL, assets).

| Structure | Code Entity | Purpose |
| :--- | :--- | :--- |
| TMD Header | `IOS::ES::TMDHeader` | Metadata including Title ID and IOS version |
| Ticket | `IOS::ES::Ticket` | Security container for Title Keys |
| Content Record | `IOS::ES::Content` | Describes individual data files and their hashes |

Sources:
- [Source/Core/Core/IOS/ES/Formats.h:65-101]()
- [Source/Core/Core/IOS/ES/Formats.h:131-152]()

## ES Device (Electronic Shop)

The ES device is responsible for managing titles and handling digital rights. In Dolphin, it is implemented by `IOS::HLE::ESDevice` and `IOS::HLE::ESCore`.

```mermaid
classDiagram
    class ESCore {
        +ImportTicket()
        +ImportTmd()
        +DeleteTitle()
        +FindInstalledTMD()
    }
    class ESDevice {
        +LaunchTitle()
        +GetTitleDirectory()
        +FinishInit()
    }
    ESDevice *-- ESCore : uses
```
The `ESCore` handles the logic for title installation and management [Source/Core/Core/IOS/ES/ES.h:46-152](), while `ESDevice` handles the IPC interface and title launching [Source/Core/Core/IOS/ES/ES.cpp:111-143]().

Sources:
- [Source/Core/Core/IOS/ES/ES.h:46-152]()
- [Source/Core/Core/IOS/ES/ES.cpp:87-174]()

## Disc I/O System

Dolphin provides a unified interface for reading different types of game media through the `DiscIO` namespace. The `DiscIO::Volume` abstraction allows the emulator to treat GameCube discs, Wii discs, and WAD files through a common interface.

For details, see [Disc I/O](#4.1).

```mermaid
graph LR
    subgraph "DiscIO::Volume Hierarchy"
        V["DiscIO::Volume"]
        VGC["DiscIO::VolumeGC"]
        VWii["DiscIO::VolumeWii"]
        VWad["DiscIO::VolumeWAD"]
    end

    V <|-- VGC
    V <|-- VWii
    V <|-- VWad

    VGC -->|"Reads"| GCM["GameCube Image (.iso, .gcm)"]
    VWii -->|"Reads"| WII["Wii Image (.iso, .rvz, .wbfs)"]
    VWad -->|"Reads"| WAD["Wii Archive (.wad)"]
```
Sources:
- [Source/Core/DiscIO/Volume.h:40-164]()
- [Source/Core/DiscIO/VolumeGC.cpp:29-55]()
- [Source/Core/DiscIO/VolumeWii.cpp:37-159]()
- [Source/Core/DiscIO/VolumeWad.cpp:30-64]()

## Security and Cryptography

Dolphin implements the Wii's security system through the `IOSC` (IOS Crypto) class. This system is critical for verifying signatures on TMDs and tickets, as well as decrypting title content.

- **Common Keys**: Hardcoded keys used to decrypt tickets.
- **Title Keys**: Found in tickets, used to decrypt game content.
- **Signatures**: RSA and ECC signatures used to verify the authenticity of system files.

Sources:
- [Source/Core/Core/IOS/IOSC.h:20-100]()
- [Source/Core/Core/IOS/IOSC.cpp:98-133]()

## MIOS (GameCube Mode)

When a GameCube game is launched on a Wii, the system boots into MIOS, which resets hardware and remaps memory to match the GameCube configuration. Dolphin emulates this process through the `IOS::HLE::MIOS` implementation, ensuring the environment is correctly transitioned from Wii mode to GameCube mode.

Sources:
- [Source/Core/Core/IOS/MIOS.cpp:33-46]()
- [Source/Core/Core/IOS/ES/ES.cpp:354-391]()

---

# Page: Disc I/O

# Disc I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Core/HW/DVD/FileMonitor.cpp
- Source/Core/Core/HW/DVD/FileMonitor.h
- Source/Core/DiscIO/Blob.cpp
- Source/Core/DiscIO/Blob.h
- Source/Core/DiscIO/CISOBlob.cpp
- Source/Core/DiscIO/CISOBlob.h
- Source/Core/DiscIO/CompressedBlob.cpp
- Source/Core/DiscIO/CompressedBlob.h
- Source/Core/DiscIO/DirectoryBlob.cpp
- Source/Core/DiscIO/DirectoryBlob.h
- Source/Core/DiscIO/DiscExtractor.cpp
- Source/Core/DiscIO/DiscExtractor.h
- Source/Core/DiscIO/DiscScrubber.cpp
- Source/Core/DiscIO/DiscScrubber.h
- Source/Core/DiscIO/DiscUtils.cpp
- Source/Core/DiscIO/DiscUtils.h
- Source/Core/DiscIO/FileBlob.cpp
- Source/Core/DiscIO/FileBlob.h
- Source/Core/DiscIO/FileSystemGCWii.cpp
- Source/Core/DiscIO/FileSystemGCWii.h
- Source/Core/DiscIO/Filesystem.cpp
- Source/Core/DiscIO/Filesystem.h
- Source/Core/DiscIO/ScrubbedBlob.cpp
- Source/Core/DiscIO/TGCBlob.cpp
- Source/Core/DiscIO/TGCBlob.h
- Source/Core/DiscIO/Volume.cpp
- Source/Core/DiscIO/Volume.h
- Source/Core/DiscIO/VolumeGC.cpp
- Source/Core/DiscIO/VolumeGC.h
- Source/Core/DiscIO/VolumeVerifier.cpp
- Source/Core/DiscIO/VolumeVerifier.h
- Source/Core/DiscIO/VolumeWad.cpp
- Source/Core/DiscIO/VolumeWad.h
- Source/Core/DiscIO/VolumeWii.cpp
- Source/Core/DiscIO/VolumeWii.h
- Source/Core/DiscIO/WIABlob.cpp
- Source/Core/DiscIO/WIABlob.h
- Source/Core/DiscIO/WbfsBlob.cpp
- Source/Core/DiscIO/WbfsBlob.h
- Source/Core/DolphinQt/Config/FilesystemWidget.cpp
- Source/Core/DolphinQt/Config/FilesystemWidget.h
- Source/Core/DolphinQt/Config/VerifyWidget.cpp
- Source/Core/DolphinQt/Config/VerifyWidget.h
- Source/Core/DolphinQt/ConvertDialog.cpp
- Source/Core/DolphinQt/ConvertDialog.h

</details>



## Purpose and Scope

The Disc I/O system in Dolphin is responsible for reading and interpreting GameCube and Wii disc images and Wii WAD files. It provides a unified interface for accessing game data, regardless of format, while handling format-specific complexities like partitioning and encryption. This page documents the core components of the Disc I/O system, including the Volume hierarchy, disc formats, and data access mechanisms.

For information about the file systems used within these volumes, see File Systems.

## Volume Abstraction

The Disc I/O system is built around the `Volume` abstraction defined in `DiscIO/Volume.h`, which provides a unified interface for accessing different types of game media. All volume implementations use a `BlobReader` to access the underlying storage.

### Volume Class Hierarchy

```mermaid
classDiagram
    class Volume {
        <<abstract>>
        +Read(u64 offset, u64 length, u8* buffer, Partition partition) bool
        +GetFileSystem(Partition partition) FileSystem*
        +GetPartitions() vector~Partition~
        +GetGamePartition() Partition
        +GetTitleID(Partition partition) optional~u64~
        +GetGameID(Partition partition) string
        +GetRegion() Region
        +GetCountry(Partition partition) Country
        +GetBlobType() BlobType
        +GetBlobReader() BlobReader&
        +GetDataSize() u64
        +GetRawSize() u64
        +GetSyncHash() array~u8,20~
        #DecodeString(span~char~ data) string
        #FilterGameID(span~char~ data) string
    }
    class VolumeDisc {
        <<abstract>>
    }
    class VolumeGC {
        -m_reader: unique_ptr~BlobReader~
        -m_file_system: Lazy~unique_ptr~FileSystem~~
        -m_converted_banner: Lazy~ConvertedGCBanner~
        -m_is_triforce: bool
        -m_triforce_header: BootID
        +VolumeGC(unique_ptr~BlobReader~ reader)
        +Read() bool
        +GetFileSystem() FileSystem*
        +LoadBannerFile() ConvertedGCBanner
    }
    class VolumeWii {
        -m_reader: unique_ptr~BlobReader~
        -m_partitions: map~Partition,PartitionDetails~
        -m_game_partition: Partition
        -m_has_hashes: bool
        -m_has_encryption: bool
        -m_last_decrypted_block: u64
        -m_last_decrypted_block_data: u8[BLOCK_DATA_SIZE]
        +VolumeWii(unique_ptr~BlobReader~ reader)
        +Read() bool
        +DecryptBlockData(u8* in, u8* out, AES::Context* ctx) void
        +DecryptBlockHashes(u8* in, HashBlock* out, AES::Context* ctx) void
        +CheckBlockIntegrity() bool
        +CheckH3TableIntegrity() bool
    }
    class VolumeWAD {
        -m_reader: unique_ptr~BlobReader~
        -m_ticket: IOS::ES::TicketReader
        -m_tmd: IOS::ES::TMDReader
        -m_cert_chain: vector~u8~
        -m_hdr_size: u32
        -m_cert_chain_size: u32
        -m_ticket_size: u32
        -m_tmd_size: u32
        -m_data_size: u32
        +VolumeWAD(unique_ptr~BlobReader~ reader)
        +GetTicketWithFixedCommonKey() IOS::ES::TicketReader
        +GetContent(u16 index) vector~u8~
        +CheckContentIntegrity() bool
    }
    
    Volume <|-- VolumeDisc
    VolumeDisc <|-- VolumeGC
    VolumeDisc <|-- VolumeWii
    Volume <|-- VolumeWAD
```

Sources:
- [Source/Core/DiscIO/Volume.h:40-164]()
- [Source/Core/DiscIO/VolumeGC.h:28-111]()
- [Source/Core/DiscIO/VolumeWii.h:34-136]()
- [Source/Core/DiscIO/VolumeWad.h:26-88]()

### Volume Base Class

The abstract `Volume` class defines the interface for all volume types. Key method categories include:

**Data Access:**
- `Read(u64 offset, u64 length, u8* buffer, const Partition& partition)` - Read raw data from the volume at a specific offset within a partition [Source/Core/DiscIO/Volume.h:45]()
- `ReadSwapped<T>(u64 offset, const Partition& partition)` - Template method for reading big-endian values [Source/Core/DiscIO/Volume.h:46-53]()
- `ReadSwappedAndShifted()` - Read and shift offset values for partition table lookups [Source/Core/DiscIO/Volume.h:54-60]()

**Partition Management:**
- `GetPartitions()` - Returns vector of all partitions (empty for GC/WAD) [Source/Core/DiscIO/Volume.h:64]()
- `GetGamePartition()` - Returns the main game partition (for Wii discs) [Source/Core/DiscIO/Volume.h:65]()
- `GetPartitionType(const Partition& partition)` - Returns partition type ID [Source/Core/DiscIO/Volume.h:66-69]()

**File System Access:**
- `GetFileSystem(const Partition& partition)` - Returns pointer to FileSystem for the partition [Source/Core/DiscIO/Volume.h:91]()

**Metadata Extraction:**
- `GetGameID()/GetGameTDBID()` - Game identifier strings [Source/Core/DiscIO/Volume.h:96-97]()
- `GetTitleID(const Partition& partition)` - 64-bit title ID (for Wii) [Source/Core/DiscIO/Volume.h:71]()
- `GetMakerID()` - Publisher/developer identifier [Source/Core/DiscIO/Volume.h:98]()
- `GetRevision()` - Game revision number [Source/Core/DiscIO/Volume.h:99]()
- `GetRegion()/GetCountry()` - Regional information [Source/Core/DiscIO/Volume.h:127-128]()
- `GetInternalName()` - Internal game name [Source/Core/DiscIO/Volume.h:100]()
- `GetLongNames()/GetShortNames()` - Multi-language game titles [Source/Core/DiscIO/Volume.h:101-102]()
- `GetBanner()` - Banner image data [Source/Core/DiscIO/Volume.h:106]()

**Security (Wii-specific):**
- `GetTicket()/GetTMD()/GetCertificateChain()` - IOS ES security structures [Source/Core/DiscIO/Volume.h:72-80]()
- `HasWiiHashes()/HasWiiEncryption()` - Encryption/hash flags [Source/Core/DiscIO/Volume.h:62-63]()
- `CheckH3TableIntegrity()/CheckBlockIntegrity()` - Data integrity verification [Source/Core/DiscIO/Volume.h:117-126]()

**Storage Information:**
- `GetBlobType()` - Returns the blob format (ISO, GCZ, WBFS, etc.) [Source/Core/DiscIO/Volume.h:129]()
- `GetBlobReader()` - Returns reference to underlying BlobReader [Source/Core/DiscIO/Volume.h:135]()
- `GetDataSize()` - Virtual disc size [Source/Core/DiscIO/Volume.h:131]()
- `GetRawSize()` - Physical file size [Source/Core/DiscIO/Volume.h:134]()
- `GetSyncHash()` - SHA-1 hash for netplay/TAS synchronization [Source/Core/DiscIO/Volume.h:142]()

Sources:
- [Source/Core/DiscIO/Volume.h:40-164]()

### Volume Factory Methods

The Disc I/O system provides factory methods in `Volume.cpp` that automatically detect and create the appropriate volume type:

| Factory Function | Purpose |
|------------------|---------|
| `CreateDisc(BlobReader*)` | Creates VolumeGC or VolumeWii by checking magic words [Source/Core/DiscIO/Volume.cpp:152-167]() |
| `CreateDisc(string path)` | Creates disc volume from file path [Source/Core/DiscIO/Volume.cpp:169-173]() |
| `CreateDiscForCore(string path)` | Same as CreateDisc, but with optional caching via `CreateScrubbingCachedBlobReader` when `MAIN_LOAD_GAME_INTO_MEMORY` config is enabled [Source/Core/DiscIO/Volume.cpp:175-184]() |
| `CreateWAD(BlobReader*)` | Creates VolumeWAD if WAD magic found [Source/Core/DiscIO/Volume.cpp:131-140]() |
| `CreateWAD(string path)` | Creates WAD volume from file path [Source/Core/DiscIO/Volume.cpp:142-146]() |
| `CreateVolume(BlobReader*)` | Tries CreateDisc first, then CreateWAD [Source/Core/DiscIO/Volume.cpp:186-194]() |
| `CreateVolume(string path)` | Generic factory for any volume type [Source/Core/DiscIO/Volume.cpp:112-129]() |

**Magic Word Detection:**

The factory uses magic word checks to determine volume type:
- `WII_DISC_MAGIC` (0x5D1C9EA3) at offset 0x18 → `VolumeWii` [Source/Core/DiscIO/Volume.cpp:157]()
- `GAMECUBE_DISC_MAGIC` (0xC2339F3D) at offset 0x1C → `VolumeGC` [Source/Core/DiscIO/Volume.cpp:159]()
- WAD magic (0x00204973 or 0x00206962) at offset 0x02 → `VolumeWAD` [Source/Core/DiscIO/Volume.cpp:134]()

Sources:
- [Source/Core/DiscIO/Volume.h:166-175]()
- [Source/Core/DiscIO/Volume.cpp:112-194]()

## BlobReader Interface

All volume types depend on the `BlobReader` interface for accessing the underlying storage. The BlobReader abstracts different disc image formats (ISO, GCZ, WBFS, CISO, etc.).

### BlobReader Key Methods

| Method | Purpose |
|--------|---------|
| `Read(u64 offset, u64 length, u8* buffer)` | Read raw bytes from disc image [Source/Core/DiscIO/Blob.h:55]() |
| `ReadSwapped<T>(u64 offset)` | Read big-endian value and swap to host order [Source/Core/DiscIO/Blob.h:56-62]() |
| `GetBlobType()` | Returns format type (PLAIN, GCZ, WBFS, etc.) [Source/Core/DiscIO/Blob.h:47]() |
| `GetDataSize()` | Virtual disc size (uncompressed) [Source/Core/DiscIO/Blob.h:50]() |
| `GetRawSize()` | Physical file size (compressed) [Source/Core/DiscIO/Blob.h:49]() |
| `GetDataSizeType()` | Whether GetDataSize is accurate or estimated [Source/Core/DiscIO/Blob.h:51]() |
| `SupportsReadWiiDecrypted()` | Whether blob can provide pre-decrypted Wii data [Source/Core/DiscIO/Blob.h:65-68]() |
| `ReadWiiDecrypted()` | Read already-decrypted Wii partition data [Source/Core/DiscIO/Blob.h:69-72]() |

The `BlobReader` interface allows volumes to work with any disc image format without knowledge of the specific compression or storage method. Factory function `CreateBlobReader(path)` creates the appropriate BlobReader implementation based on file format.

Sources:
- [Source/Core/DiscIO/Blob.h:41-86]()
- [Source/Core/DiscIO/Blob.cpp:32-108]()

## Disc Formats and Types

Dolphin supports multiple disc image formats, including specialized compressed formats:

### Disc Image Formats

| Format | Class | Key Characteristics |
|--------|-------|---------------------|
| **ISO/Plain** | `FileBlobReader` | Uncompressed sector-by-sector copy. [Source/Core/DiscIO/FileBlob.h:16]() |
| **GCZ** | `CompressedBlobReader` | Zlib-compressed blocks with a lookup table and Adler32 hashes. [Source/Core/DiscIO/CompressedBlob.h:32]() |
| **RVZ/WIA** | `WIARVZFileReader` | Modern format supporting Zstd/LZMA compression and Wii-specific optimizations like removing hash headers. [Source/Core/DiscIO/WIABlob.h:44]() |
| **WBFS** | `WBFSRegularReader` | Wii Backup File System, stores only used sectors. [Source/Core/DiscIO/WbfsBlob.h:35]() |
| **CISO** | `CISOBlobReader` | Compact ISO, a simple block-based compression format. [Source/Core/DiscIO/CISOBlob.h:17]() |
| **TGC** | `TGCBlobReader` | Embedded GameCube images used in collections (e.g., Zelda Collector's Edition). [Source/Core/DiscIO/TGCBlob.h:18]() |

Sources:
- [Source/Core/DiscIO/CompressedBlob.cpp:36-61]()
- [Source/Core/DiscIO/WIABlob.cpp:82-230]()
- [Source/Core/DiscIO/WbfsBlob.cpp:213-256]()

### GameCube Discs (VolumeGC)

GameCube discs have a relatively simple format with no encryption. The `VolumeGC` class handles access to GameCube disc images.

**Key Characteristics:**
- No partition structure (uses `PARTITION_NONE` constant) [Source/Core/DiscIO/VolumeGC.cpp:61]()
- No encryption or hashing
- Banner information stored in `opening.bnr` file (BNR1 format for NTSC, BNR2 for PAL) [Source/Core/DiscIO/VolumeGC.cpp:190-226]()
- Direct file system access via `FileSystemGCWii` [Source/Core/DiscIO/VolumeGC.cpp:34-37]()
- Triforce arcade board support via `boot.id` file detection [Source/Core/DiscIO/VolumeGC.cpp:42-54]()

Sources:
- [Source/Core/DiscIO/VolumeGC.cpp:29-284]()
- [Source/Core/DiscIO/VolumeGC.h:28-111]()

### Wii Discs (VolumeWii)

Wii discs have a complex structure with multiple partitions, AES encryption, and hierarchical hash verification. The `VolumeWii` class handles access to Wii disc images.

**Wii Disc Physical Structure**

```mermaid
graph TD
    DiscHeader["Disc Header<br/>0x00000-0x00080"] --> PartitionInfo["Partition Info<br/>0x40000"]
    PartitionInfo --> PartGroup0["Partition Group 0<br/>Number + Table Offset"]
    PartitionInfo --> PartGroup1["Partition Group 1"]
    PartitionInfo --> PartGroup2["Partition Group 2"]
    PartitionInfo --> PartGroup3["Partition Group 3"]
    
    PartGroup0 --> P0["Partition (type=0, Game)"]
    PartGroup0 --> P1["Partition (type=1, Update)"]
    PartGroup1 --> P2["Partition (type=2, Channel)"]
    
    P0 --> PartHeader["Partition Header<br/>Ticket (0x2A4 bytes)<br/>TMD Size/Offset<br/>Cert Chain Size/Offset<br/>H3 Offset<br/>Data Offset"]
    PartHeader --> Ticket["IOS::ES::TicketReader<br/>(Title Key, Title ID)"]
    PartHeader --> TMD["IOS::ES::TMDReader<br/>(Contents, Hashes)"]
    PartHeader --> CertChain["Certificate Chain"]
    PartHeader --> H3Table["H3 Hash Table<br/>(0x18000 bytes)"]
    PartHeader --> DataArea["Encrypted Data Area<br/>(Groups of 64 Blocks)"]
    
    DataArea --> Group["Group (64 blocks)<br/>0x200000 bytes"]
    Group --> Block["Block (0x8000 bytes)<br/>Header (0x400) + Data (0x7C00)"]
```

**Key Characteristics:**
- Up to 4 partition groups, each with multiple partitions [Source/Core/DiscIO/VolumeWii.cpp:49-59]()
- Game partition (type 0) contains the main game data [Source/Core/DiscIO/VolumeWii.cpp:76-77]()
- Each partition has independent encryption using title key from ticket [Source/Core/DiscIO/VolumeWii.cpp:133-138]()
- Data organized in groups of 64 blocks [Source/Core/DiscIO/VolumeWii.h:39]()
- Each block: 0x400 byte hash header + 0x7C00 byte data section [Source/Core/DiscIO/VolumeWii.h:40-42]()

Sources:
- [Source/Core/DiscIO/VolumeWii.cpp:37-161]()
- [Source/Core/DiscIO/VolumeWii.h:34-136]()

### Wii WAD Files (VolumeWAD)

WAD (Wii Application Data) files are used for distributing Wii channels and downloadable content. The `VolumeWAD` class handles access to WAD files.

**WAD File Structure**

```mermaid
graph LR
    WADHeader["WAD Header<br/>0x00-0x20<br/>Sizes of sections"] --> CertChain["Certificate Chain<br/>(aligned to 0x40)"]
    CertChain --> Ticket["Ticket<br/>(aligned to 0x40)"]
    Ticket --> TMD["TMD<br/>(aligned to 0x40)"]
    TMD --> Contents["Encrypted Contents<br/>(aligned to 0x40)"]
    Contents --> OpeningBNR["Opening Banner<br/>(optional, aligned to 0x40)"]
```

Sources:
- [Source/Core/DiscIO/VolumeWad.cpp:29-343]()
- [Source/Core/DiscIO/VolumeWad.h:26-88]()

## Partition Management (Wii Discs)

### Partition Structure

The `Partition` structure is a simple wrapper around a 64-bit offset:

```cpp
struct Partition final {
  u64 offset;  // Byte offset of partition in disc image
};
```
[Source/Core/DiscIO/Volume.h:29-36]()

Special constant: `PARTITION_NONE` used for GameCube and WAD volumes. [Source/Core/DiscIO/Volume.h:38]()

### PartitionDetails Structure

For Wii discs, `VolumeWii` maintains `std::map<Partition, PartitionDetails> m_partitions` where each `PartitionDetails` contains:

| Member | Type | Purpose |
|--------|------|---------|
| `key` | Lazy\<unique_ptr\<AES::Context\>\> | AES decryption context initialized from ticket's title key |
| `ticket` | Lazy\<IOS::ES::TicketReader\> | Ticket containing title key and rights info |
| `tmd` | Lazy\<IOS::ES::TMDReader\> | TMD with content metadata and hashes |
| `cert_chain` | Lazy\<vector\<u8\>\> | Certificate chain for signature verification |
| `h3_table` | Lazy\<vector\<u8\>\> | H3 hash table (0x18000 bytes) |
| `file_system` | Lazy\<unique_ptr\<FileSystem\>\> | FileSystemGCWii for partition |
| `data_offset` | Lazy\<u64\> | Offset from partition start to encrypted data area |
| `type` | u32 | Partition type (0=game, 1=update, 2=channel) |

Sources:
- [Source/Core/DiscIO/VolumeWii.h:116-126]()
- [Source/Core/DiscIO/VolumeWii.cpp:149-156]()

## Wii Encryption and Hash Verification

Wii discs use AES-128-CBC encryption combined with a four-level SHA-1 hash tree for data protection and integrity verification.

### Block and Hash Structure

**HashBlock Structure (BLOCK_HEADER_SIZE = 0x400 bytes):**

```mermaid
graph TD
    HashBlock["HashBlock (1024 bytes)"] --> H0["h0[31]<br/>31 SHA-1 digests<br/>620 bytes"]
    HashBlock --> Pad0["padding_0<br/>20 bytes"]
    HashBlock --> H1["h1[8]<br/>8 SHA-1 digests<br/>160 bytes"]
    HashBlock --> Pad1["padding_1<br/>32 bytes"]
    HashBlock --> H2["h2[8]<br/>8 SHA-1 digests<br/>160 bytes"]
    HashBlock --> Pad2["padding_2<br/>32 bytes"]
```
[Source/Core/DiscIO/VolumeWii.h:49-58]()

### Hierarchical Hash Verification

Verification process in `VolumeWii::CheckBlockIntegrity`:

1. **H0 verification**: For each of 31 subblocks, compute SHA-1 and compare to `HashBlock.h0[i]` [Source/Core/DiscIO/VolumeWii.cpp:528-540]()
2. **H1 verification**: Compute SHA-1 of entire H0 array, compare to `HashBlock.h1[block_index % 8]` [Source/Core/DiscIO/VolumeWii.cpp:542-552]()
3. **H2 verification**: Compute SHA-1 of H1 array, compare to `HashBlock.h2[block_index / 8 % 8]` [Source/Core/DiscIO/VolumeWii.cpp:554-564]()
4. **H3 verification**: Compute SHA-1 of H2 array, compare to `h3_table[block_index / 64]` [Source/Core/DiscIO/VolumeWii.cpp:566-574]()

Sources:
- [Source/Core/DiscIO/VolumeWii.cpp:508-577]()
- [Source/Core/DiscIO/VolumeWii.h:83-85]()

## Disc Scrubbing

The `DiscScrubber` class is used to identify "unused" areas of a disc image. This is primarily used for compression (WIA/RVZ) and for the "Load Games into Memory" feature.

**Scrubbing Process:**
1. **Setup**: `SetupScrub(const Volume& disc)` initializes a bitset (m_free_table) where each bit represents a cluster (32KB). [Source/Core/DiscIO/DiscScrubber.cpp:22-38]()
2. **Parsing**: `ParseDisc()` traverses the volume structure. [Source/Core/DiscIO/DiscScrubber.cpp:116-159]()
3. **Marking**: Important areas (headers, apploader, DOL, FST, and all files in the filesystem) are marked as "used" via `MarkAsUsed()`. [Source/Core/DiscIO/DiscScrubber.cpp:49-61]()
4. **Verification**: `CanBlockBeScrubbed(offset)` returns true if a cluster was never marked as used. [Source/Core/DiscIO/DiscScrubber.cpp:40-47]()

Sources:
- [Source/Core/DiscIO/DiscScrubber.cpp:20-217]()
- [Source/Core/DiscIO/DiscScrubber.h:18-50]()

## Metadata Extraction and Verification

### Volume Verifier

The `RedumpVerifier` class integrates with external databases (Redump.org) to verify the integrity of disc images.

**Key Features:**
- Downloads `.dat` files for GameCube and Wii systems. [Source/Core/DiscIO/VolumeVerifier.cpp:121-157]()
- Scans local disc images and compares their hashes against the database. [Source/Core/DiscIO/VolumeVerifier.cpp:216-300]()
- Handles regional variations and different revisions. [Source/Core/DiscIO/VolumeVerifier.cpp:56-114]()

Sources:
- [Source/Core/DiscIO/VolumeVerifier.cpp:56-300]()
- [Source/Core/DiscIO/VolumeVerifier.h:35-115]()

### Banner and Title Information

| Platform | Source | Pixel Format |
|----------|--------|--------------|
| **GameCube** | `opening.bnr` | RGB5A3 (96x32) [Source/Core/DiscIO/VolumeGC.cpp:250-251]() |
| **Wii/WAD** | `WiiSaveBanner` | Various (generated from Title ID) [Source/Core/DiscIO/VolumeWad.cpp:281-302]() |

Sources:
- [Source/Core/DiscIO/VolumeGC.cpp:190-280]()
- [Source/Core/DiscIO/VolumeWad.cpp:281-302]()
- [Source/Core/DiscIO/Volume.cpp:96-110]()

---

# Page: IOS Emulation

# IOS Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/Crypto/bn.cpp
- Source/Core/Common/Crypto/bn.h
- Source/Core/Common/Crypto/ec.cpp
- Source/Core/Common/Crypto/ec.h
- Source/Core/Common/WorkQueueThread.h
- Source/Core/Core/HW/WiimoteCommon/WiimoteHid.h
- Source/Core/Core/HW/WiimoteEmu/I2CBus.h
- Source/Core/Core/IOS/Device.cpp
- Source/Core/Core/IOS/Device.h
- Source/Core/Core/IOS/ES/ES.cpp
- Source/Core/Core/IOS/ES/ES.h
- Source/Core/Core/IOS/ES/Formats.cpp
- Source/Core/Core/IOS/ES/Formats.h
- Source/Core/Core/IOS/ES/Identity.cpp
- Source/Core/Core/IOS/ES/NandUtils.cpp
- Source/Core/Core/IOS/ES/TitleContents.cpp
- Source/Core/Core/IOS/ES/TitleInformation.cpp
- Source/Core/Core/IOS/ES/TitleManagement.cpp
- Source/Core/Core/IOS/ES/Views.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.h
- Source/Core/Core/IOS/IOS.cpp
- Source/Core/Core/IOS/IOS.h
- Source/Core/Core/IOS/IOSC.cpp
- Source/Core/Core/IOS/IOSC.h
- Source/Core/Core/IOS/MIOS.cpp
- Source/Core/Core/IOS/Network/IP/Top.cpp
- Source/Core/Core/IOS/Network/IP/Top.h
- Source/Core/Core/IOS/Network/KD/Mail/MailCommon.h
- Source/Core/Core/IOS/Network/KD/Mail/WC24FriendList.cpp
- Source/Core/Core/IOS/Network/KD/Mail/WC24FriendList.h
- Source/Core/Core/IOS/Network/KD/Mail/WC24Send.cpp
- Source/Core/Core/IOS/Network/KD/Mail/WC24Send.h
- Source/Core/Core/IOS/Network/KD/NWC24Config.cpp
- Source/Core/Core/IOS/Network/KD/NWC24Config.h
- Source/Core/Core/IOS/Network/KD/NWC24DL.cpp
- Source/Core/Core/IOS/Network/KD/NWC24DL.h
- Source/Core/Core/IOS/Network/KD/NetKDRequest.cpp
- Source/Core/Core/IOS/Network/KD/NetKDRequest.h
- Source/Core/Core/IOS/Network/KD/NetKDTime.cpp
- Source/Core/Core/IOS/Network/KD/NetKDTime.h
- Source/Core/Core/IOS/Network/KD/VFF/VFFUtil.cpp
- Source/Core/Core/IOS/Network/KD/VFF/VFFUtil.h
- Source/Core/Core/IOS/Network/SSL.cpp
- Source/Core/Core/IOS/Network/SSL.h
- Source/Core/Core/IOS/Network/Socket.cpp
- Source/Core/Core/IOS/Network/Socket.h
- Source/Core/Core/IOS/SDIO/SDIOSlot0.cpp
- Source/Core/Core/IOS/SDIO/SDIOSlot0.h
- Source/Core/Core/IOS/STM/STM.cpp
- Source/Core/Core/IOS/STM/STM.h
- Source/Core/Core/IOS/USB/Bluetooth/BTBase.cpp
- Source/Core/Core/IOS/USB/Bluetooth/BTBase.h
- Source/Core/Core/IOS/USB/Bluetooth/BTEmu.cpp
- Source/Core/Core/IOS/USB/Bluetooth/BTEmu.h
- Source/Core/Core/IOS/USB/Bluetooth/BTReal.cpp
- Source/Core/Core/IOS/USB/Bluetooth/BTReal.h
- Source/Core/Core/IOS/USB/Bluetooth/WiimoteDevice.cpp
- Source/Core/Core/IOS/USB/Bluetooth/WiimoteDevice.h
- Source/Core/Core/IOS/USB/Host.cpp
- Source/Core/Core/IOS/USB/Host.h
- Source/Core/Core/IOS/USB/OH0/OH0.cpp
- Source/Core/Core/IOS/USB/OH0/OH0.h
- Source/Core/Core/IOS/USB/OH0/OH0Device.cpp
- Source/Core/Core/IOS/USB/USBScanner.cpp
- Source/Core/Core/IOS/USB/USBScanner.h
- Source/Core/Core/IOS/USB/USBV5.cpp
- Source/Core/Core/IOS/USB/USBV5.h
- Source/Core/Core/IOS/USB/USB_HID/HIDv4.cpp
- Source/Core/Core/IOS/USB/USB_HID/HIDv4.h
- Source/Core/Core/IOS/USB/USB_HID/HIDv5.cpp
- Source/Core/Core/IOS/USB/USB_HID/HIDv5.h
- Source/Core/Core/IOS/USB/USB_VEN/VEN.cpp
- Source/Core/Core/IOS/USB/USB_VEN/VEN.h
- Source/Core/Core/IOS/WFS/WFSI.cpp
- Source/Core/Core/IOS/WFS/WFSI.h
- Source/Core/Core/IOS/WFS/WFSSRV.cpp
- Source/Core/Core/IOS/WFS/WFSSRV.h
- Source/Core/DolphinQt/Debugger/NetworkWidget.cpp
- Source/Core/DolphinQt/Debugger/NetworkWidget.h
- Source/UnitTests/Common/Crypto/EcTest.cpp

</details>



This page explains how Dolphin emulates the Wii's Input/Output System (IOS), which runs on the Starlet (ARM) coprocessor in the Wii. IOS manages hardware access, provides services to applications, and enforces security. For information about disc I/O specifically, see Disc I/O.

## Overview of IOS Architecture

IOS in the Wii is responsible for managing hardware devices, enforcing security, handling file systems, and providing various services to the PowerPC applications. In Dolphin, we emulate this system with a set of classes that represent the IOS kernel and its various devices.

```mermaid
graph TD
    PPC["PowerPC Emulation"] <-->|"IPC Communication"| IOS["IOS Emulation System"]
    IOS --> Kernel["IOS::HLE::Kernel"]
    Kernel --> EmulationKernel["IOS::HLE::EmulationKernel"]
    EmulationKernel --> Devices["IOS::HLE::EmulationDevice"]
    EmulationKernel --> IPC["IPC Handling (InitIPC)"]
    EmulationKernel --> Memory["Memory Management (SetupMemory)"]
    
    Devices --> FS["FS Device (FileSystemProxy)"]
    Devices --> ES["ES Device (ESDevice)"]
    Devices --> DI["DI Device (DIDevice)"]
    Devices --> Net["Network (NetIPTopDevice)"]
    Devices --> USB["USB (BluetoothRealDevice/BluetoothEmuDevice)"]
    
    ES --> ESCore["IOS::HLE::ESCore"]
    ES --> IOSC["IOS::HLE::IOSC (Cryptography)"]
```

Sources: [Source/Core/Core/IOS/IOS.h:119-149](), [Source/Core/Core/IOS/IOS.cpp:106-185](), [Source/Core/Core/IOS/ES/ES.h:46-54]()

## Kernel and EmulationKernel

The IOS emulation is built around the `Kernel` and `EmulationKernel` classes. The `Kernel` represents the base IOS kernel functionality, while `EmulationKernel` extends it to handle the actual emulation process.

```mermaid
classDiagram
    class Kernel {
        +GetFS() 
        +GetFSCore() 
        +GetESCore() 
        +GetVersion() 
        +GetIOSC() 
    }
    
    class EmulationKernel {
        +GetDeviceByName() 
        +GetDeviceByFileDescriptor() 
        +HandleIPCEvent() 
        +EnqueueIPCRequest() 
        +EnqueueIPCReply() 
        +BootstrapPPC() 
        +BootIOS() 
        +InitIPC() 
    }
    
    Kernel <|-- EmulationKernel
```

The kernel manages device emulation, IPC communication between PowerPC and IOS, and memory allocation for IOS. When a Wii title is launched, the appropriate IOS version is loaded based on the title's requirements.

| Method | Purpose |
|--------|---------|
| `GetFS()` | Returns the file system handle [Source/Core/Core/IOS/IOS.h:126-126]() |
| `GetESCore()` | Returns the ES (content management) core [Source/Core/Core/IOS/IOS.h:128-128]() |
| `GetVersion()` | Returns the current IOS version number [Source/Core/Core/IOS/IOS.h:130-130]() |
| `GetIOSC()` | Returns the cryptography component [Source/Core/Core/IOS/IOS.h:131-131]() |
| `BootIOS()` | Loads and initializes a specific IOS version [Source/Core/Core/IOS/IOS.cpp:307-334]() |
| `BootstrapPPC()` | Starts the PowerPC with a title [Source/Core/Core/IOS/IOS.cpp:406-448]() |
| `InitIPC()` | Initializes IPC communication [Source/Core/Core/IOS/IOS.cpp:280-301]() |

Sources: [Source/Core/Core/IOS/IOS.h:121-149](), [Source/Core/Core/IOS/IOS.cpp:280-301](), [Source/Core/Core/IOS/IOS.cpp:307-334]()

## IPC System

The Inter-Process Communication (IPC) system allows the PowerPC applications to communicate with IOS services. When the PowerPC needs a service, it sends an IPC request to the IOS kernel via mailbox registers.

```mermaid
sequenceDiagram
    participant PPC as "PowerPC"
    participant EMK as "EmulationKernel"
    participant Dev as "EmulationDevice"
    
    PPC->>EMK: "EnqueueIPCRequest(request)"
    EMK->>EMK: "ExecuteIPCCommand(address)"
    EMK->>EMK: "HandleIPCCommand(request)" 
    EMK->>Dev: "Device::Open/Read/IOCtl/etc."
    Dev-->>EMK: "IPCReply"
    EMK-->>PPC: "Reply via mailbox"
```

The IPC system supports several command types defined in `Source/Core/Core/IOS/IOS.h`:

| Command | Purpose |
|---------|---------|
| IPC_CMD_OPEN | Opens a device [Source/Core/Core/IOS/IOS.h:92-92]() |
| IPC_CMD_CLOSE | Closes a device [Source/Core/Core/IOS/IOS.h:93-93]() |
| IPC_CMD_READ | Reads data from a device [Source/Core/Core/IOS/IOS.h:94-94]() |
| IPC_CMD_WRITE | Writes data to a device [Source/Core/Core/IOS/IOS.h:95-95]() |
| IPC_CMD_SEEK | Changes position in a device [Source/Core/Core/IOS/IOS.h:96-96]() |
| IPC_CMD_IOCTL | Performs a device-specific control operation [Source/Core/Core/IOS/IOS.h:97-97]() |
| IPC_CMD_IOCTLV | Performs a control operation with vector data [Source/Core/Core/IOS/IOS.h:98-98]() |

Sources: [Source/Core/Core/IOS/IOS.h:91-102](), [Source/Core/Core/IOS/IOS.cpp:726-766](), [Source/Core/Core/IOS/IOS.cpp:168-204]()

## ES (External Storage) Subsystem

ES is responsible for title management, including installing, verifying, and launching titles. It consists of `ESDevice` (IPC handler) and `ESCore` (logic).

```mermaid
classDiagram
    class ESDevice {
        +LaunchTitle(ios_id, hang_ppc)
        +FinishInit()
        +ImportTicket(request)
    }
    
    class ESCore {
        +ImportTicket(ticket_bytes, cert_chain)
        +ImportTmd(context, tmd_bytes)
        +ImportContentBegin(context, title_id, content_id)
        +DeleteTitle(title_id)
    }
    
    class TMDReader {
        +GetTitleId()
        +GetIOSId()
        +GetNumContents()
        +GetContent(index, content)
    }
    
    class TicketReader {
        +GetTitleId()
        +GetTitleKey(iosc)
    }
    
    ESDevice --> ESCore
    ESCore --> TMDReader
    ESCore --> TicketReader
```

`ESCore` manages title installation into `/title`, `/ticket`, and `/import` directories [Source/Core/Core/IOS/ES/ES.cpp:49-59](). During boot, it ensures standard directories exist and finishes stale imports [Source/Core/Core/IOS/ES/ES.cpp:87-107]().

Sources: [Source/Core/Core/IOS/ES/ES.h:46-188](), [Source/Core/Core/IOS/ES/ES.cpp:112-126](), [Source/Core/Core/IOS/ES/TitleManagement.cpp:53-94]()

## Title Management and Security

IOS enforces security through signed blobs. The `SignedBlobReader` base class handles RSA/ECC signature extraction [Source/Core/Core/IOS/ES/Formats.cpp:138-166]().

1. **TMD (Title Metadata)**: Contains content hashes [Source/Core/Core/IOS/ES/Formats.h:65-88]().
2. **Ticket**: Contains the encrypted title key [Source/Core/Core/IOS/ES/Formats.h:131-152]().
3. **Content**: Individual data files, often shared in `/shared1` or `/shared2` [Source/Core/Core/IOS/ES/ES.cpp:53-54]().

`ESCore::ImportTicket` unpersonalizes tickets if necessary by checking the `DeviceId` against the console's ID [Source/Core/Core/IOS/ES/TitleManagement.cpp:61-78]().

Sources: [Source/Core/Core/IOS/ES/Formats.h:31-340](), [Source/Core/Core/IOS/ES/Formats.cpp:77-124](), [Source/Core/Core/IOS/ES/TitleManagement.cpp:53-94]()

## Network Services

Dolphin emulates Wii networking via `NetIPTopDevice` and `WiiSockMan`.

### Socket Emulation
The `WiiSockMan` class translates native OS socket errors to Wii-specific `SO_` error codes (e.g., `SO_EISCONN`, `SO_EAGAIN`) [Source/Core/Core/IOS/Network/Socket.cpp:47-86](). `WiiSocket` handles asynchronous operations by maintaining a list of `pending_sockops` [Source/Core/Core/IOS/Network/Socket.cpp:181-208]().

### WiiConnect24 (WC24)
`NetKDRequestDevice` emulates the `/dev/net/kd/request` device used for WiiConnect24 mail and background downloads. It includes a `SchedulerTimer` that periodically checks for new tasks [Source/Core/Core/IOS/Network/KD/NetKDRequest.cpp:208-238](). It also implements the `NWC24MakeUserID` algorithm to generate Wii Friend Codes from the Hollywood ID [Source/Core/Core/IOS/Network/KD/NetKDRequest.cpp:88-151]().

Sources: [Source/Core/Core/IOS/Network/Socket.cpp:88-127](), [Source/Core/Core/IOS/Network/IP/Top.cpp:69-79](), [Source/Core/Core/IOS/Network/KD/NetKDRequest.cpp:154-206]()

## USB and Bluetooth Emulation

Dolphin supports two modes for Bluetooth emulation:
1. **Emulated (`BluetoothEmuDevice`)**: Uses `WiimoteDevice` to simulate HID reports. It patches the `BT.DINF` section in `SYSCONF` to register emulated remotes [Source/Core/Core/IOS/USB/Bluetooth/BTEmu.cpp:41-78]().
2. **Passthrough (`BluetoothRealDevice`)**: Communicates directly with a real USB Bluetooth adapter via LibUSB. It handles HCI commands like `HCI_CMD_SNIFF_MODE` and manages link keys [Source/Core/Core/IOS/USB/Bluetooth/BTReal.cpp:67-120]().

Sources: [Source/Core/Core/IOS/USB/Bluetooth/BTEmu.cpp:38-78](), [Source/Core/Core/IOS/USB/Bluetooth/BTReal.cpp:34-65]()

## MIOS for GameCube Compatibility

When running GameCube games, the Wii reloads into MIOS. Dolphin handles this in `MIOS.cpp`.

```mermaid
graph TD
    SystemMenu["System Menu"] -->|"Detects GC Disc"| BC["BC (Title 1-100)"]
    BC -->|"Reload"| MIOS["MIOS (Title 1-101)"]
    MIOS -->|"Load"| GCGame["GameCube Game"]
    
    subgraph "Dolphin Implementation"
        LaunchBC["ESDevice::LaunchTitle"] -->|"Identify MIOS"| MIOSLogic["MIOS::Boot"]
        MIOSLogic -->|"Reset HW"| ReinitHardware["Memory::ReinitForGameCube"]
    end
```

The MIOS transition reinitializes memory values for GameCube mode, ensuring `ADDR_BOOT_FLAG` is set appropriately [Source/Core/Core/IOS/IOS.cpp:98-101]().

Sources: [Source/Core/Core/IOS/MIOS.cpp:31-54](), [Source/Core/Core/IOS/IOS.cpp:144-172]()

## Memory Management

`IOS::HLE::SetupMemory` configures the low memory area (0x0000-0x3FFF) with values specific to the IOS version being loaded [Source/Core/Core/IOS/IOS.cpp:104-140]().

| Address | Description |
|---------|-------------|
| `ADDR_IOS_VERSION` | Current IOS version (e.g., 58) [Source/Core/Core/IOS/IOS.cpp:91]() |
| `ADDR_MEM1_ARENA_END` | End of MEM1 for PPC [Source/Core/Core/IOS/IOS.cpp:79]() |
| `ADDR_IPC_BUFFER_BEGIN`| Start of the IPC communication buffer [Source/Core/Core/IOS/IOS.cpp:87]() |
| `ADDR_BOOT_FLAG` | System boot state flag [Source/Core/Core/IOS/IOS.cpp:98]() |

Sources: [Source/Core/Core/IOS/IOS.cpp:104-185](), [Source/Core/Core/IOS/IOS.cpp:70-102]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/jni/AchievementAdapter.cpp
- Source/Android/jni/MainAndroid.cpp
- Source/Core/Core/Host.h
- Source/Core/DolphinNoGUI/MainNoGUI.cpp
- Source/Core/DolphinQt/CMakeLists.txt
- Source/Core/DolphinQt/DolphinQt.vcxproj
- Source/Core/DolphinQt/Host.cpp
- Source/Core/DolphinQt/Host.h
- Source/Core/DolphinQt/Main.cpp
- Source/Core/DolphinQt/MainWindow.cpp
- Source/Core/DolphinQt/MainWindow.h
- Source/Core/DolphinQt/MenuBar.cpp
- Source/Core/DolphinQt/MenuBar.h
- Source/Core/DolphinQt/Settings.cpp
- Source/Core/DolphinQt/Settings.h
- Source/Core/DolphinQt/Settings/InterfacePane.cpp
- Source/Core/DolphinQt/Settings/InterfacePane.h
- Source/Core/DolphinTool/ToolHeadlessPlatform.cpp
- Source/DSPTool/StubHost.cpp
- Source/UnitTests/StubHost.cpp

</details>



This page documents Dolphin Emulator's user interface architecture, covering its various UI implementations, component structure, and how the UI interacts with the emulation core. For information about specific UI components like the graphics configuration window or controller settings, see their respective wiki pages.

## Overview

Dolphin provides user interface implementations for desktop and mobile platforms. The primary implementations are:

| Platform | Implementation | Key Technologies |
|----------|---------------|------------------|
| Desktop (Windows/macOS/Linux) | Qt-based UI | Qt6 Widgets, C++ |
| Android | Native Android UI | Kotlin/Java Activities and Fragments, JNI |

Both implementations provide game list management, configuration interfaces, and rendering surfaces for the emulation core. The desktop UI includes additional debugging tools and advanced configuration options.

**Platform-Specific UI Architecture**

```mermaid
graph TD
    subgraph Desktop["Desktop Qt UI (Source/Core/DolphinQt)"]
        MainWindow["MainWindow"]
        MenuBar["MenuBar"]
        ToolBar["ToolBar"]
        GameList["GameList"]
        RenderWidget["RenderWidget"]
        SettingsWindow["SettingsWindow"]
        DebugWidgets["Debug Widgets"]
    end
    
    subgraph Mobile["Android UI (Source/Android)"]
        MainActivity["MainActivity"]
        SettingsActivity["SettingsActivity"]
        EmulationActivity["EmulationActivity"]
        NativeLibrary["NativeLibrary (JNI)"]
    end
    
    subgraph Core["Emulation Core"]
        CoreSystem["Core::System"]
        Host["Host Interface (Core/Host.h)"]
    end
    
    MainWindow --> Host
    MainActivity --> NativeLibrary
    NativeLibrary --> Host
    Host --> CoreSystem
```

Sources:
- [Source/Core/DolphinQt/MainWindow.h:82-294]()
- [Source/Core/DolphinQt/MainWindow.cpp:1-214]()
- [Source/Core/DolphinQt/CMakeLists.txt:1-24]()
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/app/src/main/res/values/strings.xml:1-50]()

## Qt UI Architecture (Desktop)

The desktop UI is built using Qt and follows an object-oriented architecture where the `MainWindow` class is the central component that creates and manages other UI elements.

### Main Components

The `MainWindow` class (defined in [Source/Core/DolphinQt/MainWindow.h:82-294]()) serves as the primary container for all desktop UI components. It manages navigation, content display, and various utility windows.

**Core UI Components**

```mermaid
graph TD
    MW["MainWindow (DolphinQt/MainWindow.h)"]
    
    subgraph Navigation["Navigation Components"]
        MB["m_menu_bar (MenuBar*)"]
        TB["m_tool_bar (ToolBar*)"]
        SB["m_search_bar (SearchBar*)"]
    end
    
    subgraph Content["Content Display"]
        Stack["m_stack (QStackedWidget*)"]
        GL["m_game_list (GameList*)"]
        RW["m_render_widget (RenderWidget*)"]
    end
    
    subgraph Settings["Settings Windows"]
        SW["m_settings_window (SettingsWindow*)"]
        HW["m_hotkey_window (MappingWindow*)"]
        FW["m_freelook_window (FreeLookWindow*)"]
    end
    
    subgraph Debug["Debug Widgets (Dockable)"]
        LW["m_log_widget (LogWidget*)"]
        CW["m_code_widget (CodeWidget*)"]
        MW2["m_memory_widget (MemoryWidget*)"]
        JW["m_jit_widget (JITWidget*)"]
        RG["m_register_widget (RegisterWidget*)"]
        TW["m_thread_widget (ThreadWidget*)"]
        WW["m_watch_widget (WatchWidget*)"]
        BW["m_breakpoint_widget (BreakpointWidget*)"]
        NW["m_network_widget (NetworkWidget*)"]
        AW["m_assembler_widget (AssemblerWidget*)"]
    end
    
    MW --> MB
    MW --> TB
    MW --> SB
    MW --> Stack
    MW --> GL
    MW --> RW
    MW --> SW
    MW --> HW
    MW --> FW
    MW --> LW
    MW --> CW
    MW --> MW2
    MW --> JW
    MW --> RG
    MW --> TW
    MW --> WW
    MW --> BW
    MW --> NW
    MW --> AW
```

The main content area uses `m_stack` (QStackedWidget) to switch between the game list view and the render widget during emulation. Debug widgets are implemented as dockable Qt widgets that can be arranged by the user when "Debug Mode" is enabled.

For details, see [Qt Desktop UI](#5.1).

Sources:
- [Source/Core/DolphinQt/MainWindow.h:239-294]()
- [Source/Core/DolphinQt/MainWindow.cpp:161-203]()
- [Source/Core/DolphinQt/MainWindow.cpp:137-151]()

### Initialization Flow

The application entry point is in `Source/Core/DolphinQt/Main.cpp`, which initializes the `QApplication`, handles command-line arguments, and instantiates `MainWindow`.

```mermaid
sequenceDiagram
    participant Main as Main.cpp
    participant MW as MainWindow
    participant UI as UI Components
    participant Core as Core::System
    
    Main->>MW: Create MainWindow(system, ...)
    MW->>UI: CreateComponents()
    MW->>UI: ConnectMenuBar()
    MW->>UI: ConnectToolBar()
    MW->>UI: ConnectRenderWidget()
    MW->>UI: ConnectGameList()
    MW->>UI: ConnectHotkeys()
    MW->>MW: InitControllers()
    MW->>MW: InitCoreCallbacks()
    MW->>Core: Register callbacks
    MW->>MW: Restore state from settings
```

Sources:
- [Source/Core/DolphinQt/Main.cpp:120-214]()
- [Source/Core/DolphinQt/MainWindow.cpp:137-151]()

### MenuBar and Action Flow

The `MenuBar` class (defined in [Source/Core/DolphinQt/MenuBar.h:74-217]()) defines the application menus. Menu items are added during initialization in methods like `AddFileMenu()`, `AddEmulationMenu()`, and `AddToolsMenu()`.

| Menu Action | Signal / Action | MainWindow Slot / Logic |
|-------------|-----------------|-------------------------|
| File → Open | `MenuBar::Open` | `MainWindow::Open()` |
| Emulation → Play | `m_play_action` | `MainWindow::Play()` |
| Emulation → Stop | `m_stop_action` | `MainWindow::RequestStop()` |
| Options → Configure | `MenuBar::Configure` | `MainWindow::ShowSettingsWindow()` |
| Tools → FIFO Player | `MenuBar::ShowFIFOPlayer` | `MainWindow::ShowFIFOPlayer()` |

Sources:
- [Source/Core/DolphinQt/MenuBar.cpp:83-109]()
- [Source/Core/DolphinQt/MenuBar.cpp:111-170]()
- [Source/Core/DolphinQt/MainWindow.h:103-128]()

## Android UI Architecture

The Android UI is implemented using native Android components (Activities, Fragments) written in Kotlin/Java. It communicates with the C++ emulation core through JNI (Java Native Interface) via the `NativeLibrary` class.

**Android UI Component Structure**

```mermaid
graph TD
    subgraph Resources["Android Resources"]
        StringsXML["strings.xml\n(UI text strings)"]
        ArraysXML["arrays.xml\n(Setting options)"]
    end
    
    subgraph Activities["Android Activities"]
        MainActivity["MainActivity\n(Game list)"]
        EmulationActivity["EmulationActivity\n(Game rendering)"]
        SettingsActivity["SettingsActivity\n(Configuration)"]
    end
    
    subgraph Fragments["Settings Fragments"]
        SettingsFragment["SettingsFragment"]
        SettingsFragmentPresenter["SettingsFragmentPresenter"]
    end
    
    subgraph Native["Native Layer"]
        MainAndroid["MainAndroid.cpp\n(JNI implementation)"]
        AndroidHost["Android Host"]
        CoreSystem["Core::System"]
    end
    
    StringsXML --> Activities
    ArraysXML --> SettingsFragment
    MainActivity --> EmulationActivity
    SettingsActivity --> SettingsFragment
    SettingsFragment --> SettingsFragmentPresenter
    SettingsFragmentPresenter --> MainAndroid
    MainAndroid --> AndroidHost
    AndroidHost --> CoreSystem
```

For details, see [Android UI](#5.2).

Sources:
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/app/src/main/res/values/strings.xml:1-100]()
- [Source/Android/app/src/main/res/values/arrays.xml:1-206]()
- [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:41-100]()

## Settings and Configuration UI

Both platforms provide comprehensive configuration interfaces for emulation settings, graphics options, and controller mapping.

### Qt Desktop Settings

The desktop UI uses a `SettingsWindow` class that contains multiple panes for different configuration categories. The `InterfacePane` class provides UI-specific settings like language and theme.

**Settings Storage**

The Qt UI uses two storage mechanisms:

| Storage Type | Class | Purpose | Storage Location |
|-------------|-------|---------|------------------|
| UI Settings | `QSettings` | Window geometry, visibility states | `Qt.ini` |
| Core Settings | `Config::Info` | Emulation configuration | Various INI files |

The `Settings` singleton class (defined in [Source/Core/DolphinQt/Settings.h:48-189]()) manages these and provides signals for configuration changes.

Sources:
- [Source/Core/DolphinQt/Settings.cpp:111-117]()
- [Source/Core/DolphinQt/Settings/InterfacePane.cpp:88-113]()
- [Source/Core/DolphinQt/Config/SettingsWindow.cpp:1-258]()

### Qt Theme System

The desktop UI supports multiple visual themes through the `Settings::StyleType` enum. The `ApplyStyle()` method in the `Settings` class handles theme application by modifying the `QApplication` palette and style.

| StyleType | Implementation |
|-----------|----------------|
| `FusionLight` | Custom QPalette with light colors |
| `FusionDark` | Custom QPalette with dark colors |
| `User` | Custom stylesheet loaded from `User/Styles/` |

Sources:
- [Source/Core/DolphinQt/Settings.h:63-82]()
- [Source/Core/DolphinQt/Settings.cpp:158-203]()

### Android Settings System

Android settings are organized into categories managed by `SettingsFragmentPresenter`. It maps UI actions to the native configuration system using various setting models (e.g., `BooleanSetting`, `StringSetting`).

Sources:
- [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:102-170]()
- [Source/Android/app/src/main/res/values/arrays.xml:196-208]()

## Controller Configuration UI

Both platforms provide interfaces for configuring input devices, abstracting the underlying `ControllerInterface`.

### Desktop Controller Configuration

The desktop UI provides a comprehensive controller configuration system through the `MappingWindow` class and related widgets like `GamecubeControllersWidget`.

**GameCube Controller Configuration**

```mermaid
graph TD
    subgraph GCWidget["GamecubeControllersWidget (DolphinQt/Config)"]
        GCBoxes["m_gc_controller_boxes[4]\n(QComboBox*)"]
        GCButtons["m_gc_buttons[4]\n(QPushButton*)"]
    end
    
    subgraph Mapping["Mapping System"]
        MW["MappingWindow"]
        GCEmu["GCPadEmu"]
    end
    
    GCWidget --> GCButtons
    GCButtons --> MW
    MW --> GCEmu
```

Sources:
- [Source/Core/DolphinQt/Config/GamecubeControllersWidget.cpp:32-73]()
- [Source/Core/DolphinQt/Config/Mapping/GCPadEmu.cpp:14-48]()

## UI-Core Communication Flow

The communication between the UI and the emulation core follows a bidirectional pattern mediated by the `Host` interface.

```mermaid
sequenceDiagram
    participant UI as User Interface (Qt/Android)
    participant Host as Host Interface (Core/Host.h)
    participant Core as Emulation Core (Core/Core.h)
    
    UI->>Core: Core::SetState / Core::Stop
    Core->>Host: Host_UpdateTitle / Host_Message
    Host->>UI: Update UI elements / Signal dispatcher
```

Sources:
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/jni/MainAndroid.cpp:238-257]()
- [Source/Core/DolphinQt/Settings.cpp:50-58]()

---

# Page: Qt Desktop UI

# Qt Desktop UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/input/model/InputDetector.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/input/model/MappingCommon.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/input/ui/MotionAlertDialog.kt
- Source/Android/jni/Input/InputDetector.cpp
- Source/Android/jni/MainAndroid.cpp
- Source/Core/AudioCommon/Enums.h
- Source/Core/Core/CheatGeneration.cpp
- Source/Core/Core/CheatGeneration.h
- Source/Core/Core/CheatSearch.cpp
- Source/Core/Core/CheatSearch.h
- Source/Core/Core/Config/SYSCONFSettings.cpp
- Source/Core/Core/Config/SYSCONFSettings.h
- Source/Core/Core/Debugger/BranchWatch.cpp
- Source/Core/Core/Debugger/BranchWatch.h
- Source/Core/Core/HW/WiimoteEmu/Dynamics.cpp
- Source/Core/Core/HW/WiimoteEmu/Dynamics.h
- Source/Core/Core/Host.h
- Source/Core/Core/PowerPC/BreakPoints.cpp
- Source/Core/Core/PowerPC/BreakPoints.h
- Source/Core/Core/TitleDatabase.cpp
- Source/Core/Core/TitleDatabase.h
- Source/Core/DiscIO/Enums.cpp
- Source/Core/DiscIO/Enums.h
- Source/Core/DiscIO/MultithreadedCompressor.h
- Source/Core/DolphinNoGUI/MainNoGUI.cpp
- Source/Core/DolphinQt/CMakeLists.txt
- Source/Core/DolphinQt/CheatSearchFactoryWidget.cpp
- Source/Core/DolphinQt/CheatSearchFactoryWidget.h
- Source/Core/DolphinQt/CheatSearchWidget.cpp
- Source/Core/DolphinQt/CheatSearchWidget.h
- Source/Core/DolphinQt/CheatsManager.cpp
- Source/Core/DolphinQt/CheatsManager.h
- Source/Core/DolphinQt/Config/ARCodeWidget.cpp
- Source/Core/DolphinQt/Config/ARCodeWidget.h
- Source/Core/DolphinQt/Config/GeckoCodeWidget.cpp
- Source/Core/DolphinQt/Config/GeckoCodeWidget.h
- Source/Core/DolphinQt/Config/Graphics/ColorCorrectionConfigWindow.cpp
- Source/Core/DolphinQt/Config/Graphics/ColorCorrectionConfigWindow.h
- Source/Core/DolphinQt/Config/InfoWidget.cpp
- Source/Core/DolphinQt/Config/InfoWidget.h
- Source/Core/DolphinQt/Config/Mapping/MappingButton.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingButton.h
- Source/Core/DolphinQt/Config/Mapping/MappingCommon.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingCommon.h
- Source/Core/DolphinQt/Config/Mapping/MappingIndicator.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingIndicator.h
- Source/Core/DolphinQt/Config/Mapping/MappingNumeric.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingNumeric.h
- Source/Core/DolphinQt/Config/Mapping/MappingWidget.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingWidget.h
- Source/Core/DolphinQt/Config/Mapping/MappingWindow.cpp
- Source/Core/DolphinQt/Config/Mapping/MappingWindow.h
- Source/Core/DolphinQt/Config/PropertiesDialog.cpp
- Source/Core/DolphinQt/Config/PropertiesDialog.h
- Source/Core/DolphinQt/Debugger/BranchWatchDialog.cpp
- Source/Core/DolphinQt/Debugger/BranchWatchDialog.h
- Source/Core/DolphinQt/Debugger/BranchWatchTableModel.cpp
- Source/Core/DolphinQt/Debugger/BranchWatchTableModel.h
- Source/Core/DolphinQt/Debugger/BreakpointWidget.cpp
- Source/Core/DolphinQt/Debugger/BreakpointWidget.h
- Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp
- Source/Core/DolphinQt/Debugger/CodeViewWidget.h
- Source/Core/DolphinQt/Debugger/CodeWidget.cpp
- Source/Core/DolphinQt/Debugger/CodeWidget.h
- Source/Core/DolphinQt/Debugger/JITWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryViewWidget.h
- Source/Core/DolphinQt/Debugger/MemoryWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryWidget.h
- Source/Core/DolphinQt/Debugger/RegisterWidget.cpp
- Source/Core/DolphinQt/Debugger/RegisterWidget.h
- Source/Core/DolphinQt/Debugger/WatchWidget.cpp
- Source/Core/DolphinQt/Debugger/WatchWidget.h
- Source/Core/DolphinQt/DolphinQt.vcxproj
- Source/Core/DolphinQt/GameList/GameList.cpp
- Source/Core/DolphinQt/GameList/GameList.h
- Source/Core/DolphinQt/GameList/GameListModel.cpp
- Source/Core/DolphinQt/GameList/GameListModel.h
- Source/Core/DolphinQt/GameList/GameTracker.cpp
- Source/Core/DolphinQt/GameList/GameTracker.h
- Source/Core/DolphinQt/GameList/GridProxyModel.cpp
- Source/Core/DolphinQt/GameList/GridProxyModel.h
- Source/Core/DolphinQt/GameList/ListProxyModel.cpp
- Source/Core/DolphinQt/Host.cpp
- Source/Core/DolphinQt/Host.h
- Source/Core/DolphinQt/Info.plist.in
- Source/Core/DolphinQt/Main.cpp
- Source/Core/DolphinQt/MainWindow.cpp
- Source/Core/DolphinQt/MainWindow.h
- Source/Core/DolphinQt/MenuBar.cpp
- Source/Core/DolphinQt/MenuBar.h
- Source/Core/DolphinQt/QtUtils/BlockUserInputFilter.cpp
- Source/Core/DolphinQt/QtUtils/BlockUserInputFilter.h
- Source/Core/DolphinQt/QtUtils/DoubleClickEventFilter.cpp
- Source/Core/DolphinQt/QtUtils/DoubleClickEventFilter.h
- Source/Core/DolphinQt/QtUtils/WindowActivationEventFilter.cpp
- Source/Core/DolphinQt/QtUtils/WindowActivationEventFilter.h
- Source/Core/DolphinQt/Settings.cpp
- Source/Core/DolphinQt/Settings.h
- Source/Core/DolphinQt/Settings/AdvancedPane.cpp
- Source/Core/DolphinQt/Settings/AdvancedPane.h
- Source/Core/DolphinQt/Settings/AudioPane.cpp
- Source/Core/DolphinQt/Settings/AudioPane.h
- Source/Core/DolphinQt/Settings/GeneralPane.cpp
- Source/Core/DolphinQt/Settings/GeneralPane.h
- Source/Core/DolphinQt/Settings/InterfacePane.cpp
- Source/Core/DolphinQt/Settings/InterfacePane.h
- Source/Core/DolphinQt/Settings/PathPane.cpp
- Source/Core/DolphinQt/Settings/PathPane.h
- Source/Core/DolphinQt/Settings/WiiPane.cpp
- Source/Core/DolphinQt/Settings/WiiPane.h
- Source/Core/DolphinQt/ToolBar.cpp
- Source/Core/DolphinTool/ToolHeadlessPlatform.cpp
- Source/Core/InputCommon/ControllerEmu/ControlGroup/AnalogStick.cpp
- Source/Core/InputCommon/ControllerEmu/ControlGroup/AnalogStick.h
- Source/Core/InputCommon/ControllerEmu/ControlGroup/Cursor.cpp
- Source/Core/InputCommon/ControllerEmu/ControlGroup/Cursor.h
- Source/Core/InputCommon/ControllerEmu/ControlGroup/Tilt.cpp
- Source/Core/InputCommon/ControllerEmu/ControlGroup/Tilt.h
- Source/Core/InputCommon/ControllerEmu/StickGate.cpp
- Source/Core/InputCommon/ControllerEmu/StickGate.h
- Source/Core/InputCommon/ControllerInterface/CoreDevice.cpp
- Source/Core/InputCommon/ControllerInterface/CoreDevice.h
- Source/Core/InputCommon/ControllerInterface/MappingCommon.cpp
- Source/Core/InputCommon/ControllerInterface/MappingCommon.h
- Source/Core/UICommon/GameFile.cpp
- Source/Core/UICommon/GameFile.h
- Source/Core/UICommon/GameFileCache.cpp
- Source/Core/UICommon/GameFileCache.h
- Source/DSPTool/StubHost.cpp
- Source/UnitTests/StubHost.cpp

</details>



The Qt UI is Dolphin's graphical user interface built with the Qt framework. This document details the architecture of the `MainWindow`, menu system, configuration management, and the various specialized windows used for debugging, TAS, and controller mapping.

## Architecture Overview

Dolphin's Qt UI follows a standard desktop application architecture where `MainWindow` serves as the central coordinator. The UI communicates with the emulation core via `Host` and `Core` callbacks, ensuring that the interface remains responsive while the emulation runs on separate threads.

### Main UI Components

```mermaid
graph TD
    subgraph "User Interface Layer (DolphinQt)"
        MainWindow["MainWindow"] -- "contains" --> MenuBar["MenuBar"]
        MainWindow -- "contains" --> ToolBar["ToolBar"]
        MainWindow -- "contains" --> Stack["QStackedWidget"]
        MainWindow -- "contains" --> RenderWidget["RenderWidget"]
        
        Stack -- "contains" --> GameList["GameList"]
        Stack -- "contains" --> SearchBar["SearchBar"]
        
        MainWindow -- "manages" --> Debugger["Debugging UI Components"]
        Debugger -- "includes" --> CodeWidget["CodeWidget"]
        Debugger -- "includes" --> MemoryWidget["MemoryWidget"]
        Debugger -- "includes" --> JITWidget["JITWidget"]
        
        MainWindow -- "manages" --> TAS["TAS Windows"]
        TAS -- "includes" --> GCTAS["GCTASInputWindow"]
        TAS -- "includes" --> WiiTAS["WiiTASInputWindow"]
    end
    
    subgraph "Core System"
        CoreSystem["Core::System"]
        Host["DolphinQt/Host"]
    end
    
    MainWindow -- "interfaces via" --> Host
    Host -- "notifies" --> CoreSystem
    MainWindow -- "owns" --> CoreSystem
```

Sources:
- [Source/Core/DolphinQt/MainWindow.h:82-279]()
- [Source/Core/DolphinQt/MainWindow.cpp:220-338]()
- [Source/Core/DolphinQt/Settings.h:48-93]()

### MainWindow Implementation

`MainWindow` acts as the primary container. It initializes the `Core::System` instance and manages the lifecycle of the emulation session.

*   **Component Creation**: `MainWindow::CreateComponents()` instantiates the `GameList`, `ToolBar`, `MenuBar`, and `SearchBar` [Source/Core/DolphinQt/MainWindow.cpp:452-522]().
*   **Emulation Lifecycle**: Methods like `Play()`, `Pause()`, and `RequestStop()` bridge UI actions to `Core` state transitions [Source/Core/DolphinQt/MainWindow.cpp:105-110]().
*   **Window System Info**: `GetWindowSystemInfo()` retrieves platform-specific handles (HWND on Windows, Surface on Wayland) required for the video backends to attach their render targets [Source/Core/DolphinQt/MainWindow.cpp:182-203]().

Sources:
- [Source/Core/DolphinQt/MainWindow.cpp:452-522]()
- [Source/Core/DolphinQt/MainWindow.cpp:182-203]()

## MenuBar and Actions

The `MenuBar` class manages the hierarchical menu system. It dynamically enables or disables actions based on the current emulation state (e.g., disabling "Eject Disc" when no game is running).

| Menu | Key Functions / Classes |
| :--- | :--- |
| **File** | `m_eject_disc`, `m_change_disc`, `Open()` [Source/Core/DolphinQt/MenuBar.cpp:117-118]() |
| **Emulation** | `m_play_action`, `m_pause_action`, `m_stop_action` [Source/Core/DolphinQt/MenuBar.cpp:120-126]() |
| **Movie** | TAS recording controls, Read-Only mode toggles [Source/Core/DolphinQt/MenuBar.cpp:138-149]() |
| **JIT** | `m_jit_clear_cache`, `m_jit_block_linking` (Debug mode only) [Source/Core/DolphinQt/MenuBar.cpp:151-162]() |
| **View** | Toggles for Debugger widgets (Code, Registers, Memory) [Source/Core/DolphinQt/MenuBar.cpp:187-195]() |

Sources:
- [Source/Core/DolphinQt/MenuBar.cpp:83-207]()
- [Source/Core/DolphinQt/MenuBar.h:74-293]()

## Configuration and Settings

Settings management is split between the `Settings` singleton (for UI-specific preferences) and the `SettingsWindow` (for emulation/hardware configuration).

### Settings Management

The `Settings` class wraps `QSettings` and monitors `Config::AddConfigChangedCallback` to emit signals when the global configuration changes [Source/Core/DolphinQt/Settings.cpp:60-74]().

*   **Theming**: `ApplyStyle()` handles "Fusion", system, and custom CSS styles [Source/Core/DolphinQt/Settings.cpp:158-233]().
*   **InterfacePane**: Located in `SettingsWindow`, it allows users to change language, themes, and UI behavior (e.g., "Confirm on Stop") [Source/Core/DolphinQt/Settings/InterfacePane.cpp:115-165]().

Sources:
- [Source/Core/DolphinQt/Settings.cpp:60-74]()
- [Source/Core/DolphinQt/Settings/InterfacePane.cpp:115-165]()

## GameList Management

The `GameList` component uses a model-view architecture to display game metadata.

*   **Models**: `GameListModel` provides the data, while `ListProxyModel` and `GridProxyModel` handle sorting and filtering [Source/Core/DolphinQt/GameList/GameList.cpp:118-125]().
*   **Views**: Supports `GameListTableView` (List) and `GameListListView` (Grid) [Source/Core/DolphinQt/GameList/GameList.cpp:77-113]().
*   **Metadata**: Relies on `GameTracker` to scan directories and `GameFile` to parse headers, banners, and region info [Source/Core/DolphinQt/GameList/GameTracker.cpp:20-50]().

Sources:
- [Source/Core/DolphinQt/GameList/GameList.cpp:118-150]()
- [Source/Core/UICommon/GameFile.h:20-100]()

## Debugging UI Components

Dolphin includes a comprehensive suite of debugging tools accessible via the "View" menu when "Enable Debugging" is checked.

### Memory View
The `MemoryViewWidget` provides a hex-editor style view of emulated memory.
*   **Implementation**: Uses `MemoryViewTable` (inheriting `QTableWidget`) to render rows [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:65-98]().
*   **Interaction**: Supports direct editing of memory values, which triggers `AddressSpace::WriteU8` calls via the `CPUThreadGuard` [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:169-191]().

### Code and Register Widgets
*   **CodeWidget**: Displays disassembled PowerPC instructions [Source/Core/DolphinQt/Debugger/CodeWidget.cpp:20-100]().
*   **RegisterWidget**: Displays GPRs, FPRs, and system registers (SRR0, MSR, etc.) [Source/Core/DolphinQt/Debugger/RegisterWidget.cpp:15-80]().

Sources:
- [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:65-191]()
- [Source/Core/DolphinQt/Debugger/CodeWidget.cpp:20-100]()

## Controller Configuration

The `MappingWindow` and its associated widgets allow users to map physical inputs to emulated GameCube and Wii controllers.

```mermaid
graph LR
    subgraph "Input Mapping Logic"
        MappingWindow["MappingWindow"] -- "manages" --> MappingWidget["MappingWidget"]
        MappingWidget -- "contains" --> MappingButton["MappingButton"]
        MappingWidget -- "contains" --> MappingIndicator["MappingIndicator"]
    end
    
    subgraph "Input System"
        ControllerEmu["ControllerEmu::Control"]
        ControllerInterface["ControllerInterface"]
    end
    
    MappingButton -- "configures" --> ControllerEmu
    MappingIndicator -- "polls state from" --> ControllerEmu
    ControllerEmu -- "reads from" --> ControllerInterface
```

*   **MappingIndicator**: Provides visual feedback for sticks and triggers (e.g., `StickIndicator`, `ButtonIndicator`) [Source/Core/DolphinQt/Config/Mapping/MappingIndicator.cpp:134-163]().
*   **MappingButton**: Handles the "waiting for input" state and updates the underlying `ControlReference` [Source/Core/DolphinQt/Config/Mapping/MappingButton.cpp:20-60]().

Sources:
- [Source/Core/DolphinQt/Config/Mapping/MappingIndicator.cpp:134-163]()
- [Source/Core/DolphinQt/Config/Mapping/MappingWindow.cpp:30-150]()

## TAS Input Windows

Tool-Assisted Speedrun (TAS) windows provide frame-perfect input control for GameCube, Wii, and GBA controllers.

*   **Classes**: `GCTASInputWindow`, `WiiTASInputWindow`, and `GBATASInputWindow` [Source/Core/DolphinQt/MainWindow.h:36-57]().
*   **Data Flow**: These windows bypass the standard `ControllerInterface` during playback/recording to inject inputs directly into the `Movie` system [Source/Core/DolphinQt/MainWindow.cpp:215-217]().

Sources:
- [Source/Core/DolphinQt/MainWindow.h:36-57]()
- [Source/Core/DolphinQt/MainWindow.cpp:215-217]()

---

# Page: Android UI

# Android UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/app/build.gradle.kts
- Source/Android/app/proguard-rules.pro
- Source/Android/app/src/main/AndroidManifest.xml
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/utils/ContentHandler.java
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/utils/FileBrowserHelper.java
- Source/Android/app/src/main/res/layout-ldrtl/list_item_cheat.xml
- Source/Android/app/src/main/res/layout/activity_emulation.xml
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/layout/fragment_cheat_warning.xml
- Source/Android/app/src/main/res/layout/fragment_ingame_menu.xml
- Source/Android/app/src/main/res/layout/list_item_cheat.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/app/src/main/res/values/styles.xml
- Source/Android/benchmark/build.gradle.kts
- Source/Android/build.gradle.kts
- Source/Android/gradle.properties
- Source/Android/gradle/libs.versions.toml
- Source/Android/gradle/wrapper/gradle-wrapper.jar
- Source/Android/gradle/wrapper/gradle-wrapper.properties
- Source/Android/gradlew
- Source/Android/gradlew.bat
- Source/Android/jni/AchievementAdapter.cpp
- Source/Android/jni/AndroidCommon/AndroidCommon.cpp
- Source/Android/jni/AndroidCommon/AndroidCommon.h
- Source/Android/jni/AndroidCommon/IDCache.cpp
- Source/Android/jni/AndroidCommon/IDCache.h
- Source/Android/jni/CMakeLists.txt
- Source/Android/jni/Config/PostProcessing.cpp
- Source/Android/jni/GameList/GameFile.cpp
- Source/Android/jni/GameList/GameFileCache.cpp

</details>



This page documents the Android-specific user interface implementation for Dolphin Emulator. The Android UI is built using Kotlin/Java and communicates with the native C++ emulation core through JNI. The architecture emphasizes a clean separation between UI components, configuration management, and the emulation core. For the desktop UI, see page 5.1.

## Architecture Overview

The Android UI consists of Activities and Fragments that manage user interaction, with a configuration layer that wraps native settings through `AdHocSetting` classes:

```mermaid
graph TD
    subgraph "UI_Layer"
        MainActivity["MainActivity"]
        EmulationActivity["EmulationActivity"]
        SettingsActivity["SettingsActivity"]
        SettingsFragment["SettingsFragment"]
    end
    
    subgraph "Settings_Model"
        Settings["Settings"]
        AdHocBooleanSetting["AdHocBooleanSetting"]
        AdHocStringSetting["AdHocStringSetting"]
        AdHocIntSetting["AdHocIntSetting"]
        AdHocFloatSetting["AdHocFloatSetting"]
    end
    
    subgraph "JNI_Bridge"
        NativeLibrary["NativeLibrary"]
        NativeConfig["NativeConfig"]
        MainAndroid["MainAndroid.cpp"]
    end
    
    subgraph "Native_Config"
        ConfigLayer["Config::Layer"]
        ConfigInfo["Config::Info<T>"]
    end
    
    subgraph "Resources"
        StringsXml["strings.xml"]
        ArraysXml["arrays.xml"]
    end
    
    SettingsFragment -->|"Displays"| Settings
    Settings -->|"Contains"| AdHocBooleanSetting
    Settings -->|"Contains"| AdHocStringSetting
    Settings -->|"Contains"| AdHocIntSetting
    Settings -->|"Contains"| AdHocFloatSetting
    
    AdHocBooleanSetting -->|"Calls"| NativeConfig
    AdHocStringSetting -->|"Calls"| NativeConfig
    NativeConfig -->|"JNI"| ConfigLayer
    ConfigLayer -->|"Reads/Writes"| ConfigInfo
    
    SettingsFragment -->|"Uses text from"| StringsXml
    SettingsFragment -->|"Uses options from"| ArraysXml
    
    EmulationActivity -->|"Calls"| NativeLibrary
    NativeLibrary -->|"JNI"| MainAndroid
```

Sources: [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AdHocBooleanSetting.kt:1-36](), [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AdHocStringSetting.kt:1-36]()

## Key Activities and Components

### MainActivity

The entry point activity that displays the game library. It is defined in the manifest as the main launcher activity [Source/Android/app/src/main/AndroidManifest.xml:55-66]().
- Shows GameCube and Wii game list.
- Provides menu access to settings and other features.
- Handles game selection and launching via `EmulationActivity`.

### EmulationActivity

The activity that hosts the emulation session [Source/Android/app/src/main/AndroidManifest.xml:95-98]().
- Manages the emulation lifecycle (start, pause, resume, stop).
- Provides the rendering surface for the emulated game.
- Hosts the `InputOverlay` for touch controls [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt:1-50]().
- Manages save states and screenshots via the in-game menu [Source/Android/app/src/main/res/layout/fragment_ingame_menu.xml:44-128]().

### Input Overlay System

The input overlay renders on-screen touch controls over the emulation surface:

```mermaid
graph TD
    InputOverlay["InputOverlay<br/>(View)"]
    
    subgraph "Drawable_Components"
        DrawableButton["InputOverlayDrawableButton"]
        DrawableDpad["InputOverlayDrawableDpad"]
    end
    
    InputOverlay -->|"Manages"| DrawableButton
    InputOverlay -->|"Manages"| DrawableDpad
    
    InputOverlay -->|"onTouchEvent()"| TouchHandling["Touch event handling"]
    TouchHandling -->|"Calls"| SetButtonState["NativeLibrary.onGamePadEvent()"]
```

Key overlay components:
- `InputOverlayDrawableButton`: Single button (A, B, Start, etc.) [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt:1-30]().
- `InputOverlay`: Manages the collection of touch controls and coordinates their rendering and input [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt:1-50]().

Sources: [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt:1-50](), [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt:1-30]()

## SettingsActivity and SettingsFragment Architecture

The Android settings UI uses a Fragment-based architecture that presents configuration options in a hierarchical structure.

### Settings Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant SettingsActivity
    participant SettingsFragment
    participant SettingsFragmentPresenter
    participant AdHocSetting
    participant NativeConfig
    
    User->>SettingsActivity: "Open Settings"
    SettingsActivity->>SettingsFragment: "Create fragment"
    SettingsFragment->>SettingsFragmentPresenter: "loadSettingsList()"
    SettingsFragmentPresenter->>SettingsFragment: "showSettingsList(sl)"
    
    User->>SettingsFragment: "Change setting value"
    SettingsFragment->>AdHocSetting: "setBoolean() / setString()"
    AdHocSetting->>NativeConfig: "NativeConfig.setBoolean()"
```

### SettingsFragment and Presenter

`SettingsFragment` manages the display of configuration options. It uses a `SettingsFragmentPresenter` to handle the logic of which settings to display based on the `MenuTag` [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:102-180]().

The presenter populates a list of `SettingsItem` objects, which include:
- `BooleanSetting`: Checkbox for on/off options [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt:7-12]().
- `StringSetting`: Text input [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt:1-20]().
- Submenus: Navigating to sections like Graphics, Audio, or GameCube [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:105-115]().

Sources: [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:41-180](), [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt:7-12]()

## AdHocSetting Wrappers

The Android UI uses `AdHocSetting` wrapper classes to bridge Kotlin/Java code with the native configuration system. These wrappers provide type-safe access to configuration values stored in the native `Config::Layer` system.

### AdHocBooleanSetting Implementation

Each `AdHocSetting` class requires parameters to identify the setting in the native configuration [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AdHocBooleanSetting.kt:7-12]():
- `file`: Configuration file name (e.g., "Dolphin", "GFX")
- `section`: Section within the configuration file
- `key`: Setting key name
- `defaultValue`: Default value

Example structure:
- `boolean` property: Reads value via JNI from the active layer.
- `setBoolean()` method: Writes value via JNI to the write layer.

Sources: [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AdHocBooleanSetting.kt:1-36](), [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AdHocStringSetting.kt:1-36]()

## Resource Organization

The Android UI relies heavily on XML resource files to store strings, configuration arrays, and other UI elements.

### strings.xml Structure

The `strings.xml` file contains the localized text for the application [Source/Android/app/src/main/res/values/strings.xml:1-5]().
- **Controller Names**: Labels for GC and Wii inputs [Source/Android/app/src/main/res/values/strings.xml:11-24]().
- **Settings Labels**: Names and descriptions for emulation features like "Dual Core" or "Enable Cheats" [Source/Android/app/src/main/res/values/strings.xml:72-76]().
- **UI Elements**: Text for menus, buttons, and dialogs [Source/Android/app/src/main/res/layout/fragment_ingame_menu.xml:44-128]().

Sources: [Source/Android/app/src/main/res/values/strings.xml:1-1329]()

### arrays.xml Structure

The `arrays.xml` file defines paired arrays for `ListPreference` items, mapping display strings to internal values [Source/Android/app/src/main/res/values/arrays.xml:1-4]().

| Array Category | Entries Array | Values Array | Purpose |
|----------------|---------------|--------------|---------|
| CPU Core (x86) | `emuCoresEntriesX86_64` | `emuCoresValuesX86_64` | CPU JIT/Interpreter selection [Source/Android/app/src/main/res/values/arrays.xml:19-28]() |
| CPU Core (ARM) | `emuCoresEntriesARM64` | `emuCoresValuesARM64` | ARM-specific JIT selection [Source/Android/app/src/main/res/values/arrays.xml:29-38]() |
| Video Backend | `videoBackendEntries` | `videoBackendValues` | Graphics API selection [Source/Android/app/src/main/res/values/arrays.xml:197-208]() |
| DSP Engine | `dspEngineEntriesX86_64` | `dspEngineValuesX86_64` | Audio HLE/LLE selection [Source/Android/app/src/main/res/values/arrays.xml:49-58]() |

Sources: [Source/Android/app/src/main/res/values/arrays.xml:1-762]()

## JNI Bridge and IDCache

Communication between Java and C++ is facilitated by the JNI bridge. The `IDCache` system caches JNI class, method, and field IDs at startup to improve performance [Source/Android/jni/AndroidCommon/IDCache.cpp:12-127]().

### IDCache Mapping

```mermaid
graph LR
    subgraph "Native_C++"
        IDCache["IDCache.cpp"]
        s_native_library_class["s_native_library_class"]
        s_display_toast_msg["s_display_toast_msg"]
    end
    
    subgraph "Java_Kotlin"
        NativeLibrary["NativeLibrary.java"]
        DisplayToast["displayToastMessage()"]
    end
    
    IDCache -->|"Caches"| NativeLibrary
    s_display_toast_msg -->|"Points to"| DisplayToast
```

Key cached elements include:
- `NativeLibrary` methods for UI updates (toasts, alerts, title changes) [Source/Android/jni/AndroidCommon/IDCache.cpp:14-19]().
- Input system classes (`Control`, `EmulatedController`, `NumericSetting`) [Source/Android/jni/AndroidCommon/IDCache.cpp:83-105]().
- Cheat system classes (`ARCheat`, `GeckoCheat`) [Source/Android/jni/AndroidCommon/IDCache.cpp:57-67]().

Sources: [Source/Android/jni/AndroidCommon/IDCache.cpp:1-127](), [Source/Android/jni/AndroidCommon/IDCache.h:1-128]()

---

# Page: Additional Features

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/AudioCommon/AlsaSoundStream.cpp
- Source/Core/AudioCommon/AlsaSoundStream.h
- Source/Core/AudioCommon/AudioCommon.cpp
- Source/Core/AudioCommon/AudioCommon.h
- Source/Core/AudioCommon/Mixer.cpp
- Source/Core/AudioCommon/Mixer.h
- Source/Core/AudioCommon/NullSoundStream.cpp
- Source/Core/AudioCommon/NullSoundStream.h
- Source/Core/AudioCommon/OpenALStream.cpp
- Source/Core/AudioCommon/OpenALStream.h
- Source/Core/AudioCommon/OpenSLESStream.cpp
- Source/Core/AudioCommon/OpenSLESStream.h
- Source/Core/AudioCommon/PulseAudioStream.cpp
- Source/Core/AudioCommon/PulseAudioStream.h
- Source/Core/AudioCommon/SoundStream.h
- Source/Core/AudioCommon/WaveFile.cpp
- Source/Core/AudioCommon/WaveFile.h
- Source/Core/Core/AchievementManager.cpp
- Source/Core/Core/AchievementManager.h
- Source/Core/Core/Config/AchievementSettings.cpp
- Source/Core/Core/Config/AchievementSettings.h
- Source/Core/Core/HW/AudioInterface.cpp
- Source/Core/Core/HW/AudioInterface.h
- Source/Core/DolphinQt/Achievements/AchievementBox.cpp
- Source/Core/DolphinQt/Achievements/AchievementBox.h
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.h
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.h
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.h
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.h
- Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp
- Source/Core/DolphinQt/Achievements/AchievementsWindow.h

</details>



This page documents supplementary features in Dolphin that enhance the core emulation experience, including achievements, audio pipelines, input management, and developer utilities.

## RetroAchievements Integration

Dolphin includes integration with RetroAchievements.org via the `AchievementManager` [Source/Core/Core/AchievementManager.h:61](). This system monitors game memory to trigger achievement unlocks, track leaderboards, and update rich presence status.

### Hardcore Mode Enforcement
Hardcore mode is a central feature of RetroAchievements that ensures an authentic experience by disabling emulator-specific advantages. When active, `AchievementManager::IsHardcoreModeActive()` [Source/Core/Core/AchievementManager.cpp:382-385]() enforces the following:
- **Save States**: Loading states is blocked; only saving is allowed.
- **Speed Controls**: Emulation speeds below 100% and frame advance are disabled.
- **Modifications**: Cheats, Action Replay codes, and Gecko codes are filtered unless they appear in the approved list [Source/Core/Core/AchievementManager.cpp:389-416]().

### Component Architecture

```mermaid
graph TD
    subgraph "Core Logic"
        AM["AchievementManager"] --> |"Uses"| RCC["rc_client (rcheevos)"]
        AM --> |"Validates"| APH["AchievementApprovedHash.h"]
    end

    subgraph "Memory & State"
        AM --> |"Read"| MEM["Memmap / MMU"]
        AM --> |"Sync"| CW["Config::AddConfigChangedCallback"]
    end

    subgraph "UI & Feedback"
        AM --> |"Notify"| OSD["OnScreenDisplay"]
        AM --> |"Data Source"| AW["AchievementsWindow"]
        AW --> AHW["AchievementHeaderWidget"]
        AW --> ASW["AchievementSettingsWidget"]
    end

    RCC --> |"API Calls"| RAS["RetroAchievements.org"]
```

Sources:
- [Source/Core/Core/AchievementManager.cpp:58-99]()
- [Source/Core/Core/AchievementManager.h:61-180]()
- [Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp:27-44]()

For details, see [RetroAchievements](#6.1).

## Audio Emulation

The audio subsystem handles the transformation of raw samples from the DSP (Digital Signal Processor) and AI (Audio Interface) into output for various backends.

### Audio Pipeline and Mixer
The `Mixer` class [Source/Core/AudioCommon/Mixer.h:18]() is responsible for combining multiple audio streams, including:
- **DMA Audio**: Standard game audio from RAM.
- **Streaming Audio (DTK)**: Audio streamed directly from the disc.
- **Peripheral Audio**: Sounds from Wiimote speakers or GBA link cables [Source/Core/AudioCommon/Mixer.cpp:163-178]().

### Backends
Dolphin supports multiple platform-specific backends through the `SoundStream` abstraction [Source/Core/AudioCommon/SoundStream.h]():
- **Cubeb**: Default cross-platform backend.
- **OpenAL**: High-performance backend with surround support [Source/Core/AudioCommon/OpenALStream.cpp:95-125]().
- **WASAPI/ALSA/PulseAudio**: Platform-specific backends for Windows and Linux [Source/Core/AudioCommon/AudioCommon.cpp:29-46]().

Sources:
- [Source/Core/AudioCommon/Mixer.cpp:36-60]()
- [Source/Core/AudioCommon/AudioCommon.cpp:48-69]()
- [Source/Core/Core/HW/AudioInterface.cpp:73-94]()

For details, see [Audio Emulation](#6.2).

## Input System

Dolphin's input system abstracts physical hardware into emulated GameCube Controllers and Wiimotes.

### Architecture Entities

```mermaid
classDiagram
    class ControllerInterface {
        <<Singleton>>
        +Initialize()
        +UpdateInput()
    }
    class ControllerEmu {
        +ParseExpression()
        +Update()
    }
    class GCPad {
        +GetState()
    }
    class Wiimote {
        +GetState()
    }

    ControllerInterface --> ControllerEmu : "Provides backends (SDL, DInput)"
    ControllerEmu --> GCPad : "Maps to"
    ControllerEmu --> Wiimote : "Maps to"
```

The system uses a `ControllerEmu` expression parser to allow complex mappings and calibration. It also supports "Passthrough" modes for real Wiimotes and GBA hardware.

For details, see [Input System](#6.3).

## Cheats, Patches, and HLE

Dolphin provides high-level emulation (HLE) for OS functions and a robust engine for game modifications.

- **HLE System**: Intercepts standard OS calls (like file I/O or threading) to execute native C++ code instead of emulated PowerPC instructions, significantly improving performance.
- **Cheat Engines**: Supports **Action Replay** and **Gecko** codes. The `PatchEngine` [Source/Core/Core/AchievementManager.cpp:35]() applies game-specific fixes at runtime.
- **FIFO Player**: A tool for capturing and replaying graphics command streams for debugging and performance analysis.

For details, see [Cheats, Patches, and HLE](#6.4).

## Debugging and Developer Tools

Dolphin includes a comprehensive suite of tools for reverse engineering and emulator development.

### Debugger UI
The Qt-based debugger provides:
- **Code View**: Disassembly of PowerPC instructions.
- **Memory View**: Real-time hex editor for emulated RAM.
- **Breakpoints**: Support for instruction and data breakpoints (watchpoints).

### Advanced Utilities
- **PPCSymbolDB**: Manages function names and symbols for games, supporting map files and automated signature scanning.
- **GDB Stub**: Allows remote debugging of games using standard GDB-compatible clients.
- **DolphinTool**: A command-line utility for disc image manipulation and verification.

For details, see [Debugging and Developer Tools](#6.5).

---

# Page: RetroAchievements

# RetroAchievements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Core/AchievementManager.cpp
- Source/Core/Core/AchievementManager.h
- Source/Core/Core/Config/AchievementSettings.cpp
- Source/Core/Core/Config/AchievementSettings.h
- Source/Core/DolphinQt/Achievements/AchievementBox.cpp
- Source/Core/DolphinQt/Achievements/AchievementBox.h
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.h
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.h
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.h
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.h
- Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp
- Source/Core/DolphinQt/Achievements/AchievementsWindow.h

</details>



## Overview

The RetroAchievements integration in Dolphin allows players to earn achievements and compete on leaderboards while playing GameCube and Wii games. This system interfaces with the `rcheevos` library to manage game state tracking, memory monitoring, and server communication with [RetroAchievements.org](https://retroachievements.org).

Key features include:
- **Hardcore Mode**: Enforces strict emulation settings (disabling cheats, state loading, and frame advance) to ensure competitive integrity.
- **Memory Monitoring**: Uses a peeker/verifier system to observe emulated RAM for achievement triggers.
- **Rich Presence**: Updates player status on the RetroAchievements website and Discord.
- **Approved Filtering**: Validates game patches and codes against a cryptographically signed list to prevent cheating in hardcore mode.

Sources:
- [Source/Core/Core/AchievementManager.h:61-181]()
- [Source/Core/Core/AchievementManager.cpp:64-98]()

## System Architecture

The system is centered around the `AchievementManager` singleton, which coordinates between the emulation core, the UI, and the external `rc_client` (from the `rcheevos` library).

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Dolphin Core"
        AM["AchievementManager (Singleton)"]
        MP["MemoryPeeker / MemoryVerifier"]
        PE["PatchEngine / Gecko / AR"]
    end

    subgraph "External Library (rcheevos)"
        RC["rc_client_t"]
        RH["rc_hash_filereader"]
    end

    subgraph "User Interface (Qt)"
        AW["AchievementsWindow"]
        AHW["AchievementHeaderWidget"]
        ASW["AchievementSettingsWidget"]
    end

    AM -->|"Initializes"| RC
    AM -->|"Registers"| MP
    RC -->|"Calls"| MP
    AM -->|"Filters"| PE
    AW -->|"Observes"| AM
    AM -->|"Notifies"| AW
    RC -->|"API Calls"| RAServer["RetroAchievements API"]
```

Sources:
- [Source/Core/Core/AchievementManager.h:115-181]()
- [Source/Core/Core/AchievementManager.cpp:64-84]()
- [Source/Core/DolphinQt/Achievements/AchievementsWindow.h:20-41]()

## Achievement State Management

The `AchievementManager` handles the lifecycle of achievement tracking during emulation. It must process frames, manage memory access, and handle state serialization.

### Emulation Lifecycle Integration

- **DoFrame**: Called every frame via `AchievementManager::DoFrame`. It invokes `rc_client_do_frame` to evaluate achievement logic against the current state of emulated memory. [Source/Core/Core/AchievementManager.cpp:294-313]()
- **Memory Peeking**: The `MemoryPeeker` function provides the `rc_client` with direct access to emulated RAM (Main RAM, ExRAM, and potentially DSP/Audio memory) to check trigger conditions. [Source/Core/Core/AchievementManager.cpp:1003-1033]()
- **State Serialization**: `AchievementManager::DoState` handles saving and loading the internal state of the achievement client during save states. [Source/Core/Core/AchievementManager.cpp:331-366]()

### Hardcore Mode Enforcement

Hardcore mode is a state where certain emulator features are disabled to prevent cheating. The `AchievementManager::SetHardcoreMode` function checks several conditions:
- **Cheats/Patches**: If Gecko, Action Replay, or custom patches are enabled, hardcore is disabled unless they are on the "Approved" list. [Source/Core/Core/AchievementManager.cpp:446-512]()
- **Emulation Speed**: Running at speeds other than 100% (e.g., slow motion) or using Frame Advance will disable hardcore. [Source/Core/Core/AchievementManager.cpp:425-444]()
- **Debug Tools**: Opening the debugger or using FreeLook disables hardcore. [Source/Core/Core/AchievementManager.cpp:425-444]()

Sources:
- [Source/Core/Core/AchievementManager.cpp:368-389]()
- [Source/Core/Core/AchievementManager.cpp:425-512]()

## Approved Patch and Code Filtering

To maintain competitive integrity in Hardcore Mode, Dolphin uses a signed list of "Approved" patches and codes.

### Filtering Mechanism

The `AchievementManager` loads an approved list from `ACHIEVEMENT_APPROVED_LIST_FILENAME` (usually `ApprovedInis.json`) located in the Sys directory. This list is verified using a SHA1 hash defined by `ACHIEVEMENT_APPROVED_LIST_HASH`. [Source/Core/Core/AchievementManager.cpp:101-127]()

Key filtering functions:
- `FilterApprovedPatches`: Removes any user patches not present in the signed list. [Source/Core/Core/AchievementManager.cpp:514-531]()
- `FilterApprovedGeckoCodes`: Filters Gecko codes based on game ID and revision. [Source/Core/Core/AchievementManager.cpp:533-550]()
- `FilterApprovedARCodes`: Filters Action Replay codes. [Source/Core/Core/AchievementManager.cpp:552-569]()

Sources:
- [Source/Core/Core/AchievementManager.h:137-150]()
- [Source/Core/Core/AchievementManager.cpp:101-127]()
- [Source/Core/Core/AchievementApprovedHash.h:1-15]() (referenced)

## UI and Visual Components

The achievement system is exposed to the user through a dedicated Qt-based window and on-screen displays (OSD).

### UI Component Interaction

```mermaid
classDiagram
    class AchievementsWindow {
        -AchievementHeaderWidget m_header_widget
        -AchievementSettingsWidget m_settings_widget
        -AchievementProgressWidget m_progress_widget
        -AchievementLeaderboardWidget m_leaderboard_widget
        +UpdateData(UpdatedItems items)
    }
    class AchievementBox {
        -rc_client_achievement_t* m_achievement
        +UpdateProgress()
        +UpdateData()
    }
    class AchievementProgressWidget {
        -map~u32, shared_ptr~AchievementBox~~ m_achievement_boxes
        +UpdateData()
    }

    AchievementsWindow *-- AchievementHeaderWidget
    AchievementsWindow *-- AchievementProgressWidget
    AchievementProgressWidget "1" *-- "many" AchievementBox
```

### Key Widgets
- **AchievementHeaderWidget**: Displays the player's avatar, total points, and current game progress bar. [Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.cpp:21-64]()
- **AchievementBox**: An individual entry in the progress list showing the badge (fetched via `AchievementManager::GetAchievementBadge`), title, description, and a progress bar for "measured" achievements. [Source/Core/DolphinQt/Achievements/AchievementBox.cpp:22-68]()
- **AchievementLeaderboardWidget**: Tracks and displays top ranks for the current game, fetching data via `AchievementManager::GetLeaderboardInfo`. [Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.cpp:102-154]()

Sources:
- [Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp:56-76]()
- [Source/Core/DolphinQt/Achievements/AchievementBox.cpp:70-137]()
- [Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.cpp:102-154]()

## Data and Configuration

Achievement settings are managed via the standard Dolphin configuration system under the `System::Achievements` category.

| Setting Name | Code Constant | Type | Purpose |
| :--- | :--- | :--- | :--- |
| Enabled | `RA_ENABLED` | bool | Master toggle for RA integration. |
| HardcoreEnabled | `RA_HARDCORE_ENABLED` | bool | Request hardcore mode from the server. |
| Username | `RA_USERNAME` | string | RetroAchievements account name. |
| ApiToken | `RA_API_TOKEN` | string | Token used for session authentication. |
| SpectatorEnabled | `RA_SPECTATOR_ENABLED` | bool | Tracks achievements locally without submission. |

Sources:
- [Source/Core/Core/Config/AchievementSettings.h:13-24]()
- [Source/Core/Core/Config/AchievementSettings.cpp:12-30]()

---

# Page: Audio Emulation

# Audio Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/AudioCommon/AlsaSoundStream.cpp
- Source/Core/AudioCommon/AlsaSoundStream.h
- Source/Core/AudioCommon/AudioCommon.cpp
- Source/Core/AudioCommon/AudioCommon.h
- Source/Core/AudioCommon/Mixer.cpp
- Source/Core/AudioCommon/Mixer.h
- Source/Core/AudioCommon/NullSoundStream.cpp
- Source/Core/AudioCommon/NullSoundStream.h
- Source/Core/AudioCommon/OpenALStream.cpp
- Source/Core/AudioCommon/OpenALStream.h
- Source/Core/AudioCommon/OpenSLESStream.cpp
- Source/Core/AudioCommon/OpenSLESStream.h
- Source/Core/AudioCommon/PulseAudioStream.cpp
- Source/Core/AudioCommon/PulseAudioStream.h
- Source/Core/AudioCommon/SoundStream.h
- Source/Core/AudioCommon/WaveFile.cpp
- Source/Core/AudioCommon/WaveFile.h
- Source/Core/Core/DSP/DSPAccelerator.cpp
- Source/Core/Core/DSP/DSPAccelerator.h
- Source/Core/Core/DSP/DSPCore.cpp
- Source/Core/Core/DSP/DSPCore.h
- Source/Core/Core/DSP/DSPHWInterface.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntArithmetic.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntBranch.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntCCUtil.h
- Source/Core/Core/DSP/Interpreter/DSPIntExtOps.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntLoadStore.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntMisc.cpp
- Source/Core/Core/DSP/Interpreter/DSPIntMultiplier.cpp
- Source/Core/Core/DSP/Interpreter/DSPInterpreter.cpp
- Source/Core/Core/DSP/Interpreter/DSPInterpreter.h
- Source/Core/Core/DSP/Jit/x64/DSPEmitter.cpp
- Source/Core/Core/DSP/Jit/x64/DSPEmitter.h
- Source/Core/Core/DSP/Jit/x64/DSPJitArithmetic.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitBranch.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitCCUtil.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitExtOps.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitLoadStore.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitMisc.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitMultiplier.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitRegCache.cpp
- Source/Core/Core/DSP/Jit/x64/DSPJitRegCache.h
- Source/Core/Core/DSP/Jit/x64/DSPJitUtil.cpp
- Source/Core/Core/DSPEmulator.cpp
- Source/Core/Core/DSPEmulator.h
- Source/Core/Core/DolphinAnalytics.cpp
- Source/Core/Core/DolphinAnalytics.h
- Source/Core/Core/HW/AudioInterface.cpp
- Source/Core/Core/HW/AudioInterface.h
- Source/Core/Core/HW/DSP.cpp
- Source/Core/Core/HW/DSP.h
- Source/Core/Core/HW/DSPHLE/DSPHLE.cpp
- Source/Core/Core/HW/DSPHLE/DSPHLE.h
- Source/Core/Core/HW/DSPHLE/MailHandler.cpp
- Source/Core/Core/HW/DSPHLE/MailHandler.h
- Source/Core/Core/HW/DSPHLE/UCodes/AESnd.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AESnd.h
- Source/Core/Core/HW/DSPHLE/UCodes/ASnd.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/ASnd.h
- Source/Core/Core/HW/DSPHLE/UCodes/AX.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AX.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXStructs.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXVoice.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXWii.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AXWii.h
- Source/Core/Core/HW/DSPHLE/UCodes/CARD.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/CARD.h
- Source/Core/Core/HW/DSPHLE/UCodes/GBA.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/GBA.h
- Source/Core/Core/HW/DSPHLE/UCodes/INIT.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/INIT.h
- Source/Core/Core/HW/DSPHLE/UCodes/ROM.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/ROM.h
- Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/UCodes.h
- Source/Core/Core/HW/DSPHLE/UCodes/Zelda.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/Zelda.h
- Source/Core/Core/HW/DSPLLE/DSPLLE.cpp
- Source/Core/Core/HW/DSPLLE/DSPLLE.h
- Source/Core/Core/HW/ProcessorInterface.cpp
- Source/Core/Core/HW/ProcessorInterface.h
- Source/Core/Core/HW/WII_IPC.cpp
- Source/Core/Core/HW/WII_IPC.h
- Source/UnitTests/Core/DSP/DSPAcceleratorTest.cpp
- docs/DSP/GameCube_DSP_Users_Manual/GameCube_DSP_Users_Manual.tex
- docs/DSP/GameCube_DSP_Users_Manual/README.md

</details>



The audio emulation system in Dolphin is responsible for replicating the behavior of the GameCube and Wii audio hardware, specifically the **Digital Signal Processor (DSP)** and the **Audio Interface (AI)**. The pipeline transforms raw data from emulated memory or ARAM into high-fidelity audio streams output through various host backends.

## Audio Pipeline Architecture

The audio data flow originates from either the CPU (streaming audio) or the DSP (DMA-based audio). These samples are gathered by the `Mixer` and then passed to a platform-specific `SoundStream` backend.

### Data Flow Diagram
Title: Audio Pipeline Data Flow
```mermaid
graph TD
    subgraph "Emulated Hardware"
        CPU["PowerPC CPU"]
        ARAM["Audio RAM (ARAM)"]
        DSP["DSP (LLE or HLE)"]
        AI["Audio Interface (AI)"]
    end

    subgraph "AudioCommon"
        Mixer["Mixer Class"]
        MixerFifo["Mixer::MixerFifo"]
    end

    subgraph "Host Backends"
        SS["SoundStream Interface"]
        Cubeb["CubebStream"]
        OAL["OpenALStream"]
        WASAPI["WASAPIStream"]
    end

    CPU -- "PushStreamingSamples" --> Mixer
    DSP -- "PushSamples (DMA)" --> Mixer
    ARAM -- "DMA Fetch" --> DSP
    AI -- "Interrupts/Control" --> DSP
    Mixer -- "Mix()" --> SS
    SS -- "Callback" --> Cubeb
    SS -- "Thread" --> OAL
    SS -- "Thread" --> WASAPI
```
Sources: [Source/Core/AudioCommon/Mixer.h:18-60](), [Source/Core/AudioCommon/AudioCommon.cpp:29-46](), [Source/Core/Core/HW/DSP.cpp:4-23]()

## Digital Signal Processor (DSP)

The DSP is a 16-bit fixed-point processor used for audio synthesis, effects processing (reverb, chorus), and ADPCM decoding. Dolphin supports two emulation modes: **High-Level Emulation (HLE)** and **Low-Level Emulation (LLE)**.

### DSP LLE (Low-Level Emulation)
LLE emulates the DSP at the instruction level, executing the actual binary microcode (UCode) used by games.
*   **Core Logic:** Managed by `DSPCore` [Source/Core/Core/DSP/DSPCore.cpp:129-131]().
*   **Execution:** Can run on a dedicated thread (`DSPLLE::DSPThread`) to improve performance [Source/Core/Core/HW/DSPLLE/DSPLLE.cpp:54-82]().
*   **Accelerator:** Emulates the hardware ADPCM decoding accelerator via `LLEAccelerator` [Source/Core/Core/DSP/DSPCore.cpp:104-127]().
*   **JIT:** Includes a Just-In-Time compiler (`DSPEmitter`) for x64 to accelerate instruction execution [Source/Core/Core/HW/DSPLLE/DSPLLE.cpp:120-123]().

### DSP HLE (High-Level Emulation)
HLE replaces known DSP microcodes with native C++ implementations, offering significant performance gains at the cost of potential accuracy issues in edge cases.
*   **UCode Detection:** Dolphin identifies the UCode by calculating a CRC of the IRAM segment [Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp:98-122]().
*   **UCode Factory:** `UCodeFactory` instantiates the appropriate handler (e.g., `AX`, `Zelda`, `GBA`) based on the CRC [Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp:134-215]().

### Major UCodes
| UCode | Purpose | Features |
| :--- | :--- | :--- |
| **AX** | Standard Nintendo SDK | Support for up to 64 voices, polyphase resampling, and ADPCM [Source/Core/Core/HW/DSPHLE/UCodes/AXVoice.h:31-36](). |
| **Zelda** | Custom Nintendo UCode | Used in *The Wind Waker*, *Twilight Princess*, and *Super Mario Galaxy*. Features complex Dolby Pro Logic II mixing [Source/Core/Core/HW/DSPHLE/UCodes/Zelda.cpp:33-75](). |
| **GBA** | GBA-GC Connectivity | Handles audio for Game Boy Player and GBA Link Cable features [Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp:150-152](). |

Sources: [Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp:134-215](), [Source/Core/Core/HW/DSPHLE/UCodes/Zelda.cpp:77-118](), [Source/Core/Core/HW/DSPLLE/DSPLLE.cpp:249-280]()

## Mixer and Resampling

The `Mixer` class [Source/Core/AudioCommon/Mixer.h:18]() aggregates audio from multiple sources:
1.  **DMA Audio:** Primary game audio from the DSP.
2.  **Streaming Audio:** DTK (Disc Track) audio or CPU-generated streams.
3.  **Wii Remote Speaker:** Low-bitrate audio sent to the Wiimote.
4.  **GBA Audio:** Audio from connected GBA instances.

### Mixer Architecture
Title: Mixer Internal Logic
```mermaid
classDiagram
    class Mixer {
        -MixerFifo m_dma_mixer
        -MixerFifo m_streaming_mixer
        -SurroundDecoder m_surround_decoder
        +Mix(s16* samples, size_t numSamples)
        +PushSamples(s16* samples, size_t numSamples)
    }
    class MixerFifo {
        -Granule m_queue
        -atomic~size_t~ m_queue_head
        -atomic~size_t~ m_queue_tail
        +Mix(s16* samples, size_t num_samples)
        +Enqueue()
        -Dequeue()
    }
    Mixer *-- MixerFifo : contains
```
The `MixerFifo` uses **Hermite Polynomial Interpolation** (6-point, 3rd-order) to resample input audio to the host's backend sample rate [Source/Core/AudioCommon/Mixer.cpp:125-139](). It also handles time-stretching for "Audio Stretching" features to prevent crackling during emulation slowdowns [Source/Core/AudioCommon/Mixer.cpp:73-78]().

Sources: [Source/Core/AudioCommon/Mixer.h:64-163](), [Source/Core/AudioCommon/Mixer.cpp:63-161]()

## Audio Backends

Dolphin abstracts host audio output through the `SoundStream` interface. The backend is selected via `InitSoundStream` [Source/Core/AudioCommon/AudioCommon.cpp:48-69]().

| Backend | Implementation Class | Description |
| :--- | :--- | :--- |
| **Cubeb** | `CubebStream` | Cross-platform backend (default on Windows/Linux) [Source/Core/AudioCommon/AudioCommon.cpp:31-32](). |
| **OpenAL** | `OpenALStream` | Cross-platform, supports 3D audio and surround [Source/Core/AudioCommon/OpenALStream.cpp:95-125](). |
| **WASAPI** | `WASAPIStream` | Low-latency Windows-native API [Source/Core/AudioCommon/AudioCommon.cpp:43-44](). |
| **ALSA** | `AlsaSound` | Native Linux kernel audio system [Source/Core/AudioCommon/AudioCommon.cpp:37-38](). |
| **PulseAudio** | `PulseAudio` | Standard Linux desktop sound server [Source/Core/AudioCommon/AudioCommon.cpp:39-40](). |

Sources: [Source/Core/AudioCommon/AudioCommon.cpp:29-46](), [Source/Core/AudioCommon/OpenALStream.cpp:127-146]()

## Audio Interface (AI) Hardware

The AI hardware emulation is responsible for the DMA control and the sample rate of the streaming audio.
*   **Registers:** AI registers (starting at `0x0c006c00`) control DMA addresses, lengths, and control bits [Source/Core/Core/HW/DSP.cpp:46-68]().
*   **DMA Transfers:** The AI DMA pushes 32-byte blocks at a time. Dolphin schedules a `CoreTiming` event to simulate the 32kHz consumption rate of the hardware [Source/Core/Core/HW/DSP.cpp:4-11]().
*   **Interrupts:** The AI generates interrupts to the CPU when a DMA transfer starts, allowing the game to chain the next audio buffer [Source/Core/Core/HW/DSP.cpp:13-17]().

Sources: [Source/Core/Core/HW/DSP.cpp:1-23](), [Source/Core/Core/HW/DSP.cpp:164-211]()

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Externals/mGBA/CMakeLists.txt
- Externals/mGBA/exports.props
- Externals/mGBA/mgba.vcxproj
- Externals/mGBA/mgba.vcxproj.filters
- Source/Core/Core/HW/GBACore.cpp
- Source/Core/Core/HW/GBACore.h
- Source/Core/Core/HW/GCKeyboard.cpp
- Source/Core/Core/HW/GCKeyboard.h
- Source/Core/Core/HW/GCKeyboardEmu.cpp
- Source/Core/Core/HW/GCKeyboardEmu.h
- Source/Core/Core/HW/GCPad.cpp
- Source/Core/Core/HW/GCPad.h
- Source/Core/Core/HW/GCPadEmu.cpp
- Source/Core/Core/HW/GCPadEmu.h
- Source/Core/Core/HW/SI/SI.cpp
- Source/Core/Core/HW/SI/SI.h
- Source/Core/Core/HW/SI/SI_Device.cpp
- Source/Core/Core/HW/SI/SI_Device.h
- Source/Core/Core/HW/SI/SI_DeviceDanceMat.cpp
- Source/Core/Core/HW/SI/SI_DeviceDanceMat.h
- Source/Core/Core/HW/SI/SI_DeviceGBA.cpp
- Source/Core/Core/HW/SI/SI_DeviceGBA.h
- Source/Core/Core/HW/SI/SI_DeviceGBAEmu.cpp
- Source/Core/Core/HW/SI/SI_DeviceGCAdapter.cpp
- Source/Core/Core/HW/SI/SI_DeviceGCAdapter.h
- Source/Core/Core/HW/SI/SI_DeviceGCController.cpp
- Source/Core/Core/HW/SI/SI_DeviceGCController.h
- Source/Core/Core/HW/SI/SI_DeviceGCSteeringWheel.cpp
- Source/Core/Core/HW/SI/SI_DeviceGCSteeringWheel.h
- Source/Core/Core/HW/SI/SI_DeviceKeyboard.cpp
- Source/Core/Core/HW/SI/SI_DeviceKeyboard.h
- Source/Core/Core/HW/SI/SI_DeviceNull.cpp
- Source/Core/Core/HW/SI/SI_DeviceNull.h
- Source/Core/Core/HW/Wiimote.cpp
- Source/Core/Core/HW/Wiimote.h
- Source/Core/Core/HW/WiimoteCommon/DataReport.cpp
- Source/Core/Core/HW/WiimoteCommon/DataReport.h
- Source/Core/Core/HW/WiimoteCommon/WiimoteConstants.h
- Source/Core/Core/HW/WiimoteCommon/WiimoteReport.h
- Source/Core/Core/HW/WiimoteEmu/EmuSubroutines.cpp
- Source/Core/Core/HW/WiimoteEmu/MotionPlus.cpp
- Source/Core/Core/HW/WiimoteEmu/MotionPlus.h
- Source/Core/Core/HW/WiimoteEmu/Speaker.cpp
- Source/Core/Core/HW/WiimoteEmu/Speaker.h
- Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.cpp
- Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.h
- Source/Core/Core/HW/WiimoteReal/IOAndroid.cpp
- Source/Core/Core/HW/WiimoteReal/IOAndroid.h
- Source/Core/Core/HW/WiimoteReal/IODummy.h
- Source/Core/Core/HW/WiimoteReal/IOLinux.cpp
- Source/Core/Core/HW/WiimoteReal/IOLinux.h
- Source/Core/Core/HW/WiimoteReal/IOWin.cpp
- Source/Core/Core/HW/WiimoteReal/IOWin.h
- Source/Core/Core/HW/WiimoteReal/IOhidapi.cpp
- Source/Core/Core/HW/WiimoteReal/IOhidapi.h
- Source/Core/Core/HW/WiimoteReal/WiimoteReal.cpp
- Source/Core/Core/HW/WiimoteReal/WiimoteReal.h
- Source/Core/Core/HotkeyManager.cpp
- Source/Core/Core/HotkeyManager.h
- Source/Core/DolphinQt/Config/Mapping/HotkeyUSBEmu.cpp
- Source/Core/DolphinQt/Config/Mapping/HotkeyUSBEmu.h
- Source/Core/DolphinQt/Config/Mapping/IOWindow.cpp
- Source/Core/DolphinQt/Config/Mapping/IOWindow.h
- Source/Core/DolphinQt/GBAHost.cpp
- Source/Core/DolphinQt/GBAHost.h
- Source/Core/DolphinQt/GBAWidget.cpp
- Source/Core/DolphinQt/GBAWidget.h
- Source/Core/DolphinQt/HotkeyScheduler.cpp
- Source/Core/DolphinQt/HotkeyScheduler.h
- Source/Core/InputCommon/CMakeLists.txt
- Source/Core/InputCommon/ControlReference/ControlReference.cpp
- Source/Core/InputCommon/ControlReference/ControlReference.h
- Source/Core/InputCommon/ControlReference/ExpressionParser.cpp
- Source/Core/InputCommon/ControlReference/ExpressionParser.h
- Source/Core/InputCommon/ControlReference/FunctionExpression.cpp
- Source/Core/InputCommon/ControlReference/FunctionExpression.h
- Source/Core/InputCommon/ControllerEmu/ControlGroup/ControlGroup.cpp
- Source/Core/InputCommon/ControllerEmu/ControlGroup/ControlGroup.h
- Source/Core/InputCommon/ControllerEmu/ControllerEmu.cpp
- Source/Core/InputCommon/ControllerEmu/ControllerEmu.h
- Source/Core/InputCommon/ControllerEmu/Setting/NumericSetting.cpp
- Source/Core/InputCommon/ControllerEmu/Setting/NumericSetting.h
- Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp
- Source/Core/InputCommon/ControllerInterface/ControllerInterface.h
- Source/Core/InputCommon/ControllerInterface/DInput/DInputJoystick.cpp
- Source/Core/InputCommon/ControllerInterface/DInput/DInputJoystick.h
- Source/Core/InputCommon/ControllerInterface/DInput/DInputKeyboardMouse.cpp
- Source/Core/InputCommon/ControllerInterface/DInput/DInputKeyboardMouse.h
- Source/Core/InputCommon/ControllerInterface/ForceFeedback/ForceFeedbackDevice.cpp
- Source/Core/InputCommon/ControllerInterface/ForceFeedback/ForceFeedbackDevice.h
- Source/Core/InputCommon/ControllerInterface/Quartz/Quartz.h
- Source/Core/InputCommon/ControllerInterface/Quartz/Quartz.mm
- Source/Core/InputCommon/ControllerInterface/Quartz/QuartzKeyboardAndMouse.h
- Source/Core/InputCommon/ControllerInterface/Quartz/QuartzKeyboardAndMouse.mm
- Source/Core/InputCommon/ControllerInterface/SDL/SDL.cpp
- Source/Core/InputCommon/ControllerInterface/SDL/SDL.h
- Source/Core/InputCommon/ControllerInterface/SDL/SDLGamepad.cpp
- Source/Core/InputCommon/ControllerInterface/SDL/SDLGamepad.h
- Source/Core/InputCommon/ControllerInterface/XInput/XInput.cpp
- Source/Core/InputCommon/ControllerInterface/XInput/XInput.h
- Source/Core/InputCommon/ControllerInterface/Xlib/XInput2.cpp
- Source/Core/InputCommon/ControllerInterface/Xlib/XInput2.h
- Source/Core/InputCommon/ControllerInterface/evdev/evdev.cpp
- Source/Core/InputCommon/ControllerInterface/evdev/evdev.h
- Source/Core/InputCommon/InputConfig.cpp
- Source/Core/InputCommon/InputConfig.h

</details>



The Dolphin input system provides a highly flexible abstraction layer that decouples physical hardware devices from emulated GameCube and Wii controllers. It manages the translation of platform-specific APIs (DirectInput, XInput, SDL, evdev, etc.) into a unified internal representation, supports complex input expressions, and handles specialized hardware features like Wiimote motion sensing and GBA link cable communication.

## ControllerInterface and Backends

The `ControllerInterface` (ciface) is the primary abstraction layer for physical input devices. It manages a collection of `InputBackend` objects, each responsible for interfacing with a specific host platform API [Source/Core/InputCommon/ControllerInterface/ControllerInterface.h:40]().

### Platform Backends
Dolphin utilizes multiple backends to ensure cross-platform compatibility and support for specialized features:
*   **SDL**: The primary cross-platform backend using SDL3 for gamepads, joysticks, and haptics [Source/Core/InputCommon/ControllerInterface/SDL/SDL.cpp:201-205]().
*   **DInput / XInput**: Windows-specific backends for legacy controllers and Xbox-compatible devices [Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp:61-63]().
*   **evdev**: Linux-specific backend for direct access to input event devices, providing low-latency and advanced motion data [Source/Core/InputCommon/ControllerInterface/evdev/evdev.cpp:29-33]().
*   **WGInput**: Windows Game Input backend for modern UWP/Windows 10+ controller support [Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp:80]().
*   **Quartz**: macOS-specific backend for keyboard and mouse handling [Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp:67-69]().

### Device Management Flow
The `ControllerInterface` populates a list of `ciface::Core::Device` objects. Each device contains a set of `Input` (buttons/axes) and `Output` (rumble/LEDs) nodes [Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp:146-167]().

```mermaid
graph TD
    subgraph "Platform Layer"
        SDL["SDL Backend"]
        EV["evdev Backend"]
        XI["XInput Backend"]
    end

    subgraph "ControllerInterface (ciface)"
        CI["ControllerInterface Class"]
        DevList["m_devices (std::vector)"]
    end

    SDL -->|PopulateDevices| CI
    EV -->|PopulateDevices| CI
    XI -->|PopulateDevices| CI
    CI --> DevList
    
    subgraph "Device Structure"
        D["Device Object"]
        InNodes["Input Nodes (Buttons, Axes)"]
        OutNodes["Output Nodes (Rumble)"]
    end
    
    DevList --> D
    D --> InNodes
    D --> OutNodes
```
**Sources:** [Source/Core/InputCommon/ControllerInterface/ControllerInterface.cpp:50-102](), [Source/Core/InputCommon/ControllerInterface/ControllerInterface.h:110-120]()

## ControllerEmu and Expression Parser

`ControllerEmu` bridges physical inputs to emulated hardware components. It uses a sophisticated expression parser to allow users to map physical inputs to emulated actions using logical operators and mathematical functions.

### Expression Evaluation
The `ExpressionParser` converts string-based mappings (e.g., `` `Button 0` | `Button 1` ``) into an executable expression tree [Source/Core/InputCommon/ControlReference/ExpressionParser.cpp:259-276]().
*   **Lexer**: Tokenizes input strings into literals, variables, and operators [Source/Core/InputCommon/ControlReference/ExpressionParser.cpp:128-131]().
*   **ControlReference**: The runtime entity that evaluates these expressions to return a `ControlState` (typically a double between 0.0 and 1.0) [Source/Core/InputCommon/ControlReference/ControlReference.cpp:45-55]().

### Control Groups
Emulated controllers are organized into `ControlGroup` objects, such as `Buttons`, `AnalogStick`, and `Tilt` [Source/Core/InputCommon/ControllerEmu/ControlGroup/ControlGroup.h:20-30](). For example, a `Wiimote` emulated controller contains groups for D-Pad, IR, and Shake [Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.h:48-64]().

**Sources:** [Source/Core/InputCommon/ControlReference/ExpressionParser.cpp:193-257](), [Source/Core/InputCommon/ControlReference/ControlReference.h:30-45]()

## Wiimote Emulation and Passthrough

Dolphin supports three distinct ways to handle Wiimotes:

### 1. Emulated Wiimote (`WiimoteEmu`)
This mode simulates a Wiimote using standard PC inputs.
*   **Dynamics**: The `Wiimote` class calculates simulated accelerometer and gyroscope data based on user-mapped "Swing", "Tilt", and "Shake" inputs [Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.cpp:197-206]().
*   **Extensions**: Supports emulated Nunchuk, Classic Controller, Guitar, and Drums via `ExtensionPort` [Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.cpp:172-177]().
*   **I2C Bus**: Simulates the internal communication between the Wiimote and its peripherals (Speaker, Camera) [Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.cpp:168-171]().

### 2. Real Wiimote (HID Mode)
Dolphin communicates with real Wiimotes via Bluetooth. The `WiimoteReal` namespace manages discovery and data reporting.
*   **Scanning**: `WiimoteScanner` searches for Bluetooth devices with the "RVL-CNT" prefix [Source/Core/Core/HW/WiimoteReal/IOWin.cpp:51-60]().
*   **Data Reporting**: Reports are sent/received using the standard Wiimote HID protocol [Source/Core/Core/HW/WiimoteReal/WiimoteReal.cpp:169-207]().

### 3. Bluetooth Passthrough
A low-level mode where Dolphin takes exclusive control of a Bluetooth USB adapter, allowing the emulated Wii's IOS to communicate directly with Wiimotes as if they were connected to a real Wii. This bypasses the `ControllerInterface` entirely for Wiimotes.

**Sources:** [Source/Core/Core/HW/WiimoteEmu/WiimoteEmu.cpp:67-204](), [Source/Core/Core/HW/WiimoteReal/WiimoteReal.cpp:77-100](), [Source/Core/Core/HW/WiimoteReal/IOWin.cpp:72-107]()

## GameCube Controller (GCPad) and GBA Link

### GCPad Emulation
GameCube controllers are managed via `GCPadEmu.cpp`. They are simpler than Wiimotes, consisting primarily of buttons and two analog sticks (Main and C-Stick) [Source/Core/Core/HW/GCPadEmu.cpp:30-50]().

### GBA Link Cable
Dolphin emulates the GameCube-to-GBA link cable, allowing connection to integrated GBA cores (via `libmgba`) or external GBA emulators.
*   **SI_DeviceGBA**: Implements the `ISIDevice` interface to handle serial communication between the GC and the GBA [Source/Core/Core/HW/SI/SI_DeviceGBA.cpp:35-50]().
*   **GBAWidget**: Provides a UI for the integrated GBA core, allowing users to interact with the GBA screen and controls during GC gameplay [Source/Core/DolphinQt/GBAWidget.cpp:25-40]().

**Sources:** [Source/Core/Core/HW/SI/SI_DeviceGBA.h:15-30](), [Source/Core/Core/HW/SI/SI_DeviceGCController.cpp:20-40]()

## Hotkey Management

The `HotkeyManager` handles emulator-specific actions (Save States, Frame Advance, Screenshots) using the same `ControllerEmu` infrastructure as game controllers.

*   **HotkeyScheduler**: A dedicated thread that polls for hotkey inputs independently of the emulation thread to ensure responsiveness [Source/Core/DolphinQt/HotkeyScheduler.cpp:143-160]().
*   **Suppression**: The system includes logic to suppress inputs when a hotkey is active to prevent the emulated game from receiving accidental inputs [Source/Core/InputCommon/ControlReference/ExpressionParser.cpp:67-113]().

### Hotkey Data Flow
```mermaid
sequenceDiagram
    participant HW as Physical Hardware
    participant CI as ControllerInterface
    participant HS as HotkeyScheduler Thread
    participant HM as HotkeyManager
    participant Core as Core Logic

    HS->>CI: UpdateInput()
    CI->>HW: Poll Platform API (SDL/DInput)
    HS->>HM: GetStatus()
    HM->>Core: Trigger Action (e.g., HK_SAVE_STATE_SLOT_1)
    Core->>Core: State::Save(slot1)
```
**Sources:** [Source/Core/Core/HotkeyManager.cpp:205-232](), [Source/Core/DolphinQt/HotkeyScheduler.cpp:47-69]()

## Input System Architecture Overview

The following diagram bridges the high-level system names to the specific classes and files implementing them.

```mermaid
classDiagram
    class ControllerInterface {
        +m_input_backends
        +m_devices
        +RefreshDevices()
        +UpdateInput()
    }
    note for ControllerInterface "Source/Core/InputCommon/ControllerInterface/ControllerInterface.h"

    class InputBackend {
        <<interface>>
        +PopulateDevices()
        +UpdateInput()
    }
    note for InputBackend "Source/Core/InputCommon/ControllerInterface/InputBackend.h"

    class EmulatedController {
        +m_control_groups
        +Update()
    }
    note for EmulatedController "Source/Core/InputCommon/ControllerEmu/ControllerEmu.h"

    class ControlReference {
        +m_expression
        +GetValue()
    }
    note for ControlReference "Source/Core/InputCommon/ControlReference/ControlReference.h"

    ControllerInterface "1" *-- "many" InputBackend : owns
    InputBackend ..> Device : creates
    EmulatedController "1" *-- "many" ControlReference : contains
    ControlReference ..> Device : references
```
**Sources:** [Source/Core/InputCommon/ControllerInterface/ControllerInterface.h:40-100](), [Source/Core/InputCommon/ControllerEmu/ControllerEmu.h:20-50](), [Source/Core/InputCommon/ControlReference/ControlReference.h:25-60]()

---

# Page: Cheats, Patches, and HLE

# Cheats, Patches, and HLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/jni/Cheats/ARCheat.cpp
- Source/Android/jni/Cheats/GeckoCheat.cpp
- Source/Android/jni/Cheats/PatchCheat.cpp
- Source/Core/Common/Debug/Threads.h
- Source/Core/Core/ActionReplay.cpp
- Source/Core/Core/ActionReplay.h
- Source/Core/Core/CheatGeneration.cpp
- Source/Core/Core/CheatGeneration.h
- Source/Core/Core/CheatSearch.cpp
- Source/Core/Core/CheatSearch.h
- Source/Core/Core/Debugger/OSThread.cpp
- Source/Core/Core/Debugger/OSThread.h
- Source/Core/Core/Debugger/RSO.h
- Source/Core/Core/FifoPlayer/FifoDataFile.cpp
- Source/Core/Core/FifoPlayer/FifoDataFile.h
- Source/Core/Core/FifoPlayer/FifoPlayer.cpp
- Source/Core/Core/FifoPlayer/FifoPlayer.h
- Source/Core/Core/FifoPlayer/FifoRecorder.cpp
- Source/Core/Core/FifoPlayer/FifoRecorder.h
- Source/Core/Core/GeckoCode.cpp
- Source/Core/Core/GeckoCode.h
- Source/Core/Core/GeckoCodeConfig.cpp
- Source/Core/Core/GeckoCodeConfig.h
- Source/Core/Core/HLE/HLE.cpp
- Source/Core/Core/HLE/HLE.h
- Source/Core/Core/HLE/HLE_Misc.cpp
- Source/Core/Core/HLE/HLE_Misc.h
- Source/Core/Core/HLE/HLE_OS.cpp
- Source/Core/Core/HLE/HLE_OS.h
- Source/Core/Core/HLE/HLE_VarArgs.cpp
- Source/Core/Core/HLE/HLE_VarArgs.h
- Source/Core/Core/PatchEngine.cpp
- Source/Core/Core/PatchEngine.h
- Source/Core/DiscIO/MultithreadedCompressor.h
- Source/Core/DolphinQt/CheatSearchFactoryWidget.cpp
- Source/Core/DolphinQt/CheatSearchFactoryWidget.h
- Source/Core/DolphinQt/CheatSearchWidget.cpp
- Source/Core/DolphinQt/CheatSearchWidget.h
- Source/Core/DolphinQt/CheatsManager.cpp
- Source/Core/DolphinQt/CheatsManager.h
- Source/Core/DolphinQt/Config/ARCodeWidget.cpp
- Source/Core/DolphinQt/Config/ARCodeWidget.h
- Source/Core/DolphinQt/Config/GeckoCodeWidget.cpp
- Source/Core/DolphinQt/Config/GeckoCodeWidget.h
- Source/Core/DolphinQt/Config/Graphics/ColorCorrectionConfigWindow.cpp
- Source/Core/DolphinQt/Config/Graphics/ColorCorrectionConfigWindow.h
- Source/Core/DolphinQt/Config/PatchesWidget.cpp
- Source/Core/DolphinQt/Config/PatchesWidget.h
- Source/Core/DolphinQt/Config/PropertiesDialog.cpp
- Source/Core/DolphinQt/Config/PropertiesDialog.h
- Source/Core/DolphinQt/FIFO/FIFOAnalyzer.cpp
- Source/Core/DolphinQt/FIFO/FIFOAnalyzer.h
- Source/Core/DolphinQt/FIFO/FIFOPlayerWindow.cpp
- Source/Core/DolphinQt/FIFO/FIFOPlayerWindow.h
- Source/Core/VideoCommon/XFStructs.h

</details>



This section details the systems used by Dolphin to modify game behavior and intercept operating system calls. These mechanisms range from high-level emulation of system libraries to user-facing cheat engines and low-level graphics stream analysis.

## High-Level Emulation (HLE)

The HLE system intercepts PowerPC function calls to GameCube/Wii OS libraries and replaces them with native C++ implementations. This improves performance and provides debugging capabilities by logging system reports.

### Interception Mechanism
HLE works by patching specific memory addresses with "hooks." When the CPU hits a hooked address, it executes a native callback instead of the emulated instructions.

*   **Hook Types**: Defined in `HookType` as `Replace` (skip original function) or `Start` (run native code then return to original) [Source/Core/Core/HLE/HLE.cpp:29-62]().
*   **Fixed Patches**: Certain hooks are applied at static addresses, such as the `GeckoCodehandler` at `0x80001800` or the homebrew `HBReload` stub [Source/Core/Core/HLE/HLE.cpp:92-107]().
*   **Symbol-Based Patches**: Most OS HLE (like `OSReport` or `OSPanic`) is applied by searching the `PPCSymbolDB` for function names and patching all matching addresses [Source/Core/Core/HLE/HLE.cpp:131-146]().

### OS Function Support
The `HLE_OS` namespace provides implementations for standard GameCube/Wii SDK functions:
*   **Debug Logging**: Functions like `OSReport`, `printf`, and `__write_console` are redirected to Dolphin’s internal logger (`OSREPORT_HLE`) [Source/Core/Core/HLE/HLE_OS.cpp:55-137]().
*   **Panic Handling**: `HLE_OSPanic` extracts error strings from the emulated stack/registers to display a native host alert [Source/Core/Core/HLE/HLE_OS.cpp:36-52]().
*   **Variable Arguments**: `HLE_VarArgs` and `HLEPrintArgs` classes handle the translation of PowerPC `va_list` structures to native strings [Source/Core/Core/HLE/HLE_OS.cpp:213-216]().

**Sources:** [Source/Core/Core/HLE/HLE.cpp](), [Source/Core/Core/HLE/HLE_OS.cpp]()

---

## Cheat Engines: Gecko and Action Replay

Dolphin supports two primary cheat engines that run concurrently with the emulation.

### Gecko Codes
Gecko codes are managed by the `Gecko` namespace. Unlike standard memory patches, Gecko codes utilize a "Code Handler" binary (`codehandler.bin`) that is injected into the emulated RAM [Source/Core/Core/GeckoCode.cpp:117-141]().

1.  **Installation**: The handler is written to `INSTALLER_BASE_ADDRESS` (usually `0x80001800` on GC) [Source/Core/Core/GeckoCode.cpp:141]().
2.  **GCT Generation**: Active codes are converted into a GCT (Gecko Code Table) format and written directly into emulated memory following the handler [Source/Core/Core/GeckoCode.cpp:164-192]().
3.  **Execution**: The handler is triggered via HLE hooks at specific points in the frame to process the code list [Source/Core/Core/HLE/HLE.cpp:103]().

### Action Replay (AR)
The Action Replay engine is a partial implementation of the AR virtual machine. It supports:
*   **RAM Writes**: Direct modification of memory [Source/Core/Core/ActionReplay.cpp:79]().
*   **Conditionals**: Codes that only execute if a memory value matches a comparand (e.g., `CONDTIONAL_EQUAL`) [Source/Core/Core/ActionReplay.cpp:58-64]().
*   **Decryption**: Encrypted AR codes are decrypted using `ARDecrypt` before processing [Source/Core/Core/ActionReplay.cpp:221]().

### PatchEngine
The `PatchEngine` handles simple game-specific fixes defined in `.ini` files under the `[OnFrame]` section. These are applied every frame by the CPU thread [Source/Core/Core/PatchEngine.cpp:184-218]().

| Feature | Entity | Purpose |
| :--- | :--- | :--- |
| **Gecko Handler** | `Gecko::InstallCodeHandlerLocked` | Injects codehandler.bin into RAM |
| **AR Logic** | `ActionReplay::ApplyCodes` | Filters and activates AR codes |
| **OnFrame Patches** | `PatchEngine::ApplyPatches` | Applies per-frame memory overrides |

**Sources:** [Source/Core/Core/GeckoCode.cpp](), [Source/Core/Core/ActionReplay.cpp](), [Source/Core/Core/PatchEngine.cpp]()

---

## Cheat Search System

The Cheat Search system allows users to find memory addresses by comparing values across multiple "scans."

### Session Management
*   **`CheatSearchSessionBase`**: The base class for a search session, tracking memory ranges and data types (U8, U16, U32, F32, etc.) [Source/Core/DolphinQt/CheatSearchWidget.cpp:82-84]().
*   **`CheatSearchWidget`**: The Qt UI component that manages the search lifecycle. It registers a callback to `vi_end_field_event` to update current values in real-time [Source/Core/DolphinQt/CheatSearchWidget.cpp:81-91]().

### Search Flow
1.  **Initialization**: Memory ranges (MEM1/MEM2) are snapshotted.
2.  **Refinement**: Users perform subsequent scans using `CompareType` (Equal, Less Than, etc.) and `FilterType` (Value, Last Value) [Source/Core/DolphinQt/CheatSearchWidget.cpp:212-230]().
3.  **Generation**: Once an address is found, `CheatGeneration::GenerateActionReplayCode` creates a code that can be added to the `ARCodeWidget` [Source/Core/DolphinQt/CheatSearchWidget.cpp:156]().

**Sources:** [Source/Core/DolphinQt/CheatSearchWidget.cpp](), [Source/Core/DolphinQt/CheatsManager.cpp]()

---

## FIFO Player and Analyzer

The FIFO system captures and replays the stream of commands sent from the CPU to the GPU (Graphics Processor). This is used for debugging rendering issues.

### Data Capture and Replay
*   **`FifoRecorder`**: Captures the command stream, including vertex data and texture memory updates, into a `.dff` file [Source/Core/Core/FifoPlayer/FifoRecorder.cpp:23-59]().
*   **`FifoPlayer`**: Replaces the standard CPU core with a `CPUCore` that reads commands from the loaded file instead of emulating PowerPC instructions [Source/Core/Core/FifoPlayer/FifoPlayer.cpp:212-225]().

### Analysis Pipeline
The `FifoPlaybackAnalyzer` parses the captured stream to identify individual frames and "parts" (objects or EFB copies).

```mermaid
graph TD
    subgraph "FIFO Analysis Flow"
    A["FifoDataFile"] --> B["FifoPlaybackAnalyzer::AnalyzeFrames"]
    B --> C["OpcodeDecoder::RunCommand"]
    C --> D{"Opcode Type"}
    D -- "Primitive" --> E["OnPrimitiveCommand"]
    D -- "BP Register" --> F["OnBP (BPMEM_TRIGGER_EFB_COPY)"]
    E --> G["FramePartType::PrimitiveData"]
    F --> H["FramePartType::EFBCopy"]
    G --> I["AnalyzedFrameInfo"]
    H --> I
    end
```

### UI Integration
`FIFOAnalyzer` (Qt) provides a tree view of the captured frames. It uses `DetailCallback` to decode specific GPU registers (CP, BP, XF) into human-readable descriptions for the developer [Source/Core/DolphinQt/FIFO/FIFOAnalyzer.cpp:198-225]().

**Sources:** [Source/Core/Core/FifoPlayer/FifoPlayer.cpp](), [Source/Core/Core/FifoPlayer/FifoRecorder.cpp](), [Source/Core/DolphinQt/FIFO/FIFOAnalyzer.cpp]()

---

## Code Entity Map

The following diagram maps high-level cheat/HLE concepts to their implementation classes in the Dolphin codebase.

```mermaid
classDiagram
    class System {
        +GetPowerPC()
        +GetMemory()
        +GetVideoEvents()
    }
    class HLE {
        <<namespace>>
        +PatchFunctions()
        +Execute()
    }
    class Gecko {
        <<namespace>>
        +InstallCodeHandlerLocked()
        +SetActiveCodes()
    }
    class ActionReplay {
        <<namespace>>
        +ApplyCodes()
        +LoadCodes()
    }
    class PatchEngine {
        <<namespace>>
        +ApplyPatches()
        +LoadPatches()
    }
    class FifoPlayer {
        +Open(filename)
        +GetAnalyzedFrameInfo()
    }

    System --> HLE : Uses hooks
    System --> Gecko : Injects handler
    System --> ActionReplay : Runs VM
    System --> PatchEngine : Executes per-frame
    FifoPlayer ..> System : Replaces CPU
```

**Sources:** [Source/Core/Core/HLE/HLE.cpp](), [Source/Core/Core/GeckoCode.cpp](), [Source/Core/Core/ActionReplay.cpp](), [Source/Core/Core/PatchEngine.cpp](), [Source/Core/Core/FifoPlayer/FifoPlayer.cpp]()

---

# Page: Debugging and Developer Tools

# Debugging and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/CMakeLists.txt
- Source/Core/Common/SymbolDB.cpp
- Source/Core/Common/SymbolDB.h
- Source/Core/Common/WindowSystemInfo.h
- Source/Core/Core/Debugger/BranchWatch.cpp
- Source/Core/Core/Debugger/BranchWatch.h
- Source/Core/Core/Debugger/DebugInterface.h
- Source/Core/Core/Debugger/Debugger_SymbolMap.cpp
- Source/Core/Core/Debugger/Debugger_SymbolMap.h
- Source/Core/Core/Debugger/PPCDebugInterface.cpp
- Source/Core/Core/Debugger/PPCDebugInterface.h
- Source/Core/Core/Debugger/RSO.cpp
- Source/Core/Core/PowerPC/BreakPoints.cpp
- Source/Core/Core/PowerPC/BreakPoints.h
- Source/Core/Core/PowerPC/GDBStub.cpp
- Source/Core/Core/PowerPC/GDBStub.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Branch.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_FPUtils.h
- Source/Core/Core/PowerPC/Interpreter/Interpreter_FloatingPoint.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Integer.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStore.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_Paired.cpp
- Source/Core/Core/PowerPC/Interpreter/Interpreter_SystemRegisters.cpp
- Source/Core/Core/PowerPC/PPCSymbolDB.cpp
- Source/Core/Core/PowerPC/PPCSymbolDB.h
- Source/Core/Core/PowerPC/PowerPC.cpp
- Source/Core/Core/PowerPC/PowerPC.h
- Source/Core/Core/PowerPC/SignatureDB/CSVSignatureDB.cpp
- Source/Core/Core/PowerPC/SignatureDB/CSVSignatureDB.h
- Source/Core/Core/PowerPC/SignatureDB/DSYSignatureDB.cpp
- Source/Core/Core/PowerPC/SignatureDB/DSYSignatureDB.h
- Source/Core/Core/PowerPC/SignatureDB/MEGASignatureDB.cpp
- Source/Core/Core/PowerPC/SignatureDB/MEGASignatureDB.h
- Source/Core/Core/PowerPC/SignatureDB/SignatureDB.cpp
- Source/Core/Core/PowerPC/SignatureDB/SignatureDB.h
- Source/Core/DolphinNoGUI/CMakeLists.txt
- Source/Core/DolphinNoGUI/Platform.cpp
- Source/Core/DolphinNoGUI/PlatformFBDev.cpp
- Source/Core/DolphinNoGUI/PlatformHeadless.cpp
- Source/Core/DolphinNoGUI/PlatformMacos.mm
- Source/Core/DolphinNoGUI/PlatformWin32.cpp
- Source/Core/DolphinNoGUI/PlatformX11.cpp
- Source/Core/DolphinQt/Debugger/BranchWatchDialog.cpp
- Source/Core/DolphinQt/Debugger/BranchWatchDialog.h
- Source/Core/DolphinQt/Debugger/BranchWatchTableModel.cpp
- Source/Core/DolphinQt/Debugger/BranchWatchTableModel.h
- Source/Core/DolphinQt/Debugger/BreakpointWidget.cpp
- Source/Core/DolphinQt/Debugger/BreakpointWidget.h
- Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp
- Source/Core/DolphinQt/Debugger/CodeViewWidget.h
- Source/Core/DolphinQt/Debugger/CodeWidget.cpp
- Source/Core/DolphinQt/Debugger/CodeWidget.h
- Source/Core/DolphinQt/Debugger/JITWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryViewWidget.h
- Source/Core/DolphinQt/Debugger/MemoryWidget.cpp
- Source/Core/DolphinQt/Debugger/MemoryWidget.h
- Source/Core/DolphinQt/Debugger/RegisterWidget.cpp
- Source/Core/DolphinQt/Debugger/RegisterWidget.h
- Source/Core/DolphinQt/Debugger/WatchWidget.cpp
- Source/Core/DolphinQt/Debugger/WatchWidget.h
- Source/Core/DolphinQt/RenderWidget.cpp
- Source/Core/DolphinQt/RenderWidget.h
- Source/Core/DolphinTool/CMakeLists.txt
- Source/Core/DolphinTool/ConvertCommand.cpp
- Source/Core/DolphinTool/ConvertCommand.h
- Source/Core/DolphinTool/DolphinTool.filters
- Source/Core/DolphinTool/DolphinTool.vcxproj
- Source/Core/DolphinTool/HeaderCommand.cpp
- Source/Core/DolphinTool/HeaderCommand.h
- Source/Core/DolphinTool/ToolMain.cpp
- Source/Core/DolphinTool/VerifyCommand.cpp
- Source/Core/DolphinTool/VerifyCommand.h
- Source/DSPSpy/ConsoleHelper.h
- Source/DSPSpy/DSPSpy.vcproj
- Source/DSPSpy/DSPSpy.vcxproj
- Source/DSPSpy/DSPSpy.vcxproj.filters
- Source/DSPSpy/Makefile
- Source/DSPSpy/dsp_interface.cpp
- Source/DSPSpy/dsp_interface.h
- Source/DSPSpy/gba.txt
- Source/DSPSpy/main_spy.cpp
- Source/DSPSpy/mem_dump.h
- Source/DSPSpy/real_dsp.cpp
- Source/DSPSpy/real_dsp.h
- Source/DSPSpy/tests/dsp_base.inc
- Source/DSPSpy/tests/dsp_test.ds
- Source/DSPSpy/util/dump_roms.ds

</details>



Dolphin provides a comprehensive suite of debugging tools designed for both GameCube/Wii software reverse engineering and emulator development. These tools range from high-level GUI components for memory and code analysis to low-level hardware testing utilities and remote debugging protocols.

## Debugger UI Components

The primary debugging interface is integrated into the Dolphin Qt frontend, providing real-time visualization and manipulation of the emulated PowerPC state.

### Code View and Disassembler
The `CodeViewWidget` provides a disassembled view of the emulated PowerPC instructions using `Common::GekkoDisassembler` [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp:29-29](). It displays addresses, raw instruction hex, mnemonics, and associated symbols [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp:134-141]().

*   **Branch Visualization**: The `BranchDisplayDelegate` draws arrows to indicate branch targets within the current view [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp:56-126]().
*   **Instruction Patching**: Users can assemble new instructions or patch existing ones directly through the UI [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp:38-40]().
*   **Context Integration**: Right-clicking an instruction allows setting breakpoints, following branch targets, or renaming symbols [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp:177-181]().

### Memory View
The `MemoryViewWidget` provides a hex editor interface for viewing and modifying system RAM and other address spaces [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:4-35]().

*   **Address Spaces**: Supports switching between different views (e.g., Effective Address, Physical Address, or Auxiliary memory) via `AddressSpace::Accessors` [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:178-188]().
*   **Data Formatting**: Allows viewing data as Hex, Integers (8/16/32-bit), or Floating Point values [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:172-174]().
*   **Direct Editing**: Users can modify memory values in real-time, which triggers cache invalidation to ensure the JIT/Interpreter stays synchronized [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp:180-191]().

### Register and Watch Windows
*   **Register View**: Displays the state of GPRs (General Purpose Registers), FPRs (Floating Point Registers), and SPRs (Special Purpose Registers) [Source/Core/Core/PowerPC/PowerPC.h:120-183]().
*   **Watch Widget**: Allows users to track specific memory addresses. The `PPCDebugInterface` manages a list of `Common::Debug::Watch` objects that are updated every frame [Source/Core/Core/Debugger/PPCDebugInterface.cpp:101-115]().

### Breakpoints and Memory Checks
Dolphin supports two types of execution interruptions:
1.  **Instruction Breakpoints**: Managed by `BreakPoints` class, these trigger when the CPU reaches a specific Program Counter (PC) [Source/Core/Core/PowerPC/BreakPoints.cpp:11-15]().
2.  **Memory Checks (Watchpoints)**: Triggered on read, write, or access to specific memory ranges [Source/Core/Core/PowerPC/PowerPC.cpp:63-64]().

**Sources:** [Source/Core/DolphinQt/Debugger/CodeViewWidget.cpp](), [Source/Core/DolphinQt/Debugger/MemoryViewWidget.cpp](), [Source/Core/Core/Debugger/PPCDebugInterface.cpp](), [Source/Core/Core/PowerPC/PowerPC.h]()

---

## Symbol Management (PPCSymbolDB)

`PPCSymbolDB` is the central repository for function names, sizes, and metadata. It facilitates mapping raw addresses to human-readable names in the debugger.

### Implementation Details
*   **Storage**: Uses `m_functions` (a map of addresses to `Common::Symbol`) and `m_checksum_to_function` for identifying duplicate code patterns [Source/Core/Core/PowerPC/PPCSymbolDB.cpp:42-53]().
*   **Analysis**: When a new function is added, `PPCAnalyst::AnalyzeFunction` is called to determine the function's boundaries and generate a hash [Source/Core/Core/PowerPC/PPCSymbolDB.cpp:46-52]().
*   **Persistence**: Symbols can be loaded from or saved to `.map` files (standard format) or Dolphin-specific symbol files [Source/Core/Core/PowerPC/PPCSymbolDB.cpp:228-233]().

### Symbol Data Flow
The following diagram illustrates how symbols are resolved and updated during debugging.

**Diagram: Symbol Resolution Flow**
```mermaid
graph TD
    "UI_Request"["Debugger UI Request (Addr)"] --> "PPCDebugInterface"["PPCDebugInterface::GetDescription"]
    "PPCDebugInterface" --> "PPCSymbolDB"["PPCSymbolDB::GetSymbolFromAddr"]
    "PPCSymbolDB" --> "FunctionMap"["m_functions (std::map)"]
    "FunctionMap" -- "Symbol Found" --> "ReturnName"["Return Symbol Name"]
    "FunctionMap" -- "Not Found" --> "Analyst"["PPCAnalyst::AnalyzeFunction"]
    "Analyst" --> "NewSymbol"["Add to m_functions"]
    "NewSymbol" --> "ReturnName"
```
**Sources:** [Source/Core/Core/PowerPC/PPCSymbolDB.cpp:37-54](), [Source/Core/Core/PowerPC/PPCSymbolDB.cpp:160-183](), [Source/Core/Core/Debugger/PPCDebugInterface.cpp:94-96]()

---

## Remote Debugging: GDB Stub

Dolphin implements a GDB server stub that allows remote debugging using standard tools like `gdb` or `ida-pro`.

*   **Protocol**: Implements the GDB Remote Serial Protocol (RSP) over TCP/IP [Source/Core/Core/PowerPC/GDBStub.cpp:43-49]().
*   **Lifecycle**: The stub is initialized via `GDBStub::Init()` and runs a command loop in `ProcessCommands()` [Source/Core/Core/PowerPC/GDBStub.cpp:125-130]().
*   **Capabilities**:
    *   Reading/Writing registers and memory [Source/Core/Core/PowerPC/GDBStub.cpp:106-123]().
    *   Setting/Removing software and hardware breakpoints [Source/Core/Core/PowerPC/GDBStub.cpp:158-179]().
    *   Single-stepping and execution control [Source/Core/Core/PowerPC/GDBStub.cpp:210-218]().

**Sources:** [Source/Core/Core/PowerPC/GDBStub.cpp:6-38](), [Source/Core/Core/PowerPC/GDBStub.cpp:199-255]()

---

## DSPSpy: Hardware Testing Tool

`DSPSpy` is a specialized tool for testing the GameCube/Wii Digital Signal Processor (DSP). Unlike the main emulator, it is designed to run on real hardware or inside the emulator to verify UCode behavior.

*   **Verification**: It executes DSP instruction sequences and compares the output against known-good results from hardware captures [Source/DSPSpy/main_spy.cpp:1-20]().
*   **Integration**: Used by developers to validate `DSP_HLE` (High-Level Emulation) and `DSP_LLE` (Low-Level Emulation) implementations.

**Sources:** [Source/DSPSpy/main_spy.cpp](), [Source/DSPSpy/tests/dsp_base.inc]()

---

## DolphinTool

`DolphinTool` is a command-line utility for performing common tasks without launching the full GUI.

| Command | Purpose | Key Implementation |
| :--- | :--- | :--- |
| `convert` | Converts between disc formats (ISO, RVZ, GCZ, WIA) | `ConvertCommand::Execute` [Source/Core/DolphinTool/ConvertCommand.cpp]() |
| `verify` | Checks disc integrity and hashes | `VerifyCommand::Execute` [Source/Core/DolphinTool/VerifyCommand.cpp]() |
| `header` | Displays disc header information | `DolphinTool` core logic |

**Sources:** [Source/Core/DolphinTool/ConvertCommand.cpp](), [Source/Core/DolphinTool/VerifyCommand.cpp]()

---

## Internal Debugging Logic

The interaction between the CPU cores (Interpreter/JIT) and the debugger is mediated by the `PowerPCManager`.

**Diagram: Debugger-CPU Interaction**
```mermaid
sequenceDiagram
    participant UI as Debugger UI
    participant Core as Core::System
    participant PPC as PowerPCManager
    participant CPU as CPUCoreBase (Interpreter/JIT)

    UI->>Core: Request Pause
    Core->>CPU: Set CPU::State::Paused
    CPU->>PPC: Yield Control
    PPC->>UI: Update Widgets
    UI->>PPC: Set Breakpoint (Addr)
    PPC->>PPC: Add to m_breakpoints
    UI->>Core: Request Resume
    Core->>CPU: RunLoop
    loop Instruction Execution
        CPU->>PPC: Check Breakpoint (PC)
        PPC-->>CPU: Break Found?
    end
    CPU->>Core: Trigger Pause
```

**Implementation Details**:
*   **Step Logic**: `Interpreter::SingleStep()` executes exactly one instruction and updates the UI [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:196-215]().
*   **State Access**: The debugger accesses the `PowerPCState` struct, which contains all registers (GPR, FPR, SPR, PC) [Source/Core/Core/PowerPC/PowerPC.h:120-183]().
*   **Cache Invalidation**: When the debugger modifies code, `InvalidateCacheThreadSafe` is called to clear JIT blocks and the emulated Instruction Cache [Source/Core/Core/PowerPC/PowerPC.cpp:55-60]().

**Sources:** [Source/Core/Core/PowerPC/PowerPC.cpp:62-66](), [Source/Core/Core/PowerPC/PowerPC.h:120-183](), [Source/Core/Core/PowerPC/Interpreter/Interpreter.cpp:118-194]()

---

# Page: Data, Assets, and Localization

# Data, Assets, and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Externals/minizip-ng/CMakeLists.txt
- Externals/minizip-ng/exports.props
- Externals/minizip-ng/minizip-ng.vcxproj
- Languages/po/ar.po
- Languages/po/ca.po
- Languages/po/cs.po
- Languages/po/de.po
- Languages/po/el.po
- Languages/po/es.po
- Languages/po/fa.po
- Languages/po/fr.po
- Languages/po/hu.po
- Languages/po/it.po
- Languages/po/ja.po
- Languages/po/ko.po
- Languages/po/nl.po
- Languages/po/pl.po
- Languages/po/pt_BR.po
- Languages/po/ru.po
- Languages/po/tr.po
- Languages/po/zh_CN.po
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/jni/AchievementAdapter.cpp
- Source/Core/Common/MinizipUtil.h
- Source/Core/DolphinQt/ResourcePackManager.cpp
- Source/Core/DolphinQt/ResourcePackManager.h
- Source/Core/UICommon/ResourcePack/Manager.cpp
- Source/Core/UICommon/ResourcePack/Manager.h
- Source/Core/UICommon/ResourcePack/ResourcePack.cpp
- Source/Core/UICommon/ResourcePack/ResourcePack.h

</details>



This page provides an overview of how Dolphin manages non-code assets, including system data files, game-specific configurations, user-provided graphics modifications, and the multi-platform localization system. Emulation requires a variety of support files—from Wii system binaries to post-processing shaders—which are organized within the `Data/Sys` directory and various user-facing resource systems.

## Game Settings and System Data

Dolphin utilizes a structured directory layout to manage internal assets and game-specific overrides. The core of this system resides in the `Data/Sys` directory, which contains essential files for emulation such as the `codehandler` binary (used for Gecko codes) and WiiTDB metadata for game identification.

Per-game configuration is handled through INI files. These files allow the emulator to apply specific patches, enable hacks, or configure hardware settings (like dual-core mode or GPU synchronicity) on a per-title basis. For features requiring strict integrity, such as RetroAchievements, the emulator references `ApprovedInis.json` to ensure that active patches do not compromise the achievement logic.

Additionally, the system includes a collection of post-processing shaders located in the `Shaders/` directory. These GLSL/Vulkan shaders allow users to apply visual filters like FXAA, cell shading, or CRT effects to the rendered output.

For details, see [Game Settings and System Data](#7.1).

**Sources:**
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt` (Game settings UI logic)
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt` (Settings data model)

## Resource Packs and Graphics Mods

Dolphin provides a robust system for users to enhance or modify game visuals without altering the original game files. This is primarily achieved through **Resource Packs** and the **Graphics Mod** system.

*   **Resource Packs:** Distributed as ZIP files containing a `manifest.json`. These packs can include high-resolution texture replacements and metadata for the `ResourcePackManager` [Source/Core/DolphinQt/ResourcePackManager.h]().
*   **Graphics Mods:** Managed by the `GraphicsModManager`, this system allows for custom pipeline actions and more complex asset overrides. It integrates with the `DirectFilesystemAssetLibrary` to watch for file changes in real-time, enabling a "live" modding workflow.
*   **Dynamic Input Textures:** A specialized system that allows the emulator to swap controller button prompts on-screen based on the actual input device being used by the player.

For details, see [Resource Packs and Graphics Mods](#7.2).

### Asset Management Architecture

The following diagram illustrates the relationship between the resource management classes and the file system.

**Asset Loading System**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RPM["ResourcePackManager"]
        GMM["GraphicsModManager"]
        DFAL["DirectFilesystemAssetLibrary"]
        CAC["CustomAssetCache"]
    end

    subgraph "Natural Language Space (Filesystem)"
        RPZ["Resource Pack (.zip)"]
        TEX["Custom Textures"]
        MAN["manifest.json"]
    end

    RPM --> RPZ
    RPZ --> MAN
    GMM --> DFAL
    DFAL --> TEX
    TEX --> CAC
```

**Sources:**
- `Source/Core/UICommon/ResourcePack/ResourcePack.h` (Resource pack definitions)
- `Source/Core/UICommon/ResourcePack/Manager.h` (Resource manager interface)
- `Source/Core/DolphinQt/ResourcePackManager.cpp:1-50` (Qt implementation of resource management)

## Localization

Dolphin is localized into dozens of languages using two distinct workflows depending on the target platform.

### Desktop (Qt) Localization
The desktop frontend uses the Gettext `PO` file format. Translators contribute to files located in the `Languages/po/` directory (e.g., `pt_BR.po` [Languages/po/pt_BR.po:1-50](), `ja.po` [Languages/po/ja.po:1-50]()). The `update-source-strings.sh` script is used to synchronize the source code strings with the translation templates. At runtime, Dolphin loads the appropriate `.mo` (compiled PO) files based on the user's system settings.

### Android Localization
The Android app follows standard Android localization patterns using XML resources. Strings are defined in `strings.xml` [Source/Android/app/src/main/res/values/strings.xml:1-100]() and categorized lists (like region names or CPU core types) are stored in `arrays.xml` [Source/Android/app/src/main/res/values/arrays.xml:1-50]().

For details, see [Localization](#7.3).

### Localization Entity Mapping

**String Resource Mapping**
```mermaid
graph LR
    subgraph "Qt (Desktop)"
        PO["PO Files (Languages/po/)"]
        SRC["Source Code (TR() macros)"]
    end

    subgraph "Android"
        SXML["strings.xml"]
        AXML["arrays.xml"]
        SFP["SettingsFragmentPresenter"]
    end

    SRC -- "Extracted to" --> PO
    SFP -- "Loads via R.string" --> SXML
    SFP -- "Loads via R.array" --> AXML
```

| Component | Format | Location |
| :--- | :--- | :--- |
| Desktop Strings | Gettext PO | `Languages/po/*.po` |
| Android Strings | XML | `Source/Android/app/src/main/res/values/strings.xml` |
| Android Arrays | XML | `Source/Android/app/src/main/res/values/arrays.xml` |

**Sources:**
- `Source/Android/app/src/main/res/values/strings.xml:1-200` (Android string definitions)
- `Source/Android/app/src/main/res/values/arrays.xml:1-100` (Android array definitions)
- `Languages/po/fr.po:1-100` (Example PO file structure)
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:81-90` (Loading localized strings in Android UI)

---

# Page: Game Settings and System Data

# Game Settings and System Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Data/Sys/Resources/OSD_Font.ttf
- Data/Sys/Resources/OSD_Font_VeraMono_Copyright.txt
- Source/Android/jni/Config/NativeConfig.cpp
- Source/Core/Common/Config/Config.cpp
- Source/Core/Common/Config/Config.h
- Source/Core/Common/Config/ConfigInfo.cpp
- Source/Core/Common/Config/ConfigInfo.h
- Source/Core/Common/Config/Enums.h
- Source/Core/Common/Config/Layer.cpp
- Source/Core/Common/Config/Layer.h
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/CPUThreadConfigCallback.cpp
- Source/Core/Core/CPUThreadConfigCallback.h
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/BaseConfigLoader.h
- Source/Core/Core/ConfigLoaders/GameConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/GameConfigLoader.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/DolphinQt/Config/Graphics/PostProcessingConfigWindow.cpp
- Source/Core/DolphinQt/Config/Graphics/PostProcessingConfigWindow.h
- Source/Core/DolphinQt/Settings/OnScreenDisplayPane.cpp
- Source/Core/DolphinQt/Settings/OnScreenDisplayPane.h
- Source/Core/UICommon/CommandLineParse.cpp
- Source/Core/UICommon/CommandLineParse.h
- Source/Core/VideoCommon/FrameDumpFFMpeg.cpp
- Source/Core/VideoCommon/FrameDumpFFMpeg.h
- Source/Core/VideoCommon/FrameDumper.cpp
- Source/Core/VideoCommon/FrameDumper.h
- Source/Core/VideoCommon/OnScreenUI.cpp
- Source/Core/VideoCommon/OnScreenUI.h
- Source/Core/VideoCommon/PostProcessing.cpp
- Source/Core/VideoCommon/PostProcessing.h
- Source/Core/VideoCommon/Present.cpp
- Source/Core/VideoCommon/Present.h

</details>



Dolphin utilizes a multi-layered configuration system and a structured `Data/Sys` directory to manage emulated hardware settings, game-specific overrides, and graphical enhancements. This system ensures that while global defaults are maintained, individual titles can apply necessary patches or configuration changes to ensure compatibility or performance.

## Data/Sys Directory Layout

The `Data/Sys` directory (and its user-profile equivalent) serves as the primary repository for static and dynamic system data. Key subdirectories and files include:

*   **GameSettings/**: Contains per-game `.ini` files named by GameID (e.g., `GZLE01.ini`).
*   **Shaders/**: Stores post-processing GLSL/Vulkan shaders used by the `PostProcessing` subsystem.
*   **Maps/**: Symbol map files for various games and the Wii system menu.
*   **codehandler.bin**: The binary payload injected into emulated memory to handle Gecko codes and Action Replay cheats [Source/Core/Core/ConfigManager.cpp:38-53]().
*   **WiiTDB Metadata**: Files used by `TitleDatabase` to provide localized names and descriptions [Source/Core/Core/ConfigManager.cpp:242-245]().

## Configuration Layering and GameSettings

Dolphin’s configuration is not a single flat file but a hierarchy of layers. When a setting is requested, the system searches layers in a specific priority order.

### Layer Priority
1.  **Movie**: Settings embedded in a `.dtm` file to ensure deterministic playback [Source/Core/Core/Movie.cpp:109-112]().
2.  **NetPlay**: Overrides forced by a NetPlay session [Source/Core/Core/BootManager.cpp:80-88]().
3.  **Local Game**: User-defined overrides in `User/GameSettings/[GameID].ini`.
4.  **Global Game**: Dolphin-shipped defaults in `Sys/GameSettings/[GameID].ini`.
5.  **Base**: The standard `Dolphin.ini` and `Gfx.ini` settings.

### GameConfigLoader Implementation
The `GameConfigLoader` class is responsible for parsing these INI files during the boot process. It maps INI sections (e.g., `[Core]`, `[Video_Settings]`) to internal `Config::Info` locations [Source/Core/Core/ConfigLoaders/GameConfigLoader.cpp]().

```mermaid
graph TD
    subgraph "Config Entity Space"
        SConfig["SConfig (Singleton)"]
        CL["Config::Layer (Vector)"]
        GI["GameID (e.g. GZLE01)"]
    end

    subgraph "File System Space"
        SysINI["Sys/GameSettings/GZLE01.ini"]
        UserINI["User/GameSettings/GZLE01.ini"]
    end

    SConfig -->|"SetRunningGameMetadata"| GI
    GI -->|"Triggers"| GCL["GameConfigLoader"]
    GCL -->|"Reads"| SysINI
    GCL -->|"Reads"| UserINI
    GCL -->|"Populates"| CL
    CL -->|"Applied to"| Core["Core::System"]
```
*Sources: [Source/Core/Core/ConfigManager.cpp:121-156](), [Source/Core/Core/ConfigManager.h:89-96]()*

## ApprovedInis.json and Achievement Safety

For RetroAchievements integration, Dolphin must ensure that certain patches or settings (like cheats or overclocking) do not invalidate the "Hardcore" status of a session.

*   **ApprovedInis.json**: This file contains hashes of specific patches or Gecko codes that are deemed "achievement-safe" (e.g., widescreen hacks that don't provide a competitive advantage).
*   **AchievementManager**: During `SetState`, the `AchievementManager` checks if the current configuration contains any unapproved modifications [Source/Core/Core/Core.cpp:147-149](). If an unapproved setting is detected, Hardcore mode is disabled.

*Sources: [Source/Core/Core/AchievementManager.h](), [Source/Core/Core/ConfigManager.cpp:240-245]()*

## Post-Processing System (Shaders/)

The `VideoCommon/PostProcessing` subsystem handles full-screen effects applied after the frame has been rendered to the EFB/XFB.

### Data Flow
1.  **Shader Loading**: At startup or backend change, `PostProcessing::Initialize` scans the `Sys/Shaders/` directory for `.glsl` files [Source/Core/VideoCommon/Present.cpp:123-126]().
2.  **Uniform Mapping**: The system maps Dolphin's internal state (e.g., `u_resolution`, `u_time`) to shader uniforms.
3.  **Execution**: The `Presenter` class invokes `m_post_processor->Process()` before the final backbuffer swap [Source/Core/VideoCommon/Present.cpp:168-175]().

```mermaid
sequenceDiagram
    participant P as Presenter
    participant PP as PostProcessing
    participant G as AbstractGfx
    
    P->>PP: Initialize(backbuffer_format)
    PP->>PP: Load shaders from Sys/Shaders/
    loop Every Frame
        P->>G: BindBackbuffer()
        P->>PP: Process(source_texture)
        PP->>G: DrawFullScreenQuad(shader)
        P->>G: PresentBackbuffer()
    end
```
*Sources: [Source/Core/VideoCommon/Present.cpp:113-137](), [Source/Core/VideoCommon/PostProcessing.cpp]()*

## Metadata and WiiTDB

Dolphin uses the `TitleDatabase` class to resolve internal GameIDs into human-readable titles.

*   **SConfig::SetRunningGameMetadata**: This function is called by `BootManager` or `IOS::ES` when a title is launched [Source/Core/Core/ConfigManager.cpp:163-179]().
*   **WiiTDB Parsing**: The system reads `wiitdb.xml` (if present) to fetch localized names based on the user's configured interface language [Source/Core/Core/ConfigManager.cpp:242-245]().
*   **GameTDB ID**: For Wii games, the 6-character ID is often mapped to a specific GameTDB entry to fetch box art and regional metadata [Source/Core/Core/ConfigManager.cpp:127-132]().

## Codehandler and Patches

Dolphin implements a custom Gecko/Action Replay engine.

1.  **Injection**: The `codehandler.bin` is loaded into a reserved area of emulated RAM (usually `0x80001800` on GC/Wii) [Source/Core/Core/ConfigManager.cpp:38-53]().
2.  **Hooking**: The `PatchEngine` modifies the game's main loop (often the `VI` interrupt or a common SDK function) to jump to the codehandler every frame.
3.  **Patch Execution**: The codehandler parses the list of active codes stored in emulated memory and applies them to the game's state.

*Sources: [Source/Core/Core/ConfigManager.cpp:49-53](), [Source/Core/Core/PatchEngine.h]()*

## Summary Table of Data Components

| Component | Directory / File | Code Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Game Settings** | `GameSettings/*.ini` | `GameConfigLoader` | Per-game configuration overrides. |
| **Safe Patches** | `ApprovedInis.json` | `AchievementManager` | Validation for RetroAchievements. |
| **Metadata** | `wiitdb.xml` | `TitleDatabase` | Localized game names and info. |
| **Post-Processing**| `Shaders/*.glsl` | `PostProcessing` | Visual filters (Scanlines, Bloom, etc.). |
| **Cheat Engine** | `codehandler.bin` | `PatchEngine` | Binary logic for Gecko/AR codes. |

*Sources: [Source/Core/Core/ConfigManager.cpp:38-53](), [Source/Core/Core/ConfigManager.h:62-72](), [Source/Core/VideoCommon/Present.cpp:123-130]()*

---

# Page: Resource Packs and Graphics Mods

# Resource Packs and Graphics Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Externals/minizip-ng/CMakeLists.txt
- Externals/minizip-ng/exports.props
- Externals/minizip-ng/minizip-ng.vcxproj
- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/Common/JsonUtil.cpp
- Source/Core/Common/JsonUtil.h
- Source/Core/Common/MinizipUtil.h
- Source/Core/DolphinQt/ResourcePackManager.cpp
- Source/Core/DolphinQt/ResourcePackManager.h
- Source/Core/UICommon/ResourcePack/Manager.cpp
- Source/Core/UICommon/ResourcePack/Manager.h
- Source/Core/UICommon/ResourcePack/ResourcePack.cpp
- Source/Core/UICommon/ResourcePack/ResourcePack.h
- Source/Core/VideoCommon/Assets/CustomAsset.cpp
- Source/Core/VideoCommon/Assets/CustomAsset.h
- Source/Core/VideoCommon/Assets/CustomAssetLibrary.h
- Source/Core/VideoCommon/Assets/CustomAssetLoader.cpp
- Source/Core/VideoCommon/Assets/CustomAssetLoader.h
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.h
- Source/Core/VideoCommon/Assets/MeshAsset.cpp
- Source/Core/VideoCommon/Assets/MeshAsset.h
- Source/Core/VideoCommon/Assets/ShaderAsset.cpp
- Source/Core/VideoCommon/Assets/ShaderAsset.h
- Source/Core/VideoCommon/Assets/TextureAsset.cpp
- Source/Core/VideoCommon/Assets/TextureAsset.h
- Source/Core/VideoCommon/Assets/TextureAssetUtils.cpp
- Source/Core/VideoCommon/Assets/TextureAssetUtils.h
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h

</details>



This page details the systems responsible for extending and modifying the visual assets of emulated games. This includes the legacy Resource Pack system for texture replacement and the modern Graphics Mod system, which provides a programmable pipeline for custom shaders, materials, and complex asset injection.

## Resource Packs

Resource Packs are ZIP-formatted archives used primarily for bulk texture replacement. They allow users to package high-resolution textures and share them easily.

### File Format and Manifest
A valid Resource Pack must contain a `manifest.json` at its root [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:50-55](). This manifest defines the pack's metadata and whether the internal textures are compressed [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:108-113]().

The directory structure within the ZIP is standardized:
- `manifest.json`: Metadata and configuration.
- `logo.png`: (Optional) Icon for the pack in the UI [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:81-84]().
- `textures/`: Contains the replacement textures, following the standard Dolphin texture naming convention (`tex1_...`) [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:104-115]().

### Installation and Priority
Resource Packs are managed by the `ResourcePack::Manager`. When a pack is installed, Dolphin extracts its contents into the user's load directory [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:149-155](). The system supports a priority-based override: if multiple packs provide the same texture, the pack with the highest priority in the `Manager` takes precedence [Source/Core/UICommon/ResourcePack/ResourcePack.cpp:199-210]().

**Sources:**
- `Source/Core/UICommon/ResourcePack/ResourcePack.cpp`
- `Source/Core/UICommon/ResourcePack/Manifest.h`
- `Source/Core/UICommon/ResourcePack/Manager.h`

---

## High-Resolution Textures

Dolphin's texture replacement system maps original GameCube/Wii textures to high-resolution versions stored on disk.

### Texture Identification
Textures are identified using a hash-based naming scheme. The `HiresTexture::Search` function uses `TextureInfo` to calculate a unique name for the emulated texture [Source/Core/VideoCommon/HiresTextures.cpp:163-165](). It checks for:
1. **Exact Match**: Full hash including format and palette.
2. **Wildcards**: Matches that ignore the TLUT (palette) hash or the base texture hash [Source/Core/VideoCommon/HiresTextures.cpp:41-70]().

### Arbitrary Mipmaps
Dolphin supports "Arbitrary Mipmaps," where mip levels are not just downscaled versions of the base image but contain different content (common in games like *Sonic Gems Collection*). These are identified by an `_arb` suffix in the filename [Source/Core/VideoCommon/HiresTextures.cpp:108-111]().

### Implementation Diagram: Texture Loading Flow
The following diagram illustrates how the `TextureCacheBase` interacts with `HiresTexture` to provide custom assets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Requests Texture"]
        B["Dolphin Checks Disk"]
        C["High-Res Texture Found"]
    end

    subgraph "Code Entity Space"
        A --> TCB_Get["TextureCacheBase::GetTexture()"]
        TCB_Get --> HI_Search["HiresTexture::Search(TextureInfo)"]
        HI_Search --> DFAL_Watch["DirectFilesystemAssetLibrary::Watch()"]
        DFAL_Watch --> CRM_Load["CustomResourceManager::GetTextureDataFromAsset()"]
        CRM_Load --> TCB_Entry["TCacheEntry::hires_texture"]
    end
```

**Sources:**
- `Source/Core/VideoCommon/HiresTextures.cpp:29-71, 163-182`
- `Source/Core/VideoCommon/TextureCacheBase.h:173-176`
- `Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:44-46`

---

## Graphics Mod System

The Graphics Mod system is a modern, programmable framework that allows for sophisticated modifications beyond simple texture replacement. It integrates directly into the `VertexManagerBase` and `TextureCacheBase`.

### GraphicsModManager
The `GraphicsModManager` acts as the central hub for the modding runtime. It tracks active mods and handles the lifecycle of custom shaders and materials. It is triggered during configuration changes in the `TextureCacheBase::OnConfigChanged` [Source/Core/VideoCommon/TextureCacheBase.cpp:156-175]().

### Custom Pipeline Actions
Graphics mods can inject custom logic into the rendering pipeline. The `VertexManagerBase` maintains a `m_custom_shader_cache` to store compiled versions of mod-provided shaders [Source/Core/VideoCommon/VertexManagerBase.cpp:127-130](). 

Key integration points:
- **Shader Injection**: During `VertexManagerBase::Flush`, the system checks if a graphics mod requires a specialized shader for the current draw call [Source/Core/VideoCommon/VertexManagerBase.cpp:160-170]().
- **Resource Management**: The `CustomResourceManager` loads complex assets (meshes, materials, and shaders) using the `DirectFilesystemAssetLibrary` [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:162-165]().

### Data Flow: Modded Rendering
This diagram shows the relationship between the BP (Baseboard/Graphics Processor) registers and the Graphics Mod runtime.

```mermaid
graph LR
    subgraph "BP System"
        BPW["BPWritten()"]
        BPM["bpmem"]
    end

    subgraph "Graphics Mod Runtime"
        GMM["GraphicsModManager"]
        CSC["CustomShaderCache"]
        VMB["VertexManagerBase::Flush()"]
    end

    BPW -- "Update State" --> BPM
    BPM -- "Notify Changes" --> GMM
    GMM -- "Invalidate/Update" --> CSC
    VMB -- "Lookup Mod Shader" --> CSC
    CSC -- "Provide Pipeline" --> VMB
```

**Sources:**
- `Source/Core/VideoCommon/VertexManagerBase.cpp:127-130, 153-170`
- `Source/Core/VideoCommon/TextureCacheBase.cpp:148-175`
- `Source/Core/VideoCommon/BPStructs.cpp:55-112`

---

## Asset Library and Filesystem

The `DirectFilesystemAssetLibrary` provides the abstraction for loading various custom asset types from the host filesystem.

### Supported Asset Types
| Asset Type | Data Structure | Description |
| :--- | :--- | :--- |
| **Texture** | `CustomTextureData` | Supports PNG/DDS with custom mip levels [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:29-40](). |
| **Shader** | `RasterSurfaceShaderData` | Custom vertex and pixel shader sources with JSON metadata [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:44-46](). |
| **Material** | `MaterialData` | JSON-defined material properties and texture bindings [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:162-165](). |
| **Mesh** | `MeshData` | Custom geometry for injection or replacement [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:220-222](). |

### Runtime Loading
The library uses `picojson` to parse metadata files [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:129-135](). Shaders support an inclusion system via `ShaderIncluder`, allowing mods to reference shared GLSL/HLSL snippets located in the `Sys/GraphicsMods/Builtin/Shaders` directory [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:153-157]().

**Sources:**
- `Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:44-160, 162-218`
- `Source/Core/VideoCommon/Assets/CustomAssetLibrary.h`

---

## Dynamic Input Textures

The system allows textures to be updated dynamically based on emulated input state (e.g., showing different button prompts for different controllers). This is handled via the `GraphicsModActionData`, which bridges the `InputCommon` state with the `TextureCacheBase` at runtime.

When an input texture is requested, the `TextureCacheBase` checks for registered dynamic mappings. If found, it bypasses the standard `TCacheEntry` hash and pulls the current frame's texture from the `GraphicsModManager` [Source/Core/VideoCommon/TextureCacheBase.cpp:167-175]().

**Sources:**
- `Source/Core/VideoCommon/TextureCacheBase.cpp:167-175`
- `Source/Core/VideoCommon/GraphicsModSystem/Runtime/GraphicsModActionData.h`

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Data/dolphin-emu-nogui.6
- Data/dolphin-emu.6
- Installer/dolphin-emu.spec
- Languages/po/ar.po
- Languages/po/ca.po
- Languages/po/cs.po
- Languages/po/de.po
- Languages/po/el.po
- Languages/po/es.po
- Languages/po/fa.po
- Languages/po/fr.po
- Languages/po/hu.po
- Languages/po/it.po
- Languages/po/ja.po
- Languages/po/ko.po
- Languages/po/nl.po
- Languages/po/pl.po
- Languages/po/pt_BR.po
- Languages/po/qt-strings.pot
- Languages/po/ru.po
- Languages/po/tr.po
- Languages/po/zh_CN.po
- Languages/update-source-strings.sh
- Languages/update-translated-strings.sh
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/jni/AchievementAdapter.cpp
- Source/Core/AudioCommon/CubebStream.cpp
- Source/Core/AudioCommon/CubebStream.h
- Source/Core/AudioCommon/CubebUtils.cpp
- Source/Core/AudioCommon/CubebUtils.h
- Source/Core/Common/Assert.h
- Source/Core/Common/FormatUtil.h
- Source/Core/Common/Logging/Log.h
- Source/Core/Common/Logging/LogManager.cpp
- Source/Core/Common/Logging/LogManager.h
- Source/Core/Common/MsgHandler.cpp
- Source/Core/Common/MsgHandler.h
- Source/Core/Core/HW/EXI/EXI_DeviceMic.cpp
- Source/Core/Core/HW/EXI/EXI_DeviceMic.h
- Source/Core/DolphinQt/Config/LogConfigWidget.cpp
- Source/Core/DolphinQt/Config/LogConfigWidget.h
- Source/Core/DolphinQt/Translation.cpp
- Source/Core/VideoCommon/VideoCommon.h

</details>



Dolphin utilizes two distinct localization systems to support its cross-platform nature: a **gettext-based PO system** for the Qt desktop frontend and core library messages, and the **Android String Resource system** for the mobile application.

## Qt and Core Localization (PO-based)

The desktop frontend and the shared core library use the industry-standard `gettext` workflow. Translatable strings in the C++ source code are marked using the `tr()` function (for Qt classes) or the `_trans()` macro (for core messages) [Source/Core/DolphinQt/Translation.cpp:1-50]().

### Data Flow and Workflow

The translation process follows a cyclic workflow involving source extraction, template generation, and translation merging.

1.  **Extraction**: The `Languages/update-source-strings.sh` script scans the `Source/` directory for translatable markers.
2.  **Template**: It generates/updates `Languages/po/dolphin-emu.pot`, which acts as the master template containing all unique `msgid` entries.
3.  **Translation**: Translators use the `.pot` file to update language-specific `.po` files (e.g., `Languages/po/fr.po` [Languages/po/fr.po:1-30](), `Languages/po/es.po` [Languages/po/es.po:1-45]()).
4.  **Runtime Loading**: At startup, the `Translation` class in the Qt frontend detects the system locale and loads the corresponding compiled `.mo` or `.qm` files.

### PO File Structure
Each `.po` file contains metadata and translation pairs. The `msgid` represents the original English string, and `msgstr` contains the translation.

| Field | Description | Example (from `pt_BR.po`) |
| :--- | :--- | :--- |
| **Reference** | Source file and line number | `#: Source/Android/jni/MainAndroid.cpp:415` [Languages/po/pt_BR.po:61]() |
| **msgid** | Original source string | `msgid "JIT is not active"` [Languages/po/pt_BR.po:63]() |
| **msgstr** | Translated string | `msgstr "JIT não está ativo"` [Languages/po/pt_BR.po:64]() |

### C++ String Space to PO Space
The following diagram illustrates how strings move from the C++ source code into the localization files.

**String Extraction Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SRC1["Source/Core/Common/MsgHandler.cpp"]
        SRC2["Source/Core/DolphinQt/MainWindow.cpp"]
        M_TRANS["_trans() / tr() Macros"]
    end

    subgraph "Natural Language Space"
        POT["Languages/po/dolphin-emu.pot (Template)"]
        PO_FR["Languages/po/fr.po (French)"]
        PO_ES["Languages/po/es.po (Spanish)"]
    end

    SRC1 --> M_TRANS
    SRC2 --> M_TRANS
    M_TRANS -- "update-source-strings.sh" --> POT
    POT -- "Merge" --> PO_FR
    POT -- "Merge" --> PO_ES
```
**Sources:** [Languages/update-source-strings.sh](), [Languages/po/fr.po:1-100](), [Languages/po/es.po:1-100]()

## Android Localization

Dolphin's Android frontend uses the native Android resource system. Strings are defined in XML files within the `res/values/` directory.

### String Resources (`strings.xml`)
Standard UI labels, button text, and descriptions are stored in `strings.xml`. These strings are accessed in Kotlin/Java code via the `R.string.<name>` identifier [Source/Android/app/src/main/res/values/strings.xml:1-100]().

*   **Static Strings**: Simple key-value pairs like `<string name="app_name">Dolphin Emulator</string>` [Source/Android/app/src/main/res/values/strings.xml:5]().
*   **Formatted Strings**: Strings containing placeholders for dynamic data, such as `<string name="game_settings">Game Settings: %1$s</string>` [Source/Android/app/src/main/res/values/strings.xml:65]().

### Array Resources (`arrays.xml`)
Lists used in dropdown menus (Spinners) or `ListPreference` components are stored in `arrays.xml`. These often consist of two parts: `Entries` (user-visible translated text) and `Values` (internal programmatic identifiers) [Source/Android/app/src/main/res/values/arrays.xml:1-50]().

Example:
*   **Entries**: `@string/language_english`, `@string/language_german` [Source/Android/app/src/main/res/values/arrays.xml:70-71]().
*   **Values**: `0`, `1` [Source/Android/app/src/main/res/values/arrays.xml:78-79]().

### UI Implementation
The `SettingsFragmentPresenter` handles the loading of these strings into the UI. It uses `context.getString(R.string.<id>)` to fetch the localized version based on the device's current locale [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:84-86]().

**Android Resource Mapping Diagram**
```mermaid
graph LR
    subgraph "Code Entity Space (Kotlin)"
        PRES["SettingsFragmentPresenter.kt"]
        R_STR["R.string.game_settings"]
    end

    subgraph "Resource Space (XML)"
        S_XML["res/values/strings.xml"]
        A_XML["res/values/arrays.xml"]
    end

    PRES -- "getString()" --> R_STR
    R_STR -- "Lookup" --> S_XML
    S_XML -- "References" --> A_XML
```
**Sources:** [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:81-90](), [Source/Android/app/src/main/res/values/strings.xml:60-70]()

## Runtime Translation Loading

### Qt Frontend
The initialization of the translation system occurs in the early stages of the application lifecycle.

1.  **Locale Detection**: The system queries the OS for the preferred language.
2.  **Translator Installation**: `QTranslator` objects are created for both Dolphin-specific strings and standard Qt strings (e.g., "OK", "Cancel" in dialogs).
3.  **Search Paths**: The application looks for compiled `.qm` files in the `Languages/` directory relative to the binary or in the user's data directory.

### Core Logging and Messages
The `LogManager` and `MsgHandler` systems interact with localization when emitting user-facing alerts.

*   **LogManager**: Handles technical logs. While the log types (e.g., `LogType::AUDIO`, `LogType::CORE`) have descriptive names, the actual log messages are often localized if they are intended for the `OSReport` or UI-visible console [Source/Core/Common/Logging/LogManager.cpp:95-156]().
*   **MsgHandler**: Functions like `Common::MsgHandler::Success` or `Warning` use localized strings to show popups to the user [Source/Core/Common/MsgHandler.cpp:57-160]().

**Sources:** [Source/Core/Common/Logging/LogManager.cpp:95-177](), [Source/Core/Common/MsgHandler.cpp:57-60](), [Source/Core/Common/Logging/Log.h:12-74]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Source/Core/AudioCommon/CMakeLists.txt
- Source/Core/Common/Arm64Emitter.cpp
- Source/Core/Common/Arm64Emitter.h
- Source/Core/Common/CMakeLists.txt
- Source/Core/Common/Crypto/bn.cpp
- Source/Core/Common/Crypto/bn.h
- Source/Core/Common/Crypto/ec.cpp
- Source/Core/Common/Crypto/ec.h
- Source/Core/Core/BootManager.cpp
- Source/Core/Core/CMakeLists.txt
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/DSP/DSPAccelerator.cpp
- Source/Core/Core/DSP/DSPAccelerator.h
- Source/Core/Core/DolphinAnalytics.cpp
- Source/Core/Core/DolphinAnalytics.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/HW/DSPHLE/UCodes/AESnd.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AESnd.h
- Source/Core/Core/HW/DSPHLE/UCodes/ASnd.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/ASnd.h
- Source/Core/Core/HW/DSPHLE/UCodes/AX.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AX.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXStructs.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXVoice.h
- Source/Core/Core/HW/DSPHLE/UCodes/AXWii.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/AXWii.h
- Source/Core/Core/HW/DSPHLE/UCodes/CARD.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/CARD.h
- Source/Core/Core/HW/DSPHLE/UCodes/GBA.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/GBA.h
- Source/Core/Core/HW/DSPHLE/UCodes/INIT.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/INIT.h
- Source/Core/Core/HW/DSPHLE/UCodes/ROM.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/ROM.h
- Source/Core/Core/HW/DSPHLE/UCodes/UCodes.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/UCodes.h
- Source/Core/Core/HW/DSPHLE/UCodes/Zelda.cpp
- Source/Core/Core/HW/DSPHLE/UCodes/Zelda.h
- Source/Core/Core/HW/DVD/DVDInterface.cpp
- Source/Core/Core/HW/DVD/DVDInterface.h
- Source/Core/Core/HW/DVD/DVDThread.cpp
- Source/Core/Core/HW/DVD/DVDThread.h
- Source/Core/Core/HW/HW.cpp
- Source/Core/Core/HW/Memmap.cpp
- Source/Core/Core/HW/Memmap.h
- Source/Core/Core/HW/VideoInterface.cpp
- Source/Core/Core/HW/VideoInterface.h
- Source/Core/Core/IOS/DI/DI.cpp
- Source/Core/Core/IOS/DI/DI.h
- Source/Core/Core/IOS/ES/ES.cpp
- Source/Core/Core/IOS/ES/ES.h
- Source/Core/Core/IOS/ES/Formats.cpp
- Source/Core/Core/IOS/ES/Formats.h
- Source/Core/Core/IOS/ES/Identity.cpp
- Source/Core/Core/IOS/ES/NandUtils.cpp
- Source/Core/Core/IOS/ES/TitleContents.cpp
- Source/Core/Core/IOS/ES/TitleInformation.cpp
- Source/Core/Core/IOS/ES/TitleManagement.cpp
- Source/Core/Core/IOS/ES/Views.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.h
- Source/Core/Core/IOS/IOS.cpp
- Source/Core/Core/IOS/IOS.h
- Source/Core/Core/IOS/IOSC.cpp
- Source/Core/Core/IOS/IOSC.h
- Source/Core/Core/IOS/MIOS.cpp
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.cpp
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.h
- Source/Core/Core/PowerPC/Jit64/Jit.cpp
- Source/Core/Core/PowerPC/Jit64/Jit.h
- Source/Core/Core/PowerPC/Jit64/Jit64_Tables.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.h
- Source/Core/Core/PowerPC/Jit64/Jit_Branch.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Paired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_SystemRegisters.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_BackPatch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Branch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_FloatingPoint.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Integer.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStore.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Paired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_SystemRegisters.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Tables.cpp
- Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.h
- Source/Core/Core/PowerPC/JitArmCommon/BackPatch.h
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.cpp
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.h
- Source/Core/Core/PowerPC/JitCommon/JitBase.cpp
- Source/Core/Core/PowerPC/JitCommon/JitBase.h
- Source/Core/Core/PowerPC/JitCommon/JitCache.cpp
- Source/Core/Core/PowerPC/JitCommon/JitCache.h
- Source/Core/Core/PowerPC/JitInterface.cpp
- Source/Core/Core/PowerPC/JitInterface.h
- Source/Core/Core/PowerPC/MMU.cpp
- Source/Core/Core/PowerPC/MMU.h
- Source/Core/Core/System.cpp
- Source/Core/Core/System.h
- Source/Core/DiscIO/CMakeLists.txt
- Source/Core/DiscIO/Volume.cpp
- Source/Core/DiscIO/Volume.h
- Source/Core/DiscIO/VolumeGC.cpp
- Source/Core/DiscIO/VolumeGC.h
- Source/Core/DiscIO/VolumeWad.cpp
- Source/Core/DiscIO/VolumeWad.h
- Source/Core/DiscIO/VolumeWii.cpp
- Source/Core/DiscIO/VolumeWii.h
- Source/Core/DolphinLib.props
- Source/Core/UICommon/CMakeLists.txt
- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoCommon/CMakeLists.txt
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h
- Source/UnitTests/Common/Crypto/EcTest.cpp
- Source/UnitTests/Core/DSP/DSPAcceleratorTest.cpp
- Source/UnitTests/Core/PageFaultTest.cpp

</details>



This glossary defines codebase-specific terms, hardware terminology, and domain concepts used throughout the Dolphin Emulator project. It serves as a technical reference for engineers to understand the implementation details and data flow of the emulated GameCube and Wii systems.

## Hardware Terminology

| Term | Definition |
| :--- | :--- |
| **PPC** | PowerPC. Specifically, the "Gekko" (GameCube) or "Broadway" (Wii) CPU architecture [Source/Core/Core/PowerPC/PowerPC.h](). |
| **DSP** | Digital Signal Processor. A 16-bit processor used for audio mixing and effects [Source/Core/Core/HW/DSP.cpp:1-10](). |
| **EFB** | Embedded Frame Buffer. On-chip memory in the GPU used for rendering before copying to main RAM (XFB) [Source/Core/Core/VideoCommon/PixelShaderGen.cpp:34-36](). |
| **XFB** | External Frame Buffer. The region of main RAM (MEM1) from which the Video Interface (VI) reads to output an image to the display [Source/Core/Core/HW/VideoInterface.cpp:1-20](). |
| **TEV** | Texture Environment Unit. A highly programmable fixed-function pipeline stage in the GPU used for combining texture and color data [Source/Core/Core/VideoCommon/PixelShaderGen.cpp:108-136](). |
| **FIFO** | First-In-First-Out. Refers to the command buffer interface where the CPU writes commands for the GPU to process [Source/Core/Core/HW/GPFifo.cpp:1-10](). |
| **IOS** | The operating system running on the Wii's Starlet (ARM) security processor [Source/Core/Core/IOS/IOS.cpp:1-10](). |
| **EXI** | External Interface. Used for communication with peripherals like Memory Cards, the IPL, and the BBA [Source/Core/Core/HW/EXI/EXI.cpp:1-10](). |

## CPU Emulation & JIT

### JIT (Just-In-Time) Compiler
The JIT translates PowerPC instructions into host machine code (x86_64 or ARM64) at runtime.
*   **Jit64**: The x86_64 backend. It uses `XEmitter` to generate machine code [Source/Core/Core/PowerPC/Jit64/Jit.cpp:4-50]().
*   **JitArm64**: The AArch64 backend. It uses `ARM64XEmitter` [Source/Core/Common/Arm64Emitter.cpp:77-88]().
*   **Fastmem**: A technique where the emulated guest memory is mapped into a specific region of the host's virtual address space, allowing the JIT to use host load/store instructions directly without manual address translation [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:138-158]().

### Register Management
The JIT uses a register cache to map PowerPC registers (GPRs, FPRs) to host registers.
*   **GPR Cache**: Manages the 32 general-purpose registers [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp:1-20]().
*   **FPR Cache**: Manages floating-point registers, often involving conversion between PPC's double-precision and the host's representation [Source/Core/Core/PowerPC/JitArm64/JitArm64_FloatingPoint.cpp:176-185]().

### CPU Data Flow
Title: "CPU Instruction Translation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["PPC Instruction (e.g., addi)"]
        Translation["Machine Code Generation"]
        Execution["Host Execution"]
    end

    subgraph "Code Entity Space"
        PPC["PowerPC::Interpreter::Execute"]
        JIT["Jit64::Jit() / JitArm64::Jit()"]
        Emitter["Gen::XEmitter / Arm64Gen::ARM64XEmitter"]
        BlockCache["JitBaseBlockCache"]
        
        PPC -- "If JIT enabled" --> JIT
        JIT -- "Generate code" --> Emitter
        Emitter -- "Store in" --> BlockCache
        BlockCache -- "Execute" --> Execution
    end
```
Sources: [Source/Core/Core/PowerPC/JitInterface.h:1-50](), [Source/Core/Core/PowerPC/Jit64/Jit.cpp:54-80](), [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:43-50]()

## Graphics Subsystem

### Shader Generation
Dolphin generates shaders dynamically based on the current GPU state (BP, CP, and XF registers).
*   **PixelShaderGen**: Generates pixel shaders representing the TEV stages [Source/Core/Core/VideoCommon/PixelShaderGen.cpp:165-180]().
*   **VertexShaderGen**: Generates vertex shaders handling transform and lighting (XF) [Source/Core/Core/VideoCommon/VertexShaderGen.cpp:1-20]().
*   **UberShaders**: Massive, all-encompassing shaders that can handle any GPU state, used to prevent compilation stutters [Source/Core/Core/VideoCommon/UberShaderPixel.cpp:1-30]().

### UID System
Shaders are identified by a Unique Identifier (UID) which is a hash of the relevant hardware state.
*   `PixelShaderUid`: Encapsulates TEV configuration, alpha test, and blending state [Source/Core/Core/VideoCommon/PixelShaderGen.cpp:165-175]().

Title: "GPU State to Shader Translation"
```mermaid
graph LR
    subgraph "Hardware State (BPMem)"
        TEV["TEV Stages"]
        Alpha["Alpha Test"]
        Blend["Blend Mode"]
    end

    subgraph "Code Entities"
        GetUID["GetPixelShaderUid()"]
        ShaderGen["PixelShaderGen::GeneratePixelShader()"]
        VideoBackend["AbstractGfx::CreatePIPELINE"]
    end

    TEV --> GetUID
    Alpha --> GetUID
    GetUID --> ShaderGen
    ShaderGen --> VideoBackend
```
Sources: [Source/Core/Core/VideoCommon/PixelShaderGen.cpp:165-190](), [Source/Core/Core/VideoCommon/VideoBackendBase.h:1-50]()

## Core & Configuration

### SConfig
The singleton `SConfig` manages the layered configuration system and game-specific metadata [Source/Core/Core/ConfigManager.cpp:61-75]().
*   **Layers**: Base, Global, Local, and Game-specific INIs [Source/Core/Core/ConfigManager.cpp:110-117]().
*   **GameID**: A 6-character unique identifier for GameCube/Wii titles (e.g., `GZLE01` for Zelda: Wind Waker) [Source/Core/Core/ConfigManager.cpp:121-125]().

### Core Lifecycle
The `Core` namespace manages the emulation thread and state transitions [Source/Core/Core/Core.cpp:94-114]().
*   **State**: `Uninitialized`, `Starting`, `Running`, `Paused`, `Stopping` [Source/Core/Core/Core.cpp:113-114]().
*   **EmuThread**: The main loop where CPU, Audio, and Video synchronization occurs [Source/Core/Core/Core.cpp:248-250]().

## I/O and Movie System

### DTM (Dolphin TAS Movie)
A file format used to record and playback controller inputs deterministically [Source/Core/Core/Movie.cpp:74-77]().
*   **Determinism**: Required for NetPlay and Movie playback. It ensures that the same inputs always result in the same game state [Source/Core/Core/Core.cpp:211-213]().
*   **Lag Counter**: Tracks frames where the game did not poll for input, critical for TAS (Tool-Assisted Speedrun) accuracy [Source/Core/Core/Movie.cpp:173-186]().

### DiscIO
The abstraction layer for reading game data from various formats (ISO, RVZ, WAD) [Source/Core/Core/HW/DVD/DVDInterface.cpp:1-20]().
*   **Volume**: Represents a playable disc or title [Source/Core/Core/ConfigManager.cpp:163-165]().

Sources:
*   CPU Emulation: [Source/Core/Core/PowerPC/Jit64/Jit.cpp](), [Source/Core/Core/PowerPC/JitArm64/Jit.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp]()
*   Graphics: [Source/Core/Core/VideoCommon/PixelShaderGen.cpp](), [Source/Core/Core/VideoCommon/VertexShaderGen.cpp]()
*   Core/Config: [Source/Core/Core/Core.cpp](), [Source/Core/Core/ConfigManager.cpp]()
*   I/O: [Source/Core/Core/Movie.cpp](), [Source/Core/Core/HW/DVD/DVDInterface.cpp]()