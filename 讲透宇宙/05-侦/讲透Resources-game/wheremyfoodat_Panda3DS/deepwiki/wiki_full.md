# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/img/KirbyAndroid.png](docs/img/KirbyAndroid.png)
- [docs/img/KirbyRobobot.png](docs/img/KirbyRobobot.png)
- [include/emulator.hpp](include/emulator.hpp)
- [include/loader/3dsx.hpp](include/loader/3dsx.hpp)
- [readme.md](readme.md)
- [src/core/loader/3dsx.cpp](src/core/loader/3dsx.cpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



Panda3DS is a High-Level Emulation (HLE) Nintendo 3DS emulator written in C++ with a focus on performance, accuracy, and innovative features. This document provides a technical overview of the emulator's architecture, core components, and execution model.

For specific information about building the emulator, see [Building and Configuration](#2).

## Emulator Architecture

Panda3DS follows a modular design with clear separation between core emulation components and frontend interfaces. The `Emulator` class serves as the central orchestrator that coordinates all subsystems.

```mermaid
graph TD
    subgraph "Core Emulation"
        Emulator["Emulator Class"] --> Memory["Memory System"]
        Emulator --> CPU["CPU (Dynarmic ARM11)"]
        Emulator --> GPU["GPU (PICA200)"]
        Emulator --> Kernel["Kernel"]
        Emulator --> Scheduler["Scheduler"]
        Emulator --> AudioDevice["Audio Device"]
        Emulator --> CheatsManager["Cheats Manager"]
        Emulator --> LuaManager["Lua Manager"]
        
        Memory --> FCRAM["FCRAM"]
        Memory --> VRAM["VRAM"]
        
        Kernel --> ThreadMgr["Thread Manager"]
        Kernel --> ServiceMgr["Service Manager"]
        
        ServiceMgr --> FSService["FS Service"]
        ServiceMgr --> GPUService["GPU Service"]
        ServiceMgr --> HIDService["HID Service"]
        ServiceMgr --> DSPService["DSP Service"]
        ServiceMgr --> APTService["APT Service"]
        ServiceMgr --> OtherServices["Other Services"]
        
        GPU --> Renderer["Renderer"]
        Renderer --> RendererTypes["Multiple Backend Types"]
        
        CPU --> DynamicRecompiler["Dynarmic Recompiler"]
    end
    
    subgraph "User Interfaces"
        Emulator --> QtFrontend["Qt GUI Frontend"]
        Emulator --> SDLFrontend["SDL Frontend"]
        Emulator --> LibretroFrontend["Libretro Frontend"]
    end
    
    subgraph "ROM Loading"
        Emulator --> ROMLoaders["ROM Loaders"]
        ROMLoaders --> NCSD_Loader["NCSD Loader (.3ds)"]
        ROMLoaders --> NCCH_Loader["NCCH Loader (.cxi)"]
        ROMLoaders --> ThreeDSX_Loader["3DSX Loader (.3dsx)"]
        ROMLoaders --> ELF_Loader["ELF Loader (.elf)"]
    end
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-48](), [readme.md:1-37]()

## Core Components

### Emulator Class

The `Emulator` class is the central controller that manages the entire emulation process. It:
- Initializes and coordinates all subsystems
- Handles ROM loading
- Manages the emulation lifecycle (pause, resume, reset)
- Facilitates communication between components
- Executes frames and maintains timing

```mermaid
classDiagram
    class Emulator {
        +EmulatorConfig config
        +CPU cpu
        +GPU gpu
        +Memory memory
        +Kernel kernel
        +Scheduler scheduler
        +AudioDevice audioDevice
        +Cheats cheats
        +LuaManager lua
        +ROMType romType
        +bool running
        +runFrame()
        +pollScheduler()
        +loadROM(path)
        +reset(ReloadOption)
        +pause()
        +resume()
    }
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-48]()

### Memory System

The memory system (`Memory` class) emulates the 3DS memory architecture, including:
- FCRAM (Fast Cycle RAM) - main system memory
- VRAM (Video RAM) - graphics memory
- Management of virtual memory mapping
- Loading of ROM formats into appropriate memory regions

Sources: [include/emulator.hpp:44](), [src/emulator.cpp:22]()

### CPU Emulation

Panda3DS uses Dynarmic, a dynamic recompiler (JIT) for ARM11 emulation. The CPU component:
- Translates ARM11 instructions to host machine code on-the-fly
- Manages CPU state and registers
- Handles system calls (SVCs) through the kernel
- Executes code in frame-based timing

Sources: [include/emulator.hpp:43](), [src/emulator.cpp:22](), [CMakeLists.txt:307-315]()

### Graphics System

The GPU component emulates the PICA200 graphics processor of the 3DS:
- Multiple rendering backends (OpenGL, Vulkan, Metal, Software, Null)
- Shader translation and execution
- Texture and framebuffer management
- Display output to frontend

For detailed information about the graphics system, see [Graphics System](#4).

Sources: [include/emulator.hpp:44](), [src/emulator.cpp:22](), [CMakeLists.txt:490-528](), [CMakeLists.txt:530-592]()

### Kernel and Service System

The kernel subsystem implements OS-level functionality:
- Thread management
- Memory management
- Service requests handling
- Events, timers, and synchronization primitives

The Service Manager handles communication between the emulated application and system services:
- File system operations
- Input handling
- Graphics services
- Audio services
- Many other system services

For more information on services, see [Service System](#5).

Sources: [include/emulator.hpp:46](), [src/emulator.cpp:22](), [CMakeLists.txt:334-340](), [CMakeLists.txt:341-353]()

### Audio System

The audio subsystem consists of:
- DSP (Digital Signal Processor) emulation
- Audio device interface
- Audio decoding and mixing

For more details on audio emulation, see [Audio System](#6).

Sources: [include/emulator.hpp:47-48](), [src/emulator.cpp:31-35](), [CMakeLists.txt:371-374]()

## ROM Loading and Execution

Panda3DS supports multiple ROM formats:

| Format | File Extensions | Description |
|--------|----------------|-------------|
| NCSD | .3ds, .cci | Nintendo Content SDcard format - full cartridge dumps |
| NCCH/CXI | .cxi, .app, .ncch | Nintendo Content Container Header - executable containers |
| 3DSX | .3dsx | Homebrew executable format used by homebrew launcher |
| ELF | .elf, .axf | Standard executable format, used for testing and homebrew |

The ROM loading process:
1. Determine the ROM format based on file extension
2. Parse the ROM headers and verify format
3. Load code, data, and resources into memory
4. Set up initial CPU state and memory mappings
5. Begin execution

```mermaid
flowchart TD
    Start["loadROM(path)"] --> CheckFormat{"Determine Format\nby extension"}
    CheckFormat -->|".3ds, .cci"| LoadNCSD["loadNCSD(path, ROMType::NCSD)"]
    CheckFormat -->|".cxi, .app, .ncch"| LoadCXI["loadNCSD(path, ROMType::CXI)"]
    CheckFormat -->|".3dsx"| Load3DSX["load3DSX(path)"]
    CheckFormat -->|".elf, .axf"| LoadELF["loadELF(path)"]
    
    LoadNCSD --> ProcessROM["Process ROM:\n1. Map to memory\n2. Set CPU entrypoint\n3. Initialize kernel"]
    LoadCXI --> ProcessROM
    Load3DSX --> ProcessROM
    LoadELF --> ProcessROM
    
    ProcessROM --> Resume["resume()\nBegin execution"]
```

Sources: [src/emulator.cpp:222-279](), [src/emulator.cpp:288-304](), [src/emulator.cpp:306-316](), [src/emulator.cpp:319-347](), [src/core/loader/3dsx.cpp:234-288]()

## Execution Flow

The emulator operates on a frame-based execution model:

1. **Frame Execution**:
   - `runFrame()` is called to execute one frame of CPU instructions
   - The GPU renders graphics for the frame
   - Cheats (if enabled) are processed

2. **Scheduler Events**:
   - VBlank events trigger frame completion
   - Timer events are processed
   - DSP (audio) processing occurs

```mermaid
sequenceDiagram
    participant Frontend
    participant Emulator
    participant CPU
    participant GPU
    participant Scheduler
    participant ServiceMgr
    
    Frontend->>Emulator: runFrame()
    Emulator->>+CPU: runFrame()
    CPU->>-Emulator: return
    Emulator->>+GPU: display()
    GPU->>-Emulator: return
    Emulator->>Emulator: pollScheduler()
    
    loop Until no pending events
        Emulator->>Scheduler: Check events
        Scheduler-->>Emulator: VBlank event
        Emulator->>ServiceMgr: Send VBlank interrupts
        Scheduler-->>Emulator: UpdateTimers event
        Emulator->>Kernel: pollTimers()
        Scheduler-->>Emulator: RunDSP event
        Emulator->>DSP: runAudioFrame()
    end
```

Sources: [src/emulator.cpp:137-151](), [src/emulator.cpp:153-194]()

## Frontend Interfaces

Panda3DS supports multiple frontend interfaces:

1. **Qt GUI Frontend**: A full-featured graphical user interface with configuration options, debugging tools, and a modern look and feel.

2. **SDL Frontend**: A minimal interface focusing on emulation with basic input handling and display, ideal for performance-focused use.

3. **Libretro Core**: Integration with emulation frontends like RetroArch, allowing use of their features and UI.

For more information on the user interfaces, see [User Interfaces](#7).

Sources: [CMakeLists.txt:713-796](), [readme.md:17-31]()

## Special Features

Panda3DS includes several unique features:

1. **Lua Scripting**: Allows users to write scripts that can interact with the emulator and running games, useful for debugging, automation, and mods.

2. **Cheat System**: Supports Action Replay-style cheats with a built-in manager.

3. **RomFS Extraction**: Ability to extract game files from RomFS partitions.

4. **Amiibo Support**: Implementation of NFC functionality for Amiibo figures.

5. **Multiple Graphics Backends**: Support for OpenGL, Vulkan, Metal, and software rendering.

Sources: [include/emulator.hpp:52-53](), [src/emulator.cpp:22-23](), [src/emulator.cpp:396-433](), [CMakeLists.txt:229-241]()

## Build System and Configuration

Panda3DS uses CMake as its build system with numerous configuration options:

| Option | Description |
|--------|-------------|
| `ENABLE_OPENGL` | Enable OpenGL rendering backend |
| `ENABLE_VULKAN` | Enable Vulkan rendering backend |
| `ENABLE_METAL` | Enable Metal rendering backend (Apple platforms) |
| `ENABLE_QT_GUI` | Build with Qt GUI instead of SDL frontend |
| `ENABLE_LUAJIT` | Enable Lua scripting support |
| `ENABLE_DISCORD_RPC` | Enable Discord integration |
| `ENABLE_USER_BUILD` | Make a user-facing build with optimizations |

For a complete guide on building and configuration options, see [Build System](#2.1) and [Configuration Options](#2.2).

Sources: [CMakeLists.txt:48-68](), [readme.md:50-64]()

## Conclusion

Panda3DS is a modern 3DS emulator with a focus on performance, accuracy, and innovative features. Its modular architecture allows for flexible frontend options and rendering backends, while the core emulation components provide increasingly accurate Nintendo 3DS emulation.

As development continues, compatibility with commercial games and homebrew applications continues to improve, making Panda3DS a valuable addition to the 3DS emulation landscape.

Sources: [readme.md:1-49]()

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Android_Build.yml](.github/workflows/Android_Build.yml)
- [.github/workflows/HTTP_Build.yml](.github/workflows/HTTP_Build.yml)
- [.github/workflows/Hydra_Build.yml](.github/workflows/Hydra_Build.yml)
- [.github/workflows/Linux_AppImage_Build.yml](.github/workflows/Linux_AppImage_Build.yml)
- [.github/workflows/Linux_Build.yml](.github/workflows/Linux_Build.yml)
- [.github/workflows/MacOS_Build.yml](.github/workflows/MacOS_Build.yml)
- [.github/workflows/Qt_Build.yml](.github/workflows/Qt_Build.yml)
- [.github/workflows/Windows_Build.yml](.github/workflows/Windows_Build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [include/config.hpp](include/config.hpp)
- [include/emulator.hpp](include/emulator.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [src/config.cpp](src/config.cpp)
- [src/emulator.cpp](src/emulator.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/renderer.cpp](src/renderer.cpp)
- [third_party/cryptopp/CMakeLists.txt](third_party/cryptopp/CMakeLists.txt)

</details>



This document explains how to build Panda3DS from source code and configure the emulator for optimal performance. It covers the build system setup, compilation process across different platforms, and configuration options that control emulator behavior.

## Build System Overview

Panda3DS uses CMake as its build system, which provides cross-platform build capabilities. The project supports multiple architectures and platforms including Windows, macOS, Linux, Android, and iOS.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CMake[("CMake System")]
        BuildOpts["Build Options"]
        RendererOpts["Renderer Options"]
        Platforms["Target Platforms"]
        Deps["Dependencies"]
    end

    subgraph "Platforms"
        Windows["Windows"]
        MacOS["macOS"]
        Linux["Linux"]
        Android["Android"]
        iOS["iOS"]
    end

    subgraph "Renderers"
        OpenGL["OpenGL/GLES Renderer"]
        Vulkan["Vulkan Renderer"]
        Metal["Metal Renderer (Apple)"]
        Software["Software Renderer"]
        Null["Null Renderer"]
    end

    subgraph "Frontends"
        Qt["Qt GUI Frontend"]
        SDL["SDL Frontend"]
        Libretro["Libretro Core"]
    end

    CMake --> BuildOpts
    CMake --> RendererOpts
    CMake --> Platforms
    CMake --> Deps

    BuildOpts --> |Generate| BuildSystem["Platform Build Files"]
    BuildOpts --> |Controls| Features["Feature Set"]
    
    RendererOpts --> OpenGL
    RendererOpts --> Vulkan
    RendererOpts --> Metal
    RendererOpts --> Software
    RendererOpts --> Null

    Platforms --> Windows
    Platforms --> MacOS
    Platforms --> Linux
    Platforms --> Android
    Platforms --> iOS

    BuildOpts --> Qt
    BuildOpts --> SDL
    BuildOpts --> Libretro
```

Sources: [CMakeLists.txt:1-150](), [CMakeLists.txt:151-300](), [CMakeLists.txt:301-450]()

## Prerequisites

Before building Panda3DS, you need to install the following dependencies:

| Platform | Required Dependencies |
|----------|------------------------|
| All      | CMake 3.11+ (3.16+ for macOS), C++20 compiler, Git |
| Windows  | Visual Studio 2019+, Vulkan SDK (optional) |
| macOS    | Xcode, Vulkan SDK (optional) |
| Linux    | GCC/Clang, development libraries (X11, OpenGL, Wayland), Vulkan SDK (optional) |
| Android  | Android NDK, Gradle |
| iOS      | Xcode |

Additional dependencies will be fetched during the build process via Git submodules.

Sources: [CMakeLists.txt:1-20]()

## Setting Up the Build Environment

### Getting the Source Code

First, clone the repository and initialize the submodules:

```bash
git clone https://github.com/wheremyfoodat/Panda3DS
cd Panda3DS
git submodule update --init --recursive
```

### Build Options

Panda3DS offers numerous build options that can be configured through CMake:

| Option | Description | Default |
|--------|-------------|---------|
| DISABLE_PANIC_DEV | Make builds with fewer and less intrusive assertions | ON |
| GPU_DEBUG_INFO | Enable additional GPU debugging information | OFF |
| ENABLE_OPENGL | Enable OpenGL rendering backend | ON |
| ENABLE_VULKAN | Enable Vulkan rendering backend | ON |
| ENABLE_METAL | Enable Metal rendering backend (if available) | ON |
| ENABLE_WAYLAND | Enable Wayland support on Linux | ON |
| ENABLE_LTO | Enable link-time optimization | OFF |
| ENABLE_TESTS | Compile unit tests | OFF |
| ENABLE_USER_BUILD | Enable user-facing build with optimizations | OFF |
| ENABLE_HTTP_SERVER | Enable HTTP server for Discord bot support | OFF |
| ENABLE_DISCORD_RPC | Enable Discord Rich Presence support | ON |
| ENABLE_LUAJIT | Enable Lua scripting support | ON |
| ENABLE_QT_GUI | Enable Qt GUI frontend (otherwise SDL) | OFF |
| USE_SYSTEM_SDL2 | Use system SDL2 instead of bundled version | OFF |
| ENABLE_GIT_VERSIONING | Enable Git versioning | ON |
| BUILD_HYDRA_CORE | Build a Hydra core | OFF |
| BUILD_LIBRETRO_CORE | Build a Libretro core | OFF |
| ENABLE_RENDERDOC_API | Build with Renderdoc capture API support | ON |
| DISABLE_SSE4 | Disable SSE4 instructions (may impact performance) | OFF |
| USE_LIBRETRO_AUDIO | Use Libretro audio device with Libretro core | OFF |

Sources: [CMakeLists.txt:42-68]()

## Building for Different Platforms

### Windows

```mermaid
flowchart LR
    subgraph "Windows Build Process"
        GitClone["Git Clone"] --> InitSubmodules["Initialize Submodules"]
        InitSubmodules --> ConfigureCMake["Configure CMake"]
        ConfigureCMake --> BuildProject["Build Project"]
        BuildProject --> RunEmulator["Run Emulator"]
    end

    subgraph "CMake Command"
        CmdDir["cmake -B build"]
        CmdType["-DCMAKE_BUILD_TYPE=Release"]
        CmdOpts["Options (e.g., -DENABLE_QT_GUI=ON)"]
    end

    ConfigureCMake --> CmdDir
    ConfigureCMake --> CmdType
    ConfigureCMake --> CmdOpts
```

To build on Windows:

1. Open a command prompt or PowerShell window
2. Navigate to the source directory
3. Run:
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release [OPTIONS]
cmake --build build --config Release
```

For a GUI frontend with Qt:
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DENABLE_QT_GUI=ON
cmake --build build --config Release
```

The executable will be created in the `build\Release` directory.

Sources: [.github/workflows/Windows_Build.yml:1-47]()

### macOS

To build on macOS:

1. Open Terminal
2. Navigate to the source directory
3. Run:
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release [OPTIONS]
cmake --build build --config Release
```

For universal builds (x86_64 + ARM64), you need to build separate binaries and combine them.

For Metal renderer support (which is default on iOS and optional on macOS):
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DENABLE_METAL=ON
```

Sources: [.github/workflows/MacOS_Build.yml:1-95]()

### Linux

To build on Linux:

1. Open a terminal
2. Install dependencies:
```bash
sudo apt install libx11-dev libgl1 libglx-mesa0 mesa-common-dev libfuse2 libwayland-dev
```
3. Navigate to the source directory
4. Run:
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release [OPTIONS]
cmake --build build --config Release
```

For a graphical frontend with Qt:
```bash
sudo apt install qt6-base-dev qt6-base-private-dev qt6-tools-dev
cmake -B build -DCMAKE_BUILD_TYPE=Release -DENABLE_QT_GUI=ON
cmake --build build
```

Sources: [.github/workflows/Linux_Build.yml:1-56](), [.github/workflows/Linux_AppImage_Build.yml:1-59]()

### Android

Android builds require the Android NDK and are typically built using a combination of CMake and Gradle:

1. Set up the Android SDK and NDK
2. Navigate to the source directory
3. Apply GLES compatibility patch if needed
4. Configure and build:
```bash
cmake -B build -DBUILD_HYDRA_CORE=1 -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=${ANDROID_NDK_ROOT}/build/cmake/android.toolchain.cmake -DANDROID_ABI=arm64-v8a
cmake --build build --config Release
```
5. Then build the Android APK:
```bash
cd src/pandroid
./gradlew assembleRelease
```

Sources: [.github/workflows/Android_Build.yml:1-146]()

## Special Build Types

### Libretro Core

Panda3DS can be built as a Libretro core for use with RetroArch or other Libretro frontends:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_LIBRETRO_CORE=ON
cmake --build build --config Release
```

The output will be a shared library (`panda3ds_libretro.dll`, `.so`, or `.dylib` depending on platform).

Sources: [.github/workflows/Hydra_Build.yml:37-56](), [src/libretro_core.cpp:1-50]()

### Hydra Core

For compatibility with certain applications, Panda3DS can be built as a Hydra core:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_HYDRA_CORE=ON
cmake --build build --config Release
```

Sources: [.github/workflows/Hydra_Build.yml:18-40]()

## Configuration System

Panda3DS uses a configuration system based on TOML files to store user preferences. This section explains how this system works and the available options.

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigFile["config.toml"] --> EmulatorConfig["EmulatorConfig Class"]
        EmulatorConfig --> |Initializes| Emulator["Emulator Components"]
    end
    
    subgraph "Config Categories"
        General["General Settings"]
        Window["Window Settings"]
        GPU["GPU Settings"]
        Audio["Audio Settings"]
        Battery["Battery Settings"]
        SD["SD Card Settings"]
        UI["UI Settings"]
    end
    
    EmulatorConfig --> General
    EmulatorConfig --> Window
    EmulatorConfig --> GPU
    EmulatorConfig --> Audio
    EmulatorConfig --> Battery
    EmulatorConfig --> SD
    EmulatorConfig --> UI
    
    General --> |Affects| Emulator
    Window --> |Affects| Emulator
    GPU --> |Affects| RendererType["Renderer Selection"]
    Audio --> |Affects| AudioDevice["Audio System"]
    Battery --> |Affects| PTMService["PTM Service"]
    SD --> |Affects| FSService["FS Service"]
    UI --> |Affects| Frontend["Frontend Appearance"]
```

Sources: [include/config.hpp:1-126](), [src/config.cpp:1-50]()

### Configuration File Location

The configuration file (`config.toml`) is located in different places depending on the platform and settings:

- If a `config.toml` exists in the current directory, it will be used
- Otherwise, it will be stored in the platform-specific app data location:
  - Windows: `%APPDATA%\Alber\config.toml`
  - macOS: `~/Library/Application Support/Alber/config.toml`
  - Linux: `~/.local/share/Alber/config.toml`
  - Android: `/data/data/[package.name]/files/config.toml`

When the "portable build" option is enabled, configuration and save data are stored in the executable's directory.

Sources: [src/emulator.cpp:94-117]()

### Configuration Categories

#### General Settings

```toml
[General]
EnableDiscordRPC = false        # Enable Discord Rich Presence
UsePortableBuild = false        # Store data in executable directory
DefaultRomPath = ""             # Default ROM directory
PrintAppVersion = true          # Print app version at startup
SystemLanguage = "en"           # System language code
```

Sources: [src/config.cpp:40-52](), [src/config.cpp:171-175]()

#### Window Settings

```toml
[Window]
AppVersionOnWindow = false      # Show version in title bar
RememberWindowPosition = false  # Remember window position between sessions
WindowPosX = 200                # Window X position
WindowPosY = 200                # Window Y position
WindowWidth = 800               # Window width
WindowHeight = 480              # Window height
```

Sources: [src/config.cpp:54-66](), [src/config.cpp:177-182]()

#### GPU Settings

```toml
[GPU]
EnableShaderJIT = true          # Enable shader JIT compilation
Renderer = "opengl"             # Renderer type (opengl, vulkan, metal, software, null)
EnableVSync = true              # Enable vertical sync
AccurateShaderMultiplication = false  # More accurate shader multiplication (slower)
UseUbershaders = true           # Use ubershaders to prevent shader compilation stutter
ForceShadergenForLighting = true  # Force shader generation for lighting
ShadergenLightThreshold = 1     # Light count threshold for forcing shadergen
AccelerateShaders = true        # Run 3DS shaders on host GPU
EnableRenderdoc = false         # Enable Renderdoc integration
```

Sources: [src/config.cpp:69-94](), [src/config.cpp:184-192]()

#### Audio Settings

```toml
[Audio]
DSPEmulation = "HLE"            # DSP emulation method (HLE, LLE, Null)
EnableAudio = false             # Enable audio
EnableAACAudio = true           # Enable AAC audio decoding
MuteAudio = false               # Mute all audio
AudioVolume = 1.0               # Audio volume (0.0-2.0)
VolumeCurve = "cubic"           # Volume curve type (cubic, linear)
PrintDSPFirmware = false        # Debug DSP firmware information
```

Sources: [src/config.cpp:96-115](), [src/config.cpp:194-200]()

#### Battery Settings

```toml
[Battery]
ChargerPlugged = true           # Simulate charger connected
BatteryPercentage = 3           # Battery level (0-100)
```

Sources: [src/config.cpp:117-127](), [src/config.cpp:202-203]()

#### SD Card Settings

```toml
[SD]
UseVirtualSD = true             # Enable virtual SD card
WriteProtectVirtualSD = false   # Make virtual SD card read-only
```

Sources: [src/config.cpp:129-138](), [src/config.cpp:205-206]()

#### UI Settings

```toml
[UI]
Theme = "dark"                  # UI theme (dark, light)
WindowIcon = "rpog"             # Window icon type
Language = "en"                 # UI language
```

Sources: [src/config.cpp:140-148](), [src/config.cpp:208-210]()

## Key Configuration Components

The configuration system consists of several key components:

1. **EmulatorConfig**: Main class that manages all configuration options
   - Located in `include/config.hpp` and `src/config.cpp`
   - Loads and saves the configuration file
   - Provides default values for configuration options

2. **Configuration File**: TOML formatted file containing user settings
   - Structured into sections (General, Window, GPU, etc.)
   - Automatically created with default values if it doesn't exist

3. **Emulator Class**: Uses the configuration to initialize components
   - Located in `include/emulator.hpp` and `src/emulator.cpp`
   - Passes configuration values to appropriate subsystems
   - Provides methods to reload settings during runtime

Sources: [include/emulator.hpp:42-45](), [src/emulator.cpp:21-48]()

## Renderer Configuration

The renderer selection is one of the most important configuration options affecting performance and compatibility:

| Renderer | Pros | Cons | Best For |
|----------|------|------|----------|
| OpenGL | Good compatibility | Shader compilation stutter | Most systems |
| Vulkan | Lower overhead | More complex | Newer systems with good Vulkan support |
| Metal | Optimized for Apple | Apple-only | macOS, iOS |
| Software | Works everywhere | Very slow | Debugging, incompatible systems |
| Null | Fastest | No visual output | Testing, debugging |

OpenGL is the default renderer on most platforms, while Metal is the default on iOS systems.

Sources: [include/config.hpp:58-63](), [include/renderer.hpp:16-23]()

## Command-Line Arguments

While most configuration is done through the config file, some options can be provided via command-line arguments in the SDL frontend:

```
Usage: Alber [options] [rom-file]
Options:
  -h, --help                Display this help message
  --renderer=<type>         Set renderer (opengl, vulkan, metal, software, null)
  --enable-audio            Enable audio output
  --disable-audio           Disable audio output
  --fullscreen              Start in fullscreen mode
```

Sources: [src/emulator.cpp:120-158]()

## Platform-Specific Configuration

### Libretro Core Configuration

When built as a Libretro core, Panda3DS uses RetroArch's configuration system instead of its own config file. The following core options are available:

| Option | Description |
|--------|-------------|
| panda3ds_use_shader_jit | Enable/disable shader JIT compilation |
| panda3ds_accelerate_shaders | Run 3DS shaders on the GPU |
| panda3ds_accurate_shader_mul | Enable accurate shader multiplication |
| panda3ds_use_ubershader | Use ubershaders |
| panda3ds_use_vsync | Enable vertical sync |
| panda3ds_system_language | System language |
| panda3ds_dsp_emulation | DSP emulation method |
| panda3ds_use_audio | Enable audio |
| panda3ds_audio_volume | Audio volume |
| panda3ds_mute_audio | Mute audio |
| panda3ds_enable_aac | Enable AAC audio |
| panda3ds_use_virtual_sd | Enable virtual SD card |
| panda3ds_write_protect_virtual_sd | Write protect virtual SD card |
| panda3ds_battery_level | Battery percentage |
| panda3ds_use_charger | Simulate charger connected |

Sources: [src/libretro_core.cpp:170-196](), [src/libretro_core.cpp:197-226]()

## Troubleshooting Build Issues

### Common Build Problems

| Problem | Solution |
|---------|----------|
| Missing dependencies | Install required libraries for your platform |
| CMake version too old | Update CMake to at least 3.11 (3.16 for macOS) |
| Build fails with compiler errors | Make sure you're using a C++20 compliant compiler |
| Vulkan SDK not found | Install Vulkan SDK or disable with `-DENABLE_VULKAN=OFF` |
| Qt not found | Install Qt development packages or build without Qt (`-DENABLE_QT_GUI=OFF`) |
| "Universal builds not supported" error | Build separately for each architecture and combine afterward |
| CryptoPP compilation issues | Use `-DCRYPTOPP_OPT_DISABLE_ASM=ON` on problematic platforms |

Sources: [CMakeLists.txt:270-273](), [third_party/cryptopp/CMakeLists.txt:33-37]()

### Building for ARM64 or Other Architectures

For ARM64 platforms (like Apple Silicon or ARM Linux):

```bash
cmake -B build -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_BUILD_TYPE=Release
```

Panda3DS automatically detects the target architecture and enables the appropriate JIT backends.

Sources: [CMakeLists.txt:244-288]()

## Performance Optimization

To optimize performance, consider these configuration options:

1. **Shader JIT**: Enable shader JIT compilation for better performance (`EnableShaderJIT = true`)
2. **Ubershaders**: Enable ubershaders to prevent shader compilation stutter (`UseUbershaders = true`)
3. **Hardware Acceleration**: Keep shader acceleration enabled (`AccelerateShaders = true`)
4. **Renderer Selection**: Choose the appropriate renderer for your platform
   - OpenGL: Good general compatibility
   - Vulkan: Better performance on supported hardware
   - Metal: Best for Apple platforms
5. **Audio Settings**: HLE DSP emulation is faster than LLE

Sources: [include/config.hpp:35-56](), [src/config.cpp:183-192]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Android_Build.yml](.github/workflows/Android_Build.yml)
- [.github/workflows/HTTP_Build.yml](.github/workflows/HTTP_Build.yml)
- [.github/workflows/Hydra_Build.yml](.github/workflows/Hydra_Build.yml)
- [.github/workflows/Linux_AppImage_Build.yml](.github/workflows/Linux_AppImage_Build.yml)
- [.github/workflows/Linux_Build.yml](.github/workflows/Linux_Build.yml)
- [.github/workflows/MacOS_Build.yml](.github/workflows/MacOS_Build.yml)
- [.github/workflows/Qt_Build.yml](.github/workflows/Qt_Build.yml)
- [.github/workflows/Windows_Build.yml](.github/workflows/Windows_Build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [include/emulator.hpp](include/emulator.hpp)
- [src/emulator.cpp](src/emulator.cpp)
- [third_party/cryptopp/CMakeLists.txt](third_party/cryptopp/CMakeLists.txt)

</details>



This page describes the CMake-based build system used by Panda3DS, covering the build configuration options, supported platforms, and how to build the emulator on different operating systems. For information about runtime configuration options, see [Configuration Options](#2.2).

## Overview of the Build System

Panda3DS uses CMake as its build system manager, allowing it to be built on multiple platforms including Windows, macOS, Linux, and Android. The build system supports various renderer backends (OpenGL, Vulkan, Metal), user interfaces (Qt and SDL), and output formats (standalone executable, Libretro core, Hydra core).

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Configuration"]
        Config["Build Configuration\n(Release/Debug)"]
        Options["Build Options\n(Renderers, UI, etc.)"]
        Compile["Compilation"]
        Link["Linking"]
        Output["Output Artifacts"]
    end

    subgraph "Output Formats"
        Executable["Standalone Executable"]
        LibretroCore["Libretro Core"]
        HydraCore["Hydra Core"]
        AppImage["Linux AppImage"]
        AppBundle["macOS App Bundle"]
        APK["Android APK"]
    end

    CMake --> |"Configure"| Config
    CMake --> |"Set"| Options
    Config --> Compile
    Options --> Compile
    Compile --> Link
    Link --> Output
    Output --> Executable
    Output --> LibretroCore
    Output --> HydraCore
    Output --> AppImage
    Output --> AppBundle
    Output --> APK
```

Sources: [CMakeLists.txt:1-78](), [.github/workflows/Windows_Build.yml:1-46](), [.github/workflows/MacOS_Build.yml:1-94](), [.github/workflows/Linux_Build.yml:1-55](), [.github/workflows/Android_Build.yml:1-145]()

## CMake Requirements

The project requires different minimum CMake versions depending on the target platform:

- macOS: CMake 3.16 or higher (required for Objective-C support)
- Other platforms: CMake 3.11 or higher

The project uses C++20 as its standard and requires this standard to be supported by the compiler.

```mermaid
graph TD
    subgraph "CMake Requirements"
        Platform["Target Platform"]
        MacOS["macOS\nCMake 3.16+"]
        Other["Other Platforms\nCMake 3.11+"]
        Language["Language Standard\nC++20"]
    end
    
    Platform -->|"is macOS"| MacOS
    Platform -->|"is not macOS"| Other
    MacOS --> Language
    Other --> Language
```

Sources: [CMakeLists.txt:1-10]()

## Core Build Options

The build system provides numerous configuration options that can be specified at CMake configuration time. These options control which features are included in the build.

### Basic Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `CMAKE_BUILD_TYPE` | `Release` | Build type (Debug, Release, RelWithDebInfo, MinSizeRel) |
| `DISABLE_PANIC_DEV` | `ON` | Make a build with fewer and less intrusive assertions |
| `ENABLE_USER_BUILD` | `OFF` | Make a user-facing build with various assertions disabled, LTO, etc. |

### Renderer Options

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_OPENGL` | `ON` | Enable OpenGL rendering backend |
| `ENABLE_VULKAN` | `ON` | Enable Vulkan rendering backend |
| `ENABLE_METAL` | `ON` | Enable Metal rendering backend (if available) |
| `OPENGL_PROFILE` | `OpenGL` | OpenGL profile to use (`OpenGL` or `OpenGLES`) |
| `GPU_DEBUG_INFO` | `OFF` | Enable additional GPU debugging info |
| `ENABLE_RENDERDOC_API` | `ON` | Build with support for Renderdoc's capture API for graphics debugging |

### User Interface Options

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_QT_GUI` | `OFF` | Enable the Qt GUI (if off, uses minimal SDL-based UI) |
| `ENABLE_WAYLAND` | `ON` | Enable Wayland support on Linux platforms |
| `USE_SYSTEM_SDL2` | `OFF` | Use the system's SDL2 package instead of bundled version |

### Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_LTO` | `OFF` | Enable link-time optimization |
| `ENABLE_TESTS` | `OFF` | Compile unit-tests |
| `ENABLE_HTTP_SERVER` | `OFF` | Enable HTTP server (used for Discord bot support) |
| `ENABLE_DISCORD_RPC` | `ON` | Compile with Discord RPC support |
| `ENABLE_LUAJIT` | `ON` | Enable scripting with the Lua programming language |
| `ENABLE_GIT_VERSIONING` | `ON` | Enables querying git for the emulator version |
| `DISABLE_SSE4` | `OFF` | Build with SSE4 instructions disabled (may reduce performance) |

### Core Type Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_HYDRA_CORE` | `OFF` | Build a Hydra core |
| `BUILD_LIBRETRO_CORE` | `OFF` | Build a Libretro core |
| `USE_LIBRETRO_AUDIO` | `OFF` | Use the LR audio device with the LR core |

Sources: [CMakeLists.txt:46-68]()

## Build Targets

The Panda3DS build system can produce different output artifacts based on the selected build options.

```mermaid
flowchart LR
    subgraph "Core Components"
        AlberCore["AlberCore\n(Static Library)"]
    end

    subgraph "Frontend Options"
        QtGUI["Qt GUI"]
        SDL["SDL Minimal UI"]
    end

    subgraph "Build Targets"
        Alber["Standalone Emulator\n(Alber)"]
        Libretro["Libretro Core\n(panda3ds_libretro)"]
        Hydra["Hydra Core\n(libAlber)"]
    end

    AlberCore -->|"Core Library"| Alber
    AlberCore -->|"Core Library"| Libretro
    AlberCore -->|"Core Library"| Hydra
    
    QtGUI -->|"if ENABLE_QT_GUI=ON"| Alber
    SDL -->|"if ENABLE_QT_GUI=OFF"| Alber
```

### Core Static Library

The `AlberCore` static library contains the core emulation components:

- CPU emulation
- Memory system
- GPU emulation
- Kernel and service emulation
- Audio
- File system handling
- Renderer implementations

### Standalone Emulator

When built as a standalone application:
- Default target when neither `BUILD_HYDRA_CORE` nor `BUILD_LIBRETRO_CORE` is set
- Can use either Qt GUI or minimal SDL-based UI
- Output is `Alber` executable (or `Alber.exe` on Windows)

### Libretro Core

When built with `BUILD_LIBRETRO_CORE=ON`:
- Output is a shared library compatible with libretro frontends
- Linux/Unix: `panda3ds_libretro.so`
- Windows: `panda3ds_libretro.dll`
- macOS: `panda3ds_libretro.dylib`

### Hydra Core

When built with `BUILD_HYDRA_CORE=ON`:
- Output is a shared library for use with the Hydra client
- Linux/Unix: `libAlber.so`
- Windows: `Alber.dll`
- macOS: `libAlber.dylib`

Sources: [CMakeLists.txt:140-144](), [CMakeLists.txt:684-715](), [.github/workflows/Hydra_Build.yml:1-215]()

## Platform-Specific Configurations

### Windows

- Uses RC files for application icons
- Special handling for GPU optimization hints (NVIDIA OptimusEnablement, AMD PowerXpressRequestHighPerformance)
- When using Clang with MSVC, requires special handling for Crypto++ library

### macOS

- Requires Objective-C for native components
- Can target x86_64, arm64, or universal builds
- Metal renderer support via native bindings
- Special Metal shader compilation process
- App bundle creation for distribution

### Linux

- Support for X11 and Wayland
- AppImage creation for distribution
- EGL/GLX context handling
- Supports both newer Clang compiler and GCC

### Android

- Uses OpenGLES by default
- Builds as a shared library integrated into Android app
- JNI interface for communication with Java layer
- Disables certain features that don't work well on Android (like LuaJIT)

### iOS

- Special configuration for iOS and iOS simulator
- Disables incompatible features (Discord RPC, LuaJIT)

Sources: [CMakeLists.txt:22-45](), [CMakeLists.txt:70-74](), [CMakeLists.txt:419-452](), [src/emulator.cpp:11-19]()

## Renderer Configuration

Panda3DS supports multiple rendering backends, which are configured at build time. The availability of these backends depends on platform support and build options.

```mermaid
flowchart TD
    subgraph "Rendering System"
        Renderer["Renderer Abstract Class"]
        RendererNull["RendererNull"]
        RendererSW["Software Renderer"]
        
        subgraph "Hardware Renderers"
            RendererGL["OpenGL Renderer"]
            RendererVK["Vulkan Renderer"]
            RendererMTL["Metal Renderer"]
        end
    end
    
    Renderer --> RendererNull
    Renderer --> RendererSW
    Renderer --> RendererGL
    Renderer --> RendererVK
    Renderer --> RendererMTL
    
    BuildConfig["Build Configuration Options"]
    Platform["Target Platform"]
    
    BuildConfig -->|"ENABLE_OPENGL"| RendererGL
    BuildConfig -->|"ENABLE_VULKAN"| RendererVK
    BuildConfig -->|"ENABLE_METAL"| RendererMTL
    
    Platform -->|"iOS/macOS only"| RendererMTL
    Platform -->|"Android"| OpenGLES["OpenGLES Mode"]
    OpenGLES --> RendererGL
```

Sources: [CMakeLists.txt:489-679]()

## Architecture Detection

The build system detects the target architecture to enable specific optimizations and features.

```mermaid
flowchart TD
    subgraph "Architecture Detection"
        Detect["Detect System Architecture"]
        X64["x86-64 Host"]
        ARM64["ARM64 Host"]
    end
    
    Detect -->|"AMD64/x86_64"| X64
    Detect -->|"aarch64/arm64"| ARM64
    
    X64 -->|"Enable"| XbyakJIT["Xbyak JIT Support\n(x86 JIT)"]
    ARM64 -->|"Enable"| OaknutJIT["Oaknut JIT Support\n(ARM64 JIT)"]
    
    X64 -->|"If not DISABLE_SSE4"| SSE4["SSE4 Instructions"]
```

Sources: [CMakeLists.txt:243-302]()

## Third-Party Libraries

Panda3DS depends on multiple third-party libraries, most of which are included as submodules in the repository. The build system handles the configuration and building of these dependencies.

| Library | Purpose | Configuration |
|---------|---------|--------------|
| SDL2 | Window management, input | Can use system or bundled version |
| fmt | String formatting | Always included |
| Dynarmic | ARM CPU emulator | Always included, A32 frontend only |
| cryptopp | Cryptography | Special handling for Clang+MSVC |
| Boost | Various utilities | Header-only usage |
| GLAD | OpenGL loading | Always included |
| LuaJIT | Lua scripting | Optional, disabled on iOS |
| teakra | DSP emulation | Always included |
| fdk-aac | AAC audio decoding | Always included |
| capstone | Disassembly | ARM support only |
| Qt | UI framework | Optional |

Sources: [CMakeLists.txt:141-194](), [CMakeLists.txt:307-324](), [third_party/cryptopp/CMakeLists.txt:1-454]()

## Building the Emulator

### Basic Build Commands

#### Windows with Visual Studio
```
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

#### Linux/macOS
```
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Example Build Scenarios

1. **Qt GUI Build**:
```
cmake -B build -DENABLE_QT_GUI=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

2. **Libretro Core Build**:
```
cmake -B build -DBUILD_LIBRETRO_CORE=ON -DENABLE_USER_BUILD=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

3. **macOS Build with Metal Support**:
```
cmake -B build -DCMAKE_BUILD_TYPE=Release -DENABLE_METAL=ON
cmake --build build
```

4. **Android Build**:
```
cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=${ANDROID_NDK_ROOT}/build/cmake/android.toolchain.cmake -DANDROID_ABI=arm64-v8a
cmake --build build
```

Sources: [.github/workflows/Windows_Build.yml:33-39](), [.github/workflows/Linux_Build.yml:42-48](), [.github/workflows/Qt_Build.yml:36-39](), [.github/workflows/Hydra_Build.yml:30-33](), [.github/workflows/Android_Build.yml:120-128]()

## CI/CD Workflows

The project uses GitHub Actions for continuous integration and delivery. The workflows build the emulator for various platforms and configurations:

- Windows builds (SDL and Qt frontends)
- macOS builds (x86_64, ARM64, and Universal binaries)
- Linux builds (standard and AppImage)
- Android builds (ARM64 and x86_64)
- Libretro core builds
- Hydra core builds

These workflows can be referenced as examples of how to build the emulator with different configurations.

Sources: [.github/workflows/Windows_Build.yml:1-46](), [.github/workflows/MacOS_Build.yml:1-94](), [.github/workflows/Linux_Build.yml:1-55](), [.github/workflows/Android_Build.yml:1-145](), [.github/workflows/Hydra_Build.yml:1-215](), [.github/workflows/Qt_Build.yml:1-186]()

## Build System Structure

```mermaid
flowchart TD
    subgraph "Build System Files"
        CMakeLists["CMakeLists.txt\nMain build script"]
        ThirdPartyConfig["Third-party library\nconfigurations"]
        SourceGroups["Source file organization"]
        CompilerFlags["Compiler/linker flags"]
        Platform["Platform-specific settings"]
    end
    
    subgraph "Build Process"
        Configure["Configure (CMake)"]
        Generate["Generate build files"]
        Compile["Compile source code"]
        Link["Link libraries"]
        Package["Package output"]
    end

    CMakeLists --> Configure
    ThirdPartyConfig --> Configure
    Platform --> Configure
    
    Configure --> Generate
    Generate --> Compile
    SourceGroups --> Compile
    CompilerFlags --> Compile
    Compile --> Link
    Link --> Package
```

Sources: [CMakeLists.txt:477-487](), [CMakeLists.txt:682-693]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/config.hpp](include/config.hpp)
- [include/emulator.hpp](include/emulator.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [src/config.cpp](src/config.cpp)
- [src/emulator.cpp](src/emulator.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/renderer.cpp](src/renderer.cpp)

</details>



This page documents the configuration system in Panda3DS and all available configuration options. Configuration options affect how the emulator behaves, including graphics rendering, audio playback, system emulation settings, and user interface preferences.

For information about build options and compiling the emulator, see [Build System](#2.1).

## Configuration System Overview

Panda3DS uses a TOML-based configuration file to store and retrieve settings. The configuration file is automatically created with default settings when the emulator is first run.

```mermaid
flowchart TD
    subgraph "Configuration Loading Flow"
        Start["Emulator Startup"] --> ConfigCheck["Check if config.toml exists"]
        ConfigCheck -->|"Yes"| LoadConfig["Load config from file"]
        ConfigCheck -->|"No"| CreateConfig["Create new config file\nwith default values"]
        LoadConfig --> ParseConfig["Parse TOML format"]
        ParseConfig --> ApplySettings["Apply settings to emulator"]
        CreateConfig --> ApplySettings
        ApplySettings --> RunEmulator["Run emulator"]
        RunEmulator --> ChangeSetting["User changes settings"]
        ChangeSetting --> SaveConfig["Save updated config"]
        RunEmulator --> EmulatorExit["Emulator exit"]
        EmulatorExit --> SaveConfig
    end
```

Sources: [src/config.cpp:17-215](). [include/emulator.hpp:22-24](), [src/emulator.cpp:21-23](), [src/emulator.cpp:50-52]()

## Configuration File Location

The configuration file is named `config.toml` and is located in one of the following places, depending on the platform and settings:

1. In the current directory if a config file already exists there
2. In the platform-specific application data directory:
   - Windows: `%APPDATA%\Alber\`
   - Linux: `~/.local/share/Alber/`
   - macOS: `~/Library/Application Support/Alber/`
   - Android: `/data/data/<package_name>/files/`

When the portable build setting is enabled, all configuration and save data is stored in an "Emulator Files" directory next to the executable.

Sources: [src/emulator.cpp:104-115](), [src/emulator.cpp:196-219]()

## Configuration Categories

The configuration is organized into the following categories:

```mermaid
flowchart LR
    subgraph "Configuration Structure"
        Config["EmulatorConfig"]
        Config --> General["General Settings"]
        Config --> Window["Window Settings"]
        Config --> GPU["GPU Settings"]
        Config --> Audio["Audio Settings"]
        Config --> Battery["Battery Settings"]
        Config --> SD["SD Card Settings"]
        Config --> UI["UI Settings"]
        
        General --> GenOpts["- Discord RPC\n- Portable Build\n- Default ROM Path\n- System Language"]
        Window --> WinOpts["- Show App Version\n- Remember Position\n- Window Size and Position"]
        GPU --> GPUOpts["- Renderer Type\n- Shader JIT\n- VSync\n- Ubershaders\n- Shader Options"]
        Audio --> AudioOpts["- DSP Emulation\n- Audio Enable\n- Volume\n- AAC Support"]
        Battery --> BattOpts["- Charger Plugged\n- Battery Percentage"]
        SD --> SDOpts["- SD Card Inserted\n- Write Protected"]
        UI --> UIOpts["- Theme\n- Window Icon\n- UI Language"]
    end
```

Sources: [include/config.hpp:34-126](), [src/config.cpp:40-149]()

## Configuration Options Reference

### General Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `EnableDiscordRPC` | Enables Discord rich presence integration | `false` | [include/config.hpp:69]() |
| `UsePortableBuild` | Stores saves and configuration in the executable directory | `false` | [include/config.hpp:80]() |
| `DefaultRomPath` | Path used when opening ROMs in the file dialog | `""` (empty) | [include/config.hpp:97]() |
| `PrintAppVersion` | Print application version in logs | `true` | [include/config.hpp:87]() |
| `SystemLanguage` | System language for the emulated 3DS | `"en"` (English) | [include/config.hpp:94]() |

Sources: [src/config.cpp:40-52](), [src/config.cpp:171-175]()

### Window Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `AppVersionOnWindow` | Show application version in window title | `false` | [include/config.hpp:108]() |
| `RememberWindowPosition` | Remember window position and size between sessions | `false` | [include/config.hpp:107]() |
| `WindowPosX` | Window X position | `200` | [include/config.hpp:110]() |
| `WindowPosY` | Window Y position | `200` | [include/config.hpp:111]() |
| `WindowWidth` | Window width | `800` | [include/config.hpp:112]() |
| `WindowHeight` | Window height | `480` | [include/config.hpp:113]() |

Sources: [src/config.cpp:54-67](), [src/config.cpp:177-182]()

### GPU Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `Renderer` | Graphics renderer to use (`opengl`, `vulkan`, `metal`, `software`, `null`) | Platform-dependent | [include/config.hpp:75]() |
| `EnableShaderJIT` | Enables JIT compilation for GPU shaders | Platform-dependent | [include/config.hpp:65]() |
| `EnableVSync` | Enables vertical synchronization | `true` | [include/config.hpp:83]() |
| `UseUbershaders` | Use ubershaders to prevent shader compilation stutter | Platform-dependent | [include/config.hpp:66]() |
| `AccurateShaderMultiplication` | More accurate but slower multiplication in shaders | `false` | [include/config.hpp:68]() |
| `AccelerateShaders` | Run 3DS shaders on the GPU | `true` | [include/config.hpp:67]() |
| `ForceShadergenForLighting` | Force shader generation when there are lights | `true` | [include/config.hpp:72]() |
| `ShadergenLightThreshold` | Number of lights that trigger forced shader generation | `1` | [include/config.hpp:73]() |
| `EnableRenderdoc` | Enable Renderdoc API for graphics debugging | `false` | [include/config.hpp:86]() |

Sources: [src/config.cpp:69-95](), [src/config.cpp:184-192](), [src/renderer.cpp:12-43]()

### Audio Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `DSPEmulation` | DSP emulation mode (`HLE`, `LLE`, `Null`) | `"HLE"` | [include/config.hpp:76]() |
| `EnableAudio` | Enable audio output | `false` (Desktop), `true` (Libretro) | [include/config.hpp:82]() |
| `EnableAACAudio` | Enable AAC audio decoding | `true` | [include/config.hpp:84]() |
| `MuteAudio` | Mute audio output | `false` | [include/config.hpp:20]() |
| `AudioVolume` | Audio volume (0.0 to 2.0) | `1.0` | [include/config.hpp:17]() |
| `VolumeCurve` | Volume curve type (`cubic`, `linear`) | `"cubic"` | [include/config.hpp:18]() |
| `PrintDSPFirmware` | Print DSP firmware debug info | `false` | [include/config.hpp:88]() |

Sources: [src/config.cpp:97-115](), [src/config.cpp:194-200](), [include/config.hpp:10-32]()

### Battery Emulation Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `ChargerPlugged` | Simulate whether charger is plugged in | `true` | [include/config.hpp:90]() |
| `BatteryPercentage` | Simulated battery percentage | `3` | [include/config.hpp:92]() |

Sources: [src/config.cpp:117-127](), [src/config.cpp:202-203]()

### SD Card Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `UseVirtualSD` | Whether virtual SD card is inserted | `true` | [include/config.hpp:78]() |
| `WriteProtectVirtualSD` | Whether virtual SD card is write-protected | `false` | [include/config.hpp:79]() |

Sources: [src/config.cpp:130-138](), [src/config.cpp:205-206]()

### UI Options

| Option | Description | Default Value | Associated File |
|--------|-------------|---------------|----------------|
| `Theme` | UI theme | `"dark"` | [src/config.cpp:145]() |
| `WindowIcon` | Window icon | `"rpog"` | [src/config.cpp:146]() |
| `Language` | UI language | `"en"` (English) | [src/config.cpp:147]() |

Sources: [src/config.cpp:140-149](), [src/config.cpp:208-210]()

## Configuration Interaction

The configuration system interacts with various emulator components as shown below:

```mermaid
flowchart TD
    subgraph "Config Impact on Emulator Components"
        Config["EmulatorConfig"]
        
        Config -->|"rendererType"| Renderer["GPU Renderer Selection"]
        Config -->|"shaderJitEnabled"| ShaderJIT["Shader JIT System"]
        Config -->|"useUbershaders"| ShaderGen["Shader Generation"]
        Config -->|"vsyncEnabled"| VSync["VSync Control"]
        
        Config -->|"dspType"| DSPCore["DSP Core Selection"]
        Config -->|"audioEnabled\nmuteAudio\nvolumeRaw"| AudioDevice["Audio Device"]
        
        Config -->|"systemLanguage"| ServiceManager["System Services"]
        Config -->|"chargerPlugged\nbatteryPercentage"| PTMService["PTM Service (Power)"]
        Config -->|"sdCardInserted\nsdWriteProtected"| SDService["SD Card Service"]
        
        Config -->|"discordRpcEnabled"| DiscordRPC["Discord RPC"]
        Config -->|"usePortableBuild"| SaveLocations["Save Locations"]
        
        Renderer --> RendererGL["OpenGL Renderer"]
        Renderer --> RendererVK["Vulkan Renderer"]
        Renderer --> RendererMTL["Metal Renderer"]
        Renderer --> RendererSW["Software Renderer"]
        Renderer --> RendererNull["Null Renderer"]
    end
```

Sources: [src/emulator.cpp:21-48](), [src/emulator.cpp:435-474]()

## Configuration Loading Process

When the emulator starts, it performs the following steps to load its configuration:

1. Locate the configuration file path
2. Check if the configuration file exists
3. If it doesn't exist, create a new one with default values
4. If it exists, read and parse the file
5. Apply the loaded settings to the emulator components

The configuration is also saved when the emulator exits or when settings are changed.

Sources: [src/emulator.cpp:21-48](), [src/config.cpp:17-38](), [src/config.cpp:152-215]()

## Platform-Specific Default Values

Some configuration options have different default values depending on the platform:

- **Shader JIT**: Enabled by default on x64 and ARM64 platforms
- **Ubershaders**: Disabled by default on mobile devices (Android, iOS) and macOS, enabled elsewhere
- **Renderer**: Metal on iOS, OpenGL on other platforms
- **Audio Enabled**: Enabled by default in Libretro core, disabled by default in standalone app

Sources: [include/config.hpp:36-63]()

## Reloading Settings at Runtime

When settings are changed during runtime, the `reloadSettings()` method can be called to apply the changes immediately. This is particularly important for settings like audio enable/disable and Discord RPC.

Sources: [src/emulator.cpp:457-476]()

## Libretro Core Configuration

When running as a Libretro core, Panda3DS exposes configuration options through the Libretro API. The frontend application can then present these options to the user in a consistent manner.

Here's how Libretro core configuration differs from the standalone application:

1. Configuration is exposed through Libretro variables
2. Settings are checked for updates on each frame
3. Settings are immediately applied when changed
4. Some settings like renderer choice are fixed (OpenGL only for Libretro)

Sources: [src/libretro_core.cpp:140-236]()

## Editing Configuration Manually

The configuration file (`config.toml`) can be edited manually with any text editor. The file uses the TOML format, which is designed to be easy to read and write. Here's an example snippet:

```toml
[General]
EnableDiscordRPC = false
UsePortableBuild = false
SystemLanguage = "en"

[GPU]
Renderer = "opengl"
EnableShaderJIT = true
EnableVSync = true
UseUbershaders = true
```

After manually editing the configuration file, the changes will be applied the next time the emulator is started.

Sources: [src/config.cpp:152-215]()

---

# Page: Core Emulator Architecture

# Core Emulator Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/emulator.hpp](include/emulator.hpp)
- [include/kernel/config_mem.hpp](include/kernel/config_mem.hpp)
- [include/memory.hpp](include/memory.hpp)
- [src/core/kernel/memory_management.cpp](src/core/kernel/memory_management.cpp)
- [src/core/memory.cpp](src/core/memory.cpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



This document details the core architecture of the Panda3DS emulator, focusing on the central components that make up the emulation system and how they interact. It provides a technical overview of the emulator's design and structure. For information about specific subsystems like graphics rendering or service implementations, see the [Graphics System](#4) and [Service System](#5) pages.

## Emulator Core Components

The Panda3DS emulator is designed around a set of interconnected core components that work together to provide 3DS emulation.

### Core Components Overview

```mermaid
graph TD
    subgraph "Core System"
        Emulator["Emulator"] --> Memory["Memory System"]
        Emulator --> CPU["CPU/ARM11 Core"]
        Emulator --> GPU["GPU"]
        Emulator --> Kernel["Kernel"]
        Emulator --> ServiceManager["Service Manager"]
        Emulator --> Scheduler["Scheduler"]
        Emulator --> AudioDevice["Audio Device"]
        Emulator --> CheatsManager["Cheats Manager"]
        Emulator --> LuaManager["Lua Manager"]
        
        Memory --> FCRAM["FCRAM"]
        Memory --> VRAM["VRAM"]
        Memory --> DSP_Memory["DSP Memory"]
        
        CPU --> Dynarmic["Dynarmic ARM Recompiler"]
        
        Kernel --> Threads["Thread Manager"]
        Kernel --> MemMgmt["Memory Management"]
        Kernel --> IPC["IPC System"]
    end
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-35]()

## Emulator Class

The `Emulator` class is the central orchestrator of the emulation process. It initializes, manages, and coordinates all the key subsystems.

```mermaid
classDiagram
    class Emulator {
        -EmulatorConfig config
        -CPU cpu
        -GPU gpu
        -Memory memory
        -Kernel kernel
        -std::unique_ptr~Audio::DSPCore~ dsp
        -Scheduler scheduler
        -Crypto::AESEngine aesEngine
        -AudioDevice audioDevice
        -Cheats cheats
        -LuaManager lua
        -bool running
        +reset(ReloadOption)
        +runFrame()
        +pollScheduler()
        +loadROM(path)
        +resume()
        +pause()
    }
    
    Emulator --> CPU : "owns"
    Emulator --> GPU : "owns"
    Emulator --> Memory : "owns"
    Emulator --> Kernel : "owns"
    Emulator --> "Audio::DSPCore" : "owns"
    Emulator --> Scheduler : "owns"
    Emulator --> AESEngine : "owns"
    Emulator --> AudioDevice : "owns"
    Emulator --> Cheats : "owns"
    Emulator --> LuaManager : "owns"
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-35]()

The `Emulator` class is constructed with specific initialization order to ensure proper dependency setup. It maintains ownership of all major subsystems and manages their lifecycle.

Key responsibilities include:
- Initializing all subsystems
- Managing the emulation lifecycle (reset, pause, resume)
- Coordinating frame execution
- Handling scheduler events
- Loading and managing ROM files

## Memory System Architecture

The Memory system is responsible for managing the emulated device's memory, including FCRAM (Fast Cycle RAM), VRAM (Video RAM), and DSP memory. It implements a page-based memory mapping system for efficient memory access.

```mermaid
classDiagram
    class Memory {
        -u8* fcram
        -u8* dspRam
        -u8* vram
        -std::vector~uintptr_t~ readTable
        -std::vector~uintptr_t~ writeTable
        -std::vector~MemoryInfo~ memoryInfo
        -std::bitset~FCRAM_PAGE_COUNT~ usedFCRAMPages
        +read8(u32 vaddr)
        +read16(u32 vaddr)
        +read32(u32 vaddr)
        +write8(u32 vaddr, u8 value)
        +write16(u32 vaddr, u16 value)
        +write32(u32 vaddr, u32 value)
        +allocateMemory(...)
        +queryMemory(u32 vaddr)
    }
    
    class VirtualAddrs {
        +static constexpr u32 ExecutableStart
        +static constexpr u32 StackTop
        +static constexpr u32 NormalHeapStart
        +static constexpr u32 LinearHeapStartOld
        +static constexpr u32 LinearHeapStartNew
        +static constexpr u32 TLSBase
        +static constexpr u32 VramStart
        +static constexpr u32 DSPMemStart
    }
    
    class PhysicalAddrs {
        +static constexpr u32 VRAM
        +static constexpr u32 FCRAM
        +static constexpr u32 DSP_RAM
    }
    
    Memory --> VirtualAddrs : "uses"
    Memory --> PhysicalAddrs : "uses"
```

Sources: [include/memory.hpp:17-302](), [src/core/memory.cpp:16-541]()

### Memory Address Space

The memory system emulates the 3DS's virtual and physical address spaces:

| Memory Region | Virtual Address Range | Description |
|---------------|----------------------|-------------|
| Executable    | 0x00100000-0x04000000 | Program code and static data |
| Stack         | Below 0x10000000      | Main thread stack (grows downward) |
| Normal Heap   | 0x08000000-...       | Application heap memory |
| Linear Heap   | 0x14000000-0x1C000000 (old) or 0x30000000-0x40000000 (new) | Linear memory for hardware access |
| TLS           | 0xFF400000-...       | Thread Local Storage |
| VRAM          | 0x1F000000-0x1F600000 | Video memory |
| DSP Memory    | 0x1FF00000-0x1FF80000 | DSP code and data memory |

Sources: [include/memory.hpp:28-56]()

### Memory Mapping System

Panda3DS implements a page-based memory mapping system with 4KB pages:

```
readTable[page_index] = pointer_to_physical_memory
writeTable[page_index] = pointer_to_physical_memory
```

This provides efficient memory access with appropriate read/write permissions and allows memory to be mapped and unmapped dynamically.

Sources: [src/core/memory.cpp:89-257]()

### Configuration Memory

The 3DS uses special memory addresses for system configuration, which Panda3DS emulates:

| Address     | Description |
|-------------|-------------|
| 0x1FF80002  | Kernel version minor |
| 0x1FF80003  | Kernel version major |
| 0x1FF80014  | Environment info |
| 0x1FF80040  | App memory allocation |
| 0x1FF80060  | Firmware info |
| 0x1FF81080  | 3D slider state |
| 0x1FF81085  | Battery state |

Sources: [include/kernel/config_mem.hpp:1-41](), [src/core/memory.cpp:96-124]()

## Kernel System

The Kernel system implements the 3DS operating system kernel functionality, managing processes, threads, memory, system calls and services.

```mermaid
graph TD
    subgraph "Kernel"
        K["Kernel"] --> MM["Memory Management"]
        K --> TM["Thread Management"]
        K --> SVC["SVC Handler"]
        K --> SM["Service Manager"]
        K --> IPC["IPC System"]
        K --> RM["Resource Manager"]
        
        MM --> CM["controlMemory()"]
        MM --> QM["queryMemory()"]
        MM --> MMB["mapMemoryBlock()"]
        
        TM --> TC["Thread Creation"]
        TM --> TS["Thread Scheduling"]
        TM --> TE["Thread Events"]
        
        IPC --> SR["SendReceive"]
        IPC --> Reply["Reply"]
        
        SM --> Services["System Services"]
    end
```

Sources: [src/core/kernel/memory_management.cpp:1-226]()

### Memory Management

The kernel provides memory management through system calls:

- `controlMemory`: Allocates, frees, or changes the permissions of memory blocks
- `queryMemory`: Returns information about a memory region
- `mapMemoryBlock`: Maps a shared memory block into the process's address space

Sources: [src/core/kernel/memory_management.cpp:38-158]()

## Emulation Lifecycle and Flow

The emulation process follows a specific flow, managed by the Emulator class:

```mermaid
flowchart TD
    A["Constructor"] --> B["Initialize Subsystems"]
    B --> C["Reset State"]
    
    C --> D{"Load ROM?"}
    D -- "Yes" --> E["Load ROM"]
    D -- "No" --> F["Wait for ROM"]
    
    E --> G["Resume Emulation"]
    G --> H["Run Frame Loop"]
    H --> I["CPU Frame Execution"]
    I --> J["GPU Display"]
    J --> K["Poll Scheduler"]
    
    K --> L{"Events Pending?"}
    L -- "Yes" --> M["Handle Events"]
    M --> H
    L -- "No" --> H
    
    subgraph "Event Handling"
        M --> N["VBlank"]
        M --> O["Timer Updates"]
        M --> P["DSP Audio Frame"]
        M --> Q["Other Events"]
    end
```

Sources: [src/emulator.cpp:60-194]()

### Initialization and Reset

The emulator initializes all subsystems during construction and can reset them to a clean state:

```
Emulator::Emulator()
    : config(getConfigPath()), 
      kernel(cpu, memory, gpu, config), 
      cpu(memory, kernel, *this), 
      gpu(memory, config), 
      memory(cpu.getTicksRef(), config),
      cheats(memory, kernel.getServiceManager().getHID()), 
      audioDevice(config.audioDeviceConfig), 
      lua(*this)
```

The reset function reinitializes the system state:

```
void Emulator::reset(ReloadOption reload) {
    cpu.reset();
    gpu.reset();
    memory.reset();
    dsp->reset();
    scheduler.reset();
    kernel.reset();
    // ...
}
```

Sources: [src/emulator.cpp:21-47](), [src/emulator.cpp:60-92]()

### Frame Execution

The emulator operates on a frame-by-frame basis:

```
void Emulator::runFrame() {
    if (running) {
        cpu.runFrame(); // Run 1 frame of instructions
        gpu.display();  // Display graphics
        
        // Run cheats if any are loaded
        if (cheats.haveCheats()) {
            cheats.run();
        }
    } else if (romType != ROMType::None) {
        // If paused but game loaded, still display framebuffer
        gpu.display();
    }
}
```

Sources: [src/emulator.cpp:137-151]()

### Scheduler and Event Handling

The scheduler manages timing-based events like VBlank interrupts, timer updates, and DSP audio frames:

```
void Emulator::pollScheduler() {
    auto& events = scheduler.events;
    
    // Pop events until there's none pending anymore
    while (scheduler.currentTimestamp >= scheduler.nextTimestamp) {
        // Read event timestamp and type, pop it from the scheduler and handle it
        auto [time, eventType] = std::move(*events.begin());
        events.erase(events.begin());
        
        scheduler.updateNextTimestamp();
        
        switch (eventType) {
            case Scheduler::EventType::VBlank:
                // Signal that we've reached the end of a frame
                frameDone = true;
                lua.signalEvent(LuaEvent::Frame);
                
                // Send VBlank interrupts
                ServiceManager& srv = kernel.getServiceManager();
                srv.sendGPUInterrupt(GPUInterrupt::VBlank0);
                srv.sendGPUInterrupt(GPUInterrupt::VBlank1);
                
                // Queue next VBlank event
                scheduler.addEvent(Scheduler::EventType::VBlank, time + CPU::ticksPerSec / 60);
                break;
                
            case Scheduler::EventType::UpdateTimers: 
                kernel.pollTimers(); 
                break;
                
            case Scheduler::EventType::RunDSP:
                dsp->runAudioFrame(time);
                break;
                
            // ...
        }
    }
}
```

Sources: [src/emulator.cpp:153-194]()

## ROM Loading Process

Panda3DS supports multiple ROM formats with different loading procedures:

```mermaid
flowchart TD
    A["loadROM()"] --> B{"Determine Format"}
    
    B -- ".3ds, .cci" --> C["loadNCSD()"]
    B -- ".cxi, .app, .ncch" --> D["loadCXI()"]
    B -- ".3dsx" --> E["load3DSX()"]
    B -- ".elf, .axf" --> F["loadELF()"]
    
    C --> G["AES Decryption if needed"]
    D --> G
    
    G --> H["Map to Memory"]
    E --> H
    F --> H
    
    H --> I["Set CPU Entrypoint"]
    I --> J["Resume Emulation"]
```

Sources: [src/emulator.cpp:222-279]()

### Memory Allocation Process

When loading a ROM, the memory system allocates and maps the required memory regions:

1. Code memory is allocated for the executable
2. Thread stack is allocated
3. Thread Local Storage (TLS) is set up
4. Heap memory is initialized

The memory system tracks all allocations using the `memoryInfo` vector, which stores information about each memory block:

```
struct MemoryInfo {
    u32 baseAddr; // Base virtual address
    u32 size;     // Size of allocation
    u32 perms;    // Permissions (read/write/execute)
    u32 state;    // Memory state
};
```

Sources: [include/memory.hpp:82-91](), [src/core/memory.cpp:299-398]()

## Build Configuration and Settings

Panda3DS can be built with various configurations to enable or disable features and optimize for different platforms:

| Option | Description |
|--------|-------------|
| ENABLE_OPENGL | Enable OpenGL rendering backend |
| ENABLE_VULKAN | Enable Vulkan rendering backend |
| ENABLE_METAL | Enable Metal rendering backend |
| ENABLE_LUAJIT | Enable Lua scripting support |
| ENABLE_QT_GUI | Use Qt GUI instead of SDL frontend |
| DISABLE_PANIC_DEV | Reduce number of assertion checks |
| GPU_DEBUG_INFO | Enable additional GPU debugging |

Sources: [CMakeLists.txt:48-68]()

## Conclusion

The Core Emulator Architecture of Panda3DS is built around a set of specialized components that work together to provide 3DS emulation. The Emulator class serves as the central coordinator, managing the Memory system, CPU emulation, GPU rendering, and Kernel services. The emulation process follows a frame-based approach with event scheduling to handle timing-sensitive operations.

Understanding this architecture provides the foundation for diving into more specific subsystems like the [Graphics System](#4), [Service System](#5), and [Audio System](#6).

---

# Page: Emulator Class

# Emulator Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/emulator.hpp](include/emulator.hpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



The Emulator class is the central orchestration component of Panda3DS that coordinates all emulation subsystems. It initializes, manages, and connects the various components required for 3DS emulation, including CPU, GPU, memory, kernel, and services. This page focuses on the structure and behavior of the Emulator class itself. For information about the Memory System, see [Memory System](#3.2). For information about the Kernel System, see [Kernel System](#3.3).

## Overview

The Emulator class serves as the primary interface between frontend applications and the underlying emulation core. It manages the emulation lifecycle, ROM loading, scheduling, audio processing, and various other features. It orchestrates all components necessary for emulation and maintains their state.

```mermaid
classDiagram
    class "Emulator" {
        +CPU cpu
        +GPU gpu
        +Memory memory
        +Kernel kernel
        +Scheduler scheduler
        +AudioDevice audioDevice
        +Cheats cheats
        +LuaManager lua
        +runFrame()
        +pollScheduler()
        +loadROM()
        +reset()
        +pause()/resume()
    }
    
    "Emulator" --> "CPU"
    "Emulator" --> "GPU"
    "Emulator" --> "Memory"
    "Emulator" --> "Kernel"
    "Emulator" --> "Scheduler"
    "Emulator" --> "AudioDevice"
    "Emulator" --> "Cheats"
    "Emulator" --> "LuaManager"
    "Emulator" --> "EmulatorConfig"
    
    "Kernel" --> "ServiceManager"
    "ServiceManager" --> "Services"
    
    note for "Emulator" "Central orchestration class that\nmanages all emulation components"
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-47]()

## Class Structure

The Emulator class contains and manages several key components:

```mermaid
graph TD
    subgraph "Emulator Class"
        EmulatorCore["Emulator"]
        Config["EmulatorConfig"]
        CPU["CPU"]
        GPU["GPU"]
        Memory["Memory"]
        Kernel["Kernel"]
        DSP["DSP Core"]
        Scheduler["Scheduler"]
        AESEngine["AESEngine"]
        AudioDevice["AudioDevice"]
        Cheats["Cheats"]
        Lua["LuaManager"]
    end
    
    EmulatorCore --> Config
    EmulatorCore --> CPU
    EmulatorCore --> GPU
    EmulatorCore --> Memory
    EmulatorCore --> Kernel
    EmulatorCore --> DSP
    EmulatorCore --> Scheduler
    EmulatorCore --> AESEngine
    EmulatorCore --> AudioDevice
    EmulatorCore --> Cheats
    EmulatorCore --> Lua
    
    subgraph "Runtime State"
        ROM["ROMType"]
        Running["running"]
        ROMPath["romPath"]
        LoadedData["loaded ROM data"]
    end
    
    EmulatorCore --> ROM
    EmulatorCore --> Running
    EmulatorCore --> ROMPath
    EmulatorCore --> LoadedData
```

Sources: [include/emulator.hpp:41-78](), [src/emulator.cpp:21-27]()

### Key Member Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `config` | `EmulatorConfig` | Stores emulation configuration settings |
| `cpu` | `CPU` | ARM11 CPU emulation |
| `gpu` | `GPU` | PICA GPU emulation |
| `memory` | `Memory` | Memory management |
| `kernel` | `Kernel` | OS kernel emulation |
| `dsp` | `std::unique_ptr<Audio::DSPCore>` | Audio processor emulation |
| `scheduler` | `Scheduler` | Event scheduling system |
| `aesEngine` | `Crypto::AESEngine` | Cryptography for encrypted content |
| `audioDevice` | `AudioDevice` | Audio output management |
| `cheats` | `Cheats` | Cheat code handler |
| `lua` | `LuaManager` | Lua scripting interface |
| `romType` | `ROMType` | Type of loaded ROM |
| `running` | `bool` | Emulation state flag |

Sources: [include/emulator.hpp:42-77]()

## Initialization and Lifecycle

### Constructor

The Emulator constructor initializes all subsystems in the appropriate order:

1. Initializes core components (CPU, GPU, Memory, Kernel, etc.)
2. Creates the DSP core based on configuration
3. Initializes the audio device
4. Sets up optional components like Renderdoc (if enabled)
5. Sets up Discord RPC (if enabled)
6. Performs an initial reset

Sources: [src/emulator.cpp:21-48]()

### Destructor

The destructor handles cleanup before shutdown:

1. Saves the configuration
2. Closes Lua scripting
3. Closes the audio device
4. Stops Discord RPC (if enabled)

Sources: [src/emulator.cpp:50-58]()

### Reset

The `reset` method reinitializes the emulation state:

```mermaid
flowchart TD
    Start["reset(ReloadOption)"] --> ResetCPU["Reset CPU"]
    ResetCPU --> ResetGPU["Reset GPU"]
    ResetGPU --> ResetMemory["Reset Memory"]
    ResetMemory --> ResetDSP["Reset DSP"]
    ResetDSP --> ResetScheduler["Reset Scheduler"]
    ResetScheduler --> ResetKernel["Reset Kernel"]
    ResetKernel --> SetupStack["Set SP register (r13)\nto StackTop"]
    SetupStack --> CheckReload{"Reload == Reload?"}
    CheckReload -- "No" --> ResetCheats["Reset Cheats"]
    CheckReload -- "Yes" --> CheckROMLoaded{"ROM loaded?"}
    CheckROMLoaded -- "No" --> End
    CheckROMLoaded -- "Yes" --> ReloadROM["Reload current ROM"]
    ReloadROM --> End
    ResetCheats --> End["End"]
```

Sources: [src/emulator.cpp:60-92]()

## Emulation Control Flow

### Running a Frame

The `runFrame` method advances emulation by one frame:

1. If emulation is running:
   - Executes one frame of CPU instructions
   - Updates and displays graphics
   - Runs cheat codes (if any are loaded)
2. If emulation is paused but a ROM is loaded:
   - Only updates the display to prevent visual artifacts

Sources: [src/emulator.cpp:137-151]()

### Scheduler Polling

The `pollScheduler` method processes scheduled events:

```mermaid
flowchart TD
    Start["pollScheduler()"] --> CheckEvents{"scheduler.currentTimestamp\n>= scheduler.nextTimestamp?"}
    CheckEvents -- "No" --> End
    CheckEvents -- "Yes" --> PopEvent["Pop next event"]
    PopEvent --> UpdateNextTimestamp["Update next timestamp"]
    UpdateNextTimestamp --> HandleEvent{"Event Type?"}
    HandleEvent -- "VBlank" --> SignalFrame["Set frameDone=true\nSignal Lua event"]
    SignalFrame --> SendInterrupts["Send VBlank interrupts"]
    SendInterrupts --> QueueNextVBlank["Queue next VBlank event"]
    QueueNextVBlank --> CheckEvents
    HandleEvent -- "UpdateTimers" --> PollTimers["kernel.pollTimers()"]
    PollTimers --> CheckEvents
    HandleEvent -- "RunDSP" --> RunAudioFrame["dsp->runAudioFrame()"]
    RunAudioFrame --> CheckEvents
    HandleEvent -- "Other events" --> HandleOther["Handle other events"]
    HandleOther --> CheckEvents
    End["End"]
```

Sources: [src/emulator.cpp:153-194]()

### Pause and Resume

The Emulator provides methods to control the emulation state:

- `pause()`: Stops the emulation and audio playback
- `resume()`: Starts the emulation if a ROM is loaded and starts audio playback if enabled
- `togglePause()`: Switches between pause and resume states

Sources: [src/emulator.cpp:122-135]()

## ROM Loading

The Emulator supports multiple ROM formats through specialized loading methods:

```mermaid
flowchart TD
    Start["loadROM(path)"] --> CheckExisting{"ROM already\nloaded?"}
    CheckExisting -- "Yes" --> Reset["Reset emulator state"]
    CheckExisting -- "No" --> ResetMemory["Reset memory state"]
    Reset --> ResetMemory
    ResetMemory --> SetupPaths["Set up app data paths"]
    SetupPaths --> LoadAESKeys["Load AES keys\nif available"]
    LoadAESKeys --> InitFS["Initialize filesystem"]
    InitFS --> CheckExtension{"File extension?"}
    CheckExtension -- ".elf, .axf" --> LoadELF["loadELF()"]
    CheckExtension -- ".3ds, .cci" --> LoadNCSD["loadNCSD(path, NCSD)"]
    CheckExtension -- ".cxi, .app, .ncch" --> LoadCXI["loadNCSD(path, CXI)"]
    CheckExtension -- ".3dsx" --> Load3DSX["load3DSX()"]
    CheckExtension -- "other" --> Failure["Report unknown format"]
    
    LoadELF --> CheckSuccess{"Success?"}
    LoadNCSD --> CheckSuccess
    LoadCXI --> CheckSuccess
    Load3DSX --> CheckSuccess
    Failure --> CheckSuccess
    
    CheckSuccess -- "Yes" --> SavePath["Save ROM path"]
    CheckSuccess -- "No" --> ResetPath["Reset ROM path\nand type"]
    
    SavePath --> UpdateDiscord["Update Discord RPC\n(if enabled)"]
    ResetPath --> Resume["Resume emulation"]
    
    UpdateDiscord --> Resume
    Resume --> End["End"]
```

Sources: [src/emulator.cpp:222-279](), [include/emulator.hpp:102-107]()

### Loading Process

For each ROM format, the Emulator:

1. Loads the file into memory using the appropriate loader
2. Sets up the CPU entry point
3. Initializes necessary system services
4. Updates the ROM state and path

The supported formats include:
- NCSD (.3ds, .cci): Nintendo 3DS cartridge dumps
- CXI (.cxi, .app, .ncch): Executable content
- 3DSX (.3dsx): Homebrew format
- ELF (.elf, .axf): Standard executable format

Sources: [src/emulator.cpp:288-346]()

## File System and Configuration

The Emulator handles configuration files and manages application data paths:

- Determines the appropriate config file location based on platform
- Creates and manages directory structures for game-specific data
- Provides portable and non-portable build options

On desktop platforms, data can be stored in:
- Portable mode: Alongside the executable in "Emulator Files" folder
- Standard mode: Platform-specific user data folders

Sources: [src/emulator.cpp:196-220](), [include/emulator.hpp:135-138]()

## Additional Features

### Audio Management

The Emulator manages audio processing through:
- DSP core initialization based on configuration
- Audio device control (start/stop/enable/disable)
- Synchronization with emulation state

Sources: [src/emulator.cpp:435-449](), [include/emulator.hpp:100]()

### RomFS Dumping

The Emulator provides functionality to extract RomFS data from ROMs:
- Supports RomFS extraction from NCSD, CXI, and 3DSX formats
- Creates a directory structure matching the RomFS hierarchy
- Extracts all files in their original format

Sources: [src/emulator.cpp:375-433](), [include/emulator.hpp:116]()

### Integrations

The Emulator optionally integrates with external tools:
- Renderdoc for graphics debugging (if enabled)
- Discord RPC for rich presence status (if compiled with support)

Sources: [src/emulator.cpp:451-476](), [include/emulator.hpp:63-69]()

## Usage in Frontends

The Emulator class serves as the primary interface between the frontend applications and the emulation core. Frontends typically:

1. Create an Emulator instance
2. Initialize the graphics context
3. Load a ROM
4. Run frames in a loop
5. Handle user input through the appropriate service

```mermaid
sequenceDiagram
    participant Frontend
    participant Emulator
    participant Components as "Emulation Components"
    
    Frontend->>Emulator: Create instance
    Emulator->>Components: Initialize components
    Frontend->>Emulator: initGraphicsContext()
    Frontend->>Emulator: loadROM(path)
    Emulator->>Components: Set up ROM memory and state
    
    loop Main Emulation Loop
        Frontend->>Emulator: runFrame()
        Emulator->>Components: Execute CPU instructions
        Emulator->>Components: Update GPU state
        Emulator->>Components: Poll scheduler
        Components-->>Frontend: Display output
        Frontend->>Components: Process input
    end
    
    Frontend->>Emulator: deinitGraphicsContext()
    Frontend->>Emulator: Destroy
    Emulator->>Components: Clean up resources
```

Sources: [include/emulator.hpp:88-114]()

## Conclusion

The Emulator class is the central component that coordinates all aspects of 3DS emulation in Panda3DS. It provides a clean interface for frontends to interact with the emulation core while handling the complex interactions between the various subsystems. Understanding the Emulator class is essential for anyone working with the Panda3DS codebase.

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/emulator.hpp](include/emulator.hpp)
- [include/kernel/config_mem.hpp](include/kernel/config_mem.hpp)
- [include/memory.hpp](include/memory.hpp)
- [src/core/kernel/memory_management.cpp](src/core/kernel/memory_management.cpp)
- [src/core/memory.cpp](src/core/memory.cpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



This document explains the memory management system in Panda3DS. It covers the architecture of the emulator's memory subsystem, including how it maps physical and virtual memory, handles memory access, performs memory allocation, and manages special memory regions specific to the 3DS.

The memory system is a core component of the emulator, providing access to FCRAM (main memory), VRAM (video memory), and DSP memory, as well as implementing special memory-mapped registers and configuration memory.

Sources: [include/memory.hpp:104-303](include/memory.hpp), [src/core/memory.cpp:1-16](src/core/memory.cpp)

## Memory Architecture Overview

```mermaid
graph TD
    subgraph "Memory System Components"
        Memory["Memory Class"]
        PageTables["Page Tables"]
        FCRAM["FCRAM<br>(128 MB)"]
        VRAM["VRAM<br>(6 MB)"]
        DSPMem["DSP Memory<br>(512 KB)"]
        ConfigMem["Configuration Memory"]
        SharedMemBlocks["Shared Memory Blocks"]
    end

    Memory --> PageTables
    Memory --> FCRAM
    Memory --> VRAM
    Memory --> DSPMem
    Memory --> ConfigMem
    Memory --> SharedMemBlocks

    PageTables --> ReadTable["readTable[]"]
    PageTables --> WriteTable["writeTable[]"]

    SharedMemBlocks --> FontMem["Font Shared Memory"]
    SharedMemBlocks --> GSPMem["GSP Shared Memory"]
    SharedMemBlocks --> HIDMem["HID Shared Memory"]
    SharedMemBlocks --> CSNDMem["CSND Shared Memory"]
    SharedMemBlocks --> APTCaptureMem["APT Capture Memory"]

    CPU["CPU/ARM11 Core"] -- "read8/16/32/64" --> Memory
    CPU -- "write8/16/32/64" --> Memory
    
    Kernel["Kernel System"] -- "allocateMemory" --> Memory
    Kernel -- "queryMemory" --> Memory
    Kernel -- "mapSharedMemory" --> Memory
    
    GPU["GPU"] -- "access VRAM" --> Memory
    DSP["DSP Core"] -- "access DSP memory" --> Memory
```

Sources: [include/memory.hpp:104-127](include/memory.hpp), [src/core/memory.cpp:17-23](src/core/memory.cpp)

## Address Spaces

The 3DS uses separate physical and virtual address spaces. The emulator's memory system handles the mapping between these spaces through page tables.

### Physical Address Space

| Region | Start Address | End Address | Size |
|--------|--------------|------------|------|
| VRAM   | 0x18000000   | 0x1805FFFF | 6 MB |
| FCRAM  | 0x20000000   | 0x27FFFFFF | 128 MB |
| DSP RAM | 0x1FF00000  | 0x1FF7FFFF | 512 KB |

### Virtual Address Space

| Region | Start Address | End Address | Purpose |
|--------|--------------|------------|---------|
| Executable | 0x00100000 | 0x04000000 | Program code and data |
| Normal Heap | 0x08000000 | - | Heap memory (non-linear) |
| Stack | Below 0x10000000 | 0x10000000 | Thread stacks (grows down) |
| Linear Heap (Old) | 0x14000000 | 0x1C000000 | Linear memory for kernel < 0x22C |
| VRAM | 0x1F000000 | 0x1F600000 | Video memory |
| DSP Memory | 0x1FF00000 | - | DSP code and data memory |
| Linear Heap (New) | 0x30000000 | 0x40000000 | Linear memory for kernel >= 0x22C |
| TLS | 0xFF400000 | - | Thread Local Storage (4KB per thread) |

Sources: [include/memory.hpp:17-56](include/memory.hpp)

## Page Table Architecture

Panda3DS implements memory access through page tables that map virtual addresses to physical memory locations.

```mermaid
graph LR
    subgraph "Memory Access Flow"
        VirtualAddress["Virtual Address"] --> SplitAddr["Split Address"]
        SplitAddr --> PageNumber["Page Number<br>(VAddr >> 12)"]
        SplitAddr --> Offset["Page Offset<br>(VAddr & 0xFFF)"]
        
        PageNumber --> ReadTable["readTable[]<br>or<br>writeTable[]"]
        ReadTable --> PhysPointer["Physical Pointer"]
        
        PhysPointer --> PointerCheck{"Pointer != 0?"}
        PointerCheck -- "Yes" --> AccessMemory["Access Physical Memory<br>(Pointer + Offset)"]
        PointerCheck -- "No" --> SpecialRegion["Handle Special Memory Region"]
        
        Offset --> AccessMemory
    end
```

Key characteristics:
- Page size: 4KB (4096 bytes)
- Page tables: `readTable` and `writeTable` vectors mapping virtual pages to physical memory addresses
- Total page count: 2^20 (covers the entire 32-bit address space)
- Special handling for unmapped memory regions (configuration memory, etc.)

Sources: [include/memory.hpp:128-133](include/memory.hpp), [src/core/memory.cpp:89-257](src/core/memory.cpp)

## Memory Regions

### FCRAM (Fast-Cycle RAM)

FCRAM is the main system memory of the 3DS.

- Total size: 128 MB
- Application memory: 80 MB (lower portion)
- System memory: 48 MB (upper portion)
- Memory is tracked using a bitset to mark allocated pages

### VRAM (Video RAM)

VRAM is used by the GPU for rendering.

- Size: 6 MB
- Virtual address: 0x1F000000 - 0x1F600000
- Direct access is handled specially through the memory system

### DSP Memory

Memory used by the DSP (Digital Signal Processor) for audio processing.

- Size: 512 KB
- Split into:
  - Code memory: Lower 256 KB
  - Data memory: Upper 256 KB
- Mapped as readable/writable at 0x1FF00000

### Configuration Memory

Special memory-mapped registers providing system configuration information:

- Kernel version
- Firmware version
- Battery state
- Hardware type
- Date and time
- WiFi MAC address and signal strength
- 3D slider state

Sources: [include/memory.hpp:104-126](include/memory.hpp), [include/kernel/config_mem.hpp:1-42](include/kernel/config_mem.hpp), [src/core/memory.cpp:96-187](src/core/memory.cpp)

## Memory Allocation

Panda3DS implements memory allocation to simulate the 3DS's memory management system.

```mermaid
graph TD
    subgraph "Memory Allocation Process"
        AllocateReq["Allocation Request"] --> CheckAlign["Check Alignment<br>(addr & size)"]
        CheckAlign --> FindPaddr["Find Physical Address<br>findPaddr()"]
        FindPaddr --> CheckAvailable{"Is Memory<br>Available?"}
        
        CheckAvailable -- "Yes" --> SetupVAddr["Setup Virtual Address"]
        CheckAvailable -- "No" --> FailAlloc["Allocation Failed"]
        
        SetupVAddr --> UpdateUsage["Update Memory Usage"]
        UpdateUsage --> SetupPageTables["Setup Page Tables"]
        SetupPageTables --> TrackAllocation["Track in memoryInfo"]
        
        TrackAllocation --> Success["Return Virtual Address"]
    end
    
    subgraph "Physical Address Finding"
        FindPaddr --> ScanPages["Scan usedFCRAMPages Bitset"]
        ScanPages --> FindContiguous["Find Contiguous Free Pages"]
        FindContiguous --> ReturnPAddr["Return Physical Address"]
    end
```

Key components:
- `allocateMemory`: Allocates memory and maps it to the virtual address space
- `allocateSysMemory`: Allocates memory from the system memory region
- `findPaddr`: Finds available physical addresses for allocation
- `memoryInfo`: Tracks allocated memory regions

Allocation types:
- Linear memory: Physical pages must be contiguous
- Non-linear memory: Physical pages can be anywhere in physical memory

Memory permissions:
- Read (R): Allow reading from the memory
- Write (W): Allow writing to the memory
- Execute (X): Allow executing code from the memory

Sources: [include/memory.hpp:258-268](include/memory.hpp), [src/core/memory.cpp:299-425](src/core/memory.cpp)

## Shared Memory System

Shared memory blocks are used for communication between system components and services.

| Shared Memory Block | Size | Handle | Purpose |
|--------------------|------|--------|---------|
| Font Shared Memory | Variable | 0x00000100 | System font data |
| GSP Shared Memory | 0x1000 | 0x00000101 | GPU service communication |
| HID Shared Memory | 0x1000 | 0x00000102 | Input service data |
| CSND Shared Memory | 0x3000 | 0x00000103 | Sound service data |
| APT Capture Memory | 0xE7000 | 0x00000104 | Application capture buffer |

The shared memory implementation:
1. Allocates memory from the system memory region
2. Maps the memory to the specified virtual address with requested permissions
3. Provides pointers to the relevant services

Sources: [include/memory.hpp:119-126](include/memory.hpp), [src/core/memory.cpp:444-476](src/core/memory.cpp), [src/core/kernel/memory_management.cpp:112-158](src/core/kernel/memory_management.cpp)

## Memory Access Implementation

The memory system implements various access methods for reading and writing memory:

```mermaid
graph TD
    subgraph "Memory Access Implementation"
        Access["Memory Access"] --> Type{"Access Type"}
        
        Type -- "Read" --> Read["read8/16/32/64()"]
        Type -- "Write" --> Write["write8/16/32/64()"]
        Type -- "Pointer" --> Pointer["getReadPointer()<br>getWritePointer()"]
        
        Read --> ReadTable["Check readTable"]
        Write --> WriteTable["Check writeTable"]
        
        ReadTable --> MappedR{"Is Mapped?"}
        WriteTable --> MappedW{"Is Mapped?"}
        
        MappedR -- "Yes" --> DirectRead["Direct Memory Access"]
        MappedR -- "No" --> SpecialRead["Handle Special Region<br>(Config Memory, etc.)"]
        
        MappedW -- "Yes" --> DirectWrite["Direct Memory Access"]
        MappedW -- "No" --> SpecialWrite["Handle Special Region<br>(VRAM, etc.)"]
    end
```

Special access handling:
- Configuration memory: Provides system information (battery, time, etc.)
- VRAM access: Special handling for GPU memory
- Memory-mapped registers: Special functionality triggered by memory access

Additional utilities:
- `readString`: Reads a null-terminated string from memory
- `getReadPointer`/`getWritePointer`: Get direct pointers for efficient memory access

Sources: [src/core/memory.cpp:89-275](src/core/memory.cpp)

## Kernel Memory Management

The kernel system interacts with the memory system through various system calls:

```mermaid
graph LR
    subgraph "Kernel Memory Management"
        SVC["System Calls"] --> ControlMem["controlMemory()"]
        SVC --> QueryMem["queryMemory()"]
        SVC --> MapMemBlock["mapMemoryBlock()"]
        SVC --> UnmapMemBlock["unmapMemoryBlock()"]
        SVC --> CreateMemBlock["createMemoryBlock()"]
        
        ControlMem --> Operations["Operations:<br>Commit, Map, Free,<br>Reserve, Protect"]
        
        MapMemBlock --> SharedMem["Shared Memory"]
        CreateMemBlock --> MakeObject["makeObject()"]
    end
```

Memory operations:
- `Commit`: Allocate and map memory
- `Map`: Map existing memory to a different address
- `Free`: Free memory
- `Reserve`: Reserve address space without allocating
- `Protect`: Change memory permissions

Memory permissions:
- None (0): No access
- Read (1): Allow reading
- Write (2): Allow writing
- ReadWrite (3): Allow reading and writing
- Execute (4): Allow executing
- ReadExecute (5): Allow reading and executing
- WriteExecute (6): Allow writing and executing
- ReadWriteExecute (7): Allow all access

Sources: [src/core/kernel/memory_management.cpp:1-226](src/core/kernel/memory_management.cpp)

## Special Memory Functions

The memory system implements several special functions for specific use cases:

- `mirrorMapping`: Creates a mirror of memory from one address to another
- `queryMemory`: Returns information about memory at a specific address
- `allocateMainThreadStack`: Allocates stack memory for the main thread
- `mapSharedMemory`: Maps a shared memory block to a virtual address
- `copySharedFont`: Copies and relocates the shared font to its destination
- `timeSince3DSEpoch`: Calculates time since the 3DS epoch (January 1, 1900)
- `getProgramID`: Returns the program ID of the loaded application

Sources: [src/core/memory.cpp:476-541](src/core/memory.cpp)

## Initialization and Reset

The memory system is initialized by the `Emulator` class during emulator startup and can be reset during operation.

During initialization:
1. Allocate FCRAM (128MB)
2. Initialize page tables
3. Set up shared memory blocks
4. Map DSP RAM

During reset:
1. Clear all memory allocations
2. Reset page tables
3. Allocate Thread Local Storage (TLS) blocks
4. Initialize shared memory blocks

Sources: [src/emulator.cpp:21-48](src/emulator.cpp), [src/core/memory.cpp:17-75](src/core/memory.cpp)

## Memory System in the Context of Emulation

The memory system provides the foundation for emulating the 3DS hardware:

```mermaid
graph TD
    subgraph "Emulator Architecture"
        Emulator["Emulator"] --> Memory["Memory System"]
        Emulator --> CPU["CPU/ARM11 Core"]
        Emulator --> GPU["GPU"]
        Emulator --> Kernel["Kernel"]
        
        Memory -- "Provides memory access" --> CPU
        Memory -- "Provides VRAM" --> GPU
        Memory -- "Provides DSP memory" --> DSP["DSP Core"]
        Memory -- "Memory management" --> Kernel
        
        ROMLoader["ROM Loader"] --> Memory
        Kernel -- "Controls memory" --> Memory
    end
```

The memory system's role in ROM loading:
1. Receives ROM data from the ROM loader
2. Maps executable sections to memory
3. Sets up stack and heap regions
4. Initializes system memory regions

As a critical component, the memory system interacts with virtually all other parts of the emulator, providing the foundation for system emulation.

Sources: [src/emulator.cpp:222-279](src/emulator.cpp)

---

# Page: Kernel System

# Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/kernel/config_mem.hpp](include/kernel/config_mem.hpp)
- [include/kernel/kernel.hpp](include/kernel/kernel.hpp)
- [include/kernel/kernel_types.hpp](include/kernel/kernel_types.hpp)
- [include/memory.hpp](include/memory.hpp)
- [src/core/kernel/address_arbiter.cpp](src/core/kernel/address_arbiter.cpp)
- [src/core/kernel/events.cpp](src/core/kernel/events.cpp)
- [src/core/kernel/kernel.cpp](src/core/kernel/kernel.cpp)
- [src/core/kernel/memory_management.cpp](src/core/kernel/memory_management.cpp)
- [src/core/kernel/ports.cpp](src/core/kernel/ports.cpp)
- [src/core/kernel/threads.cpp](src/core/kernel/threads.cpp)
- [src/core/kernel/timers.cpp](src/core/kernel/timers.cpp)
- [src/core/memory.cpp](src/core/memory.cpp)

</details>



The Kernel System in Panda3DS emulates the operating system kernel of the Nintendo 3DS. It manages key resources like threads, events, ports, memory, and provides system services through supervisor calls (SVCs). This document explains the design and implementation of the kernel subsystem, which serves as the intermediary between emulated applications and the rest of the emulator.

For information about thread scheduling specifically, see [Thread Management](#3.4).

Sources: [include/kernel/kernel.hpp:20-257](), [src/core/kernel/kernel.cpp:6-425]()

## Kernel Architecture Overview

The kernel system acts as an abstraction layer between emulated applications and the hardware components of the emulator. It provides an interface for applications to access system resources and services through supervisor calls (SVCs).

```mermaid
graph TD
    APP["3DS Application"] --"SVC Calls"--> Kernel
    
    subgraph "Kernel System"
        Kernel["Kernel Class"] --"Manages"--> KernelObjects
        KernelObjects --"Includes"--> ThreadMgmt["Thread Management"]
        KernelObjects --"Includes"--> MemBlocks["Memory Blocks"]
        KernelObjects --"Includes"--> SyncObjects["Synchronization Objects"]
        KernelObjects --"Includes"--> IPCPrimitives["IPC Primitives"]
        
        ThreadMgmt --"Contains"--> Threads["Threads"]
        SyncObjects --"Contains"--> Events["Events"]
        SyncObjects --"Contains"--> Mutexes["Mutexes"]
        SyncObjects --"Contains"--> Semaphores["Semaphores"]
        SyncObjects --"Contains"--> Timers["Timers"]
        SyncObjects --"Contains"--> AddressArbiters["Address Arbiters"]
        IPCPrimitives --"Contains"--> Ports["Ports"]
        IPCPrimitives --"Contains"--> Sessions["Sessions"]
    end
    
    Kernel --"Accesses"--> Memory["Memory System"]
    Kernel --"Uses"--> ServiceManager["Service Manager"]
    Kernel --"Schedules"--> CPU["CPU/ARM11"]
```

Sources: [include/kernel/kernel.hpp:20-257](), [src/core/kernel/kernel.cpp:6-425]()

## Kernel Objects

The kernel manages various kernel objects through a handle-based system. Each object has a unique handle that applications use to reference it. The `KernelObject` structure provides a generic wrapper around different types of kernel objects.

```mermaid
classDiagram
    class KernelObject {
        +Handle handle
        +void* data
        +KernelObjectType type
    }
    
    KernelObject <|-- Event
    KernelObject <|-- Thread
    KernelObject <|-- Mutex
    KernelObject <|-- Semaphore
    KernelObject <|-- Timer
    KernelObject <|-- Port
    KernelObject <|-- Session
    KernelObject <|-- MemoryBlock
    KernelObject <|-- AddressArbiter
    KernelObject <|-- Process
    KernelObject <|-- ResourceLimit
    
    class KernelObjectType {
        <<enumeration>>
        AddressArbiter
        Archive
        Directory
        File
        MemoryBlock
        Process
        ResourceLimit
        Session
        Dummy
        Event
        Mutex
        Port
        Semaphore
        Timer
        Thread
    }
    
    class Thread {
        +u32 initialSP
        +u32 entrypoint
        +u32 priority
        +ThreadStatus status
        +std::array<u32, 16> gprs
        +std::array<u32, 32> fprs
        +u32 cpsr
        +u32 fpscr
        +u32 tlsBase
    }
    
    class Event {
        +u64 waitlist
        +ResetType resetType
        +CallbackType callback
        +bool fired
    }
```

Sources: [include/kernel/kernel_types.hpp:9-253]()

### Handle System

The Kernel uses handles as identifiers for kernel objects. Handles are 32-bit values that applications use to reference kernel objects. Special handle values are reserved for certain objects like the current process or thread.

```
Special Handle Values:
- 0xFFFF8001: Current Process
- 0xFFFF8000: Current Thread
```

Sources: [include/kernel/kernel_types.hpp:9-253](), [src/core/kernel/kernel.cpp:217-249]()

## Synchronization Objects

The kernel implements various synchronization primitives that applications can use to synchronize execution between threads.

### Events

Events are simple synchronization primitives that can be signaled or cleared. Threads can wait on an event until it is signaled.

Types of events:
- **One-shot**: Automatically clears itself after waking up a thread
- **Sticky**: Remains signaled until explicitly cleared
- **Pulse**: For timers; periodically signals the timer

Sources: [src/core/kernel/events.cpp:6-246]()

### Mutexes

Mutexes (Mutual Exclusion) are used to protect critical sections of code by ensuring only one thread can access them at a time. They can be recursively locked by the same thread.

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> Locked: Thread acquires
    Locked --> Locked: Same thread acquires again
    Locked --> Unlocked: Last release by owning thread
    Locked --> Waiting: Other thread attempts to acquire
    Waiting --> Locked: Thread wakes up and acquires
```

Sources: [src/core/kernel/threads.cpp:164-202]()

### Semaphores

Semaphores are counting synchronization primitives that can be used to control access to a limited number of resources.

Sources: [src/core/kernel/threads.cpp:204-209](), [src/core/kernel/threads.cpp:617-664]()

### Timers

Timers are objects that can be set to signal after a specified time interval. They can be one-shot or repeating.

Sources: [src/core/kernel/timers.cpp:7-155]()

### Address Arbiters

Address arbiters are used for synchronization based on the value at a memory address. They provide operations like "signal" and "wait if less".

Sources: [src/core/kernel/address_arbiter.cpp:4-109]()

## Memory Management

The kernel manages memory allocation and mapping. It supports various memory operations like allocating, freeing, protecting, and mapping memory.

### Memory Allocation

The kernel provides functions for allocating and managing memory blocks. Memory can be allocated with different permissions (read, write, execute).

Sources: [src/core/memory.cpp:299-369](), [src/core/kernel/memory_management.cpp:1-226]()

### Memory Mapping

Memory can be mapped from physical to virtual addresses. This is used for shared memory blocks and other special memory regions.

Sources: [src/core/memory.cpp:370-475](), [src/core/kernel/memory_management.cpp:112-158]()

## IPC System

The Inter-Process Communication (IPC) system allows processes to communicate with each other and with system services.

```mermaid
graph TD
    App["3DS Application"] --"SendSyncRequest"--> Kernel
    Kernel --"Port/Session Lookup"--> Session["Session Object"]
    Session --"Identifies"--> Port["Port Object"]
    
    subgraph "Service Handling"
        Port --"Routes to"--> ServiceManager["Service Manager"]
        ServiceManager --"Dispatches to"--> Services["System Services"]
    end
    
    Services --"Response"--> Kernel
    Kernel --"Response"--> App
```

### Ports and Sessions

Ports represent endpoints for IPC communication. Sessions are established connections to ports.

- **Ports**: Named entities that services expose for client connection
- **Sessions**: Connections between clients and services through ports

Sources: [src/core/kernel/ports.cpp:4-130]()

## Thread Management

The kernel manages threads, which are the basic units of execution in the system. It supports creating, scheduling, and synchronizing threads.

### Thread States

Threads can be in various states, which determine their execution status.

```mermaid
stateDiagram-v2
    [*] --> Dormant: Thread created
    Dormant --> Ready: Thread initialized
    Ready --> Running: Thread scheduled
    Running --> Ready: Thread preempted
    Running --> WaitSync1: Wait on single object
    Running --> WaitSyncAny: Wait on any object
    Running --> WaitSyncAll: Wait on all objects
    Running --> WaitSleep: Sleep thread
    Running --> WaitArbiter: Wait on arbiter
    Running --> WaitIPC: Wait on IPC
    
    WaitSync1 --> Ready: Object signaled
    WaitSyncAny --> Ready: Any object signaled
    WaitSyncAll --> Ready: All objects signaled
    WaitSleep --> Ready: Sleep timer expired
    WaitArbiter --> Ready: Arbiter signaled
    WaitIPC --> Ready: IPC response received
    
    Running --> Dead: Thread exits
    Dead --> [*]
```

Sources: [include/kernel/kernel_types.hpp:100-111](), [src/core/kernel/threads.cpp:12-699]()

### Thread Scheduling

The kernel implements a priority-based scheduler that selects which thread to run based on priorities.

Sources: [src/core/kernel/threads.cpp:41-77](), [src/core/kernel/threads.cpp:89-109]()

## SVC Interface

The Supervisor Call (SVC) interface is the primary way for applications to interact with the kernel. Applications make SVC calls to request system services.

```mermaid
graph TD
    App["3DS Application"] --"SVC Call"--> CPU["CPU"]
    CPU --"serviceSVC()"--> Kernel["Kernel"]
    
    Kernel --"Implementation"--> SVCFunctions["SVC Functions"]
    
    SVCFunctions --> MemoryMgmt["Memory Management"]
    SVCFunctions --> ThreadMgmt["Thread Management"]
    SVCFunctions --> SyncObjects["Synchronization Objects"]
    SVCFunctions --> IPC["IPC"]
```

The kernel implements various SVC handlers for different system functions:

| SVC Category | Examples |
|--------------|----------|
| Thread | CreateThread, ExitThread, SleepThread |
| Synchronization | CreateEvent, SignalEvent, WaitSynchronization |
| Memory | ControlMemory, QueryMemory, MapMemoryBlock |
| IPC | ConnectToPort, SendSyncRequest |
| System | GetSystemTick, GetSystemInfo |

Sources: [src/core/kernel/kernel.cpp:29-80]()

## Kernel Initialization and Reset

The kernel is initialized when the emulator starts and can be reset when loading a new application.

```mermaid
sequenceDiagram
    participant Emulator
    participant Kernel
    participant Memory
    participant ServiceManager
    
    Emulator->>Kernel: Initialize
    Kernel->>Memory: Access
    Kernel->>+Kernel: reset()
    Kernel->>Kernel: makeProcess(1)
    Kernel->>Kernel: makeThread(entrypoint, stack, priority)
    Kernel->>Kernel: setupIdleThread()
    Kernel->>Kernel: makePort("srv:")
    Kernel->>Kernel: makePort("err:f")
    Kernel->>-ServiceManager: Initialize
```

Sources: [src/core/kernel/kernel.cpp:6-27](), [src/core/kernel/kernel.cpp:140-178]()

## Conclusion

The Kernel System in Panda3DS provides a comprehensive emulation of the Nintendo 3DS operating system kernel. It manages resources, handles system calls, and mediates interactions between applications and the emulated hardware. Understanding the kernel's architecture and functionality is essential for developing and maintaining the emulator.

---

# Page: Thread Management

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/kernel/kernel.hpp](include/kernel/kernel.hpp)
- [include/kernel/kernel_types.hpp](include/kernel/kernel_types.hpp)
- [src/core/kernel/address_arbiter.cpp](src/core/kernel/address_arbiter.cpp)
- [src/core/kernel/events.cpp](src/core/kernel/events.cpp)
- [src/core/kernel/kernel.cpp](src/core/kernel/kernel.cpp)
- [src/core/kernel/ports.cpp](src/core/kernel/ports.cpp)
- [src/core/kernel/threads.cpp](src/core/kernel/threads.cpp)
- [src/core/kernel/timers.cpp](src/core/kernel/timers.cpp)

</details>



This document details the thread management system in Panda3DS, which emulates the Nintendo 3DS's kernel-level thread functionality. It covers how threads are created, scheduled, synchronized, and terminated. For information about the broader kernel system, see [Kernel System](#3.3).

## Thread Structure and Representation

The thread management system is built around the `Thread` structure, which represents an individual thread within the emulated system. Each thread contains execution context, status information, and synchronization data.

```mermaid
classDiagram
    class Thread {
        +std::array<u32, 16> gprs
        +std::array<u32, 32> fprs
        +u32 cpsr
        +u32 fpscr
        +u32 tlsBase
        +ThreadStatus status
        +u32 priority
        +ProcessorID processorID
        +int index
        +Handle handle
        +u32 initialSP
        +u32 entrypoint
        +u32 arg
        +std::vector<Handle> waitList
        +bool waitAll
        +u32 outPointer
        +u64 wakeupTick
        +u32 waitingAddress
        +u64 threadsWaitingForTermination
    }

    class ThreadStatus {
        <<enumeration>>
        Running
        Ready
        WaitArbiter
        WaitSleep
        WaitSync1
        WaitSyncAny
        WaitSyncAll
        WaitIPC
        Dormant
        Dead
    }

    Thread --> ThreadStatus
```

Sources: [include/kernel/kernel_types.hpp:100-145]()

The key components of a thread include:

| Component | Description |
|-----------|-------------|
| Context Registers | `gprs`, `fprs`, `cpsr`, `fpscr` store the CPU context when switching threads |
| `tlsBase` | Base address for Thread-Local Storage (TLS) |
| `status` | Current thread status (Running, Ready, Waiting, etc.) |
| `priority` | Thread priority (0-63, lower values = higher priority) |
| `processorID` | Which CPU this thread is assigned to |
| `waitList` | Handles of objects this thread is waiting on |
| `wakeupTick` | CPU tick when thread should wake up from timed sleep |

## Thread States and Lifecycle

Threads in Panda3DS can exist in various states defined by the `ThreadStatus` enum. The state determines whether a thread is actively running, ready to run, waiting on a resource, or terminated.

```mermaid
stateDiagram-v2
    [*] --> Dormant: Create Thread
    Dormant --> Ready: Initialize
    Ready --> Running: Schedule
    Running --> Ready: Yield/Preempt
    Running --> WaitSleep: SleepThread
    Running --> WaitSync1: WaitSynchronization1
    Running --> WaitSyncAny: WaitSynchronizationN
    Running --> WaitSyncAll: WaitSynchronizationN (waitAll)
    Running --> WaitArbiter: ArbitrateAddress
    Running --> WaitIPC: SendSyncRequest
    Running --> Dead: ExitThread
    WaitSleep --> Ready: Time Elapsed
    WaitSync1 --> Ready: Object Signaled
    WaitSyncAny --> Ready: Any Object Signaled
    WaitSyncAll --> Ready: All Objects Signaled
    WaitArbiter --> Ready: Address Signaled
    WaitIPC --> Ready: Response Received
    Dead --> [*]
```

Sources: [include/kernel/kernel_types.hpp:100-111](), [src/core/kernel/threads.cpp:40-601]()

### Thread State Descriptions

| State | Description |
|-------|-------------|
| Running | Currently executing on the CPU |
| Ready | Ready to execute, waiting to be scheduled |
| WaitSleep | Sleeping for a specified time |
| WaitSync1 | Waiting for a single synchronization object |
| WaitSyncAny | Waiting for any of multiple synchronization objects |
| WaitSyncAll | Waiting for all specified synchronization objects |
| WaitArbiter | Waiting on an address arbiter |
| WaitIPC | Waiting for an IPC (Inter-Process Communication) response |
| Dormant | Created but not yet ready to run |
| Dead | Terminated or exited |

## Thread Scheduling

The thread scheduler in Panda3DS implements a priority-based preemptive scheduling system. Threads with higher priority (lower numerical value) are scheduled before threads with lower priority.

```mermaid
flowchart TD
    A["requireReschedule()"]
    B["rescheduleThreads()"]
    C["getNextThread()"]
    D["canThreadRun(thread)"]
    E["switchThread(newThreadIndex)"]
    F["Idle Thread"]

    A -->|"Set needReschedule=true"| G["evalReschedule()"]
    G -->|"If needReschedule"| B
    B --> |"First set current thread to Ready"| C
    C --> |"Iterate through\nthreadIndices by priority"| D
    D -->|"True"| H["Found thread that can run"]
    D -->|"False"| I["Try next thread"]
    I --> D
    H --> E
    C -->|"No thread can run"| F
    F --> |"Wait for events or\ncheck if other threads\nare ready"| B
```

Sources: [src/core/kernel/threads.cpp:42-108](), [include/kernel/kernel.hpp:207-215]()

Key scheduling functions:

1. `rescheduleThreads()` - Finds the highest priority thread that is ready to run and switches to it
2. `getNextThread()` - Returns the highest priority thread that can run
3. `switchThread()` - Performs the context switch between threads
4. `canThreadRun()` - Determines if a thread is ready to run

The kernel maintains an array of threads (`threads`) and a sorted vector of thread indices (`threadIndices`) that is ordered by priority to optimize thread selection. A special "idle thread" runs when no other thread is ready to execute.

## Thread Synchronization

Panda3DS implements several synchronization primitives that emulate those available on the Nintendo 3DS:

```mermaid
flowchart TD
    Thread["Thread"] --> |"waits on"| Sync["Synchronization Objects"]
    
    Sync --> Event["Event\n- OneShot\n- Sticky\n- Pulse"]
    Sync --> Mutex["Mutex\n(Recursive)"]
    Sync --> Semaphore["Semaphore"]
    Sync --> Timer["Timer\n- OneShot\n- Sticky\n- Pulse"]
    Sync --> AddressArbiter["Address Arbiter"]
    Sync --> ThreadObj["Thread Object\n(for joining)"]
    
    Event --> |"signalEvent()"| WL["Waitlist System"]
    Mutex --> |"acquireSyncObject()\nreleaseMutex()"| WL
    Semaphore --> |"releaseSemaphore()"| WL
    Timer --> |"signalTimer()"| WL
    AddressArbiter --> |"signalArbiter()"| WL
    ThreadObj --> |"exitThread()"| WL
    
    WL --> |"wakeupOneThread()\nwakeupAllThreads()"| Thread
```

Sources: [src/core/kernel/threads.cpp:220-268](), [src/core/kernel/events.cpp:15-53](), [src/core/kernel/timers.cpp:7-80](), [src/core/kernel/address_arbiter.cpp:15-109]()

### Waitlist System

The thread management system uses a bitfield-based waitlist system to efficiently track which threads are waiting on synchronization objects. Each synchronization object has a 64-bit waitlist field where each bit corresponds to a thread index.

```mermaid
classDiagram
    class KernelObject {
        +Handle handle
        +void* data
        +KernelObjectType type
        +u64& getWaitlist()
    }
    
    class Event {
        +u64 waitlist
        +ResetType resetType
        +bool fired
    }
    
    class Mutex {
        +u64 waitlist
        +Handle ownerThread
        +u32 lockCount
        +bool locked
    }
    
    class Thread {
        +ThreadStatus status
        +std::vector<Handle> waitList
    }
    
    KernelObject --> Event: data*
    KernelObject --> Mutex: data*
    Thread --> KernelObject: waits on
```

Sources: [include/kernel/kernel_types.hpp:232-252](), [src/core/kernel/threads.cpp:272-352]()

For example, if threads 0, 2, and 5 are waiting on an event, the event's waitlist would be `0b...0000100101` (binary).

### Wakeup Mechanism

When a synchronization object is signaled, the system wakes up threads waiting on that object:

1. For sticky events and semaphores: All waiting threads are awakened
2. For one-shot events, mutexes, and timers: Only the highest priority thread is awakened

This is implemented through the `wakeupOneThread()` and `wakeupAllThreads()` functions that scan the waitlist bitfield to find waiting threads.

## Thread Creation and Termination

### Thread Creation

Thread creation is handled by the kernel's `makeThread` function, which is exposed to user programs through the `svcCreateThread` supervisor call.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SVC as "SVC Handler"
    participant Kernel as "Kernel"
    participant Thread as "Thread Pool"
    
    App->>SVC: svcCreateThread(priority, entry, arg, sp, id)
    SVC->>Kernel: createThread()
    Kernel->>Thread: makeThread(entry, sp, priority, id, arg)
    Thread-->>Kernel: thread handle
    Kernel->>Kernel: sortThreads()
    Kernel->>Kernel: requireReschedule()
    Kernel-->>SVC: thread handle
    SVC-->>App: thread handle
```

Sources: [src/core/kernel/threads.cpp:112-162](), [src/core/kernel/threads.cpp:404-427]()

The system supports up to 32 threads per process (defined by `appResourceLimits.maxThreads`). When a thread is created:

1. It is assigned an index in the thread pool
2. Initial register state is setup (including entrypoint, stack pointer, and argument)
3. The thread's priority is set and the thread indices array is re-sorted
4. A reschedule is requested to consider running the new thread

### Thread Termination

Thread termination occurs when a thread calls `svcExitThread` or reaches its end. The termination process:

1. Releases any mutexes owned by the terminating thread
2. Removes the thread from the scheduling queue
3. Sets the thread status to `Dead`
4. Wakes up any threads waiting on this thread's termination (thread joining)
5. Triggers a reschedule to select a new thread to run

Sources: [src/core/kernel/threads.cpp:546-585]()

## Context Switching

Context switching is one of the core operations in thread management, allowing the CPU to switch execution between different threads.

```mermaid
flowchart TD
    A["switchThread(newThreadIndex)"]
    B["Save current thread context"]
    C["Load new thread context"]
    D["Update current thread index"]
    
    A --> |"If current != new"| B
    B --> |"Copy GPRs, FPRs,\nCPSR, FPSCR"| C
    C --> |"Copy GPRs, FPRs,\nCPSR, FPSCR,\nset TLS base"| D
```

Sources: [src/core/kernel/threads.cpp:13-39]()

The context switch operation:

1. Saves the current thread's register state (general registers, floating point registers, and status registers)
2. Loads the new thread's register state
3. Sets the CPU's thread-local storage base register
4. Updates the current thread index

This mechanism allows execution to be paused and resumed seamlessly between different threads.

## Idle Thread

The system maintains a special "idle thread" that runs when no other thread is capable of running. The idle thread is the last thread in the thread array and simply yields in a loop, checking if any other thread has woken up.

Sources: [include/kernel/kernel.hpp:32-33](), [src/core/kernel/kernel.cpp:171-173]()

## Supervisor Calls (SVCs)

The thread management system exposes functionality to applications through supervisor calls. Key threading-related SVCs include:

| SVC | Description | Implementation |
|-----|-------------|----------------|
| `0x08` | CreateThread | Creates a new thread |
| `0x09` | ExitThread | Terminates the current thread |
| `0x0A` | SleepThread | Puts the current thread to sleep |
| `0x0B` | GetThreadPriority | Gets a thread's priority |
| `0x0C` | SetThreadPriority | Sets a thread's priority |
| `0x0F` | GetThreadIdealProcessor | Gets a thread's ideal processor |
| `0x11` | GetCurrentProcessorNumber | Gets the current processor number |
| `0x24` | WaitSynchronization1 | Waits on a single synchronization object |
| `0x25` | WaitSynchronizationN | Waits on multiple synchronization objects |
| `0x37` | GetThreadID | Gets a thread's ID |

Sources: [src/core/kernel/kernel.cpp:29-80](), [src/core/kernel/threads.cpp:401-544](), [src/core/kernel/events.cpp:101-238]()

Each SVC is implemented as a method in the `Kernel` class that manipulates the thread state and scheduling as needed.

## Resource Management

The thread management system works within the constraints of the system's resource limits. Important resource limits for threading include:

1. Maximum threads per process (32)
2. Maximum address arbiters
3. Maximum events, mutexes, semaphores, and timers

The waitlist system is designed to work with a maximum of 63 active threads plus 1 idle thread, though in practice the system is limited to 32 threads per process.

Sources: [include/kernel/kernel.hpp:32-37](), [src/core/kernel/kernel.cpp:112-176]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/PICA/gpu.hpp](include/PICA/gpu.hpp)
- [include/PICA/regs.hpp](include/PICA/regs.hpp)
- [include/renderer_gl/renderer_gl.hpp](include/renderer_gl/renderer_gl.hpp)
- [include/services/dsp.hpp](include/services/dsp.hpp)
- [include/services/dsp_firmware_db.hpp](include/services/dsp_firmware_db.hpp)
- [include/services/gsp_gpu.hpp](include/services/gsp_gpu.hpp)
- [src/core/PICA/gpu.cpp](src/core/PICA/gpu.cpp)
- [src/core/PICA/regs.cpp](src/core/PICA/regs.cpp)
- [src/core/renderer_gl/renderer_gl.cpp](src/core/renderer_gl/renderer_gl.cpp)
- [src/core/services/dsp.cpp](src/core/services/dsp.cpp)
- [src/core/services/gsp_gpu.cpp](src/core/services/gsp_gpu.cpp)

</details>



The Graphics System in Panda3DS is responsible for emulating the PICA200 GPU found in the Nintendo 3DS hardware. It handles everything from register management to command processing, shader execution, and rendering the final output to the screen. This document provides a technical overview of how the graphics emulation system works and how it interfaces with the rest of the emulator.

For more detailed information about specific rendering implementations, see [Renderer Abstraction](#4.1), [OpenGL Renderer](#4.2), and [Vulkan Renderer](#4.3). For information about shader compilation and execution, see [Shader System](#4.4).

## Architecture Overview

The Graphics System consists of several key components that work together to emulate the 3DS GPU:

```mermaid
graph TD
    subgraph "Core Components"
        GPU["GPU Class"] --> Renderer["Renderer Interface"]
        GPU --> ShaderUnit["Shader Unit"]
        GPU --> VRAM["VRAM (6MB)"]
        
        Renderer --> RendererGL["RendererGL"]
        Renderer --> RendererVK["RendererVK"]
        Renderer --> RendererSW["RendererSW"]
        Renderer --> RendererMTL["RendererMTL"]
        Renderer --> RendererNull["RendererNull"]
    end
    
    subgraph "Service Layer"
        GSP["GSP::GPU Service"] --> GPU
        DSP["DSP Service"] -.-> GPU
    end
    
    subgraph "Register System"
        InternalRegs["Internal Registers"] --> GPU
        ExternalRegs["External Registers"] --> GPU
    end
    
    subgraph "Command Processing"
        CmdLists["Command Lists"] --> GPU
        DrawCalls["Draw Calls"] --> GPU
    end
```

Sources:
- [include/PICA/gpu.hpp:1-214]()
- [src/core/PICA/gpu.cpp:1-431]()
- [src/core/renderer_gl/renderer_gl.cpp:1-200]()

## GPU Core

The GPU class is the central component of the Graphics System. It manages register state, processes commands, handles shader execution, and coordinates with the renderer implementations.

```mermaid
graph LR
    subgraph "GPU Core"
        regs["Internal Registers"]
        externalRegs["External Registers"]
        vram["VRAM (6MB)"]
        shaderUnit["ShaderUnit"]
        shaderJIT["ShaderJIT"]
    end
    
    subgraph "Input Processing"
        readReg["readReg()"]
        writeReg["writeReg()"]
        startCommandList["startCommandList()"]
        drawArrays["drawArrays()"]
    end
    
    subgraph "Output"
        renderer["Renderer"]
        display["display()"]
        clearBuffer["clearBuffer()"]
        displayTransfer["displayTransfer()"]
        textureCopy["textureCopy()"]
    end
    
    readReg --> regs
    readReg --> externalRegs
    writeReg --> regs
    writeReg --> externalRegs
    
    startCommandList --> regs
    drawArrays --> shaderUnit
    drawArrays --> shaderJIT
    
    shaderUnit --> renderer
    shaderJIT --> renderer
    regs --> renderer
    externalRegs --> renderer
    vram --> renderer
    
    renderer --> display
    renderer --> clearBuffer
    renderer --> displayTransfer
    renderer --> textureCopy
```

Sources:
- [include/PICA/gpu.hpp:92-213]()
- [src/core/PICA/gpu.cpp:31-70]()
- [src/core/PICA/gpu.cpp:75-131]()

### Register System

The 3DS GPU is controlled through two sets of registers:

1. **Internal Registers** - Control the core GPU functionality (shader execution, rendering state, etc.)
2. **External Registers** - Control display output, memory transfers, and other peripheral functions

The GPU class maintains arrays for both register sets and provides methods to read and write to them:

```
regs - Array of internal registers (size: 0x300)
externalRegs - Array of external registers (size: 0x1000)

readReg(address) - Read from GPU register at physical address
writeReg(address, value) - Write to GPU register at physical address
readInternalReg(index) - Read from internal register by index
writeInternalReg(index, value, mask) - Write to internal register with mask
readExternalReg(index) - Read from external register by index
writeExternalReg(index, value) - Write to external register
```

Sources:
- [include/PICA/regs.hpp:1-540]()
- [src/core/PICA/regs.cpp:8-63]()
- [src/core/PICA/regs.cpp:80-379]()

### Command Processing

The GPU processes commands through two main mechanisms:

1. **Command Lists** - Sequences of commands processed as a batch
2. **Direct Register Writes** - Immediate commands executed through register writes

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant Service as "GSP::GPU Service"
    participant GPU as "GPU Class"
    participant Renderer as "Renderer"
    
    App->>Service: Process Command List
    Service->>GPU: startCommandList(addr, size)
    GPU->>GPU: Parse commands
    GPU->>GPU: Write to registers
    GPU->>Renderer: Execute rendering commands
    
    App->>Service: WriteHwRegs
    Service->>GPU: writeReg(addr, value)
    GPU->>GPU: Process register write
    GPU->>Renderer: Update state or execute command
```

Sources:
- [src/core/PICA/regs.cpp:381-431]()
- [src/core/services/gsp_gpu.cpp:482-492]()

## Rendering Pipeline

The GPU emulates the complete PICA200 rendering pipeline:

```mermaid
graph LR
    subgraph "Input Assembly"
        vertexAttribs["Vertex Attributes"]
        fixedAttribs["Fixed Attributes"]
    end
    
    subgraph "Vertex Processing"
        vShader["Vertex Shader"]
        vShaderOutput["VS Output Mapping"]
    end
    
    subgraph "Primitive Assembly"
        primType["Primitive Type"]
        triAssembly["Triangle Assembly"]
    end
    
    subgraph "Rasterization"
        viewport["Viewport Transform"]
        rasterize["Rasterization"]
    end
    
    subgraph "Fragment Processing"
        texEnv["Texture Environment"]
        fShading["Fragment Shading"]
        lighting["Lighting"]
        fog["Fog"]
    end
    
    subgraph "Output Merger"
        depthTest["Depth Test"]
        stencilTest["Stencil Test"]
        alphaTest["Alpha Test"]
        blending["Blending/Logic Op"]
    end
    
    vertexAttribs --> vShader
    fixedAttribs --> vShader
    vShader --> vShaderOutput
    vShaderOutput --> triAssembly
    primType --> triAssembly
    triAssembly --> rasterize
    viewport --> rasterize
    
    rasterize --> texEnv
    texEnv --> fShading
    lighting --> fShading
    fog --> fShading
    
    fShading --> depthTest
    depthTest --> stencilTest
    stencilTest --> alphaTest
    alphaTest --> blending
    blending --> FrameBuffer["Frame Buffer"]
```

Sources:
- [src/core/PICA/gpu.cpp:133-171]()
- [src/core/renderer_gl/renderer_gl.cpp:424-529]()

### Vertex Processing

The GPU handles two types of vertices:

1. **Indexed Vertices** - Referenced by indices from an index buffer
2. **Array Vertices** - Processed sequentially from a vertex array

Vertex attributes are fetched from memory or provided as fixed values, then processed by the vertex shader:

```mermaid
graph TD
    subgraph "Vertex Attribute Sources"
        vboBase["Vertex Buffer Base Address"]
        indexBuffer["Index Buffer (Optional)"]
        fixedAttribs["Fixed Attributes"]
    end
    
    subgraph "Vertex Processing"
        attrFetch["Fetch Attributes"]
        vsMapping["Map to VS Inputs"]
        vsExec["Execute Vertex Shader"]
        vsOutput["Map VS Outputs"]
    end
    
    vboBase --> attrFetch
    indexBuffer --> attrFetch
    fixedAttribs --> vsMapping
    attrFetch --> vsMapping
    vsMapping --> vsExec
    vsExec --> vsOutput
```

Sources:
- [src/core/PICA/gpu.cpp:133-216]()
- [src/core/PICA/gpu.cpp:231-387]()

### Fragment Processing and Output

After vertex processing, primitives are assembled, rasterized, and processed through the fragment pipeline:

```mermaid
graph TD
    subgraph "Fragment Pipeline"
        texLookup["Texture Lookup"]
        texEnv["Texture Environment"]
        lighting["Lighting"]
        fog["Fog"]
    end
    
    subgraph "Output Tests"
        depthTest["Depth Test"]
        stencilTest["Stencil Test"]
        alphaTest["Alpha Test"]
    end
    
    subgraph "Blending"
        blendEq["Blend Equation"]
        blendFunc["Blend Function"]
        logicOp["Logic Op"]
    end
    
    texLookup --> texEnv
    texEnv --> lighting
    lighting --> fog
    
    fog --> depthTest
    depthTest --> stencilTest
    stencilTest --> alphaTest
    
    alphaTest --> blendEq
    blendEq --> blendFunc
    blendFunc --> logicOp
    
    logicOp --> FrameBuffer["Frame Buffer"]
```

Sources:
- [src/core/renderer_gl/renderer_gl.cpp:195-310]()
- [src/core/renderer_gl/renderer_gl.cpp:447-529]()

## Service Interface

The GPU is accessed from the emulated OS through the GSP::GPU service, which handles commands and provides interrupts when operations complete.

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant GSP as "GSP::GPU Service"
    participant GPU as "GPU Class"
    participant Renderer as "Renderer"
    
    App->>GSP: WriteHwRegs
    GSP->>GPU: writeReg(addr, value)
    
    App->>GSP: TriggerCmdReqQueue
    GSP->>GSP: processCommandBuffer()
    GSP->>GSP: processCommandList()
    GSP->>GPU: startCommandList(addr, size)
    
    App->>GSP: MemoryFill
    GSP->>GPU: clearBuffer()
    GPU->>Renderer: clearBuffer()
    
    App->>GSP: DisplayTransfer
    GSP->>GPU: displayTransfer()
    GPU->>Renderer: displayTransfer()
    
    App->>GSP: TextureCopy
    GSP->>GPU: textureCopy()
    GPU->>Renderer: textureCopy()
    
    GPU-->>GSP: Operation Complete
    GSP-->>App: Interrupt
```

Sources:
- [include/services/gsp_gpu.hpp:1-124]()
- [src/core/services/gsp_gpu.cpp:42-70]()
- [src/core/services/gsp_gpu.cpp:353-509]()

## Display Output

The final output from the GPU is displayed on the emulated screens. The system supports both the top and bottom screens of the 3DS:

```mermaid
graph TD
    subgraph "Frame Buffers"
        topFB["Top Screen Frame Buffer"]
        bottomFB["Bottom Screen Frame Buffer"]
    end
    
    subgraph "Display Process"
        GPU["GPU"]
        Renderer["Renderer"]
        displayMethod["display()"]
        screenFB["Screen Framebuffer"]
        finalOutput["Output Window"]
    end
    
    topFB --> GPU
    bottomFB --> GPU
    GPU --> Renderer
    Renderer --> displayMethod
    displayMethod --> screenFB
    screenFB --> finalOutput
```

Sources:
- [src/core/renderer_gl/renderer_gl.cpp:531-574]()
- [src/core/services/gsp_gpu.cpp:458-480]()

## Memory Interface

The GPU accesses three main memory regions:

1. **VRAM (6MB)** - Dedicated video memory for textures, render targets, and display buffers
2. **FCRAM** - Main system memory, accessed for data transfers and command lists
3. **GPU Registers** - Control registers for configuring the GPU

```mermaid
graph TD
    subgraph "Memory Access"
        vram["VRAM (6MB)"]
        fcram["FCRAM"]
        registers["GPU Registers"]
    end
    
    subgraph "Access Methods"
        getPointerPhys["getPointerPhys()"]
        readPhysical["readPhysical()"]
        VaddrToPaddr["VaddrToPaddr()"]
    end
    
    subgraph "Operations"
        textureFetch["Texture Fetch"]
        frameBufferAccess["Frame Buffer Access"]
        displayTransfer["Display Transfer"]
        textureCopy["Texture Copy"]
        clearBuffer["Clear Buffer"]
    end
    
    vram --> getPointerPhys
    fcram --> getPointerPhys
    getPointerPhys --> textureFetch
    getPointerPhys --> frameBufferAccess
    
    vram --> readPhysical
    fcram --> readPhysical
    readPhysical --> textureFetch
    
    registers --> GPU["GPU"]
    GPU --> displayTransfer
    GPU --> textureCopy
    GPU --> clearBuffer
    
    VaddrToPaddr --> displayTransfer
    VaddrToPaddr --> textureCopy
    VaddrToPaddr --> clearBuffer
```

Sources:
- [include/PICA/gpu.hpp:152-181]()
- [src/core/services/gsp_gpu.cpp:384-404]()

## Renderer Implementation Selection

The GPU class instantiates the appropriate renderer implementation based on the configuration:

```mermaid
graph TD
    Config["EmulatorConfig::rendererType"] --> GPU["GPU Constructor"]
    
    GPU -->|RendererType::Null| RendererNull["RendererNull"]
    GPU -->|RendererType::Software| RendererSW["RendererSW"]
    GPU -->|RendererType::OpenGL| RendererGL["RendererGL"]
    GPU -->|RendererType::Vulkan| RendererVK["RendererVK"]
    GPU -->|RendererType::Metal| RendererMTL["RendererMTL"]
    
    RendererNull --> Renderer["Renderer Interface"]
    RendererSW --> Renderer
    RendererGL --> Renderer
    RendererVK --> Renderer
    RendererMTL --> Renderer
```

Sources:
- [src/core/PICA/gpu.cpp:31-70]()

## Conclusion

The Panda3DS Graphics System provides a comprehensive emulation of the Nintendo 3DS's PICA200 GPU. Through a flexible renderer architecture, it supports multiple graphics backends while maintaining accurate emulation of the GPU's behavior. The system handles everything from register management to command processing, shader execution, and display output, enabling games to run as they would on the original hardware.

The design separates the core GPU logic from the rendering implementations, allowing for optimizations in both areas without affecting the other. This separation also facilitates the addition of new rendering backends as needed.

---

# Page: Renderer Abstraction

# Renderer Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/config.hpp](include/config.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [include/renderer_null/renderer_null.hpp](include/renderer_null/renderer_null.hpp)
- [include/renderer_sw/renderer_sw.hpp](include/renderer_sw/renderer_sw.hpp)
- [include/renderer_vk/renderer_vk.hpp](include/renderer_vk/renderer_vk.hpp)
- [src/config.cpp](src/config.cpp)
- [src/core/renderer_null/renderer_null.cpp](src/core/renderer_null/renderer_null.cpp)
- [src/core/renderer_sw/renderer_sw.cpp](src/core/renderer_sw/renderer_sw.cpp)
- [src/core/renderer_vk/renderer_vk.cpp](src/core/renderer_vk/renderer_vk.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/renderer.cpp](src/renderer.cpp)

</details>



This page documents the renderer abstraction system in Panda3DS, which provides a common interface for multiple graphics backends to render the 3DS GPU functionality. For information about specific renderers like OpenGL or Vulkan, see [OpenGL Renderer](#4.2) or [Vulkan Renderer](#4.3).

## Renderer Base Class

The core of the renderer abstraction is the `Renderer` abstract base class, which defines the interface that all renderer implementations must follow. This class provides a common set of methods that handle 3DS GPU operations, acting as a bridge between the emulator core and the specific graphics APIs.

```mermaid
classDiagram
    class Renderer {
        <<abstract>>
        #GPU& gpu
        #std::array<u32, regNum>& regs
        #std::array<u32, extRegNum>& externalRegs
        #u32 colourBufferLoc
        #PICA::ColorFmt colourBufferFormat
        #u32 depthBufferLoc
        #PICA::DepthFmt depthBufferFormat
        +Renderer(GPU&, registers, extRegs)
        +~Renderer()
        +reset()* 
        +display()* 
        +initGraphicsContext(SDL_Window*)* 
        +clearBuffer(startAddr, endAddr, value, control)* 
        +displayTransfer(inputAddr, outputAddr, inputSize, outputSize, flags)* 
        +textureCopy(inputAddr, outputAddr, totalBytes, inputSize, outputSize, flags)* 
        +drawVertices(primType, vertices)* 
        +screenshot(name)* 
        +deinitGraphicsContext()* 
        +setFBSize(width, height)
        +setColourFormat(format)
        +setDepthFormat(format)
        +setColourBufferLoc(loc)
        +setDepthBufferLoc(loc)
        +setOutputSize(width, height)
        +setConfig(config)
    }
```

Sources: [include/renderer.hpp:31-126]()

The `Renderer` class maintains critical state about the 3DS GPU, including:
- Framebuffer size and location
- Color and depth buffer formats and memory locations
- Output window dimensions
- Reference to the GPU and its registers

All renderer implementations must implement the virtual methods marked with `*` above, which handle the core rendering operations such as drawing vertices, transferring display data, and presenting the final image.

## Renderer Implementations

Panda3DS supports multiple renderer backends, each implemented as a concrete subclass of the `Renderer` abstract base class:

```mermaid
classDiagram
    Renderer <|-- RendererNull
    Renderer <|-- RendererSw
    Renderer <|-- RendererGL
    Renderer <|-- RendererVK
    Renderer <|-- RendererMetal

    class Renderer {
        <<abstract>>
        +reset()*
        +display()*
        +drawVertices()*
        +etc...
    }
    
    class RendererNull {
        +reset()
        +display()
        +drawVertices()
        +etc...
    }
    
    class RendererSw {
        +reset()
        +display()
        +drawVertices()
        +etc...
    }
    
    class RendererGL {
        +reset()
        +display()
        +drawVertices()
        +etc...
    }
    
    class RendererVK {
        +reset()
        +display()
        +drawVertices()
        +etc...
    }
    
    class RendererMetal {
        +reset()
        +display()
        +drawVertices()
        +etc...
    }
```

Sources: 
- [include/renderer_null/renderer_null.hpp:5-27]()
- [include/renderer_sw/renderer_sw.hpp:5-24]()
- [include/renderer_vk/renderer_vk.hpp:13-124]()

### Available Renderer Backends

1. **Null Renderer** (`RendererNull`): A non-functional renderer that implements the interface but performs no actual rendering operations. Useful for testing or when graphics output is not needed.

2. **Software Renderer** (`RendererSw`): A CPU-based software renderer. Currently a placeholder with minimal implementation.

3. **OpenGL Renderer** (`RendererGL`): Uses OpenGL for hardware-accelerated rendering. This is the default renderer on most platforms.

4. **Vulkan Renderer** (`RendererVK`): Uses the Vulkan API for hardware-accelerated rendering, providing lower-level control and potentially better performance on supported hardware.

5. **Metal Renderer** (`RendererMetal`): Uses Apple's Metal API for hardware-accelerated rendering on macOS and iOS devices. This is the default renderer on iOS.

## Renderer Configuration and Selection

The emulator's configuration system allows selecting the desired renderer through the configuration file. The `RendererType` enum in `renderer.hpp` defines the available renderer types:

```cpp
enum class RendererType : s8 {
    Null = 0,
    OpenGL = 1,
    Vulkan = 2,
    Metal = 3,
    Software = 4,
};
```

Sources: [include/renderer.hpp:16-23]()

The configuration system provides default settings for different platforms and allows users to override these settings:

```mermaid
flowchart TD
    A["Configuration System"] --> B{Platform Check}
    B -->|iOS| C["Default: Metal"]
    B -->|Others| D["Default: OpenGL"]
    A --> E["User Config"]
    E --> F["Renderer Selection"]
    F --> G["String to Type Conversion"]
    G --> H{Valid Type?}
    H -->|Yes| I["Use Selected Renderer"]
    H -->|No| J["Use Default Renderer"]
```

Sources: 
- [include/config.hpp:58-63]()
- [src/config.cpp:74-83]()

The configuration system maps string representations of renderer types to the corresponding enum values, with various aliases for each renderer to accommodate different spellings:

| String Input | Renderer Type |
|--------------|---------------|
| "null", "nil", "none" | RendererType::Null |
| "gl", "ogl", "opengl" | RendererType::OpenGL |
| "vk", "vulkan", "vulcan" | RendererType::Vulkan |
| "mtl", "metal" | RendererType::Metal |
| "sw", "soft", "software", "softrast" | RendererType::Software |

Sources: [src/renderer.cpp:12-32]()

## Integration with Frontends

The renderer abstraction is designed to work with different frontend implementations. Each frontend initializes the appropriate renderer and provides the necessary window or context for rendering.

```mermaid
flowchart TD
    subgraph "Frontend Layer"
        A["Qt Frontend"]
        B["SDL Frontend"]
        C["Libretro Frontend"]
    end
    
    subgraph "Renderer Abstraction"
        D["Renderer Base Class"]
        E["Renderer Factory"]
    end
    
    subgraph "Renderer Implementations"
        F["RendererGL"]
        G["RendererVK"]
        H["RendererMetal"]
        I["RendererSw"]
        J["RendererNull"]
    end
    
    A --> D
    B --> D
    C --> D
    
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
```

Sources: 
- [src/libretro_core.cpp:91-101]()
- [src/libretro_core.cpp:300-315]()

### Frontend-Specific Initialization

Different frontends require specific initialization processes:

1. **SDL Frontend**:
   - Uses `SDL_Window*` for context creation
   - Initializes the renderer with `initGraphicsContext(SDL_Window* window)`

2. **Qt Frontend**:
   - Uses `GL::Context*` for OpenGL-based renderers
   - Initializes with `initGraphicsContext(GL::Context* context)`

3. **Libretro Frontend**:
   - Uses the libretro hardware context API
   - Sets up callbacks for context creation and destruction
   - Initializes the renderer appropriately based on available API support

Sources: 
- [include/renderer.hpp:100-102]()
- [src/libretro_core.cpp:34-58]()
- [src/libretro_core.cpp:91-101]()

## Example: Vulkan Renderer Structure

The Vulkan renderer (`RendererVK`) demonstrates how a specific renderer implementation manages its resources and interfaces with the 3DS GPU emulation:

```mermaid
classDiagram
    Renderer <|-- RendererVK
    
    class RendererVK {
        -SDL_Window* targetWindow
        -vk::UniqueInstance instance
        -vk::UniqueDebugUtilsMessengerEXT debugMessenger
        -vk::SurfaceKHR swapchainSurface
        -vk::PhysicalDevice physicalDevice
        -vk::UniqueDevice device
        -vk::Queue presentQueue, graphicsQueue, computeQueue, transferQueue
        -vk::UniqueCommandPool commandPool
        -vk::UniqueSwapchainKHR swapchain
        -std::map<u64, Texture> textureCache
        -std::map<u64, vk::UniqueRenderPass> renderPassCache
        +RendererVK(GPU&, registers, extRegs)
        +~RendererVK()
        +reset()
        +display()
        +initGraphicsContext(SDL_Window*)
        +clearBuffer(startAddr, endAddr, value, control)
        +displayTransfer(inputAddr, outputAddr, inputSize, outputSize, flags)
        +textureCopy(inputAddr, outputAddr, totalBytes, inputSize, outputSize, flags)
        +drawVertices(primType, vertices)
        +screenshot(name)
        +deinitGraphicsContext()
        -recreateSwapchain(surface, swapchainExtent)
        -findRenderTexture(addr)
        -getColorRenderTexture(addr, format, width, height)
        -getDepthRenderTexture(addr, format, width, height)
        -getRenderPass(colorFormat, depthFormat)
    }
```

Sources: [include/renderer_vk/renderer_vk.hpp:13-124](), [src/core/renderer_vk/renderer_vk.cpp:1-831]()

The Vulkan renderer maintains internal state including:
- Vulkan instance, device, and queues
- Swapchain for presenting to the window
- Command buffers for GPU command submission
- Caches for textures and render passes to improve performance
- Triple-buffering system for frame rendering

## Configuration Properties

The emulator's configuration system provides several properties related to renderers that can be adjusted by the user:

| Configuration Property | Description | Default Value |
|-----------------------|-------------|---------------|
| `rendererType` | The type of renderer to use | OpenGL (Vulkan, Metal, etc. depending on platform) |
| `shaderJitEnabled` | Whether to use JIT compilation for shaders | True (x64/ARM64), False (other platforms) |
| `useUbershaders` | Whether to use ubershaders instead of specialized shaders | True (except on macOS/Android) |
| `accurateShaderMul` | Whether to use accurate shader multiplication | False |
| `vsyncEnabled` | Whether to enable vertical synchronization | True |
| `accelerateShaders` | Whether to accelerate shaders | True |
| `forceShadergenForLights` | Whether to force shader generation for lighting | True |
| `lightShadergenThreshold` | Threshold for forcing shader generation for lighting | 1 |
| `enableRenderdoc` | Whether to enable Renderdoc integration | False |

Sources: 
- [include/config.hpp:34-126]()
- [src/config.cpp:183-192]()

## Cross-Platform Considerations

The renderer abstraction handles platform-specific differences and provides appropriate defaults:

```mermaid
flowchart TD
    A["Platform Detection"] --> B{Platform Type}
    B -->|iOS| C["Default: Metal"]
    B -->|Other platforms| D["Default: OpenGL"]
    
    E["Platform Capabilities"] --> F{Platform Architecture}
    F -->|x64/ARM64| G["Default: Shader JIT Enabled"]
    F -->|Other architectures| H["Default: Shader JIT Disabled"]
    
    I["GPU Driver Behavior"] --> J{Platform}
    J -->|macOS/Android| K["Default: Specialized Shaders"]
    J -->|Other platforms| L["Default: Ubershaders"]
```

Sources: [include/config.hpp:36-63]()

The renderer abstraction system allows Panda3DS to adapt to different platforms and hardware capabilities, providing optimal performance and compatibility across a wide range of devices.

---

# Page: OpenGL Renderer

# OpenGL Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/PICA/gpu.hpp](include/PICA/gpu.hpp)
- [include/PICA/regs.hpp](include/PICA/regs.hpp)
- [include/renderer_gl/renderer_gl.hpp](include/renderer_gl/renderer_gl.hpp)
- [src/core/PICA/gpu.cpp](src/core/PICA/gpu.cpp)
- [src/core/PICA/regs.cpp](src/core/PICA/regs.cpp)
- [src/core/renderer_gl/renderer_gl.cpp](src/core/renderer_gl/renderer_gl.cpp)

</details>



The OpenGL Renderer is one of several graphics backend implementations in Panda3DS, responsible for translating Nintendo 3DS PICA200 GPU commands into OpenGL API calls for rendering on the host system. This document details the architecture, components, and operation of the OpenGL renderer implementation.

For information about the abstract Renderer interface that the OpenGL Renderer implements, see [Renderer Abstraction](#4.1). For details about other renderers like the Vulkan implementation, see [Vulkan Renderer](#4.3).

## Architecture Overview

The OpenGL Renderer is implemented by the `RendererGL` class, which inherits from the abstract `Renderer` base class. It provides a complete implementation of the rendering functionality required to emulate the PICA200 GPU on the host system using OpenGL.

### Component Architecture Diagram

```mermaid
classDiagram
    class Renderer {
        <<abstract>>
        +reset()
        +display()
        +initGraphicsContext()
        +clearBuffer()
        +displayTransfer()
        +textureCopy()
        +drawVertices()
    }
    
    class RendererGL {
        -GLStateManager gl
        -OpenGL::Program triangleProgram
        -OpenGL::Program displayProgram
        -SurfaceCache~DepthBuffer~ depthBufferCache
        -SurfaceCache~ColourBuffer~ colourBufferCache
        -SurfaceCache~Texture~ textureCache
        -ShaderCache shaderCache
        -StreamBuffer hwVertexBuffer
        -StreamBuffer hwIndexBuffer
        +reset()
        +display()
        +initGraphicsContext()
        +clearBuffer()
        +displayTransfer()
        +textureCopy()
        +drawVertices()
    }
    
    Renderer <|-- RendererGL
```

Sources: [include/renderer_gl/renderer_gl.hpp:31-192](), [src/core/PICA/gpu.cpp:37-69]()

### Key Components

The `RendererGL` class manages several core components:

1. **State Manager**: `GLStateManager gl` tracks OpenGL state to minimize redundant state changes
2. **Shader Programs**: Various shader programs for rendering and display
3. **Buffer Caches**: 
   - `depthBufferCache` for depth/stencil buffer management
   - `colourBufferCache` for framebuffer management
   - `textureCache` for texture management
4. **Vertex Processing**:
   - `OpenGL::VertexArray` objects for attribute management
   - Stream buffers for hardware-accelerated vertex data
5. **Shader Management**:
   - `ShaderCache` for caching compiled shader programs
   - Support for both ubershaders and specialized shaders

Sources: [include/renderer_gl/renderer_gl.hpp:31-141]()

## Initialization Process

The OpenGL Renderer initialization occurs in `initGraphicsContextInternal()`:

```mermaid
flowchart TD
    Init["initGraphicsContextInternal()"] --> ResetGL["gl.reset()"]
    ResetGL --> LoadResources["Load shader resources"]
    LoadResources --> CompileShaders["Compile triangle/display shaders"]
    CompileShaders --> CreateBuffers["Create buffer objects"]
    CreateBuffers --> SetupVAOs["Set up vertex array objects"]
    SetupVAOs --> CreateTextures["Create screen and LUT textures"]
    CreateTextures --> SetupFramebuffers["Set up screen framebuffers"]
    SetupFramebuffers --> ResetState["reset() renderer state"]
    ResetState --> ConfigureShaderGen["Configure fragment shader generator"]
```

During initialization, the renderer:

1. Loads vertex and fragment shader source files from embedded resources
2. Compiles the main triangle and display shader programs
3. Creates stream buffers for vertex/index data
4. Allocates uniform buffer objects for shader data
5. Sets up vertex array objects with attribute layouts
6. Creates textures for the screen outputs and lookup tables
7. Initializes default state for vertex attributes and output settings

Sources: [src/core/renderer_gl/renderer_gl.cpp:56-189]()

## Buffer Management System

The OpenGL renderer uses three specialized cache systems to manage graphics resources:

```mermaid
graph TD
    subgraph "Buffer Cache System"
        ColorCache["colourBufferCache"] --> ColorBuffer["ColourBuffer"]
        DepthCache["depthBufferCache"] --> DepthBuffer["DepthBuffer"]
        TexCache["textureCache"] --> Texture["Texture"]
        
        ColorBuffer --> ColorInfo["Memory location, format, dimensions"]
        ColorBuffer --> ColorTexture["OpenGL::Texture"]
        ColorBuffer --> ColorFBO["OpenGL::Framebuffer"]
        
        DepthBuffer --> DepthInfo["Memory location, format, dimensions"]
        DepthBuffer --> DepthTexture["OpenGL::Texture"] 
        DepthBuffer --> DepthFBO["OpenGL::Framebuffer"]
        
        Texture --> TextureInfo["Memory location, format, dimensions, config"]
        Texture --> TextureObj["OpenGL::Texture"]
    end
    
    DrawVertices["drawVertices()"] --> GetColourBuffer["getColourBuffer()"]
    DrawVertices --> BindDepthBuffer["bindDepthBuffer()"]
    DrawVertices --> BindTextures["bindTexturesToSlots()"]
    
    GetColourBuffer --> ColorCache
    BindDepthBuffer --> DepthCache
    BindTextures --> GetTexture["getTexture()"]
    GetTexture --> TexCache
```

The buffer caching system works by:

1. Searching for resources by their VRAM address, format, and dimensions
2. Creating and caching new resources when not found
3. Managing the lifecycle of OpenGL resources to prevent leaks or excess creation

Sources: [include/renderer_gl/renderer_gl.hpp:80-82](), [src/core/renderer_gl/renderer_gl.cpp:624-677](), [src/core/renderer_gl/renderer_gl.cpp:818-834]()

## Shader System

The OpenGL renderer implements a comprehensive shader management system:

```mermaid
flowchart TD
    subgraph "Shader Compilation System"
        FragConfig["PICA::FragmentConfig"] --> GenFragShader["fragShaderGen.generate()"]
        GenFragShader --> FragShader["Fragment Shader"]
        
        VertShader["Vertex Shader"] --> LinkProgram["Link Program"]
        FragShader --> LinkProgram
        LinkProgram --> ShaderProgram["OpenGL::Program"]
        
        ShaderCache["shaderCache"] --> VSCache["vertexShaderCache"]
        ShaderCache --> FSCache["fragmentShaderCache"]
        ShaderCache --> ProgramCache["programCache"]
    end
    
    PrepForDraw["prepareForDraw()"] --> UseHW{"Use hardware shader?"}
    UseHW -->|"Yes"| HWShader["Set up hardware shader"]
    UseHW -->|"No"| DefaultShader["Use default shader"]
    
    DrawVertices["drawVertices()"] --> GetSpecialized["getSpecializedShader()"]
    GetSpecialized --> ShaderCache
```

The shader system supports two approaches:

1. **Ubershader**: A general-purpose shader that can handle any rendering configuration
2. **Specialized Shaders**: Dynamically generated shaders optimized for specific configurations

Fragment shaders are generated by parsing PICA GPU registers into a configuration structure and then creating GLSL code to match that configuration.

Sources: [include/renderer_gl/renderer_gl.hpp:107-139](), [src/core/renderer_gl/renderer_gl.cpp:836-922]()

## Rendering Pipeline

The main rendering pipeline is implemented in the `drawVertices` method:

```mermaid
flowchart TD
    DrawVerts["drawVertices()"] --> SetupState["Setup GL State"]
    SetupState --> SetupVAO["Bind Appropriate VAO"]
    SetupVAO --> SetupClip["Set Up Clipping Planes"]
    SetupClip --> SetupBlend["setupBlending()"]
    SetupBlend --> GetBuffer["Get Colour Buffer"]
    GetBuffer --> GetDepth["Bind Depth Buffer"]
    GetDepth --> BindTexs["bindTexturesToSlots()"]
    BindTexs --> UpdateLUTs["Update LUTs if needed"]
    UpdateLUTs --> SetViewport["Set Viewport"]
    SetViewport --> SetupStencil["setupStencilTest()"]
    SetupStencil --> IsHWAccel{"Using Accelerated Shader?"}
    IsHWAccel -->|"No"| BufferVerts["Buffer Vertices"]
    IsHWAccel -->|"Yes"| IsIndexed{"Indexed Rendering?"}
    IsIndexed -->|"Yes"| DrawIndexed["Draw with Elements"]
    IsIndexed -->|"No"| DrawArray["Draw with Arrays"]
    BufferVerts --> DrawGL["OpenGL::draw()"]
    DrawIndexed --> Complete["Rendering Complete"]
    DrawArray --> Complete
    DrawGL --> Complete
```

The key steps in this process are:

1. **State Setup**: Configure OpenGL state including blending, depth testing, and clipping
2. **Buffer Binding**: Bind appropriate framebuffers, depth buffers, and textures
3. **Viewport Configuration**: Set up the viewport based on PICA registers
4. **Draw Call Execution**: Issue the appropriate OpenGL drawing command

Sources: [src/core/renderer_gl/renderer_gl.cpp:424-529]()

### Blending Setup

The renderer translates PICA blending configurations to OpenGL state:

```mermaid
flowchart TD
    SetupBlending["setupBlending()"] --> IsBlendEnabled{"Blending Enabled?"}
    IsBlendEnabled -->|"Yes"| EnableBlend["gl.enableBlend()"]
    IsBlendEnabled -->|"No"| EnableLogicOp["gl.enableLogicOp()"]
    
    EnableBlend --> GetBlendConfig["Get Blend Control Register"]
    GetBlendConfig --> SetBlendEq["Set Blend Equations"]
    SetBlendEq --> SetBlendFunc["Set Blend Functions"]
    SetBlendFunc --> SetBlendColor["Set Blend Color"]
    
    EnableLogicOp --> GetLogicOp["Get Logic Op Register"]
    GetLogicOp --> SetLogicOp["gl.setLogicOp()"]
```

The implementation handles both standard blending and logic operations, depending on the PICA configuration.

Sources: [src/core/renderer_gl/renderer_gl.cpp:196-262]()

### Stencil Test Setup

Stencil testing is configured by:

1. Reading stencil test configuration from PICA registers
2. Translating the configuration to equivalent OpenGL state
3. Setting up stencil operations for different test outcomes

Sources: [src/core/renderer_gl/renderer_gl.cpp:264-310]()

## Texture Environment Configuration

The PICA GPU's Texture Environment (TEV) system is emulated through:

```mermaid
flowchart TD
    SetupTEV["setupUbershaderTexEnv()"] --> GetEnvBase["Get TEV register bases"]
    GetEnvBase --> ReadRegs["Read TEV registers for each stage"]
    ReadRegs --> UploadUniforms["Upload uniforms to shader"]
    
    BindTexs["bindTexturesToSlots()"] --> CheckActive["Check active texture units"]
    CheckActive --> GetTexInfo["Get texture info from registers"]
    GetTexInfo --> ForEachTex["For each active texture"]
    ForEachTex --> CheckAddr{"Valid address?"}
    CheckAddr -->|"Yes"| GetTex["getTexture()"]
    CheckAddr -->|"No"| BindBlank["Bind blank texture"]
    GetTex --> BindTex["Bind texture to unit"]
    BindBlank --> BindLUT["Bind LUT texture to unit 3"]
```

The TEV configuration controls how textures are combined and processed before being output to the framebuffer.

Sources: [src/core/renderer_gl/renderer_gl.cpp:312-340](), [src/core/renderer_gl/renderer_gl.cpp:342-380]()

## LUT Management

The renderer manages Lookup Tables (LUTs) for lighting and fog effects:

1. **Lighting LUT**: Used for lighting calculations, stored as a 2D texture
2. **Fog LUT**: Used for fog calculations, stored in the same texture

When the GPU marks these LUTs as dirty, the renderer uploads the updated data to the GPU.

Sources: [src/core/renderer_gl/renderer_gl.cpp:382-422]()

## Display and Screen Output

The `display()` method manages the final output to the emulator window:

```mermaid
flowchart TD
    Display["display()"] --> DisableState["Disable unnecessary GL state"]
    DisableState --> BindProgram["Bind display program"]
    BindProgram --> BindVAO["Bind dummy VAO"]
    BindVAO --> BindFBO["Bind screen framebuffer"]
    BindFBO --> Clear["Clear framebuffer"]
    
    Clear --> GetTopAddr["Get top screen framebuffer address"]
    GetTopAddr --> FindTopBuf["Find top screen in cache"]
    FindTopBuf --> HasTop{"Top screen found?"}
    HasTop -->|"Yes"| BindTopTex["Bind top screen texture"]
    HasTop -->|"Yes"| SetTopViewport["Set top screen viewport"]
    SetTopViewport --> DrawTop["Draw top screen quad"]
    
    DrawTop --> GetBotAddr["Get bottom screen framebuffer address"]
    GetBotAddr --> FindBotBuf["Find bottom screen in cache"]
    FindBotBuf --> HasBot{"Bottom screen found?"}
    HasBot -->|"Yes"| BindBotTex["Bind bottom screen texture"]
    HasBot -->|"Yes"| SetBotViewport["Set bottom screen viewport"]
    SetBotViewport --> DrawBot["Draw bottom screen quad"]
    
    DrawBot --> BlitToWindow["Blit to window framebuffer"]
```

The display method:

1. Finds the framebuffers containing the top and bottom screens
2. Renders these screens to the screen framebuffer
3. Blits the result to the window's framebuffer

Sources: [src/core/renderer_gl/renderer_gl.cpp:531-574]()

## Special GPU Operations

### Display Transfer

The `displayTransfer` function copies framebuffer data with optional format conversion and scaling:

```mermaid
flowchart TD
    DisplayTransfer["displayTransfer()"] --> GetParams["Get parameters"]
    GetParams --> GetSrcBuf["Get source framebuffer"]
    GetSrcBuf --> GetSrcRect["Calculate source rectangle"]
    GetSrcRect --> CheckFlip{"Vertical flip?"}
    CheckFlip -->|"Yes"| SwapCoords["Swap top/bottom coordinates"]
    CheckFlip -->|"No"| CheckScale["Check scaling mode"]
    SwapCoords --> CheckScale
    
    CheckScale --> ApplyScale["Apply scaling if needed"]
    ApplyScale --> GetDestBuf["Get destination framebuffer"]
    GetDestBuf --> GetDestRect["Calculate destination rectangle"]
    GetDestRect --> BindSrcFBO["Bind source as read framebuffer"]
    BindSrcFBO --> BindDestFBO["Bind destination as draw framebuffer"]
    BindDestFBO --> BlitFBO["glBlitFramebuffer()"]
```

This operation is used for screen capture, scaling, and other framebuffer manipulations.

Sources: [src/core/renderer_gl/renderer_gl.cpp:688-734]()

### Texture Copy

The `textureCopy` function implements raw memory-to-memory copies within GPU memory:

1. Interprets memory regions as framebuffers
2. Uses `glBlitFramebuffer` to perform the copy

This operation is used for various texture management tasks in games.

Sources: [src/core/renderer_gl/renderer_gl.cpp:736-816]()

### Buffer Clearing

The `clearBuffer` function provides a hardware-accelerated way to clear regions of GPU memory:

```mermaid
flowchart TD
    ClearBuffer["clearBuffer()"] --> FindColorBuf["Try finding as color buffer"]
    FindColorBuf --> IsColor{"Is color buffer?"}
    IsColor -->|"Yes"| SetupColorClear["Set up color clear values"]
    IsColor -->|"No"| FindDepthBuf["Try finding as depth buffer"]
    
    FindDepthBuf --> IsDepth{"Is depth buffer?"}
    IsDepth -->|"Yes"| CheckFormat["Check depth format"]
    IsDepth -->|"No"| NotFound["Buffer not found"]
    
    CheckFormat --> HasStencil{"Has stencil?"}
    HasStencil -->|"Yes"| ClearDepthStencil["Clear depth and stencil"]
    HasStencil -->|"No"| ClearDepthOnly["Clear depth only"]
    
    SetupColorClear --> DoClearColor["OpenGL::clearColor()"]
```

This operation is used to efficiently clear framebuffers and textures.

Sources: [src/core/renderer_gl/renderer_gl.cpp:576-622]()

## Integration with GPU Subsystem

The OpenGL Renderer is instantiated and managed by the GPU class, which selects the appropriate renderer based on emulator configuration:

```mermaid
graph TD
    GPU["GPU Class"] --> Config{"Check rendererType"}
    Config -->|"OpenGL"| CreateGL["new RendererGL()"]
    Config -->|"Vulkan"| CreateVK["new RendererVK()"]
    Config -->|"Software"| CreateSW["new RendererSW()"]
    Config -->|"Null"| CreateNull["new RendererNull()"]
    
    CreateGL --> Renderer["renderer.reset()"]
    CreateVK --> Renderer
    CreateSW --> Renderer
    CreateNull --> Renderer
    
    GPU --> ProcessReg["writeInternalReg()"]
    ProcessReg --> CheckRegType{"Register type?"}
    CheckRegType -->|"Framebuffer"| UpdateRenderer["Update renderer state"]
    
    GPU --> DrawCommand["drawArrays()"]
    DrawCommand --> PrepDraw["renderer->prepareForDraw()"]
    PrepDraw --> DrawVerts["renderer->drawVertices()"]
```

The GPU handles:
1. Creating the appropriate renderer
2. Managing GPU registers and forwarding relevant writes to the renderer
3. Coordinating draw commands and buffer operations

Sources: [src/core/PICA/gpu.cpp:32-70](), [src/core/PICA/regs.cpp:77-125]()

## Performance Considerations

The OpenGL Renderer implements several optimizations:

1. **State Tracking**: The `GLStateManager` tracks OpenGL state to minimize redundant state changes
2. **Resource Caching**: Caches for textures, shaders, and framebuffers prevent redundant resource creation
3. **Stream Buffers**: Efficient buffer management for vertex and index data
4. **Hardware Acceleration**: Support for hardware-accelerated shaders when possible

These optimizations help maintain performance while accurately emulating the 3DS GPU behavior.

Sources: [include/renderer_gl/renderer_gl.hpp:31-46](), [src/core/renderer_gl/renderer_gl.cpp:425-529]()

---

# Page: Vulkan Renderer

# Vulkan Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/renderer_null/renderer_null.hpp](include/renderer_null/renderer_null.hpp)
- [include/renderer_sw/renderer_sw.hpp](include/renderer_sw/renderer_sw.hpp)
- [include/renderer_vk/renderer_vk.hpp](include/renderer_vk/renderer_vk.hpp)
- [src/core/renderer_null/renderer_null.cpp](src/core/renderer_null/renderer_null.cpp)
- [src/core/renderer_sw/renderer_sw.cpp](src/core/renderer_sw/renderer_sw.cpp)
- [src/core/renderer_vk/renderer_vk.cpp](src/core/renderer_vk/renderer_vk.cpp)

</details>



This document details the architecture and implementation of the Vulkan rendering backend in Panda3DS. The Vulkan renderer provides hardware-accelerated graphics rendering using the Vulkan API, enabling efficient display of the emulated 3DS screens.

For information about the general renderer abstraction that all renderer implementations follow, see [Renderer Abstraction](#4.1). For details on other renderers, see [OpenGL Renderer](#4.2).

## Architecture Overview

The Vulkan renderer (`RendererVK` class) implements the abstract `Renderer` interface and manages all Vulkan-specific resources required for rendering the emulated 3DS graphics.

### Renderer Architecture Diagram

```mermaid
graph TD
    GPU["GPU Core"] --> Renderer["Renderer Abstract Interface"]
    
    Renderer --> RendererVK["RendererVK"]
    Renderer --> RendererGL["OpenGL Renderer"]
    Renderer --> RendererSW["Software Renderer"]
    Renderer --> RendererNull["Null Renderer"]
    
    RendererVK --> VkResources["Vulkan Resources"]
    RendererVK --> TextureManagement["Texture Management"]
    RendererVK --> RenderPipelines["Rendering Pipelines"]
    
    VkResources --> VkInstance["vk::UniqueInstance"]
    VkResources --> VkDevice["vk::UniqueDevice"]
    VkResources --> VkSwapchain["vk::UniqueSwapchainKHR"]
    VkResources --> CommandPools["vk::UniqueCommandPool"]
    
    TextureManagement --> TextureCache["textureCache Map"]
    TextureManagement --> ScreenTexture["Screen Texture"]
    
    RenderPipelines --> RenderPassCache["renderPassCache"]
    RenderPipelines --> DisplayPipeline["Display Pipeline"]
```

Sources: [include/renderer_vk/renderer_vk.hpp:13-123](), [include/renderer_null/renderer_null.hpp:5-27](), [include/renderer_sw/renderer_sw.hpp:5-23]()

## Core Components

### RendererVK Class

The `RendererVK` class is the main implementation of the Vulkan renderer, inheriting from the base `Renderer` class and overriding its virtual methods to provide Vulkan-specific functionality:

```mermaid
classDiagram
    class Renderer {
        <<abstract>>
        #GPU& gpu
        #internalRegs
        #externalRegs
        +reset()
        +display()
        +initGraphicsContext()
        +clearBuffer()
        +displayTransfer()
        +textureCopy()
        +drawVertices()
        +screenshot()
        +deinitGraphicsContext()
    }
    
    class RendererVK {
        -vk::UniqueInstance instance
        -vk::UniqueDevice device
        -vk::UniqueSwapchainKHR swapchain
        -std::map<u64, Texture> textureCache
        -std::map<u64, vk::UniqueRenderPass> renderPassCache
        -frameBufferingIndex
        +reset()
        +display()
        +initGraphicsContext()
        +clearBuffer()
        +displayTransfer()
        +textureCopy()
        +drawVertices()
        +screenshot()
        +deinitGraphicsContext()
        -recreateSwapchain()
        -getRenderPass()
        -getColorRenderTexture()
        -getDepthRenderTexture()
        -findRenderTexture()
    }
    
    Renderer <|-- RendererVK
```

Sources: [include/renderer_vk/renderer_vk.hpp:13-123]()

### Vulkan Resources

The renderer manages various Vulkan resources through RAII wrappers that ensure proper cleanup:

- `vk::UniqueInstance`: The Vulkan instance
- `vk::UniqueDevice`: The logical device
- `vk::UniqueSwapchainKHR`: The swapchain for presenting rendered content
- `vk::UniqueCommandPool`: The command pool for allocating command buffers
- Queue handles: Graphics, present, compute, and transfer queues

Sources: [include/renderer_vk/renderer_vk.hpp:17-34]()

### Texture Cache System

The renderer implements a texture cache to efficiently manage 3DS render textures:

```mermaid
graph TD
    TextureCache["textureCache map<u64, Texture>"] --> ColorTextures["Color Textures"]
    TextureCache --> DepthTextures["Depth Textures"]
    
    subgraph "Texture Struct"
        TextureLoc["loc: GPU Memory Address"]
        TextureSize["size: Dimensions"]
        TextureFormat["format: vk::Format"]
        TextureImage["image: vk::UniqueImage"]
        TextureMemory["imageMemory: vk::UniqueDeviceMemory"]
        TextureView["imageView: vk::UniqueImageView"]
    end
    
    getColorRenderTexture["getColorRenderTexture()"] --> TextureCache
    getDepthRenderTexture["getDepthRenderTexture()"] --> TextureCache
    findRenderTexture["findRenderTexture()"] --> TextureCache
```

Sources: [include/renderer_vk/renderer_vk.hpp:59-82](), [src/core/renderer_vk/renderer_vk.cpp:235-404]()

### Frame Buffering

The renderer uses triple buffering to improve performance by allowing multiple frames to be processed simultaneously:

```
static constexpr usize frameBufferingCount = 3;
```

This involves maintaining multiple sets of resources per frame:
- Command buffers
- Semaphores (swapImageFree, renderFinished)
- Fences (frameFinished)
- Framebuffers

Sources: [include/renderer_vk/renderer_vk.hpp:45-55]()

### Render Pass Management

Render passes are cached based on their color and depth formats to avoid recreating identical render passes:

```mermaid
flowchart TD
    getRenderPass["getRenderPass(format, depthFormat)"] --> computeHash["Compute Hash from Formats"]
    computeHash --> checkCache{"In renderPassCache?"}
    checkCache -->|Yes| returnCached["Return Cached RenderPass"]
    checkCache -->|No| createNew["Create New RenderPass"]
    createNew --> setAttachments["Set Color/Depth Attachments"]
    setAttachments --> configureSubpass["Configure Subpass"]
    configureSubpass --> setDependencies["Set Subpass Dependencies"]
    setDependencies --> createRenderPass["Create vk::RenderPass"]
    createRenderPass --> addToCache["Add to renderPassCache"]
    addToCache --> returnCached
```

Sources: [include/renderer_vk/renderer_vk.hpp:90-93](), [src/core/renderer_vk/renderer_vk.cpp:406-490]()

## Rendering Pipeline

### Initialization Process

The initialization flow establishes all necessary Vulkan resources:

```mermaid
flowchart TD
    initGraphicsContext["initGraphicsContext(window)"] --> createInstance["Create Vulkan Instance"]
    createInstance --> setupDebug["Setup Debug Messenger"]
    setupDebug --> createSurface["Create Surface from SDL Window"]
    createSurface --> selectPhysicalDevice["Select Physical Device"]
    selectPhysicalDevice --> findQueueFamilies["Find Queue Families"]
    findQueueFamilies --> createLogicalDevice["Create Logical Device"]
    createLogicalDevice --> getQueueHandles["Get Queue Handles"]
    getQueueHandles --> createCommandPool["Create Command Pool"]
    createCommandPool --> createSwapchain["Create Swapchain"]
    createSwapchain --> createScreenTextures["Create Screen Textures"]
    createScreenTextures --> createRenderPasses["Create Render Passes"]
    createRenderPasses --> createPipelines["Create Graphics Pipelines"]
    createPipelines --> setupFrameBuffering["Setup Frame Buffering Resources"]
```

Sources: [include/renderer_vk/renderer_vk.hpp:116](), [src/core/renderer_vk/renderer_vk.cpp:59-207]()

### Display Method

The `display()` method is the main rendering function, coordinating the process of rendering and presenting the emulated 3DS screens:

```mermaid
flowchart TD
    display["display()"] --> acquireImage["Acquire Next Swapchain Image"]
    
    acquireImage --> checkResult{"Success?"}
    checkResult -->|No| handleError{"Error Type?"}
    handleError -->|"Suboptimal/OutOfDate"| recreateSwapchain["Recreate Swapchain"]
    recreateSwapchain --> renderToTexture
    checkResult -->|Yes| renderToTexture["Render 3DS Screens to Texture"]
    
    renderToTexture --> getScreenAddresses["Get Screen Framebuffer Addresses"]
    getScreenAddresses --> beginRenderPass["Begin Render Pass"]
    beginRenderPass --> findTopTexture["Find Top Screen Texture"]
    beginRenderPass --> findBottomTexture["Find Bottom Screen Texture"]
    findTopTexture --> bindPipeline["Bind Display Pipeline"]
    findBottomTexture --> bindPipeline
    
    bindPipeline --> updateDescriptors["Update Descriptor Sets"]
    updateDescriptors --> drawTopScreen["Draw Top Screen"]
    updateDescriptors --> drawBottomScreen["Draw Bottom Screen"]
    drawTopScreen --> endRenderPass["End Render Pass"]
    drawBottomScreen --> endRenderPass
    
    endRenderPass --> preparePresent["Prepare for Present"]
    preparePresent --> submitCommands["Submit Command Buffer"]
    submitCommands --> presentImage["Present Swapchain Image"]
```

Sources: [src/core/renderer_vk/renderer_vk.cpp:634-844]()

### Texture Management

The renderer caches textures based on their memory address, size, and format to avoid redundant creation:

```mermaid
flowchart TD
    getColorRenderTexture["getColorRenderTexture(addr, format, width, height)"] --> computeHash["Compute Texture Hash"]
    computeHash --> checkCache{"In textureCache?"}
    checkCache -->|Yes| returnCached["Return Cached Texture"]
    checkCache -->|No| createNew["Create New Texture"]
    
    createNew --> setupInfo["Setup Image Create Info"]
    setupInfo --> createImage["Create vk::Image"]
    createImage --> allocateMemory["Allocate Device Memory"]
    allocateMemory --> createImageView["Create Image View"]
    createImageView --> transitionLayout["Initial Layout Transition"]
    transitionLayout --> addToCache["Add to textureCache"]
    addToCache --> returnCached
```

Sources: [src/core/renderer_vk/renderer_vk.cpp:256-327](), [src/core/renderer_vk/renderer_vk.cpp:329-404]()

## Swapchain Management

The Vulkan renderer dynamically manages the swapchain to handle window resizing and other surface changes:

```mermaid
flowchart TD
    recreateSwapchain["recreateSwapchain(surface, extent)"] --> getCapabilities["Get Surface Capabilities"]
    getCapabilities --> determineExtent["Determine Swapchain Extent"]
    determineExtent --> determineImageCount["Determine Image Count"]
    determineImageCount --> checkUsageFlags["Check Image Usage Support"]
    checkUsageFlags --> determinePresentMode["Determine Present Mode"]
    determinePresentMode --> determineSurfaceFormat["Determine Surface Format"]
    determineSurfaceFormat --> createSwapchain["Create New Swapchain"]
    createSwapchain --> getSwapchainImages["Get Swapchain Images"]
    getSwapchainImages --> createImageViews["Create Image Views"]
```

Sources: [src/core/renderer_vk/renderer_vk.cpp:492-625]()

## Comparison with Other Renderers

Panda3DS supports multiple rendering backends to accommodate different system capabilities:

| Renderer | API | Purpose | Key Characteristics |
|----------|-----|---------|---------------------|
| Vulkan Renderer | Vulkan | Modern hardware-accelerated rendering | Lower-level API, potentially higher performance, explicit memory management |
| OpenGL Renderer | OpenGL | Widely supported GPU acceleration | More widely supported, simpler API model |
| Software Renderer | CPU-based | Systems without GPU support | Portable but slower, CPU-intensive |
| Null Renderer | None | Testing, headless operation | No actual rendering, minimal overhead |

Sources: [include/renderer_vk/renderer_vk.hpp:13-123](), [include/renderer_sw/renderer_sw.hpp:5-23](), [include/renderer_null/renderer_null.hpp:5-27]()

## Synchronization System

The Vulkan renderer uses a comprehensive synchronization system to coordinate operations:

```mermaid
flowchart TD
    subgraph "Per Frame Resources"
        swapImageFreeSemaphore["swapImageFreeSemaphore[frameIndex]"]
        renderFinishedSemaphore["renderFinishedSemaphore[frameIndex]"]
        frameFinishedFence["frameFinishedFences[frameIndex]"]
    end
    
    acquireImage["Acquire Swapchain Image"] --> signalSwapFree["Signal swapImageFreeSemaphore"]
    signalSwapFree --> waitOnSwapFree["Wait on swapImageFreeSemaphore"]
    waitOnSwapFree --> rendering["Execute Rendering Commands"]
    rendering --> signalRenderFinished["Signal renderFinishedSemaphore"]
    signalRenderFinished --> waitOnRenderFinished["Wait on renderFinishedSemaphore"]
    waitOnRenderFinished --> present["Present Swapchain Image"]
    present --> signalFrameFinished["Signal frameFinishedFence"]
    nextFrame["Prepare Next Frame"] --> waitOnFrameFinished["Wait on frameFinishedFence"]
    waitOnFrameFinished --> resetFence["Reset Fence"]
    resetFence --> acquireImage
```

Sources: [include/renderer_vk/renderer_vk.hpp:49-51](), [src/core/renderer_vk/renderer_vk.cpp:810-832]()

The Vulkan renderer provides a modern, efficient graphics backend for Panda3DS, leveraging the performance advantages of the Vulkan API while maintaining compatibility with the emulator's architecture.

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/PICA/dynapica/shader_rec.hpp](include/PICA/dynapica/shader_rec.hpp)
- [include/PICA/dynapica/shader_rec_emitter_arm64.hpp](include/PICA/dynapica/shader_rec_emitter_arm64.hpp)
- [include/PICA/dynapica/shader_rec_emitter_x64.hpp](include/PICA/dynapica/shader_rec_emitter_x64.hpp)
- [include/PICA/shader.hpp](include/PICA/shader.hpp)
- [src/core/PICA/dynapica/shader_rec.cpp](src/core/PICA/dynapica/shader_rec.cpp)
- [src/core/PICA/dynapica/shader_rec_emitter_arm64.cpp](src/core/PICA/dynapica/shader_rec_emitter_arm64.cpp)
- [src/core/PICA/dynapica/shader_rec_emitter_x64.cpp](src/core/PICA/dynapica/shader_rec_emitter_x64.cpp)
- [src/core/PICA/shader_interpreter.cpp](src/core/PICA/shader_interpreter.cpp)
- [src/core/PICA/shader_unit.cpp](src/core/PICA/shader_unit.cpp)
- [tests/shader.cpp](tests/shader.cpp)

</details>



The Shader System in Panda3DS provides emulation of the PICA200 GPU shader pipeline, supporting both vertex and geometry shaders. This system handles the interpretation and dynamic recompilation (JIT) of shader instructions, management of shader state including registers and uniforms, and ensures accurate execution of the 3DS shader programs within the emulator.

This page focuses on the shader execution system. For information about shader code generation during rendering, see [Fragment Generation](#4.5).

## Overview of Shader Architecture

The Panda3DS shader system implements the PICA200 shader architecture which features a programmable shader pipeline. The shader system consists of two main execution methods:

1. **Shader Interpreter** - A direct software implementation that interprets shader instructions
2. **Shader JIT (Just-In-Time) Compiler** - A dynamic recompiler that translates shader code to native host instructions

The shader system primarily handles:
- Execution of shader programs
- Management of shader registers (inputs, outputs, temporaries)
- Processing of uniforms (shader constants)
- Implementation of PICA200-specific behavior (like non-IEEE compliant floating-point operations)

```mermaid
flowchart TD
    subgraph "Shader System"
        PICAShader["PICAShader Class"]
        ShaderJIT["ShaderJIT"]
        ShaderEmitter["ShaderEmitter"]
        
        PICAShader --> |"Interpreter Mode"| Execution["Software Execution"]
        PICAShader --> |"Prepare"| ShaderJIT
        ShaderJIT --> |"Compile"| ShaderEmitter
        ShaderEmitter --> |"Native Code"| Execution
    end
    
    subgraph "GPU Subsystem"
        GPU["GPU Core"] --> PICAShader
        PICAShader --> |"Results"| GPU
    end
    
    subgraph "Memory"
        ShaderCode["Shader Program"]
        OperandDesc["Operand Descriptors"]
        Uniforms["Uniform Values"]
        
        ShaderCode --> PICAShader
        OperandDesc --> PICAShader
        Uniforms --> PICAShader
    end
```

Sources: [include/PICA/shader.hpp:1-320](), [src/core/PICA/dynapica/shader_rec.hpp:1-56]()

## PICAShader Class

The `PICAShader` class is the core of the shader system, representing a PICA200 shader program with all its state. It contains the shader code, registers, uniforms, and execution state necessary to run shader programs.

### Shader Types and State

The Panda3DS shader system supports two types of shaders:
- **Vertex Shaders** - Process vertex data
- **Geometry Shaders** - Operate on primitives

Each shader has:
- Program code (up to 4096 instructions)
- Operand descriptors (for instruction decoding)
- Execution state (program counter, loop counters, etc.)
- Register sets (inputs, outputs, temporaries)
- Uniform values (constant data)

```mermaid
classDiagram
    class PICAShader {
        +entrypoint: u32
        +loadedShader: array[4096]
        +operandDescriptors: array[128]
        
        +inputs: array[16]
        +outputs: array[16]
        +tempRegisters: array[16]
        +floatUniforms: array[96]
        +intUniforms: array[4]
        +boolUniform: u32
        
        +pc: u32
        +addrRegister: array[2]
        +cmpRegister: array[2]
        +loopCounter: u32
        
        +run()
        +reset()
        +uploadWord()
        +uploadDescriptor()
        +uploadFloatUniform()
    }
    
    class ShaderType {
        <<enumeration>>
        Vertex
        Geometry
    }
    
    PICAShader --> ShaderType
```

Sources: [include/PICA/shader.hpp:12-15](), [include/PICA/shader.hpp:66-320]()

### Register Organization

The PICA shader has several register banks:

| Register Type | Count | Range | Purpose |
|---------------|-------|-------|---------|
| Input | 16 | 0x00-0x0F | Attributes passed to the shader |
| Temporary | 16 | 0x10-0x1F | General purpose registers |
| Float Uniform | 96 | 0x20-0x7F | Constant float values |
| Output | 16 | 0x00-0x0F (Dest) | Shader outputs |

Additionally, the shader unit has special purpose registers:
- Two address registers (`addrRegister[0]` and `addrRegister[1]`)
- Two comparison registers (`cmpRegister[0]` and `cmpRegister[1]`)
- Loop counter (`loopCounter`)

Sources: [include/PICA/shader.hpp:106-109](), [include/PICA/shader.hpp:118-121]()

### Uniform System

The shader supports three types of uniforms:
1. **Float Uniforms** - 96 vec4 values of f24 floating point format
2. **Integer Uniforms** - 4 vec4 values of u8 integers
3. **Boolean Uniforms** - 16 boolean values packed into a single u32

Float uniforms can be uploaded in either f24 or f32 format, with automatic conversion when needed. Each uniform upload involves accumulating data into a buffer and then processing it once complete.

Sources: [include/PICA/shader.hpp:88-95](), [include/PICA/shader.hpp:262-293]()

## Shader Instruction Set

The PICA shader uses a fixed-width 32-bit instruction encoding with a wide range of operations.

### Opcode Categories

The shader instruction set includes:
- **Arithmetic operations**: ADD, MUL, MAD, etc.
- **Mathematical functions**: EX2, LG2, RCP, RSQ, etc.
- **Comparisons**: CMP, SGE, SLT, etc.
- **Flow control**: CALL, CALLC, IF, LOOP, etc.
- **Data movement**: MOV, MOVA, etc.
- **SIMD dot products**: DP3, DP4, DPH, etc.

```mermaid
flowchart LR
    Instruction["Shader Instruction (32-bit)"] 
    
    subgraph "Instruction Fields"
        Opcode["Opcode\n(6 bits)"]
        Operands["Operand Indices\n(5-7 bits each)"]
        Index["Index Reg\n(2 bits)"]
        Destination["Destination\n(5 bits)"]
        Extra["Condition/Extra\n(Varies)"]
    end
    
    Instruction --> Opcode
    Instruction --> Operands
    Instruction --> Index
    Instruction --> Destination
    Instruction --> Extra
    
    Operands --> |"References"| OperandDesc["Operand Descriptor"]
    OperandDesc --> |"Contains"| WriteMask["Write Mask\n(4 bits)"]
    OperandDesc --> |"Contains"| Swizzle["Swizzle Patterns\n(8 bits per src)"]
    OperandDesc --> |"Contains"| Negate["Negation Flags\n(1 bit per src)"]
```

Sources: [include/PICA/shader.hpp:17-59](), [src/core/PICA/shader_interpreter.cpp:1-788]()

### Operand Descriptors and Swizzling

Each instruction references an operand descriptor that contains information about component swizzling, negation, and write masking. Swizzling allows selecting and rearranging vector components (x, y, z, w) from source registers.

The operand descriptor format includes:
- Write mask (4 bits) - Controls which components are written (w, z, y, x)
- Source swizzle patterns (8 bits each) - Controls component selection for each source
- Source negation flags (1 bit each) - Controls whether to negate source values

Sources: [include/PICA/shader.hpp:186-222](), [src/core/PICA/shader_interpreter.cpp:143-164]()

## Shader Execution

The shader system offers two execution methods:

### Interpreter Execution

The interpreter directly executes shader instructions one at a time, maintaining the shader state and handling all operations in software. This is the baseline implementation and ensures correct behavior for all shader operations.

The execution flow:
1. Set PC to the shader entrypoint
2. Fetch the instruction at the current PC
3. Decode and execute the instruction
4. Update shader state (registers, PC, etc.)
5. Handle control flow (loops, conditionals, calls)
6. Repeat until END instruction or jump out of bound

Sources: [src/core/PICA/shader_interpreter.cpp:7-115]()

### JIT Execution (DynaPICA)

For improved performance, Panda3DS includes a JIT compiler system called DynaPICA. This system dynamically translates shader code to native host instructions for x86-64 or ARM64 architectures.

```mermaid
flowchart TD
    subgraph "JIT Compilation Process"
        Prepare["ShaderJIT::prepare()"]
        ComputeHash["Compute Shader Hash"]
        CheckCache["Check Shader Cache"]
        Recompile["Recompile Shader"]
        Execute["Execute Native Code"]
        
        Prepare --> ComputeHash
        ComputeHash --> CheckCache
        CheckCache --> |"Miss"| Recompile
        CheckCache --> |"Hit"| Execute
        Recompile --> Execute
    end
    
    subgraph "ShaderEmitter"
        ScanCode["Scan for special instructions"]
        EmitPrologue["Emit Prologue"]
        EmitInstructions["Compile Instructions"]
        EmitHelpers["Emit Helper Functions"]
        
        ScanCode --> EmitPrologue
        EmitPrologue --> EmitInstructions
        ScanCode --> EmitHelpers
    end
    
    Recompile --> ScanCode
```

The JIT system uses a caching mechanism based on a hash of the shader code and operand descriptors. This allows previously compiled shaders to be reused without recompilation.

Key JIT features:
- Platform-specific optimizations (SSE/AVX for x86-64, NEON for ARM64)
- Special handling for PICA-specific floating point behavior
- Efficient register access and component swizzling
- Optimized implementation of common shader operations

Sources: [src/core/PICA/dynapica/shader_rec.cpp:1-32](), [src/core/PICA/dynapica/shader_rec_emitter_x64.cpp:1-205](), [src/core/PICA/dynapica/shader_rec_emitter_arm64.cpp:1-100]()

### Architecture-Specific JIT Implementation

The shader JIT has separate implementations for different host architectures:

1. **x86-64 Implementation** (ShaderEmitter_x64)
   - Uses Xbyak for x86-64 code generation
   - Leverages SSE/AVX instructions for vector operations
   - Special ABI optimized for shader execution

2. **ARM64 Implementation** (ShaderEmitter_arm64)
   - Uses Oaknut for ARM64 code generation
   - Utilizes NEON SIMD instructions
   - Optimized for mobile devices

Both implementations handle special cases in the PICA shader architecture, such as non-IEEE floating-point behavior where `0 * inf = 0`.

Sources: [include/PICA/dynapica/shader_rec_emitter_x64.hpp:1-157](), [include/PICA/dynapica/shader_rec_emitter_arm64.hpp:1-138]()

## Shader Execution Flow

The complete execution flow of a shader program is:

```mermaid
sequenceDiagram
    participant GPU as "GPU Core"
    participant Shader as "PICAShader"
    participant JIT as "ShaderJIT"
    participant Emitter as "ShaderEmitter"
    participant NativeCode as "Native Code"
    
    GPU->>Shader: Set uniforms
    GPU->>Shader: Upload shader code
    GPU->>Shader: Upload operand descriptors
    GPU->>Shader: Set entrypoint
    
    alt JIT Mode
        GPU->>JIT: prepare(shader)
        JIT->>Shader: Get code & opdesc hash
        JIT->>JIT: Check shader cache
        
        alt Cache Miss
            JIT->>Emitter: compile(shader)
            Emitter->>Emitter: Scan code
            Emitter->>Emitter: Emit native code
            Emitter->>JIT: Return callbacks
        end
        
        GPU->>JIT: run(shader)
        JIT->>NativeCode: Execute
        NativeCode->>Shader: Read inputs & state
        NativeCode->>Shader: Update outputs & state
    else Interpreter Mode
        GPU->>Shader: run()
        loop Until END instruction
            Shader->>Shader: Fetch instruction
            Shader->>Shader: Execute instruction
            Shader->>Shader: Update state
        end
    end
    
    GPU->>Shader: Read outputs
```

Sources: [src/core/PICA/shader_interpreter.cpp:7-115](), [src/core/PICA/dynapica/shader_rec.cpp:9-31]()

## Floating Point Format

A key aspect of the PICA shader system is its use of a custom 24-bit floating-point format (f24) instead of standard IEEE 32-bit floats. The PICAShader class handles the conversion between these formats.

Key differences in PICA floating-point behavior:
- `0 * inf = 0` (rather than NaN as in IEEE)
- Special handling for denormals and subnormals
- Differences in rounding behavior

The shader JIT includes special handling to emulate this non-IEEE behavior accurately when needed.

Sources: [include/PICA/shader.hpp:67-68](), [src/core/PICA/dynapica/shader_rec_emitter_x64.cpp:47-56]()

## Testing and Verification

Panda3DS includes a comprehensive shader test system that verifies both interpreter and JIT implementations:

1. **Instruction Tests** - Test individual instructions with various inputs
2. **Edge Case Tests** - Test special cases like NaN, infinity, and zero handling
3. **Register Access Tests** - Test different register access patterns including indexed access
4. **Uniform System Tests** - Verify uniform uploads and access

This testing ensures consistent behavior between the interpreter and JIT implementations.

Sources: [tests/shader.cpp:1-371]()

## Conclusion

The Panda3DS Shader System provides a complete implementation of the PICA200 GPU's shader architecture with both an interpreter and JIT compiler. It handles all aspects of shader execution including instruction processing, register management, uniform handling, and accurate floating-point emulation. The system's design prioritizes compatibility with the 3DS hardware behavior while offering significant performance improvements through JIT compilation.

---

# Page: Fragment Generation

# Fragment Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/gles.patch](.github/gles.patch)
- [include/PICA/pica_frag_config.hpp](include/PICA/pica_frag_config.hpp)
- [include/PICA/pica_frag_uniforms.hpp](include/PICA/pica_frag_uniforms.hpp)
- [include/PICA/shader_gen.hpp](include/PICA/shader_gen.hpp)
- [include/PICA/shader_gen_types.hpp](include/PICA/shader_gen_types.hpp)
- [src/core/PICA/shader_gen_glsl.cpp](src/core/PICA/shader_gen_glsl.cpp)
- [src/host_shaders/opengl_es_display.frag](src/host_shaders/opengl_es_display.frag)
- [src/host_shaders/opengl_es_display.vert](src/host_shaders/opengl_es_display.vert)
- [third_party/opengl/opengl.hpp](third_party/opengl/opengl.hpp)

</details>



## Purpose and Scope

The Fragment Generation system in Panda3DS is responsible for generating fragment shaders that emulate the 3DS GPU's fragment processing pipeline. It translates the PICA200 GPU state into platform-specific shader code that can be executed on the host GPU. This document explains how fragment shaders are generated, the configuration structures used, and the various fragment processing operations supported such as texture environment (TEV) stages, lighting, alpha testing, and fog effects.

For information about the shader execution system and JIT compilation, see [Shader System](#4.4).

## Architecture Overview

The Fragment Generation system is built around the `FragmentGenerator` class, which takes a `FragmentConfig` structure that encapsulates the current state of the 3DS GPU and generates GLSL shader code for various rendering backends (OpenGL, OpenGL ES, etc.).

```mermaid
classDiagram
    class "FragmentGenerator" {
        -API api
        -Language language
        +generate(FragmentConfig, driverInfo)
        +getDefaultVertexShader()
        +getVertexShaderAccelerated()
        -compileTEV()
        -compileLights()
        -compileFog()
        -applyAlphaTest()
        -compileLogicOps()
    }
    
    class "FragmentConfig" {
        +OutputConfig outConfig
        +TextureConfig texConfig
        +FogConfig fogConfig
        +LightingConfig lighting
    }
    
    class "OutputConfig" {
        +alphaTestFunction
        +depthMapEnable
        +logicOpMode
    }
    
    class "TextureConfig" {
        +texUnitConfig
        +texEnvUpdateBuffer
        +tevConfigs[24]
    }
    
    class "FogConfig" {
        +mode
        +flipDepth
    }
    
    class "LightingConfig" {
        +enable
        +lightNum
        +clampHighlights
        +luts[7]
        +lights[8]
    }
    
    "FragmentGenerator" ..> "FragmentConfig" : uses
    "FragmentConfig" *-- "OutputConfig"
    "FragmentConfig" *-- "TextureConfig" 
    "FragmentConfig" *-- "FogConfig"
    "FragmentConfig" *-- "LightingConfig"
```

Sources: [include/PICA/shader_gen.hpp:12-43](), [include/PICA/pica_frag_config.hpp:199-244]()

## Fragment Shader Generation Process

The fragment shader generation process involves taking the current state of the 3DS GPU (encapsulated in a `FragmentConfig` structure) and generating GLSL code that replicates the behavior of the PICA200 GPU.

```mermaid
flowchart TD
    A["FragmentGenerator::generate()"] --> B["Setup Shader Version/Precision"]
    B --> C["Generate Uniforms Definition"]
    C --> D["Compile Lighting Calculations"]
    D --> E["Compile TEV Stages (1-6)"]
    E --> F["Compile Fog Effects"]
    F --> G["Apply Alpha Test"]
    G --> H["Apply Logic Operations"]
    H --> I["Return Generated Shader Code"]
    
    subgraph "Configuration Input"
        J["FragmentConfig"]
        K["OutputConfig"]
        L["TextureConfig"]
        M["FogConfig"]
        N["LightingConfig"]
    end
    
    J --> A
    K --> A
    L --> A
    M --> A
    N --> A
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:107-235]()

### Generation Entry Point

The main entry point for fragment shader generation is the `generate` method in the `FragmentGenerator` class. This method takes a `FragmentConfig` structure and optional driver information, and returns GLSL shader code as a string.

```cpp
std::string FragmentGenerator::generate(const FragmentConfig& config, void* driverInfo) {
    // Set up shader version based on API (GL or GLES)
    // Generate shader code for:
    // - Uniform definitions
    // - Lighting calculations
    // - TEV stages
    // - Fog effects
    // - Alpha testing
    // - Logic operations
    // Return the generated shader code
}
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:107-235]()

## Texture Environment (TEV) Stages

The 3DS GPU uses a series of Texture Environment (TEV) stages to process textures and colors. Each stage can combine colors from various sources using different operations. The `compileTEV` method in `FragmentGenerator` is responsible for generating shader code for these TEV stages.

```mermaid
flowchart LR
    A["Input Sources"] --> B["TEV Stage 1"]
    B --> C["TEV Stage 2"]
    C --> D["TEV Stage 3"]
    D --> E["TEV Stage 4"]
    E --> F["TEV Stage 5"]
    F --> G["TEV Stage 6"]
    G --> H["Final Color"]
    
    subgraph "TEV Stage Operations"
        I["Color Sources\n- Primary Color\n- Textures\n- Constant Colors\n- Previous Results"]
        J["Color Operations\n- Replace\n- Add\n- Subtract\n- Modulate\n- Lerp\n- Dot3"]
        K["Alpha Operations\n- Replace\n- Add\n- Subtract\n- Modulate\n- Lerp"]
    end
    
    I --> B
    J --> B
    K --> B
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:237-297](), [src/core/PICA/shader_gen_glsl.cpp:299-345](), [src/core/PICA/shader_gen_glsl.cpp:347-385](), [src/core/PICA/shader_gen_glsl.cpp:418-436](), [src/core/PICA/shader_gen_glsl.cpp:438-454]()

Each TEV stage in the 3DS GPU allows for complex color and alpha operations. The `compileTEV` method generates shader code that:

1. Gets color and alpha operands from various sources (textures, constant colors, previous results)
2. Applies operations (addition, subtraction, multiplication, etc.) to these operands
3. Updates the combiner output and previous buffer for use in subsequent stages

Sources: [src/core/PICA/shader_gen_glsl.cpp:237-297]()

## Lighting System

The lighting system in the 3DS GPU supports up to 8 light sources with various parameters such as diffuse, specular, and ambient colors, as well as positional vs. directional lighting. The `compileLights` method in `FragmentGenerator` generates shader code to emulate this lighting system.

```mermaid
flowchart TD
    A["compileLights()"] --> B{"Lighting Enabled?"}
    B -- "Yes" --> C["Calculate Surface Normal"]
    C --> D["Initialize Light Accumulators"]
    D --> E["For each enabled light (1-8)"]
    E --> F["Calculate Light Vector"]
    F --> G["Apply Distance Attenuation"]
    G --> H["Apply Spotlight Attenuation"]
    H --> I["Calculate Specular Contribution"]
    I --> J["Calculate Diffuse Contribution"]
    J --> K["Accumulate Light Results"]
    K --> L["Apply Fresnel Effect (if enabled)"]
    L --> M["Set Primary/Secondary Colors"]
    B -- "No" --> N["Skip Lighting Calculations"]
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:485-609]()

The lighting system also uses a series of Look-Up Tables (LUTs) for various lighting calculations. The `compileLUTLookup` method generates code to access these LUTs based on lighting parameters.

Sources: [src/core/PICA/shader_gen_glsl.cpp:629-688]()

## Alpha Testing and Fog

### Alpha Testing

Alpha testing allows for early fragment discarding based on the fragment's alpha value compared to a reference value. The `applyAlphaTest` method generates code for this functionality.

```cpp
void FragmentGenerator::applyAlphaTest(std::string& shader, const PICA::FragmentConfig& config) {
    // Generate code that discards fragments based on alpha test configuration
    // Supported compare functions: Never, Always, Equal, NotEqual, Less, LessOrEqual, Greater, GreaterOrEqual
}
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:456-483]()

### Fog Effects

The 3DS GPU supports fog effects to blend fragment colors with a fog color based on depth. The `compileFog` method generates shader code for this functionality.

```cpp
void FragmentGenerator::compileFog(std::string& shader, const PICA::FragmentConfig& config) {
    // Generate code for fog effects based on depth
    // Support for depth flipping and fog color sampling from LUTs
}
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:690-707]()

## Uniform Buffers

The fragment shaders use uniform buffers to receive state information from the CPU. The `FragmentUniforms` structure defines the layout of these uniforms.

```mermaid
classDiagram
    class "FragmentUniforms" {
        +s32 alphaReference
        +float depthScale
        +float depthOffset
        +vec4 constantColors[6]
        +vec4 tevBufferColor
        +vec4 clipCoords
        +u32 globalAmbientLight
        +u32 fogColor
        +LightUniform lightUniforms[8]
    }
    
    class "LightUniform" {
        +vec3 specular0
        +vec3 specular1
        +vec3 diffuse
        +vec3 ambient
        +vec3 position
        +vec3 spotlightDirection
        +float distanceAttenuationBias
        +float distanceAttenuationScale
    }
    
    "FragmentUniforms" *-- "LightUniform"
```

Sources: [include/PICA/pica_frag_uniforms.hpp:9-47](), [src/core/PICA/shader_gen_glsl.cpp:15-41]()

## Cross-Platform Considerations

The Fragment Generation system supports different graphics APIs, including OpenGL and OpenGL ES. The implementation handles the differences between these APIs, such as:

1. Shader version declarations (#version 410 core for GL, #version 300 es for GLES)
2. Precision qualifiers (required for GLES)
3. Logic operations (handled differently in GLES)
4. Clip planes (not directly supported in GLES)

For OpenGL ES support, the system uses framebuffer fetch extensions to emulate logic operations that aren't natively supported:

```cpp
if (emitLogicOps) {
    auto driver = static_cast<OpenGL::Driver*>(driverInfo);
    
    // If the driver does not support framebuffer fetch at all, don't emit logic op code
    if (!driver->supportFbFetch()) {
        emitLogicOps = false;
    }
    
    // Figure out which fb fetch extension we have and enable it
    else {
        if (driver->supportsExtFbFetch) {
            ret += "\n#extension GL_EXT_shader_framebuffer_fetch : enable\n#define fb_color fragColor\n";
        } else if (driver->supportsArmFbFetch) {
            ret += "\n#extension GL_ARM_shader_framebuffer_fetch : enable\n#define fb_color gl_LastFragColorARM[0]\n";
        }
    }
}
```

Sources: [src/core/PICA/shader_gen_glsl.cpp:116-135](), [src/core/PICA/shader_gen_glsl.cpp:816-839](), [.github/gles.patch:1-254]()

## Caching and Performance Considerations

Fragment shaders are generated based on unique combinations of GPU state encapsulated in the `FragmentConfig` structure. The system uses hashing to efficiently identify and reuse shaders for identical configurations:

```cpp
// Override std::hash for our fragment config class
template <>
struct std::hash<PICA::FragmentConfig> {
    std::size_t operator()(const PICA::FragmentConfig& config) const noexcept { 
        return PICAHash::computeHash((const char*)&config, sizeof(config)); 
    }
};
```

This allows for efficient shader caching and reuse, improving performance by avoiding regenerating shaders for identical configurations.

Sources: [include/PICA/pica_frag_config.hpp:254-257]()

## Conclusion

The Fragment Generation system in Panda3DS is a critical component for accurately emulating the 3DS GPU's fragment processing pipeline. By generating GLSL shaders that match the behavior of the PICA200 GPU, it enables the emulator to accurately reproduce the graphics of 3DS games on various platforms.

---

# Page: Service System

# Service System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/kernel/handles.hpp](include/kernel/handles.hpp)
- [include/logger.hpp](include/logger.hpp)
- [include/services/service_manager.hpp](include/services/service_manager.hpp)
- [src/core/services/service_manager.cpp](src/core/services/service_manager.cpp)

</details>



The Service System in Panda3DS emulates the Nintendo 3DS's service architecture, which provides system functionality to applications through a set of standard interfaces. This document covers the core architecture of the service system, how services are registered and accessed, and how Inter-Process Communication (IPC) is used for communication between applications and system services.

For information about specific service implementations like the File System Service or GPU Service, see [Service Manager](#5.1), [File System Service](#5.2), and [GPU and DSP Services](#5.3).

## System Architecture

The Service System acts as an intermediary layer between user applications and the hardware/OS functionality. Applications communicate with services through an IPC (Inter-Process Communication) mechanism to request operations like file access, graphics rendering, or input handling.

```mermaid
graph TD
    subgraph "Application Layer"
        App["3DS Application/Game"]
    end
    
    subgraph "Kernel Layer"
        SVC["SVC Handler"]
        IPC["IPC System"]
        Kernel["Kernel"]
    end
    
    subgraph "Service Manager"
        ServiceMgr["ServiceManager"]
        ServiceMap["Service Mapping Table"]
    end
    
    subgraph "Services"
        FS["FSService"]
        GPU["GPUService"]
        APT["APTService"]
        HID["HIDService"]
        DSP["DSPService"]
        Other["Other Services..."]
    end
    
    App -->|"SendSyncRequest SVC"| SVC
    SVC --> Kernel
    Kernel -->|"Forward request"| IPC
    IPC -->|"Route message"| ServiceMgr
    ServiceMgr -->|"Lookup service"| ServiceMap
    ServiceMgr -->|"Dispatch"| FS
    ServiceMgr -->|"Dispatch"| GPU
    ServiceMgr -->|"Dispatch"| APT
    ServiceMgr -->|"Dispatch"| HID
    ServiceMgr -->|"Dispatch"| DSP
    ServiceMgr -->|"Dispatch"| Other
```

Sources: [include/services/service_manager.hpp:45-117](), [src/core/services/service_manager.cpp:8-12](), [src/core/services/service_manager.cpp:206-249]()

## Service Manager

The Service Manager is the central component of the service system. It maintains instances of all service classes and routes IPC messages to the appropriate service based on the service handle.

```mermaid
classDiagram
    class ServiceManager {
        -Memory& mem
        -Kernel& kernel
        -std::optional~Handle~ notificationSemaphore
        +handleSyncRequest(u32 messagePointer)
        +sendCommandToService(u32 messagePointer, Handle handle)
        +reset()
        -enableNotification(u32 messagePointer)
        -getServiceHandle(u32 messagePointer)
        -receiveNotification(u32 messagePointer)
        -registerClient(u32 messagePointer)
    }
    
    ServiceManager *-- "1" FSService
    ServiceManager *-- "1" GPUService
    ServiceManager *-- "1" APTService
    ServiceManager *-- "1" HIDService
    ServiceManager *-- "1" DSPService
    ServiceManager *-- "many" OtherServices
```

The `ServiceManager` class contains instances of all implemented service classes and provides methods to dispatch requests to them. It also handles basic service management operations like client registration and service handle acquisition.

Sources: [include/services/service_manager.hpp:45-117](), [src/core/services/service_manager.cpp:8-12]()

## Service Handles

Service handles are unique identifiers assigned to each service. They are used to route IPC messages to the correct service implementation. Handles are defined as constants in the `KernelHandles` namespace.

```mermaid
graph LR
    subgraph "Service Handles"
        H1["FS (File System)"]
        H2["GPU (Graphics)"]
        H3["APT (Applet)"]
        H4["HID (Input)"]
        H5["DSP (Audio)"]
        H6["Other Services..."]
    end
    
    subgraph "Handle Map"
        Map["serviceMap~string, Handle~"]
    end
    
    subgraph "Service Manager"
        SM["sendCommandToService()"]
    end
    
    IPC["IPC Request"] --> SM
    SM -->|"Lookup by handle"| Map
    Map -->|"Route to"| H1
    Map -->|"Route to"| H2
    Map -->|"Route to"| H3
    Map -->|"Route to"| H4
    Map -->|"Route to"| H5
    Map -->|"Route to"| H6
```

The emulator defines service handles in the `KernelHandles` namespace, with each service having a unique identifier. When an application requests access to a service, it receives this handle to use in future communications.

Sources: [include/kernel/handles.hpp:6-122](), [src/core/services/service_manager.cpp:97-144]()

## IPC Communication Flow

The IPC (Inter-Process Communication) system provides the mechanism for applications to communicate with system services. Messages follow a specific format defined by the 3DS operating system.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Kernel as "Kernel"
    participant SM as "ServiceManager"
    participant Service as "Specific Service"
    
    App->>Kernel: SendSyncRequest SVC (handle, buffer)
    Kernel->>SM: handleSyncRequest(messagePointer)
    
    alt If handle is srv:
        SM->>SM: Process srv: command
        Note over SM: Commands include:<br/>- RegisterClient<br/>- GetServiceHandle<br/>- EnableNotification
    else If handle is service
        SM->>SM: sendCommandToService(messagePointer, handle)
        SM->>Service: handleSyncRequest(messagePointer)
        Service->>Service: Process command
        Service-->>SM: Write response to buffer
    end
    
    SM-->>Kernel: Return from SVC
    Kernel-->>App: Return from SVC
```

When an application needs a service, it first contacts the `srv:` service to get a handle, then uses that handle for subsequent requests. The `ServiceManager` routes messages based on the handle.

Sources: [src/core/services/service_manager.cpp:75-87](), [src/core/services/service_manager.cpp:206-249]()

## Service Registration and Lookup

Applications need to obtain service handles before they can communicate with services. This is done through the `srv:` service, which is handled by the `ServiceManager` itself.

```mermaid
graph TD
    subgraph "Application Startup"
        A1["1. RegisterClient"]
        A2["2. GetServiceHandle"]
        A3["3. Use Service"]
    end
    
    subgraph "ServiceManager"
        S1["registerClient()"]
        S2["getServiceHandle()"]
        SM["serviceMap"]
    end
    
    subgraph "Service Usage"
        U1["SendSyncRequest"]
        U2["sendCommandToService()"]
        U3["Service Implementation"]
    end
    
    A1 -->|"srv: command"| S1
    A2 -->|"srv: command"| S2
    S2 -->|"Lookup"| SM
    S2 -->|"Return handle"| A3
    A3 -->|"Use handle"| U1
    U1 --> U2
    U2 -->|"Dispatch"| U3
```

The `serviceMap` in the `ServiceManager` maps service names (like "fs:USER") to their corresponding handles, enabling the system to route requests to the appropriate service implementation.

Sources: [src/core/services/service_manager.cpp:97-144](), [src/core/services/service_manager.cpp:148-165]()

## Implemented Services

Panda3DS implements a wide range of 3DS system services. Each service handles different system functionalities.

| Service | Handle Name | Description | Class Implementation |
|---------|-------------|-------------|----------------------|
| File System | FS | File operations, archive management | `FSService` |
| Graphics | GPU | Graphics processing, rendering | `GPUService` |
| Application | APT | Application management, applet handling | `APTService` |
| Input | HID | User input handling | `HIDService` |
| Audio | DSP | Digital signal processing, audio playback | `DSPService` |
| Configuration | CFG | System configuration | `CFGService` |
| Network | AC | Network connectivity | `ACService` |
| NFC | NFC | Near Field Communication, amiibo support | `NFCService` |

Each service implements a `handleSyncRequest` method to process commands specific to that service.

Sources: [include/services/service_manager.hpp:56-85](), [src/core/services/service_manager.cpp:206-249]()

## Service Command Handling

When a service receives an IPC message, it examines the command header to determine which action to perform. Each service implements a `handleSyncRequest` method to process these commands.

```mermaid
flowchart TD
    Start["IPC Message Received"] --> ParseHeader["Parse Command Header"]
    ParseHeader --> Switch["Switch on Header Value"]
    
    Switch -->|"Command A"| HandleA["Handle Command A"]
    Switch -->|"Command B"| HandleB["Handle Command B"]
    Switch -->|"Command C"| HandleC["Handle Command C"]
    Switch -->|"Unknown"| Error["Report Error"]
    
    HandleA --> WriteResponse["Write Response to Memory"]
    HandleB --> WriteResponse
    HandleC --> WriteResponse
    Error --> WriteResponse
    
    WriteResponse --> End["Return Control"]
```

The IPC message format includes:
- Command header (identifies the operation)
- Command parameters
- Input/output buffers

The service processes the command and writes the response back to the message buffer in memory.

Sources: [src/core/services/service_manager.cpp:73-87](), [src/core/services/service_manager.cpp:148-165]()

## Notification System

The Service System includes a notification mechanism to alert applications of system events. This is implemented through semaphores.

```mermaid
graph TD
    subgraph "Application"
        A1["Enable Notifications"]
        A2["Receive Notification"]
    end
    
    subgraph "ServiceManager"
        S1["enableNotification()"]
        S2["receiveNotification()"]
        Sem["notificationSemaphore"]
    end
    
    subgraph "Kernel"
        K1["Create Semaphore"]
        K2["Signal Semaphore"]
    end
    
    A1 -->|"Request"| S1
    S1 -->|"Create if needed"| K1
    K1 -->|"Store"| Sem
    S1 -->|"Return handle"| A1
    
    A2 -->|"Wait"| S2
    S2 -->|"Check"| Sem
    Sem -->|"Return event"| S2
    S2 -->|"Return data"| A2
```

Services can publish notifications which applications can subscribe to and receive through this mechanism.

Sources: [src/core/services/service_manager.cpp:167-188](), [src/core/services/service_manager.cpp:190-204]()

## Service Reset

The `ServiceManager` provides a `reset` method to reset all services to their initial state. This is used when restarting emulation or loading a new application.

```mermaid
graph TD
    Reset["ServiceManager::reset()"] --> ResetAll["Reset All Services"]
    
    ResetAll --> S1["ac.reset()"]
    ResetAll --> S2["act.reset()"]
    ResetAll --> S3["am.reset()"]
    ResetAll --> Dots["..."]
    ResetAll --> Sn["y2r.reset()"]
    
    ResetAll --> ClearNotif["Clear notification semaphore"]
```

Each service implements its own `reset` method to clear state and return to initialization conditions.

Sources: [src/core/services/service_manager.cpp:17-50]()

## Logging

The Service System includes logging capabilities for debugging and analysis. Each service has its own logger defined in the `Log` namespace.

Sources: [include/logger.hpp:9-94]()

---

# Page: Service Manager

# Service Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/kernel/handles.hpp](include/kernel/handles.hpp)
- [include/logger.hpp](include/logger.hpp)
- [include/services/service_manager.hpp](include/services/service_manager.hpp)
- [src/core/services/service_manager.cpp](src/core/services/service_manager.cpp)

</details>



The Service Manager is a core component of the Panda3DS emulator responsible for handling Inter-Process Communication (IPC) between applications and system services. It serves as a central hub that routes service requests from applications to the appropriate service implementations, essentially emulating the behavior of the 3DS operating system's service manager (srv:).

This document covers the architecture and implementation of the Service Manager system. For information about specific services like the File System service, see [File System Service](#5.2).

## Service Manager Overview

The Service Manager in Panda3DS emulates the functionality of the 3DS's system service manager, which allows applications to access various system services through Inter-Process Communication (IPC). It handles service registration, discovery, and message routing.

```mermaid
graph TD
    subgraph "Application"
        App["3DS Application"]
    end
    
    subgraph "Kernel Layer"
        SVC["SVC Handler"]
        IPC["IPC System"]
    end
    
    subgraph "Service Manager System"
        SrvService["srv: Service"]
        ServiceManager["ServiceManager Class"]
        ServiceMap["Service Name to Handle Mapping"]
    end
    
    subgraph "Service Implementations"
        FSService["FS Service"]
        GPUService["GSP GPU Service"]
        APTService["APT Service"]
        DSPService["DSP Service"]
        OtherServices["Other Services..."]
    end
    
    App -->|"SendSyncRequest SVC"| SVC
    SVC -->|"Route IPC"| IPC
    IPC -->|"Forward Command"| ServiceManager
    
    ServiceManager -->|"Route to srv:"| SrvService
    ServiceManager -->|"Route to service"| ServiceImplementations
    
    SrvService -->|"Lookup"| ServiceMap
    ServiceMap -->|"Return Handle"| SrvService
    
    ServiceImplementations -->|"Execute Command"| FSService
    ServiceImplementations -->|"Execute Command"| GPUService
    ServiceImplementations -->|"Execute Command"| APTService
    ServiceImplementations -->|"Execute Command"| DSPService
    ServiceImplementations -->|"Execute Command"| OtherServices
```

Sources: [include/services/service_manager.hpp:45-117](), [src/core/services/service_manager.cpp:8-12](), [src/core/services/service_manager.cpp:97-145]()

## Service Manager Implementation

The `ServiceManager` class manages all services provided by the emulator. It contains instances of each service and routes IPC messages to the appropriate service handler.

```mermaid
classDiagram
    class ServiceManager {
        -std::span<u32, 16> regs
        -Memory& mem
        -Kernel& kernel
        -std::optional<Handle> notificationSemaphore
        -ACService ac
        -APTService apt
        -FSService fs
        -GPUService gsp_gpu
        -OtherServices ...
        +handleSyncRequest(u32 messagePointer)
        +sendCommandToService(u32 messagePointer, Handle handle)
        +reset()
    }
    
    ServiceManager --> "Many" Service : contains
    
    class Service {
        +handleSyncRequest(u32 messagePointer)
        +reset()
    }
    
    class FSService {
        +handleSyncRequest(u32 messagePointer)
        +reset()
        +initializeFilesystem()
    }
    
    class GPUService {
        +handleSyncRequest(u32 messagePointer)
        +reset()
        +requestInterrupt(GPUInterrupt type)
    }
    
    Service <|-- FSService
    Service <|-- GPUService
    Service <|-- OtherServices
```

Sources: [include/services/service_manager.hpp:45-117](), [src/core/services/service_manager.cpp:8-12]()

### ServiceManager Constructor

The `ServiceManager` constructor initializes all service objects with references to necessary system components such as memory, kernel, and GPU. This allows services to interact with these components when handling requests.

Sources: [src/core/services/service_manager.cpp:8-12]()

### Service Handles

Each service is assigned a specific handle (a numeric identifier) that is used to route IPC messages. The 3DS OS uses predefined handles for system services, which are emulated in Panda3DS through the `KernelHandles` enumeration.

| Service Name | Handle Constant | Description |
|--------------|-----------------|-------------|
| AC | KernelHandles::AC | Network-related service |
| APT | KernelHandles::APT | Application management service |
| FS | KernelHandles::FS | File system service |
| GSP::GPU | KernelHandles::GPU | GPU service |
| HID | KernelHandles::HID | Input handling service |
| DSP | KernelHandles::DSP | Audio processing service |
| ... | ... | ... |

Sources: [include/kernel/handles.hpp:6-122]()

## IPC Message Handling

When an application sends an IPC message to a service, it goes through the following process:

1. The application uses the `SendSyncRequest` system call (SVC) with a handle to the target service
2. The kernel routes this to the `ServiceManager::sendCommandToService` method
3. This method uses a switch statement to dispatch the message to the appropriate service handler
4. The service processes the message and writes the response to the message buffer

### IPC Message Structure

IPC messages in the 3DS follow a specific format defined in the [3dbrew wiki](https://www.3dbrew.org/wiki/IPC). The basic structure includes:

- A command header (first 32 bits)
- Command-specific parameters
- Descriptors for buffer transfers

The `ServiceManager` and individual services parse these messages and construct appropriate responses.

Sources: [src/core/services/service_manager.cpp:72-87]()

## srv: Service Implementation

The `ServiceManager` class implements the system service manager ("srv:") functionality directly. This includes handling special commands such as:

| Command | Method | Description |
|---------|--------|-------------|
| RegisterClient | registerClient | Registers a client with the service manager |
| EnableNotification | enableNotification | Enables notifications for service events |
| GetServiceHandle | getServiceHandle | Retrieves a handle to a specific service |
| ReceiveNotification | receiveNotification | Receives pending notifications |
| Subscribe | subscribe | Subscribes to service notifications |
| Unsubscribe | unsubscribe | Unsubscribes from service notifications |

When a service is requested by name via `GetServiceHandle`, the service manager looks up the handle in a static map and returns it to the client.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SM as "ServiceManager"
    participant Service as "Service (e.g., FS)"
    
    App->>SM: SendSyncRequest(srv:, GetServiceHandle, "fs:USER")
    SM->>SM: getServiceHandle()
    SM->>App: Return FS handle
    
    App->>SM: SendSyncRequest(FS handle, OpenFile, ...)
    SM->>Service: handleSyncRequest()
    Service->>App: Return result
```

Sources: [src/core/services/service_manager.cpp:52-70](), [src/core/services/service_manager.cpp:89-196]()

## Service Mapping

The service manager maintains a static mapping from service names (as strings) to service handles. This allows applications to request service handles by name.

```cpp
static std::map<std::string, HorizonHandle> serviceMap = {
    { "ac:u", KernelHandles::AC },
    { "ac:i", KernelHandles::AC },
    { "act:a", KernelHandles::ACT },
    // ... many more services ...
    { "y2r:u", KernelHandles::Y2R },
};
```

The service implementation is selected based on the handle in `sendCommandToService()`.

Sources: [src/core/services/service_manager.cpp:96-145](), [src/core/services/service_manager.cpp:206-249]()

## Service Reset

The `ServiceManager` provides a `reset()` method that resets all services to their initial state. This is typically called when a new application is loaded or the system is reset.

Sources: [src/core/services/service_manager.cpp:17-50]()

## Notification System

The Service Manager implements a notification system that allows services to notify clients of events. This is implemented using semaphores:

1. When a client enables notifications via `EnableNotification`, a semaphore is created if it doesn't exist
2. The semaphore handle is returned to the client
3. When a notification is raised, the semaphore is signaled
4. The client can receive notifications by waiting on the semaphore and then calling `ReceiveNotification`

Sources: [src/core/services/service_manager.cpp:167-188]()

## Adding New Services

To add a new service to the Service Manager:

1. Create a new service class implementing the required functionality
2. Add the service to the `ServiceManager` class as a member variable
3. Initialize the service in the `ServiceManager` constructor
4. Add a reset call in the `ServiceManager::reset()` method
5. Add a handler case in `sendCommandToService()`
6. Add the service name and handle to the `serviceMap`

Sources: [include/services/service_manager.hpp:45-117](), [src/core/services/service_manager.cpp:8-12](), [src/core/services/service_manager.cpp:17-50](), [src/core/services/service_manager.cpp:96-145](), [src/core/services/service_manager.cpp:206-249]()

---

# Page: File System Service

# File System Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/fs/archive_base.hpp](include/fs/archive_base.hpp)
- [include/fs/archive_ext_save_data.hpp](include/fs/archive_ext_save_data.hpp)
- [include/fs/archive_ncch.hpp](include/fs/archive_ncch.hpp)
- [include/fs/archive_save_data.hpp](include/fs/archive_save_data.hpp)
- [include/fs/archive_sdmc.hpp](include/fs/archive_sdmc.hpp)
- [include/services/fs.hpp](include/services/fs.hpp)
- [src/core/fs/archive_ext_save_data.cpp](src/core/fs/archive_ext_save_data.cpp)
- [src/core/fs/archive_ncch.cpp](src/core/fs/archive_ncch.cpp)
- [src/core/fs/archive_save_data.cpp](src/core/fs/archive_save_data.cpp)
- [src/core/fs/archive_sdmc.cpp](src/core/fs/archive_sdmc.cpp)
- [src/core/services/fs.cpp](src/core/services/fs.cpp)

</details>



The File System Service (FS) is a core component of the Panda3DS emulator responsible for emulating the 3DS's file system functionality. It implements the interface between the emulated applications and various storage locations, handling file operations, directory management, and different types of archives. This page documents the architecture and implementation of the File System Service in Panda3DS.

For information about the Service Manager that coordinates all services including this one, see [Service Manager](#5.1).

## Overview and Architecture

The File System Service provides a comprehensive abstraction of the 3DS file system to emulated applications. It translates virtual file system operations from 3DS applications into operations on the host system's file system, maintaining the structure and hierarchy expected by 3DS software.

```mermaid
classDiagram
    class FSService {
        +handleSyncRequest(u32 messagePointer)
        +initializeFilesystem()
        +reset()
        -various command handlers
    }
    
    class ArchiveBase {
        <<abstract>>
        +name(): string
        +getFreeBytes(): u64
        +createFile(path, size): HorizonResult
        +deleteFile(path): HorizonResult
        +openFile(path, perms): FileDescriptor
        +openArchive(path): Result~ArchiveBase*~
        +openDirectory(path): Result~DirectorySession~
        +readFile(file, offset, size, dataPointer): optional~u32~
    }
    
    class FileSession {
        +ArchiveBase* archive
        +FILE* fd
        +FSPath path
        +FSPath archivePath
        +bool isOpen
    }
    
    class DirectorySession {
        +ArchiveBase* archive
        +optional~path~ pathOnDisk
        +vector~DirectoryEntry~ entries
        +size_t currentEntry
        +bool isOpen
    }
    
    class ArchiveSession {
        +ArchiveBase* archive
        +FSPath path
        +bool isOpen
    }
    
    class FSPath {
        +u32 type
        +vector~u8~ binary
        +string string
        +u16string utf16_string
    }
    
    FSService --> "many" ArchiveBase: manages
    ArchiveBase <|-- SaveDataArchive
    ArchiveBase <|-- SDMCArchive
    ArchiveBase <|-- NCCHArchive
    ArchiveBase <|-- ExtSaveDataArchive
    ArchiveBase <|-- SelfNCCHArchive
    ArchiveBase <|-- SystemSaveDataArchive
    FSService --> "creates" FileSession
    FSService --> "creates" DirectorySession
    FSService --> "creates" ArchiveSession
    FSService --> "reads" FSPath
```

Sources: 
- [include/services/fs.hpp:21-104]()
- [include/fs/archive_base.hpp:171-291]()
- [include/fs/archive_base.hpp:113-165]()
- [include/fs/archive_base.hpp:67-101]()

The File System Service architecture consists of:

1. **FSService**: The main service class that handles IPC requests from applications and dispatches them to the appropriate handlers.

2. **Archive Implementations**: Different types of storage locations (archives) with specific implementations for handling operations.

3. **Sessions**: Objects representing open handles to files, directories, or archives.

4. **Path Handling**: Logic for processing and validating different path formats.

## Archives

The File System Service supports several archive types, each representing a different storage location or concept in the 3DS system.

```mermaid
graph TD
    subgraph "FS Service"
        Service["FSService"]
    end

    subgraph "Archive Types"
        ArchiveBase["ArchiveBase (Abstract)"]
        SaveData["SaveDataArchive"]
        SDMC["SDMCArchive"]
        NCCH["NCCHArchive"]
        ExtSaveData["ExtSaveDataArchive"]
        SelfNCCH["SelfNCCHArchive"]
        SystemSaveData["SystemSaveDataArchive"]
        TWLPhoto["TWLPhotoArchive"]
        TWLSound["TWLSoundArchive"]
        CardSPI["CardSPIArchive"]
    end

    subgraph "Physical Locations"
        SaveFolder["AppData/SaveData/"]
        SDMCFolder["AppData/SDMC/"]
        ROM["Game ROM Data"]
        SystemFolder["SharedFiles/SystemSaveData/"]
    end

    Service --> ArchiveBase
    ArchiveBase --> SaveData
    ArchiveBase --> SDMC
    ArchiveBase --> NCCH
    ArchiveBase --> ExtSaveData
    ArchiveBase --> SelfNCCH
    ArchiveBase --> SystemSaveData
    ArchiveBase --> TWLPhoto
    ArchiveBase --> TWLSound
    ArchiveBase --> CardSPI

    SaveData --> SaveFolder
    SDMC --> SDMCFolder
    NCCH --> ROM
    SystemSaveData --> SystemFolder
    ExtSaveData --> SDMCFolder
```

Sources:
- [include/services/fs.hpp:30-47]()
- [src/core/services/fs.cpp:86-111]()
- [src/core/services/fs.cpp:55-84]()

The key archive types include:

| Archive Type | ID | Description | Location |
|--------------|------|-------------|----------|
| SaveData | 0x4 | Game save data | AppData/SaveData/ |
| SDMC | 0x9 | SD card files | AppData/SDMC/ |
| NCCH | 0x2345678A | Game ROM data | In-memory from loaded ROM |
| ExtSaveData | 0x6 | Extended save data | AppData/SDMC or NAND |
| SharedExtSaveData | 0x7 | Shared extended save data | SharedFiles/NAND |
| SystemSaveData | 0x8 | System save data | SharedFiles/SystemSaveData |
| SelfNCCH | 0x3 | NCCH of the current process | In-memory |
| SDMCWriteOnly | 0xA | Write-only SDMC access | AppData/SDMC/ |

When the file system is initialized, the necessary directories are created on the host file system to mirror the 3DS's expected structure:

```cpp
void FSService::initializeFilesystem() {
    // Create SDMC directory
    const auto sdmcPath = IOFile::getAppData() / "SDMC"; 
    const auto nandSharedpath = IOFile::getAppData() / ".." / "SharedFiles" / "NAND";
    const auto savePath = IOFile::getAppData() / "SaveData"; // Create SaveData
    const auto formatPath = IOFile::getAppData() / "FormatInfo"; // Create folder for storing archive formatting info
    const auto systemSaveDataPath = IOFile::getAppData() / ".." / "SharedFiles" / "SystemSaveData";
    
    // Create directories if they don't exist
    // ...
}
```

Sources:
- [src/core/services/fs.cpp:50-84]()
- [include/fs/archive_base.hpp:28-49]()

## Path Handling

The File System Service handles several different path types when accessing files and directories:

```mermaid
classDiagram
    class FSPath {
        +u32 type
        +vector~u8~ binary
        +string string
        +u16string utf16_string
        +isUTF16(): bool
        +isASCII(): bool
        +isBinary(): bool
        +isEmptyType(): bool
        +isTextPath(): bool
    }

    class PathType {
        <<enumeration>>
        Invalid = 0
        Empty = 1
        Binary = 2
        ASCII = 3
        UTF16 = 4
    }

    FSPath --> PathType: uses
```

Sources:
- [include/fs/archive_base.hpp:18-26]()
- [include/fs/archive_base.hpp:67-101]()
- [src/core/services/fs.cpp:161-169]()

The File System Service implements path safety checks to prevent directory traversal attacks:

```cpp
template <u32 format>
bool isPathSafe(const FSPath& path) {
    // Check if path starts with '/'
    // Count directory levels to prevent climbing out of sandbox
    // ...
}
```

This security measure ensures that emulated applications cannot access files outside their designated areas on the host system.

Sources:
- [include/fs/archive_base.hpp:187-230]()

## File and Directory Operations

The File System Service provides implementations for various file and directory operations:

### File Operations

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant FS as "FSService"
    participant Archive as "Archive Implementation"
    participant Host as "Host File System"
    
    App->>FS: OpenFile request
    FS->>FS: Read path parameters
    FS->>Archive: openFile(path, perms)
    Archive->>Host: Open file on disk
    Host-->>Archive: File handle
    Archive-->>FS: FileDescriptor
    FS->>FS: Create FileSession
    FS-->>App: File handle
    
    App->>FS: Read/Write request
    FS->>Archive: readFile/writeFile
    Archive->>Host: Read/Write operation
    Host-->>Archive: Data/Status
    Archive-->>FS: Result
    FS-->>App: Data/Status
    
    App->>FS: CloseFile request
    FS->>Host: Close file handle
    Host-->>FS: Status
    FS-->>App: Status
```

Sources:
- [src/core/services/fs.cpp:261-294]()
- [src/core/services/fs.cpp:113-125]()
- [src/core/fs/archive_save_data.cpp:98-132]()
- [src/core/fs/archive_sdmc.cpp:74-130]()

### Directory Operations

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant FS as "FSService"
    participant Archive as "Archive Implementation"
    participant Host as "Host File System"
    
    App->>FS: OpenDirectory request
    FS->>FS: Read path parameters
    FS->>Archive: openDirectory(path)
    Archive->>Host: Open directory on disk
    Host-->>Archive: Directory info
    Archive-->>FS: DirectorySession
    FS-->>App: Directory handle
    
    App->>FS: Read directory entry
    FS->>FS: Process from DirectorySession
    FS-->>App: Directory entry data
    
    App->>FS: CreateDirectory request
    FS->>Archive: createDirectory(path)
    Archive->>Host: Create directory on disk
    Host-->>Archive: Status
    Archive-->>FS: Result
    FS-->>App: Status
```

Sources:
- [src/core/services/fs.cpp:319-345]()
- [src/core/services/fs.cpp:127-138]()
- [src/core/services/fs.cpp:296-317]()
- [src/core/fs/archive_save_data.cpp:134-157]()
- [src/core/fs/archive_sdmc.cpp:168-196]()

## Archive-Specific Implementations

Each archive type has specific implementations for file operations:

### SaveData Archive

The SaveData archive provides access to game save files. It includes special handling for formatting save data and managing save data files.

Sources:
- [include/fs/archive_save_data.hpp:1-32]()
- [src/core/fs/archive_save_data.cpp:1-214]()

### SDMC Archive

The SDMC archive provides access to files on the emulated SD card. It supports both read-write and write-only modes.

Sources:
- [include/fs/archive_sdmc.hpp:1-25]()
- [src/core/fs/archive_sdmc.cpp:1-210]()

### NCCH Archive

The NCCH archive provides access to the game ROM data, including RomFS and ExeFS.

Sources:
- [include/fs/archive_ncch.hpp:1-29]()
- [src/core/fs/archive_ncch.cpp:1-170]()

### ExtSaveData Archive

The ExtSaveData archive provides access to extended save data, which can be either on the SDMC or in NAND.

Sources:
- [include/fs/archive_ext_save_data.hpp:1-33]()
- [src/core/fs/archive_ext_save_data.cpp:1-206]()

## Service Commands

The File System Service handles a wide range of commands from 3DS applications. These commands are received via IPC messages and dispatched to the appropriate handlers in the `FSService` class.

```mermaid
flowchart TD
    subgraph "IPC Message Handling"
        Receive["Receive IPC Message"]
        ParseCommand["Parse Command ID"]
        Dispatch["Dispatch to Handler"]
        HandleResult["Handle Result"]
        SendResponse["Send Response"]
    end
    
    subgraph "Common Commands"
        Initialize["Initialize"]
        OpenFile["OpenFile"]
        OpenDirectory["OpenDirectory"]
        OpenArchive["OpenArchive"]
        CreateFile["CreateFile"]
        DeleteFile["DeleteFile"]
        CreateDirectory["CreateDirectory"]
        CloseArchive["CloseArchive"]
    end
    
    subgraph "Archive Management"
        GetFormatInfo["GetFormatInfo"]
        FormatSaveData["FormatSaveData"]
        GetFreeBytes["GetFreeBytes"]
        ControlArchive["ControlArchive"]
    end
    
    subgraph "System Queries"
        IsSdmcDetected["IsSdmcDetected"]
        IsSdmcWritable["IsSdmcWritable"]
        CardSlotIsInserted["CardSlotIsInserted"]
    end
    
    Receive --> ParseCommand
    ParseCommand --> Dispatch
    Dispatch --> HandleResult
    HandleResult --> SendResponse
    
    Dispatch --> Initialize
    Dispatch --> OpenFile
    Dispatch --> OpenDirectory
    Dispatch --> OpenArchive
    Dispatch --> CreateFile
    Dispatch --> DeleteFile
    Dispatch --> CreateDirectory
    Dispatch --> CloseArchive
    
    Dispatch --> GetFormatInfo
    Dispatch --> FormatSaveData
    Dispatch --> GetFreeBytes
    Dispatch --> ControlArchive
    
    Dispatch --> IsSdmcDetected
    Dispatch --> IsSdmcWritable
    Dispatch --> CardSlotIsInserted
```

Sources:
- [src/core/services/fs.cpp:13-47]()
- [src/core/services/fs.cpp:171-206]()

The key commands include:

| Command | Description | Handler |
|---------|-------------|---------|
| Initialize | Initialize the FS service | initialize() |
| OpenFile | Open a file | openFile() |
| OpenDirectory | Open a directory | openDirectory() |
| OpenArchive | Open an archive | openArchive() |
| CreateFile | Create a new file | createFile() |
| DeleteFile | Delete a file | deleteFile() |
| CreateDirectory | Create a directory | createDirectory() |
| GetFormatInfo | Get archive format information | getFormatInfo() |
| FormatSaveData | Format save data | formatSaveData() |
| GetFreeBytes | Get free space in an archive | getFreeBytes() |
| IsSdmcDetected | Check if SD card is present | isSdmcDetected() |
| IsSdmcWritable | Check if SD card is writable | isSdmcWritable() |

Sources:
- [src/core/services/fs.cpp:209-732]()

## Implementation Details

### File Handles and Sessions

When an application opens a file, directory, or archive, the File System Service creates a session object that tracks the state of the opened resource:

- `FileSession`: Represents an open file, storing the file descriptor and path
- `DirectorySession`: Represents an open directory, caching directory entries
- `ArchiveSession`: Represents an open archive handle

These sessions are managed by the Kernel and accessed via handles.

Sources:
- [include/fs/archive_base.hpp:113-135]()
- [src/core/services/fs.cpp:113-159]()

### File Permissions

File operations use a permission system to control access:

```cpp
struct FilePerms {
    u32 raw;
    
    FilePerms(u32 val) : raw(val) {}
    bool read() const { return (raw & 1) != 0; }
    bool write() const { return (raw & 2) != 0; }
    bool create() const { return (raw & 4) != 0; }
};
```

Sources:
- [include/fs/archive_base.hpp:103-110]()

### Archive Resources

Archives report resource information such as capacity and free space:

```cpp
struct ArchiveResource {
    u32 sectorSize;   // Size of a sector in bytes
    u32 clusterSize;  // Size of a cluster in bytes
    u32 partitionCapacityInClusters;
    u32 freeSpaceInClusters;
};
```

Sources:
- [include/fs/archive_base.hpp:293-298]()
- [src/core/services/fs.cpp:625-644]()
- [src/core/services/fs.cpp:776-793]()

## Conclusion

The File System Service is a crucial component of Panda3DS that provides emulation of the 3DS file system functionality. It manages different storage locations, handles file operations, and ensures proper isolation between different parts of the emulated system. The service's architecture allows for flexible extension with new archive types and file operations as needed.

---

# Page: GPU and DSP Services

# GPU and DSP Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/services/dsp.hpp](include/services/dsp.hpp)
- [include/services/dsp_firmware_db.hpp](include/services/dsp_firmware_db.hpp)
- [include/services/gsp_gpu.hpp](include/services/gsp_gpu.hpp)
- [src/core/services/dsp.cpp](src/core/services/dsp.cpp)
- [src/core/services/gsp_gpu.cpp](src/core/services/gsp_gpu.cpp)

</details>



This page documents the GPU and DSP services in Panda3DS, which serve as interfaces between applications and hardware components. They handle communication, resource allocation, and command execution for graphics and audio processing. For information on the actual implementation of the GPU and audio systems themselves, see [Graphics System](#4) and [Audio System](#6).

## Overview

The GPU and DSP services are part of the 3DS operating system's service framework. They provide a standardized way for applications to interact with the graphics processing unit and digital signal processor hardware. In Panda3DS, these services are implemented as part of the service system, responding to IPC (Inter-Process Communication) requests from applications.

```mermaid
graph TD
    subgraph "Application"
        App["Application Code"]
    end

    subgraph "HOS Services"
        ServiceManager["Service Manager"]
        GSP_GPU["GSP::GPU Service"]
        DSP_Service["DSP Service"]
    end

    subgraph "Hardware Components"
        GPU["GPU (PICA200)"]
        DSP["DSP Core"]
    end

    App -->|"IPC (SendSyncRequest)"| ServiceManager
    ServiceManager -->|"Route Request"| GSP_GPU
    ServiceManager -->|"Route Request"| DSP_Service
    GSP_GPU -->|"Execute Commands"| GPU
    DSP_Service -->|"Execute Commands"| DSP
```

Sources: [include/services/gsp_gpu.hpp](), [include/services/dsp.hpp]()

## GPU Service (GSP::GPU)

The GSP::GPU service provides an interface for applications to interact with the GPU hardware. It's responsible for processing various graphics-related commands, managing framebuffers, and handling GPU interrupts.

### Command Processing

The GPU service handles two types of commands:
1. **Service Commands**: Direct IPC commands processed by the service
2. **Command Buffer Commands**: Commands written to shared memory and processed in batches

#### Service Commands

Service commands are sent via IPC and processed directly by the `handleSyncRequest` method in the GPU service. Each command has a unique command ID and associated parameters.

```mermaid
graph TD
    subgraph "Application"
        App["Application"]
    end

    subgraph "GPU Service"
        HandleRequest["handleSyncRequest()"]
        
        subgraph "Command Handlers"
            ReadHwRegs["readHwRegs()"]
            WriteHwRegs["writeHwRegs()"]
            WriteHwRegsWithMask["writeHwRegsWithMask()"]
            TriggerCmdReqQueue["triggerCmdReqQueue()"]
            SetBufferSwap["setBufferSwap()"]
            AcquireRight["acquireRight()"]
            ReleaseRight["releaseRight()"]
            RegisterIRQ["registerInterruptRelayQueue()"]
            OtherHandlers["Other Command Handlers..."]
        end
    end

    App -->|"SendSyncRequest"| HandleRequest
    HandleRequest -->|"ServiceCommands::ReadHwRegs"| ReadHwRegs
    HandleRequest -->|"ServiceCommands::WriteHwRegs"| WriteHwRegs
    HandleRequest -->|"ServiceCommands::WriteHwRegsWithMask"| WriteHwRegsWithMask
    HandleRequest -->|"ServiceCommands::TriggerCmdReqQueue"| TriggerCmdReqQueue
    HandleRequest -->|"ServiceCommands::SetBufferSwap"| SetBufferSwap
    HandleRequest -->|"ServiceCommands::AcquireRight"| AcquireRight
    HandleRequest -->|"ServiceCommands::ReleaseRight"| ReleaseRight
    HandleRequest -->|"ServiceCommands::RegisterInterruptRelayQueue"| RegisterIRQ
    HandleRequest -->|"Other Command IDs"| OtherHandlers
```

Sources: [src/core/services/gsp_gpu.cpp:8-27](), [src/core/services/gsp_gpu.cpp:49-71]()

The most common service commands include:

| Command | Purpose |
|---------|---------|
| `ReadHwRegs` | Read GPU hardware registers |
| `WriteHwRegs` | Write to GPU hardware registers |
| `WriteHwRegsWithMask` | Write to GPU registers using a mask |
| `AcquireRight` | Acquire privileged access to GPU |
| `ReleaseRight` | Release privileged access |
| `RegisterInterruptRelayQueue` | Set up interrupts and shared memory |
| `TriggerCmdReqQueue` | Process commands in shared memory |
| `SetBufferSwap` | Configure framebuffer settings |

Sources: [src/core/services/gsp_gpu.cpp:73-102](), [src/core/services/gsp_gpu.cpp:162-271]()

#### Command Buffer Processing

Applications can also submit batches of commands via a shared memory buffer. These commands are processed when the application calls `TriggerCmdReqQueue`.

```mermaid
graph TD
    subgraph "Application"
        App["Application"]
        SharedMem["Shared Memory"]
    end

    subgraph "GPU Service"
        TriggerReq["triggerCmdReqQueue()"]
        ProcessCmd["processCommandBuffer()"]
        
        subgraph "Command Handlers"
            ProcessCmdList["processCommandList()"]
            MemFill["memoryFill()"]
            DisplayTransfer["triggerDisplayTransfer()"]
            DMARequest["triggerDMARequest()"]
            TextureCopy["triggerTextureCopy()"]
            FlushCache["flushCacheRegions()"]
        end
    end

    subgraph "GPU Hardware"
        GPU["PICA200 GPU"]
    end

    App -->|"1. Write Commands"| SharedMem
    App -->|"2. Call TriggerCmdReqQueue"| TriggerReq
    TriggerReq -->|"3. Process Commands"| ProcessCmd
    ProcessCmd -->|"GXCommands::ProcessCommandList"| ProcessCmdList
    ProcessCmd -->|"GXCommands::MemoryFill"| MemFill
    ProcessCmd -->|"GXCommands::TriggerDisplayTransfer"| DisplayTransfer
    ProcessCmd -->|"GXCommands::TriggerDMARequest"| DMARequest
    ProcessCmd -->|"GXCommands::TriggerTextureCopy"| TextureCopy
    ProcessCmd -->|"GXCommands::FlushCacheRegions"| FlushCache
    
    ProcessCmdList -->|"Execute GPU Commands"| GPU
    MemFill -->|"Clear Buffer"| GPU
    DisplayTransfer -->|"Transfer Display Data"| GPU
    DMARequest -->|"DMA Operation"| GPU
    TextureCopy -->|"Copy Texture Data"| GPU
```

Sources: [src/core/services/gsp_gpu.cpp:30-40](), [src/core/services/gsp_gpu.cpp:353-382](), [src/core/services/gsp_gpu.cpp:482-509]()

### Interrupt Mechanism

The GPU service also manages interrupts to notify applications when certain operations complete. Applications register an event handle to receive these notifications.

Common interrupt types include:
- `PSC0`: Memory fill completed
- `VBlank0/VBlank1`: Vertical blank interrupts
- `PPF`: Display transfer finished
- `P3D`: Command list processing finished
- `DMA`: DMA transfer completed

Sources: [include/services/gsp_gpu.hpp:12-20](), [src/core/services/gsp_gpu.cpp:130-161]()

### Framebuffer Management

The GPU service manages framebuffer configuration through the `setBufferSwap` command. This allows applications to configure display output for both screens.

```mermaid
graph TD
    subgraph "Application"
        App["Application"]
    end

    subgraph "GPU Service"
        SetBufferSwap["setBufferSwap()"]
        SetBufferSwapImpl["setBufferSwapImpl()"]
    end

    subgraph "Shared Memory"
        FramebufferUpdate["FramebufferUpdate Struct"]
        FramebufferInfo["FramebufferInfo Array"]
    end

    subgraph "Hardware Registers"
        FBConfig["Framebuffer Config Registers"]
        FBAddr["Framebuffer Address Registers"]
        FBStride["Framebuffer Stride Registers"]
    end

    App -->|"SetBufferSwap Command"| SetBufferSwap
    SetBufferSwap -->|"Call implementation"| SetBufferSwapImpl
    SetBufferSwapImpl -->|"Update"| FBConfig
    SetBufferSwapImpl -->|"Update"| FBAddr
    SetBufferSwapImpl -->|"Update"| FBStride
    
    SetBufferSwap -.->|"On VBlank"| FramebufferUpdate
    FramebufferUpdate -->|"Contains"| FramebufferInfo
```

Sources: [src/core/services/gsp_gpu.cpp:328-344](), [src/core/services/gsp_gpu.cpp:458-480](), [include/services/gsp_gpu.hpp:46-64]()

## DSP Service

The DSP service provides an interface for applications to interact with the digital signal processor, primarily used for audio processing.

### Architecture and Command Flow

```mermaid
graph TD
    subgraph "Application"
        App["Application"]
    end

    subgraph "DSP Service"
        HandleRequest["handleSyncRequest()"]
        
        subgraph "Command Handlers"
            LoadComponent["loadComponent()"]
            WriteProcessPipe["writeProcessPipe()"]
            ReadPipeIfPossible["readPipeIfPossible()"]
            RecvData["recvData()"]
            SetSemaphore["setSemaphore()"]
            RegisterEvents["registerInterruptEvents()"]
            OtherHandlers["Other Command Handlers..."]
        end
    end

    subgraph "DSP Core"
        DSPCore["Audio::DSPCore"]
        FirmwareDB["DSP Firmware Database"]
    end

    App -->|"SendSyncRequest"| HandleRequest
    HandleRequest -->|"DSPCommands::LoadComponent"| LoadComponent
    HandleRequest -->|"DSPCommands::WriteProcessPipe"| WriteProcessPipe
    HandleRequest -->|"DSPCommands::ReadPipeIfPossible"| ReadPipeIfPossible
    HandleRequest -->|"DSPCommands::RecvData"| RecvData
    HandleRequest -->|"DSPCommands::SetSemaphore"| SetSemaphore
    HandleRequest -->|"DSPCommands::RegisterInterruptEvents"| RegisterEvents
    HandleRequest -->|"Other Command IDs"| OtherHandlers
    
    LoadComponent -->|"Load firmware"| DSPCore
    LoadComponent -.->|"Check against"| FirmwareDB
    WriteProcessPipe -->|"Write to pipe"| DSPCore
    ReadPipeIfPossible -->|"Read from pipe"| DSPCore
    RecvData -->|"Read register"| DSPCore
    SetSemaphore -->|"Set semaphore"| DSPCore
```

Sources: [src/core/services/dsp.cpp:16-33](), [src/core/services/dsp.cpp:59-78]()

### Key Components

#### Firmware Loading

The DSP service loads firmware components into the DSP core. Panda3DS includes a database of known DSP firmware hashes to identify and support different firmware versions.

```mermaid
graph LR
    subgraph "DSP Service"
        LoadComponent["loadComponent()"]
        StoreComponent["loadedComponent vector"]
        PrintInfo["printFirmwareInfo()"]
    end

    subgraph "DSP Core"
        DSPCore["Audio::DSPCore"]
    end

    subgraph "Firmware Database"
        DB["firmwareDB"]
        Entries["FirmwareInfo entries"]
    end

    LoadComponent -->|"Store firmware"| StoreComponent
    LoadComponent -->|"Pass to DSP core"| DSPCore
    StoreComponent -.->|"Analyze"| PrintInfo
    PrintInfo -->|"Compare hash with"| DB
    DB -->|"Contains"| Entries
```

Sources: [src/core/services/dsp.cpp:91-115](), [include/services/dsp_firmware_db.hpp:8-75]()

#### Communication Mechanism

The DSP service provides several ways for applications to communicate with the DSP:

1. **Pipes**: For sending data between the application and DSP
2. **Registers**: For simple data exchange
3. **Semaphores**: For synchronization

Sources: [src/core/services/dsp.cpp:124-163](), [src/core/services/dsp.cpp:233-262]()

#### Event and Interrupt Handling

The DSP service manages several types of events:

1. **Semaphore events**: Triggered when semaphore values change
2. **Interrupt events**: For DSP interrupts (interrupt0, interrupt1)
3. **Pipe events**: Signaled when data is available in specific pipes

Applications register event handles with the DSP service to receive notifications.

```mermaid
graph TD
    subgraph "DSP Service"
        RegEvents["registerInterruptEvents()"]
        GetEventRef["getEventRef()"]
        TriggerPipe["triggerPipeEvent()"]
        TriggerSem["triggerSemaphoreEvent()"]
        TriggerInt0["triggerInterrupt0()"]
        TriggerInt1["triggerInterrupt1()"]
        
        subgraph "Event Storage"
            SemaphoreEvent["semaphoreEvent"]
            Interrupt0["interrupt0"]
            Interrupt1["interrupt1"]
            PipeEvents["pipeEvents[]"]
        end
    end

    subgraph "Kernel"
        SignalEvent["kernel.signalEvent()"]
    end

    subgraph "Application"
        AppEvent["Application Event Handler"]
    end

    RegEvents -->|"Store event handle"| GetEventRef
    GetEventRef -->|"Store in appropriate event"| SemaphoreEvent
    GetEventRef -->|"Store in appropriate event"| Interrupt0
    GetEventRef -->|"Store in appropriate event"| Interrupt1
    GetEventRef -->|"Store in appropriate event"| PipeEvents
    
    TriggerPipe -->|"Signal pipe event"| SignalEvent
    TriggerSem -->|"Signal semaphore event"| SignalEvent
    TriggerInt0 -->|"Signal interrupt0 event"| SignalEvent
    TriggerInt1 -->|"Signal interrupt1 event"| SignalEvent
    
    SignalEvent -->|"Notify"| AppEvent
```

Sources: [src/core/services/dsp.cpp:165-208](), [src/core/services/dsp.cpp:287-330](), [include/services/dsp.hpp:32-38]()

## Integration with Emulator Components

Both the GPU and DSP services are integrated into the overall emulator structure, with connections to the memory system, kernel, and hardware emulation components.

```mermaid
graph TD
    subgraph "Service Manager"
        GPUService["GPUService"]
        DSPService["DSPService"]
    end

    subgraph "Core Emulation"
        Memory["Memory"]
        Kernel["Kernel"]
        GPU["GPU"]
        DSPCore["Audio::DSPCore"]
    end

    subgraph "Hardware Access"
        GPURegs["GPU Registers"]
        ShaderUnit["Shader Unit"]
        DSPRegs["DSP Registers"]
        DSPMemory["DSP Memory"]
    end

    GPUService -->|"Read/Write"| Memory
    GPUService -->|"Register Events"| Kernel
    GPUService -->|"Execute Commands"| GPU
    
    DSPService -->|"Read/Write"| Memory
    DSPService -->|"Register Events"| Kernel
    DSPService -->|"Execute Commands"| DSPCore
    
    GPU -->|"Access"| GPURegs
    GPU -->|"Use"| ShaderUnit
    DSPCore -->|"Access"| DSPRegs
    DSPCore -->|"Access"| DSPMemory
```

Sources: [include/services/gsp_gpu.hpp:25-35](), [include/services/dsp.hpp:17-25]()

## Memory Address Translation

Both services implement functions to translate between virtual and physical memory addresses when accessing hardware resources.

For the GPU service, this is handled by the `VaddrToPaddr` function, which translates application virtual addresses to physical addresses that the GPU can understand.

For the DSP service, the `convertProcessAddressFromDspDram` function handles translation between DSP memory space and application memory space.

Sources: [src/core/services/gsp_gpu.cpp:384-404](), [src/core/services/dsp.cpp:81-89]()

## Summary

The GPU and DSP services form a critical part of the Panda3DS emulator, facilitating communication between applications and hardware components. They handle command processing, resource management, memory translation, and event notification, effectively emulating the behavior of the actual 3DS system services.

---

# Page: APT Service and Applets

# APT Service and Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/applets/applet.hpp](include/applets/applet.hpp)
- [include/applets/applet_manager.hpp](include/applets/applet_manager.hpp)
- [include/applets/error_applet.hpp](include/applets/error_applet.hpp)
- [include/applets/mii_selector.hpp](include/applets/mii_selector.hpp)
- [include/applets/software_keyboard.hpp](include/applets/software_keyboard.hpp)
- [include/services/apt.hpp](include/services/apt.hpp)
- [src/core/applets/applet.cpp](src/core/applets/applet.cpp)
- [src/core/applets/applet_manager.cpp](src/core/applets/applet_manager.cpp)
- [src/core/applets/error_applet.cpp](src/core/applets/error_applet.cpp)
- [src/core/applets/mii_selector.cpp](src/core/applets/mii_selector.cpp)
- [src/core/applets/software_keyboard.cpp](src/core/applets/software_keyboard.cpp)
- [src/core/services/apt.cpp](src/core/services/apt.cpp)

</details>



## Overview

The APT (Application) service is one of the core services in the Nintendo 3DS operating system. It manages application lifecycles, handles communication between applications and system applets, and provides various system-level capabilities. This document covers the implementation of the APT service and applet system in Panda3DS.

Sources: [include/services/apt.hpp:9-109](), [src/core/services/apt.cpp:8-33]()

## APT Service Architecture

The APT service in Panda3DS is implemented through the `APTService` class, which handles various application-related commands sent from games via the IPC (Inter-Process Communication) system.

```mermaid
classDiagram
    class APTService {
        -Memory& mem
        -Kernel& kernel
        -AppletManager appletManager
        -std::optional~Handle~ lockHandle
        -std::optional~Handle~ notificationEvent
        -std::optional~Handle~ resumeEvent
        -ConsoleModel model
        -u32 cpuTimeLimit
        +void handleSyncRequest(u32 messagePointer)
        +void reset()
        ... command handlers ...
    }
    
    class AppletManager {
        -MiiSelectorApplet miiSelector
        -SoftwareKeyboardApplet swkbd
        -ErrorApplet error
        -std::optional~Parameter~ nextParameter
        +AppletBase* getApplet(u32 id)
        +Parameter receiveParameter()
        +Parameter glanceParameter()
        +void reset()
    }
    
    APTService *-- AppletManager : contains
```

The APT service receives IPC requests through its `handleSyncRequest` method, which processes the command and dispatches it to the appropriate handler based on the command ID.

Sources: [include/services/apt.hpp:44-109](), [src/core/services/apt.cpp:36-79]()

### Key Commands

The APT service implements numerous commands that applications can call. Some of the most important ones include:

| Command | ID | Description |
|---------|----------|-------------|
| GetLockHandle | 0x00010040 | Gets a mutex handle for application synchronization |
| Initialize | 0x00020080 | Initializes the APT service and creates notification/resume events |
| SendParameter | 0x000C0104 | Sends parameters from one application to another or to an applet |
| ReceiveParameter | 0x000D0080 | Receives parameters sent from another application or applet |
| GlanceParameter | 0x000E0080 | Views parameters without removing them from the queue |
| StartLibraryApplet | 0x001E0084 | Starts a library applet (e.g., Software Keyboard) |
| GetSharedFont | 0x00440000 | Gets the system shared font |
| CheckNew3DS | 0x01020000 | Checks if running on a New 3DS model |

Sources: [src/core/services/apt.cpp:8-33](), [src/core/services/apt.cpp:48-79]()

### Events and Signaling

The APT service uses events to communicate state changes to applications:

1. **Notification Event**: Used to notify applications of system events like home button presses
2. **Resume Event**: Signaled when an application should resume execution

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant APT as "APT Service"
    participant Kernel as "Kernel"
    
    App->>APT: Initialize()
    APT->>Kernel: makeEvent(ResetType::OneShot) for notification
    APT->>Kernel: makeEvent(ResetType::OneShot) for resume
    Kernel-->>APT: Return event handles
    APT->>Kernel: signalEvent(resumeEvent) // Signal on startup
    APT-->>App: Return event handles
    
    Note over App,APT: Later when an applet completes...
    App->>APT: StartLibraryApplet()
    APT->>Applet: start()
    Applet-->>APT: Return result
    APT->>Kernel: signalEvent(resumeEvent)
    APT-->>App: Return result
```

Sources: [src/core/services/apt.cpp:180-201](), [src/core/services/apt.cpp:203-218]()

## Applet System

Applets are small system applications that provide specific functionality to regular applications. Examples include the software keyboard for text input and the Mii selector for choosing Mii characters.

### Applet Architecture

```mermaid
classDiagram
    class AppletBase {
        <<abstract>>
        #Memory& mem
        #std::optional~Parameter~& nextParameter
        +virtual const char* name() = 0
        +virtual Result start(...) = 0
        +virtual Result receiveParameter(...) = 0
        +virtual void reset() = 0
    }
    
    class SoftwareKeyboardApplet {
        +SoftwareKeyboardConfig config
        +const char* name()
        +Result start(...)
        +Result receiveParameter(...)
        +void reset()
        +void closeKeyboard(u32 appID)
    }
    
    class MiiSelectorApplet {
        +MiiConfig config
        +MiiResult output
        +const char* name()
        +Result start(...)
        +Result receiveParameter(...)
        +void reset()
        +MiiResult getDefaultMii()
    }
    
    class ErrorApplet {
        +const char* name()
        +Result start(...)
        +Result receiveParameter(...)
        +void reset()
    }
    
    AppletBase <|-- SoftwareKeyboardApplet
    AppletBase <|-- MiiSelectorApplet
    AppletBase <|-- ErrorApplet
```

The `AppletBase` class defines the interface that all applets must implement. The emulator currently implements three applets:

1. **Software Keyboard**: For text input
2. **Mii Selector**: For choosing Mii characters
3. **Error Applet**: For displaying error messages and EULA agreements

Sources: [include/applets/applet.hpp:10-94](), [include/applets/applet_manager.hpp:1-26]()

### Parameter Passing

Applets communicate with applications through parameters, which are encapsulated in the `Parameter` structure:

```mermaid
classDiagram
    class Parameter {
        +u32 senderID
        +u32 destID
        +u32 signal
        +u32 object
        +std::vector~u8~ data
    }
```

A parameter contains:
- `senderID`: ID of the application or applet sending the parameter
- `destID`: ID of the intended recipient
- `signal`: Type of signal or command being sent (e.g., request, response, exit)
- `object`: Optional handle to shared memory or other object
- `data`: Vector of bytes containing parameter-specific data

Sources: [include/applets/applet.hpp:48-77]()

### Applet Manager

The `AppletManager` class manages the applet instances and parameter passing:

```
AppletManager
├── MiiSelectorApplet
├── SoftwareKeyboardApplet
├── ErrorApplet
└── nextParameter (optional Parameter)
```

Key methods:
- `getApplet(u32 id)`: Returns a pointer to the appropriate applet instance based on the ID
- `receiveParameter()`: Returns and clears the next pending parameter
- `glanceParameter()`: Returns the next pending parameter without clearing it

Sources: [src/core/applets/applet_manager.cpp:1-61](), [include/applets/applet_manager.hpp:1-26]()

## Applet Lifecycle

The typical lifecycle of an applet includes:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant APT as "APT Service"
    participant Manager as "AppletManager"
    participant Applet as "Applet"
    
    App->>APT: Initialize()
    
    App->>APT: PreloadLibraryApplet(appID)
    APT-->>App: Success
    
    App->>APT: PrepareToStartLibraryApplet(appID)
    APT-->>App: Success
    
    App->>APT: StartLibraryApplet(appID, bufferSize, parameters, buffer)
    APT->>Manager: getApplet(appID)
    Manager-->>APT: Return applet reference
    APT->>Applet: start(sharedMem, data, appID)
    Applet->>Applet: Process input, store result in nextParameter
    Applet-->>APT: Return success
    APT->>Kernel: signalEvent(resumeEvent)
    APT-->>App: Return success
    
    App->>APT: ReceiveParameter()
    APT->>Manager: receiveParameter()
    Manager->>Manager: Extract stored parameter
    Manager-->>APT: Return parameter
    APT-->>App: Return parameter data
```

Sources: [src/core/services/apt.cpp:128-175](), [src/core/services/apt.cpp:251-292](), [src/core/services/apt.cpp:294-320]()

## Implemented Applets

### Software Keyboard

The Software Keyboard applet provides text input functionality. When started, it:
1. Receives configuration from the application
2. Simulates user input (currently returns a fixed string "Pand")
3. Returns the entered text and result code

```mermaid
classDiagram
    class SoftwareKeyboardApplet {
        +SoftwareKeyboardConfig config
        +const char* name()
        +Result start(sharedMem, parameters, appID)
        +Result receiveParameter(parameter)
        +void reset()
        +void closeKeyboard(appID)
    }
    
    class SoftwareKeyboardConfig {
        +SoftwareKeyboardType type
        +SoftwareKeyboardButtonConfig numButtonsM1
        +SoftwareKeyboardValidInput validInput
        +SoftwareKeyboardPasswordMode passwordMode
        +buttonText[]
        +hintText[]
        +textOffset
        +textLength
        +returnCode
        ... additional configuration ...
    }
    
    SoftwareKeyboardApplet *-- SoftwareKeyboardConfig
```

Sources: [include/applets/software_keyboard.hpp:6-162](), [src/core/applets/software_keyboard.cpp:1-93]()

### Mii Selector

The Mii Selector applet allows users to select a Mii character. In the current implementation:
1. It returns a default Mii (currently hardcoded)
2. The default Mii is named "Panda3DS"

```mermaid
classDiagram
    class MiiSelectorApplet {
        +MiiConfig config
        +MiiResult output
        +const char* name()
        +Result start(sharedMem, parameters, appID)
        +Result receiveParameter(parameter)
        +void reset()
        +MiiResult getDefaultMii()
    }
    
    class MiiConfig {
        +enableCancelButton
        +enableGuestMii
        +title[]
        +showGuestMiis
        +initiallySelectedIndex
        ... additional configuration ...
    }
    
    class MiiResult {
        +returnCode
        +isGuestMiiSelected
        +selectedGuestMiiIndex
        +selectedMiiData
        +miiChecksum
        +guestMiiName[]
    }
    
    MiiSelectorApplet *-- MiiConfig
    MiiSelectorApplet *-- MiiResult
```

Sources: [include/applets/mii_selector.hpp:1-83](), [src/core/applets/mii_selector.cpp:1-86]()

### Error Applet

The Error Applet displays system errors and EULA agreements. The current implementation is minimal and simply returns success.

Sources: [include/applets/error_applet.hpp:1-15](), [src/core/applets/error_applet.cpp:1-32]()

## APT Service Additional Features

### Hardware Detection

The APT service provides commands to check hardware capabilities:

- `CheckNew3DS`: Checks if the emulator is configured to emulate a New 3DS model
- `GetApplicationCpuTimeLimit`: Gets the CPU time limit percentage (between 5% and 89%)
- `SetApplicationCpuTimeLimit`: Sets the CPU time limit percentage

Sources: [src/core/services/apt.cpp:177-190](), [src/core/services/apt.cpp:357-379]()

### Shared Resources

The APT service also manages access to shared system resources:

- `GetSharedFont`: Provides access to the system shared font
- `GetLockHandle`: Provides a mutex handle for synchronization

Sources: [src/core/services/apt.cpp:228-242](), [src/core/services/apt.cpp:391-399]()

## Implementation Status

The current implementation of the APT service and applets in Panda3DS is functional but not yet complete:

- Most common APT commands are implemented
- Basic applet functionality is in place
- More complex applet features (like full keyboard input) are still being developed

The implementation prioritizes compatibility with commercial games while continuing to expand functionality.

Sources: [src/core/services/apt.cpp:48-79](), [src/core/applets/software_keyboard.cpp:34-78](), [src/core/applets/mii_selector.cpp:11-34]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/audio/aac_decoder.hpp](include/audio/aac_decoder.hpp)
- [include/audio/dsp_shared_mem.hpp](include/audio/dsp_shared_mem.hpp)
- [include/audio/dsp_simd.hpp](include/audio/dsp_simd.hpp)
- [include/audio/hle_core.hpp](include/audio/hle_core.hpp)
- [include/services/dsp.hpp](include/services/dsp.hpp)
- [include/services/dsp_firmware_db.hpp](include/services/dsp_firmware_db.hpp)
- [include/services/gsp_gpu.hpp](include/services/gsp_gpu.hpp)
- [src/core/audio/aac_decoder.cpp](src/core/audio/aac_decoder.cpp)
- [src/core/audio/hle_core.cpp](src/core/audio/hle_core.cpp)
- [src/core/services/dsp.cpp](src/core/services/dsp.cpp)
- [src/core/services/gsp_gpu.cpp](src/core/services/gsp_gpu.cpp)

</details>



This document describes the audio emulation system in Panda3DS. It covers the high-level Digital Signal Processor (DSP) emulation, audio processing pipeline, and service interfaces used to produce sound output. For information about the AAC decoding subsystem specifically, see [AAC Decoding](#6.2).

## Overview

The Nintendo 3DS uses a dedicated DSP (Digital Signal Processor) for audio processing. Panda3DS implements a high-level emulation (HLE) of this DSP to generate and process audio. The audio system consists of:

1. A DSP core emulation layer that processes and mixes audio
2. A shared memory interface between the ARM11 CPU and DSP
3. Service interfaces for applications to communicate with the DSP
4. Audio decoding and mixing components for different audio formats
5. SIMD-optimized processing for performance

```mermaid
graph TD
    subgraph "Application Layer"
        App["3DS Application"]
    end

    subgraph "Service Layer"
        DSPService["DSP::DSP Service"]
        GPUService["GSP::GPU Service"]
    end

    subgraph "DSP Emulation"
        HLE_DSP["Audio::HLE_DSP"]
        SharedMem["Audio::HLE::SharedMemory"]
        AAC["Audio::AAC::Decoder"]
        SampleBuffer["Audio Sample Buffer"]
    end

    subgraph "Host Audio"
        AudioDevice["Audio Device Interface"]
    end

    App --> |"SVC SendSyncRequest"| DSPService
    App --> |"SVC SendSyncRequest"| GPUService
    DSPService --> |"Commands"| HLE_DSP
    GPUService --> |"VSync Events"| HLE_DSP
    HLE_DSP <--> |"Read/Write"| SharedMem
    HLE_DSP --> |"Push Samples"| SampleBuffer
    HLE_DSP --> |"Decode AAC"| AAC
    SampleBuffer --> AudioDevice
```

Sources: [include/audio/hle_core.hpp](), [src/core/services/dsp.cpp](), [src/core/audio/hle_core.cpp]()

## DSP Emulation Architecture

The DSP emulation in Panda3DS is based on a HLE approach, with the `Audio::HLE_DSP` class as the central component. Instead of emulating the DSP at the instruction level, it implements the high-level functionality of the DSP, including audio decoding, mixing, and processing.

```mermaid
classDiagram
    class DSPCore {
        <<abstract>>
        +reset()
        +runAudioFrame()
        +recvData()
        +writeProcessPipe()
        +readPipe()
        +loadComponent()
        +unloadComponent()
    }
    
    class HLE_DSP {
        -DSPState dspState
        -std::array~Source, 24~ sources
        -std::array~std::vector~u8~, 8~ pipeData
        -DSPMixer mixer
        -std::unique_ptr~AAC::Decoder~ aacDecoder
        -DspMemory dspRam
        +reset()
        +runAudioFrame()
        +generateFrame()
        +outputFrame()
        -decodeBuffer()
        -decodePCM8()
        -decodePCM16()
        -decodeADPCM()
        -handleAACRequest()
    }
    
    class DSPService {
        -DSPCore* dsp
        -std::vector~u8~ loadedComponent
        -std::optional~Handle~ semaphoreEvent
        -std::optional~Handle~ interrupt0
        -std::optional~Handle~ interrupt1
        -std::array~DSPEvent, 8~ pipeEvents
        +handleSyncRequest()
        +recvData()
        +writeProcessPipe()
        +loadComponent()
        +readPipeIfPossible()
        +triggerPipeEvent()
    }
    
    class Source {
        +SampleBuffer currentSamples
        +BufferQueue buffers
        +StereoFrame~s16~ currentFrame
        +SampleFormat sampleFormat
        +SourceType sourceType
        +InterpolationMode interpolationMode
        +bool enabled
        +u32 samplePosition
        +float rateMultiplier
        +reset()
        +pushBuffer()
        +popBuffer()
    }

    DSPCore <|-- HLE_DSP
    DSPService --> DSPCore : uses
    HLE_DSP *-- Source : contains
```

Sources: [include/audio/hle_core.hpp:112-226](), [include/audio/dsp_core.hpp](), [include/services/dsp.hpp:16-94]()

## Shared Memory Structure

Communication between the ARM11 CPU and DSP is facilitated through shared memory regions. This memory is divided into two regions that are alternately used for reading and writing (double-buffering technique).

The shared memory contains various data structures used for audio configuration and processing:

```mermaid
graph TD
    subgraph "DSP Shared Memory"
        SharedMemory["Audio::HLE::SharedMemory"]
        
        subgraph "Source Configuration"
            SourceConfigs["sourceConfigurations [24]"]
            ADPCMCoeffs["adpcmCoefficients [24]"]
        end
        
        subgraph "Status Tracking"
            SourceStatus["sourceStatuses [24]"]
            DSPStatus["dspStatus"]
        end
        
        subgraph "Mixing Data"
            FinalSamples["finalSamples"]
            IntermediateMix["intermediateMixSamples"]
        end
        
        DSPConfig["dspConfiguration"]
        FrameCounter["frameCounter"]
    end
    
    SourceConfigs --> DSPConfig
    SourceConfigs --> ADPCMCoeffs
    SourceConfigs --> SourceStatus
    DSPConfig --> IntermediateMix
    IntermediateMix --> FinalSamples
    FinalSamples --> DSPStatus
```

Each region is 0x8000 bytes in size. The DSP alternates between reading one region while the application writes to the other. The frame counter at the end of each region is used to determine which region is currently active.

Key structures in shared memory:

| Structure | Purpose |
|-----------|---------|
| sourceConfigurations | Configuration for up to 24 audio sources |
| sourceStatuses | Status info for each audio source |
| adpcmCoefficients | ADPCM coefficients for audio decoding |
| dspConfiguration | Overall DSP configuration (volume, mixing, etc.) |
| finalSamples | Final mixed audio output samples |
| intermediateMixSamples | Intermediate mixing buffers |
| frameCounter | Counter used for region synchronization |

Sources: [include/audio/dsp_shared_mem.hpp:16-532](), [src/core/audio/hle_core.cpp:157-173]()

## Audio Processing Pipeline

The audio processing pipeline in Panda3DS handles multiple audio sources, decodes them into PCM samples, applies interpolation, and mixes them to produce the final audio output.

```mermaid
flowchart TD
    Start["runAudioFrame()" ] --> AudioPipe["Signal Audio Pipe Event"]
    AudioPipe --> OutputFrame["outputFrame()"]
    OutputFrame --> GenerateFrame["generateFrame()"]
    
    subgraph "For each source"
        GenerateFrame --> CheckSourceEnabled{"Source Enabled?"}
        CheckSourceEnabled -->|"Yes"| GenerateSourceFrame["generateFrame(source)"]
        GenerateSourceFrame --> CheckBuffer{"Has Samples?"}
        CheckBuffer -->|"No"| DecodeBuffer["decodeBuffer()"]
        CheckBuffer -->|"Yes"| Interpolate["Apply Interpolation"]
        DecodeBuffer --> Interpolate
        Interpolate --> Mix["Mix Into Intermediate"]
    end
    
    Mix --> PerformMix["performMix()"]
    PerformMix --> Push["Push to Audio Device"]
```

The audio frame generation process:

1. The `runAudioFrame` method is called periodically by the scheduler
2. The DSP signals audio pipe events to notify applications
3. For each audio source:
   - Check if the source is enabled
   - Decode buffer data if no samples are available
   - Apply interpolation based on the source's configuration
   - Mix the source output into intermediate mix buffers
4. Perform final mixing to produce stereo output
5. Push the samples to the audio device output buffer

Sources: [src/core/audio/hle_core.cpp:105-223](), [src/core/audio/hle_core.cpp:488-541]()

## Audio Formats and Decoding

Panda3DS supports multiple audio formats used by 3DS games:

| Format | Description | Decoding Method |
|--------|-------------|----------------|
| PCM8   | 8-bit PCM   | `decodePCM8()` |
| PCM16  | 16-bit PCM  | `decodePCM16()` |
| ADPCM  | Adaptive Differential PCM | `decodeADPCM()` |
| AAC    | Advanced Audio Coding | Via `AAC::Decoder` |

The decoding process converts these formats into raw PCM samples for processing. ADPCM decoding is particularly complex, as it uses a prediction mechanism with coefficients to reconstruct the audio signal.

```mermaid
flowchart TD
    Buffer["Source::Buffer"] --> CheckFormat{"Format?"}
    CheckFormat -->|"PCM8"| DecodePCM8["decodePCM8()"]
    CheckFormat -->|"PCM16"| DecodePCM16["decodePCM16()"]
    CheckFormat -->|"ADPCM"| DecodeADPCM["decodeADPCM()"]
    
    DecodePCM8 --> StereoCheck{"Is Stereo?"}
    DecodePCM16 --> StereoCheck
    DecodeADPCM --> OutputSamples["Decoded PCM Samples"]
    
    StereoCheck -->|"Yes"| DecodeStereo["Decode as Stereo"]
    StereoCheck -->|"No"| DecodeMono["Decode as Mono"]
    
    DecodeStereo --> OutputSamples
    DecodeMono --> OutputSamples
```

ADPCM decoding process:
1. Read scale and predictor values from the block header
2. Fetch the appropriate ADPCM coefficients
3. Process samples in batches of 2 (4-bit differentials)
4. Apply the formula: `y[n] = x[n] + 0.5 + coeff1 * y[n-1] + coeff2 * y[n-2]`
5. Update history samples for the next iteration

Sources: [src/core/audio/hle_core.cpp:587-701]()

## Audio Mixing

Audio mixing combines multiple audio sources into the final output. Panda3DS implements this with both standard and SIMD-optimized mixing functions.

The mixing process:

1. **Source-level mixing**:
   - Each source can contribute to up to 3 intermediate mixes
   - Gain values control the contribution level to each mix
   - SIMD optimizations accelerate this process

2. **Final mixing**:
   - Combines intermediate mixes into the final stereo output
   - Applies master volume and other effects

```mermaid
flowchart TD
    subgraph "Source Mixing"
        Source1["Source 1"] --> |"gains[0]"| Mix1["Intermediate Mix 1"]
        Source1 --> |"gains[1]"| Mix2["Intermediate Mix 2"]
        Source1 --> |"gains[2]"| Mix3["Intermediate Mix 3"]
        
        Source2["Source 2"] --> |"gains[0]"| Mix1
        Source2 --> |"gains[1]"| Mix2
        Source2 --> |"gains[2]"| Mix3
        
        SourceN["Source N"] --> |"gains[0]"| Mix1
        SourceN --> |"gains[1]"| Mix2
        SourceN --> |"gains[2]"| Mix3
    end
    
    subgraph "Final Mixing"
        Mix1 --> |"masterVolume"| FinalMix["Final Stereo Output"]
        Mix2 --> |"auxVolumes[0]"| FinalMix
        Mix3 --> |"auxVolumes[1]"| FinalMix
    end
```

SIMD optimizations are implemented for:
- x86-64 platforms using SSE4.1 instructions
- ARM64 platforms using NEON instructions
- A portable fallback implementation for other platforms

Sources: [include/audio/dsp_simd.hpp:16-78](), [src/core/audio/hle_core.cpp:543-585]()

## DSP Service Interface

The DSP Service acts as an interface between 3DS applications and the DSP emulation. Applications communicate with the DSP through this service using IPC (Inter-Process Communication).

```mermaid
sequenceDiagram
    participant App as 3DS Application
    participant SVC as SVC Handler
    participant DSP as DSP Service
    participant Core as HLE_DSP Core
    
    App->>SVC: SendSyncRequest
    SVC->>DSP: handleSyncRequest()
    
    alt RecvData
        DSP->>Core: recvData()
        Core-->>DSP: Return data
        DSP-->>App: Response
    else WriteProcessPipe
        DSP->>Core: writeProcessPipe()
        Core-->>DSP: Success
        DSP-->>App: Response
    else LoadComponent
        DSP->>Core: loadComponent()
        Core-->>DSP: Success
        DSP-->>App: Response
    else ReadPipeIfPossible
        DSP->>Core: readPipe()
        Core-->>DSP: Pipe data
        DSP-->>App: Response
    end
```

Key DSP Service functions:

| Function | Command ID | Purpose |
|----------|------------|---------|
| `recvData` | 0x00010040 | Receive data from DSP registers |
| `recvDataIsReady` | 0x00020040 | Check if data is ready to be received |
| `setSemaphore` | 0x00070040 | Set DSP semaphore value |
| `writeProcessPipe` | 0x000D0082 | Write data to DSP communication pipe |
| `readPipeIfPossible` | 0x001000C0 | Read data from DSP communication pipe |
| `loadComponent` | 0x001100C2 | Load DSP firmware component |
| `unloadComponent` | 0x00120000 | Unload DSP firmware component |
| `registerInterruptEvents` | 0x00150082 | Register events for DSP interrupts |

Sources: [src/core/services/dsp.cpp:34-78](), [src/core/services/dsp.cpp:124-221]()

## DSP Firmware

The 3DS DSP requires firmware to function. Panda3DS stores a database of known DSP firmware hashes and their capabilities, particularly noting which ones support AAC decoding.

When a firmware component is loaded, Panda3DS:
1. Receives the firmware binary through the `loadComponent` service call
2. Passes it to the DSP emulation core
3. Optionally identifies the firmware by calculating its SHA-256 hash
4. Determines its capabilities (e.g., AAC decoding support)

The firmware determines what audio features are available. Most standard firmwares are around 48KB in size, while those with AAC decoding support are typically around 210KB.

```mermaid
flowchart TD
    LoadComponent["loadComponent()"] --> ReadFirmware["Read firmware from memory"]
    ReadFirmware --> PassToDSP["Pass to DSP emulation core"]
    PassToDSP --> CalcHash["Calculate SHA-256 hash"]
    CalcHash --> CheckDB["Check firmware database"]
    CheckDB --> |"Match found"| IdentifyCapabilities["Identify capabilities"]
    CheckDB --> |"No match"| EstimateCapabilities["Estimate capabilities by size"]
    IdentifyCapabilities --> StoreInfo["Store firmware information"]
    EstimateCapabilities --> StoreInfo
```

Sources: [src/core/services/dsp.cpp:91-115](), [src/core/services/dsp.cpp:332-370](), [include/services/dsp_firmware_db.hpp:1-76]()

## Audio Sample Output

The final stage of audio processing is outputting the samples to the host audio system. Panda3DS maintains a buffer of audio samples that are pushed to the audio device when ready.

```mermaid
flowchart TD
    GenerateFrame["generateFrame()"] --> OutputFrame["outputFrame()"]
    OutputFrame --> CheckAudioEnabled{"audioEnabled?"}
    CheckAudioEnabled -->|"Yes"| WaitForBuffer["Wait for buffer space"]
    WaitForBuffer --> PushSamples["Push samples to buffer"]
    CheckAudioEnabled -->|"No"| Skip["Skip output"]
    PushSamples --> AudioDevice["Host Audio Device"]
```

The output process:
1. Generate a frame of stereo audio samples
2. If audio is enabled, wait until there's space in the sample buffer
3. Push the samples to the buffer
4. The host audio system consumes samples from the buffer

Sources: [src/core/audio/hle_core.cpp:211-223]()

## Performance Considerations

Audio processing can be computationally expensive, especially with many active sources. Panda3DS implements several optimizations:

1. **SIMD Instructions**: Uses platform-specific SIMD instructions (SSE4.1 for x86-64, NEON for ARM64) to accelerate audio mixing operations.

2. **Efficient Buffering**: Minimizes buffer copies and uses efficient data structures for audio sample storage.

3. **Skipping Disabled Sources**: Only processes enabled audio sources, skipping any that are disabled.

4. **Mix Stage Optimization**: Tracks which mix stages are enabled (have non-zero gain) and skips processing for disabled stages.

```mermaid
flowchart TD
    CheckSource{"Source enabled?"} -->|"No"| Skip["Skip processing"]
    CheckSource -->|"Yes"| CheckMixStage{"Mix stage enabled?"}
    CheckMixStage -->|"No"| SkipMix["Skip mix stage"]
    CheckMixStage -->|"Yes"| Process["Process and mix"]
    Process --> CheckSIMD{"SIMD available?"}
    CheckSIMD -->|"Yes"| SIMD["Use SIMD mixing"]
    CheckSIMD -->|"No"| Portable["Use portable mixing"]
```

Sources: [include/audio/dsp_simd.hpp:16-78](), [src/core/audio/hle_core.cpp:261-283]()

## Audio Synchronization

Audio processing is synchronized with the emulation using the scheduler. The DSP processes audio frames at a fixed rate, determined by the 3DS hardware specifications.

```mermaid
sequenceDiagram
    participant Scheduler
    participant DSPCore as HLE_DSP Core
    participant Service as DSP Service
    
    Scheduler->>DSPCore: runAudioFrame(timestamp)
    DSPCore->>Service: triggerPipeEvent(Audio)
    DSPCore->>DSPCore: outputFrame()
    DSPCore->>Scheduler: addEvent(RunDSP, nextTimestamp)
```

The synchronization process:
1. The scheduler triggers the `runAudioFrame` method at regular intervals
2. The DSP core processes an audio frame and outputs samples
3. The DSP signals relevant events to notify applications
4. The DSP schedules the next audio frame processing

Sources: [src/core/audio/hle_core.cpp:105-117](), [src/core/services/dsp.cpp:308-370]()

---

# Page: HLE DSP Implementation

# HLE DSP Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/audio/aac_decoder.hpp](include/audio/aac_decoder.hpp)
- [include/audio/dsp_shared_mem.hpp](include/audio/dsp_shared_mem.hpp)
- [include/audio/dsp_simd.hpp](include/audio/dsp_simd.hpp)
- [include/audio/hle_core.hpp](include/audio/hle_core.hpp)
- [src/core/audio/aac_decoder.cpp](src/core/audio/aac_decoder.cpp)
- [src/core/audio/hle_core.cpp](src/core/audio/hle_core.cpp)

</details>



This document describes the High-Level Emulation (HLE) implementation of the Nintendo 3DS DSP (Digital Signal Processor) in Panda3DS. The HLE DSP implementation focuses on emulating the functionality of the 3DS DSP without emulating the actual DSP hardware, making it more efficient at the cost of some accuracy. For information about AAC audio decoding specifically, see [AAC Decoding](#6.2).

## Overview

The Nintendo 3DS uses a dedicated DSP for audio processing. The DSP handles various audio-related tasks including:

- Audio playback from different sources
- Decoding various audio formats (PCM8, PCM16, ADPCM)
- Mixing multiple audio sources together
- Applying audio effects
- Communicating with the main application processor

In Panda3DS, the HLE DSP implementation simulates these functions by directly implementing them in C++ rather than emulating the DSP hardware and firmware.

Sources: [include/audio/hle_core.hpp:112-226](), [src/core/audio/hle_core.cpp:24-31]()

## Architecture

### DSP Class Structure

```mermaid
classDiagram
    class DSPCore {
        <<Abstract>>
        +reset()
        +runAudioFrame()
        +loadComponent()
        +unloadComponent()
        +getDspMemory()
        +recvData()
        +writeProcessPipe()
        +readPipe()
    }
    
    class HLE_DSP {
        -DSPState dspState
        -std::array~Source, 24~ sources
        -Audio::HLE::DspMemory dspRam
        -Audio::DSPMixer mixer
        -std::unique_ptr~AAC::Decoder~ aacDecoder
        +reset()
        +runAudioFrame()
        +loadComponent()
        +unloadComponent()
        +generateFrame()
        +decodeBuffer()
        +decodePCM8()
        +decodePCM16()
        +decodeADPCM()
        +handleAACRequest()
    }
    
    class DSPSource {
        +std::array~s16, 2~ currentFrame
        +SampleFormat sampleFormat
        +SourceType sourceType
        +InterpolationMode interpolationMode
        +std::queue~Buffer~ buffers
        +reset()
        +pushBuffer()
        +popBuffer()
    }
    
    DSPCore <|-- HLE_DSP
    HLE_DSP *-- DSPSource : contains
```

The HLE DSP implementation is built around the `HLE_DSP` class which inherits from the abstract `DSPCore` class. Each `HLE_DSP` instance contains an array of 24 audio sources, each represented by a `DSPSource` object.

Sources: [include/audio/hle_core.hpp:112-226](), [include/audio/hle_core.hpp:18-110]()

### DSP Memory and Communication

```mermaid
graph TD
    subgraph "Application"
        App["3DS Application"]
    end
    
    subgraph "DSP Service"
        DSPService["DSP Service"]
        Pipes["DSP Pipes"]
    end
    
    subgraph "HLE DSP"
        HLEDSP["HLE_DSP"]
        SharedMem["DSP Shared Memory"]
        Sources["Audio Sources"]
        AAC["AAC Decoder"]
    end
    
    App --> DSPService
    DSPService --> Pipes
    Pipes --> HLEDSP
    HLEDSP --> SharedMem
    HLEDSP --> Sources
    HLEDSP --> AAC
    
    SharedMem --> |"Double-Buffered"| SharedRegion0["Region 0"]
    SharedMem --> |"Double-Buffered"| SharedRegion1["Region 1"]
    
    Pipes --> |"Debug Pipe"| DebugPipe["Debug (Type 0)"]
    Pipes --> |"DMA Pipe"| DMAPipe["DMA (Type 1)"]
    Pipes --> |"Audio Pipe"| AudioPipe["Audio (Type 2)"]
    Pipes --> |"Binary Pipe"| BinaryPipe["Binary (Type 3)"]
```

Communication between the application and the DSP occurs through a shared memory region and a series of pipes. The shared memory is double-buffered, with one region being read from while the other is being written to. The pipes are used for different types of communication, with the Audio pipe being used for state changes and the Binary pipe for requests like AAC decoding.

Sources: [src/core/audio/hle_core.cpp:15-21](), [include/audio/hle_core.hpp:154-173](), [src/core/audio/hle_core.cpp:127-186]()

## Audio Sources and Buffers

### DSP Source Structure

Each audio source (voice) in the DSP can play one buffer at a time and has a queue of buffers waiting to be played. The source handles decoding the audio data from the buffer and generating stereo samples.

```mermaid
graph TD
    Source["DSPSource"]
    Source --> |"contains"| SampleFormat["Sample Format\n- PCM8\n- PCM16\n- ADPCM"]
    Source --> |"contains"| SourceType["Source Type\n- Mono\n- Stereo"]
    Source --> |"contains"| InterpolationMode["Interpolation Mode\n- None\n- Linear\n- Polyphase"]
    Source --> |"contains"| Buffers["Buffer Queue"]
    Source --> |"contains"| CurrentSamples["Decoded Samples"]
    Source --> |"contains"| CurrentFrame["Current Frame Output"]
    Source --> |"contains"| Gains["Channel Gains\n(3 stages x 4 channels)"]
    
    Buffers --> |"contains"| Buffer1["Buffer 1"]
    Buffers --> |"contains"| Buffer2["Buffer 2"]
    Buffers --> |"contains"| BufferN["Buffer N"]
    
    Buffer1 --> |"has"| PhysAddr["Physical Address"]
    Buffer1 --> |"has"| SampleCount["Sample Count"]
    Buffer1 --> |"has"| Format["Audio Format"]
    Buffer1 --> |"has"| LoopFlag["Loop Flag"]
```

Sources: [include/audio/hle_core.hpp:18-110](), [src/core/audio/hle_core.cpp:727-750]()

### Audio Buffer and Source Configuration

Audio sources and buffers are configured through a shared memory region. The application writes configuration data to this region, and the DSP reads and applies these configurations.

| Configuration Field | Description |
|---------------------|-------------|
| `enableDirty` | Flag indicating whether the enabled state has changed |
| `syncCountDirty` | Flag indicating whether the sync count has changed |
| `adpcmCoefficientsDirty` | Flag indicating whether ADPCM coefficients have changed |
| `formatDirty` | Flag indicating whether the format has changed |
| `monoOrStereoDirty` | Flag indicating whether the channel configuration has changed |
| `embeddedBufferDirty` | Flag indicating whether an embedded buffer has been updated |
| `bufferQueueDirty` | Flag indicating whether the buffer queue has been updated |

The DSP checks these "dirty" flags to know which configurations need to be updated, then clears them once the update is applied.

Sources: [src/core/audio/hle_core.cpp:284-431](), [include/audio/dsp_shared_mem.hpp:101-292]()

## Audio Decoding

The DSP supports decoding three main audio formats:

### PCM8 (8-bit Pulse Code Modulation)

PCM8 is an uncompressed audio format where each sample is represented by an 8-bit value. The DSP decodes PCM8 by reading each byte and converting it to a 16-bit sample by shifting left by 8 bits.

```
s16 sample = s16(u16(*data++) << 8);
```

Sources: [src/core/audio/hle_core.cpp:587-605]()

### PCM16 (16-bit Pulse Code Modulation)

PCM16 is an uncompressed audio format where each sample is represented by a 16-bit value. The DSP simply reads each 16-bit sample directly.

```
s16 sample = *data16++;
```

Sources: [src/core/audio/hle_core.cpp:607-626]()

### ADPCM (Adaptive Differential Pulse Code Modulation)

ADPCM is a compressed audio format that stores differences between consecutive samples. Decoding ADPCM requires:

1. Reading a scale and predictor value from the block header
2. Reading each sample differential (4-bit nibble)
3. Applying a formula using the sample's history and coefficients

```mermaid
graph TD
    Start["Start ADPCM Decoding"]
    Read["Read Scale and Predictor"]
    GetCoefficients["Get Coefficients for Predictor"]
    ProcessNibbles["Process 4-bit Nibbles"]
    
    Start --> Read
    Read --> GetCoefficients
    GetCoefficients --> ProcessNibbles
    
    ProcessNibbles --> |"For each nibble"| ExtendNibble["Sign-extend Nibble to 32 bits"]
    ExtendNibble --> ScaleDiff["Scale the difference"]
    ScaleDiff --> ApplyFormula["Apply formula:\ny[n] = x[n] + 0.5 + coeff1*y[n-1] + coeff2*y[n-2]"]
    ApplyFormula --> Clamp["Clamp result to s16 range"]
    Clamp --> UpdateHistory["Update history samples"]
    UpdateHistory --> NextNibble["Process next nibble"]
    
    NextNibble --> |"More nibbles"| ExtendNibble
    NextNibble --> |"Done"| End["End ADPCM Decoding"]
```

Sources: [src/core/audio/hle_core.cpp:628-701]()

## Audio Interpolation and Mixing

### Interpolation

When a source's rate multiplier is not exactly 1.0, interpolation is needed to resample the audio. The DSP supports three interpolation modes:

1. **None**: Simple sample dropping or duplication
2. **Linear**: Linear interpolation between adjacent samples
3. **Polyphase**: More advanced interpolation (currently implemented the same as linear)

Sources: [src/core/audio/hle_core.cpp:489-541]()

### Mixing

Audio mixing in the DSP combines the output of all active sources:

1. Each source generates a stereo frame of audio
2. The source applies gains to its output to determine how much it contributes to each channel in the intermediate mix
3. The intermediate mixes are combined into the final output

The mixing process can be optimized using SIMD instructions on supported platforms:

```mermaid
graph TD
    Start["Start Mixing"]
    InitializeMix["Initialize Intermediate Mixes"]
    ProcessSources["Process Each Source"]
    ApplyGains["Apply Gains to Source Output"]
    MixIntoIntermediates["Mix into Intermediate Mixes"]
    FinalMix["Create Final Mix"]
    Output["Output Stereo Frame"]
    
    Start --> InitializeMix
    InitializeMix --> ProcessSources
    ProcessSources --> |"For each source"| ApplyGains
    ApplyGains --> MixIntoIntermediates
    MixIntoIntermediates --> |"Next source"| ProcessSources
    MixIntoIntermediates --> |"All sources processed"| FinalMix
    FinalMix --> Output
```

Sources: [src/core/audio/hle_core.cpp:225-283](), [include/audio/dsp_simd.hpp:16-77]()

## DSP Communication and State Management

### DSP States

The DSP can be in one of the following states:

1. **Off**: DSP is inactive
2. **On**: DSP is active and processing audio
3. **Slep**: Sleep state (appears to be unused)

Sources: [include/audio/hle_core.hpp:135-139](), [src/core/audio/hle_core.cpp:147-158]()

### Pipe Communication

The DSP communicates with the application through four types of pipes:

| Pipe Type | ID | Purpose |
|-----------|---|---------|
| Debug | 0 | Debug information |
| DMA | 1 | Direct Memory Access |
| Audio | 2 | Audio state changes |
| Binary | 3 | Binary data like AAC requests |

When the application writes to a pipe, the DSP receives the data and processes it accordingly. For example, writing to the Audio pipe can change the DSP state, while writing to the Binary pipe can trigger an AAC decoding operation.

Sources: [src/core/audio/hle_core.cpp:15-21](), [src/core/audio/hle_core.cpp:127-186]()

## SIMD Optimizations

The DSP mixing operation is optimized using SIMD (Single Instruction, Multiple Data) instructions on supported platforms:

### Mixing Implementations

```mermaid
graph TD
    MixIntoQuad["DSP::MixIntoQuad::mix()"]
    MixIntoQuad --> |"ARM64?"| NEON["mixNEON()\nUses ARM NEON SIMD"]
    MixIntoQuad --> |"x86_64 with SSE4.1/AVX?"| SSE["mixSSE4_1()\nUses x86 SSE4.1 SIMD"]
    MixIntoQuad --> |"Otherwise"| Portable["mixPortable()\nNo SIMD, pure C++"]
    
    NEON --> Operations["Operations:\n1. Load gains\n2. Load stereo samples\n3. Convert to float\n4. Multiply by gains\n5. Convert to int\n6. Add to intermediate mix\n7. Store result"]
    SSE --> Operations
    Portable --> PortableOps["Loop through samples:\n1. Apply left gain to left sample\n2. Apply right gain to right sample\n3. Add to intermediate mix"]
```

The SIMD-optimized implementations use vector operations to process multiple samples simultaneously, significantly improving performance on supported platforms.

Sources: [include/audio/dsp_simd.hpp:16-77]()

## AAC Decoding

The HLE DSP includes support for AAC (Advanced Audio Coding) decoding through a dedicated AAC decoder. AAC decoding requests are received through the Binary pipe and processed by the `handleAACRequest` method.

Sources: [src/core/audio/hle_core.cpp:703-726](), [include/audio/aac_decoder.hpp:9-25](), [src/core/audio/aac_decoder.cpp:8-146]()

## Implementation Details

### Frame Generation

The DSP generates audio frames by processing each enabled source, mixing their outputs together, and writing the final output to the shared memory region. This happens at a fixed rate, typically corresponding to the audio frame rate.

```
1. For each source:
   a. Update configuration
   b. Generate audio frame
   c. Update status
2. Mix sources into intermediate buffers
3. Apply effects (not fully implemented)
4. Output final stereo frame
```

Sources: [src/core/audio/hle_core.cpp:225-283]()

### Frame Scheduling

The DSP schedules audio frames to be processed at regular intervals. After processing a frame, it schedules the next frame considering any timing drift to maintain a consistent frame rate.

```cpp
// How many cycles we were late
const u64 cycleDrift = scheduler.currentTimestamp - eventTimestamp;
scheduler.addEvent(Scheduler::EventType::RunDSP, scheduler.currentTimestamp + Audio::cyclesPerFrame - cycleDrift);
```

Sources: [src/core/audio/hle_core.cpp:105-117]()

---

# Page: AAC Decoding

# AAC Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/audio/aac_decoder.hpp](include/audio/aac_decoder.hpp)
- [include/audio/dsp_shared_mem.hpp](include/audio/dsp_shared_mem.hpp)
- [include/audio/dsp_simd.hpp](include/audio/dsp_simd.hpp)
- [include/audio/hle_core.hpp](include/audio/hle_core.hpp)
- [src/core/audio/aac_decoder.cpp](src/core/audio/aac_decoder.cpp)
- [src/core/audio/hle_core.cpp](src/core/audio/hle_core.cpp)

</details>



This document details the AAC (Advanced Audio Coding) decoding system within Panda3DS. The AAC decoder provides high-level emulation (HLE) of the Nintendo 3DS's Digital Signal Processor (DSP) capability to decode AAC audio streams, commonly used for background music and audio playback in games and applications. For information about the overall audio system architecture, see [Audio System](#6).

## Overview

The 3DS hardware uses its DSP for AAC decoding, which Panda3DS emulates through a high-level implementation. The emulator integrates with the open-source FDK AAC library to handle the actual decoding process while maintaining the interface expected by 3DS applications.

AAC decoding is requested by applications through the DSP binary pipe. The emulator processes these requests, decodes the AAC data, and provides PCM samples that can be mixed and output through the audio system.

Sources: [include/audio/aac_decoder.hpp](), [src/core/audio/aac_decoder.cpp]()

## Architecture

The AAC decoding subsystem consists of several key components that work together to process audio data:

```mermaid
flowchart TD
    subgraph "Application Layer"
        App["3DS Application"]
    end

    subgraph "DSP Service Layer"
        DSPService["DSPService"]
        BinaryPipe["Binary Pipe"]
    end

    subgraph "HLE DSP Implementation"
        HLE_DSP["HLE_DSP"]
        handleAACRequest["handleAACRequest()"]
    end

    subgraph "AAC Decoder"
        Decoder["AAC::Decoder"]
        initialize["initialize()"]
        decode["decode()"]
        FDK["FDK AAC Library"]
    end

    App -->|"DSP Service Request"| DSPService
    DSPService -->|"Write Process Pipe"| BinaryPipe
    BinaryPipe -->|"Message"| HLE_DSP
    HLE_DSP -->|"AAC::Message"| handleAACRequest
    handleAACRequest -->|"Request"| decode
    decode -->|"aacDecoder_* calls"| FDK
    FDK -->|"Decoded PCM"| decode
    decode -->|"PCM data + response"| handleAACRequest
    handleAACRequest -->|"Response"| BinaryPipe
    BinaryPipe -->|"Pipe Event"| DSPService
    DSPService -->|"Completion"| App
    
    initialize -->|"Create decoder"| FDK
```

Sources: [src/core/audio/hle_core.cpp:703-726](), [src/core/audio/aac_decoder.cpp:8-124]()

## AAC Message Format and Processing

AAC decoding requests and responses are passed through a standardized message format that resembles the real hardware's communication protocol:

```mermaid
classDiagram
    class "AAC::Message" {
        command: Command
        mode: Mode
        resultCode: ResultCode
        union {
            decodeRequest: DecodeRequest
            decodeResponse: DecodeResponse
        }
    }
    
    class "DecodeRequest" {
        address: u32
        size: u32
        destAddrLeft: u32
        destAddrRight: u32
    }
    
    class "DecodeResponse" {
        size: u32
        sampleCount: u32
        channelCount: u32
        sampleRate: SampleRate
    }
    
    class "Command" {
        <<enumeration>>
        EncodeDecode
        Init
        Shutdown
        LoadState
        SaveState
    }
    
    class "ResultCode" {
        <<enumeration>>
        Success
        Error
    }
    
    "AAC::Message" *-- "DecodeRequest" : contains
    "AAC::Message" *-- "DecodeResponse" : contains
    "AAC::Message" *-- "Command" : uses
    "AAC::Message" *-- "ResultCode" : uses
```

When a 3DS application needs to decode AAC audio, it sends an AAC message through the DSP binary pipe. The `HLE_DSP` class receives this message and passes it to the `handleAACRequest` method, which uses the AAC decoder to process the request.

Sources: [src/core/audio/hle_core.cpp:162-177](), [src/core/audio/hle_core.cpp:703-726]()

## Decoding Process

The AAC decoding process in Panda3DS follows these steps:

1. The emulated application writes to the binary pipe with an AAC decode request
2. The `HLE_DSP::writeProcessPipe` method detects an AAC request and calls `handleAACRequest`
3. `handleAACRequest` invokes the AAC decoder's `decode` method
4. The decoder initializes the FDK AAC library if necessary
5. The decoder processes the input AAC data frame by frame
6. Decoded PCM samples are written to the specified output buffers
7. A response is generated and written back to the binary pipe
8. The binary pipe event is triggered to notify the application

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant DSP as "DSP Service"
    participant HLE as "HLE_DSP"
    participant AAC as "AAC::Decoder"
    participant FDK as "FDK AAC Library"
    
    App->>DSP: Write to DSP binary pipe
    DSP->>HLE: writeProcessPipe()
    Note over HLE: Detects AAC request
    HLE->>HLE: handleAACRequest()
    HLE->>AAC: decode(request)
    
    alt Not initialized
        AAC->>AAC: initialize()
        AAC->>FDK: aacDecoder_Open()
        AAC->>FDK: aacDecoder_SetParam()
    end
    
    AAC->>AAC: Get input/output pointers
    
    loop Until all input processed
        AAC->>FDK: aacDecoder_Fill()
        AAC->>FDK: aacDecoder_DecodeFrame()
        AAC->>FDK: aacDecoder_GetStreamInfo()
        AAC->>AAC: Process decoded samples
    end
    
    AAC->>AAC: Write PCM data to output buffers
    AAC->>HLE: Return response
    HLE->>DSP: Write response to binary pipe
    HLE->>DSP: Trigger pipe event
    DSP->>App: Notify completion
```

Sources: [src/core/audio/aac_decoder.cpp:8-124](), [src/core/audio/hle_core.cpp:703-726]()

## AAC Decoder Implementation

The core of the AAC decoding functionality is implemented in the `AAC::Decoder` class. This class wraps the FDK AAC library and provides an interface compatible with the emulated DSP's expectations.

### Key Components:

#### Initialization
The decoder is initialized lazily when the first decode request is received:

```cpp
void AAC::Decoder::initialize() {
    decoderHandle = aacDecoder_Open(TRANSPORT_TYPE::TT_MP4_ADTS, 1);
    
    if (decoderHandle == nullptr) [[unlikely]] {
        return;
    }
    
    // Cap output channel count to 2
    if (aacDecoder_SetParam(decoderHandle, AAC_PCM_MAX_OUTPUT_CHANNELS, 2) != AAC_DEC_OK) [[unlikely]] {
        aacDecoder_Close(decoderHandle);
        decoderHandle = nullptr;
        return;
    }
}
```

The decoder opens an ADTS format decoder with a maximum of 2 output channels (stereo).

#### Decode Method
The `decode` method handles the actual AAC decoding:

1. It sets up initial response values
2. Initializes the decoder if needed
3. Gets pointers to input and output buffers
4. Processes the input data in a loop:
   - Fills the decoder with input data
   - Decodes frames
   - Extracts stream information and decoded samples
5. Writes the decoded PCM data to the output buffers

The method also supports disabling audio output for debugging purposes, in which case it fills the output buffers with zeros.

Sources: [src/core/audio/aac_decoder.cpp:8-124](), [src/core/audio/aac_decoder.cpp:126-146]()

## Integration with DSP Emulation

The AAC decoder is integrated with the DSP emulation through the `HLE_DSP` class, which manages all aspects of high-level DSP emulation in Panda3DS.

### Decoder Initialization

The `HLE_DSP` constructor creates and owns the AAC decoder instance:

```cpp
HLE_DSP::HLE_DSP(Memory& mem, Scheduler& scheduler, DSPService& dspService, EmulatorConfig& config)
    : DSPCore(mem, scheduler, dspService, config) {
    // Set up source indices
    for (int i = 0; i < sources.size(); i++) {
        sources[i].index = i;
    }

    aacDecoder.reset(new Audio::AAC::Decoder());
}
```

### Request Handling

AAC decoding requests are received through the binary pipe and processed by `handleAACRequest`:

```cpp
void HLE_DSP::handleAACRequest(const AAC::Message& request) {
    AAC::Message response;

    switch (request.command) {
        case AAC::Command::EncodeDecode:
            aacDecoder->decode(response, request, [this](u32 paddr) { return getPointerPhys<u8>(paddr); }, settings.aacEnabled);
            break;

        case AAC::Command::Init:
        case AAC::Command::Shutdown:
        case AAC::Command::LoadState:
        case AAC::Command::SaveState:
            response = request;
            response.resultCode = AAC::ResultCode::Success;
            break;

        default: Helpers::warn("Unknown AAC command type"); break;
    }

    // Copy response data to the binary pipe
    auto& pipe = pipeData[DSPPipeType::Binary];
    pipe.resize(sizeof(response));
    std::memcpy(&pipe[0], &response, sizeof(response));
}
```

This method:
1. Creates a response message
2. Processes the request based on the command type
3. For decode requests, calls the AAC decoder with a callback to translate physical addresses to pointers
4. For other commands, creates a simple success response
5. Writes the response to the binary pipe for the application to read

Sources: [src/core/audio/hle_core.cpp:703-726](), [include/audio/hle_core.hpp:150-151]()

## Configuration Options

The AAC decoder can be enabled or disabled through the emulator's configuration settings. When disabled, the decoder still processes requests but fills the output buffers with zeros instead of actual decoded audio.

This option is controlled by the `aacEnabled` setting in the emulator configuration, which is passed to the `decode` method:

```cpp
aacDecoder->decode(response, request, [this](u32 paddr) { return getPointerPhys<u8>(paddr); }, settings.aacEnabled);
```

Sources: [src/core/audio/hle_core.cpp:708](), [src/core/audio/aac_decoder.cpp:104-108]()

## Summary

The AAC decoding system in Panda3DS provides a high-level emulation of the 3DS DSP's AAC decoding functionality. It integrates with the FDK AAC library for the actual decoding work while maintaining the interface expected by 3DS applications. The system follows the typical request-response pattern of the DSP's binary pipe communication, processing AAC data and providing PCM samples that can be mixed and output through the audio system.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitfield.hpp](include/bitfield.hpp)
- [include/config.hpp](include/config.hpp)
- [include/panda_qt/main_window.hpp](include/panda_qt/main_window.hpp)
- [include/panda_qt/screen.hpp](include/panda_qt/screen.hpp)
- [include/panda_sdl/frontend_sdl.hpp](include/panda_sdl/frontend_sdl.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [src/config.cpp](src/config.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/panda_qt/main.cpp](src/panda_qt/main.cpp)
- [src/panda_qt/main_window.cpp](src/panda_qt/main_window.cpp)
- [src/panda_qt/screen.cpp](src/panda_qt/screen.cpp)
- [src/panda_sdl/frontend_sdl.cpp](src/panda_sdl/frontend_sdl.cpp)
- [src/panda_sdl/main.cpp](src/panda_sdl/main.cpp)
- [src/renderer.cpp](src/renderer.cpp)

</details>



This page documents the user interface systems in Panda3DS, covering the different frontend implementations that allow users to interact with the emulator. For information about the core emulation architecture, see [Core Emulator Architecture](#3).

## Overview

Panda3DS supports three distinct user interface implementations:

1. **Qt Frontend** - A feature-rich graphical user interface using the Qt framework
2. **SDL Frontend** - A lightweight interface using SDL for more basic usage
3. **Libretro Core** - An implementation that allows Panda3DS to be used as a core in libretro-compatible frontends like RetroArch

Each frontend provides access to the same core emulator functionality but differs in how they present the interface, handle inputs, and manage rendering.

Sources: [src/panda_qt/main.cpp](), [src/panda_sdl/main.cpp](), [src/libretro_core.cpp]()

## User Interface Architecture

### Frontend-Core Relationship

The following diagram illustrates how the different frontends interact with the emulator core:

```mermaid
graph TD
    subgraph "User Interfaces"
        QtFrontend["Qt Frontend\n(MainWindow)"]
        SDLFrontend["SDL Frontend\n(FrontendSDL)"]
        LibretroFrontend["Libretro Core"]
    end
    
    subgraph "Core Emulation"
        Emulator["Emulator"]
        GPU["GPU"]
        Memory["Memory"]
        Renderer["Renderer"]
        HIDService["HID Service"]
        AudioDevice["Audio Device"]
    end
    
    QtFrontend --> |"creates\nEmulator instance"| Emulator
    SDLFrontend --> |"contains\nEmulator instance"| Emulator
    LibretroFrontend --> |"creates\nEmulator instance"| Emulator
    
    Emulator --> GPU
    Emulator --> Memory
    Emulator --> Renderer
    Emulator --> HIDService
    Emulator --> AudioDevice
    
    QtFrontend --> |"generates input events"| HIDService
    SDLFrontend --> |"generates input events"| HIDService
    LibretroFrontend --> |"maps libretro input"| HIDService
    
    Renderer --> |"renders to"| QtFrontend
    Renderer --> |"renders to"| SDLFrontend
    Renderer --> |"renders to framebuffer"| LibretroFrontend
    
    AudioDevice --> |"outputs audio"| QtFrontend
    AudioDevice --> |"outputs audio"| SDLFrontend
    AudioDevice --> |"outputs audio batch"| LibretroFrontend
```

Each frontend implementation serves as an interface layer between the user and the emulator core, handling:

1. **Rendering** - Displaying the emulated 3DS screens
2. **Input** - Capturing and translating user inputs to emulated 3DS inputs
3. **Configuration** - Managing emulator settings
4. **File Operations** - Loading ROMs, save files, etc.

Sources: [src/panda_qt/main_window.cpp:16-158](), [src/panda_sdl/frontend_sdl.cpp:9-159](), [src/libretro_core.cpp:14-102]()

## Qt Frontend

The Qt frontend provides a fully-featured GUI interface with menus, dialogs, and advanced options. It uses a multi-threaded architecture where the UI and emulation run in separate threads.

### Qt Frontend Architecture

```mermaid
graph TD
    MainWindow["MainWindow"] --> EmulatorThread["Emulator Thread"]
    MainWindow --> ScreenWidget["ScreenWidget"]
    MainWindow --> ConfigWindow["ConfigWindow"]
    MainWindow --> CheatsEditor["CheatsWindow"]
    MainWindow --> PatchWindow["PatchWindow"]
    MainWindow --> TextEditor["TextEditorWindow"]
    MainWindow --> ShaderEditor["ShaderEditorWindow"]
    MainWindow --> AboutWindow["AboutWindow"]
    
    MainWindow --> |"sends messages via"| MessageQueue["Message Queue"]
    EmulatorThread --> |"processes messages from"| MessageQueue
    
    EmulatorThread --> |"runs"| Emulator["Emulator"]
    ScreenWidget --> |"provides GL context"| GLContext["GL::Context"]
    EmulatorThread --> |"uses"| GLContext
    
    Emulator --> HIDService["HID Service"]
    MainWindow --> |"keyboard/mouse events"| InputEvents["Input Events"]
    InputEvents --> |"converted to"| HIDInputs["HID Inputs"]
    HIDInputs --> HIDService
    
    MainWindow --> |"polls"| SDLController["SDL Game Controller"]
    SDLController --> |"controller input"| HIDService
```

The Qt frontend employs a multi-threaded design where:

1. The main UI thread handles user interface events and input
2. A separate emulator thread runs the actual emulation
3. Communication between threads happens through a message queue system

Sources: [include/panda_qt/main_window.hpp:32-160](), [src/panda_qt/main_window.cpp:16-159](), [src/panda_qt/screen.cpp:20-145]()

### Threading and Message Passing

The Qt frontend uses a thread-safe message queue to communicate between the UI thread and emulator thread:

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Queue as Message Queue
    participant Emu as Emulator Thread
    
    UI->>Queue: Create EmulatorMessage (LoadROM)
    UI->>Queue: Lock messageQueueMutex
    UI->>Queue: Push message to queue
    UI->>Queue: Unlock mutex
    
    Emu->>Queue: Lock messageQueueMutex
    Emu->>Queue: Get all messages
    Emu->>Queue: Clear queue
    Emu->>Queue: Unlock mutex
    
    Emu->>Emu: Process messages (dispatchMessage)
    
    Note over UI,Emu: Message types include: LoadROM, Reset, Pause, PressKey, etc.
```

Message Types are defined in the `MessageType` enum in [include/panda_qt/main_window.hpp:37-55](), with the full message structure defined in [include/panda_qt/main_window.hpp:58-92]().

Sources: [src/panda_qt/main_window.cpp:161-190](), [src/panda_qt/main_window.cpp:272-275](), [src/panda_qt/main_window.cpp:356-432]()

### Screen Rendering

The Qt frontend uses the `ScreenWidget` class to handle rendering of the emulated display:

1. The widget creates an OpenGL context using a platform-independent abstraction
2. The emulator thread uses this context to render the 3DS screens
3. Screen resizing is communicated from the UI thread to the emulator thread

Sources: [include/panda_qt/screen.hpp:10-42](), [src/panda_qt/screen.cpp:20-145]()

### Input Handling

Input handling in the Qt frontend is split between:

1. **Keyboard & Mouse** - Processed through Qt event handlers and sent to the emulator thread via messages
2. **Game Controllers** - Handled using SDL's game controller API and polled in the emulator thread

Sources: [src/panda_qt/main_window.cpp:434-570](), [src/panda_qt/main_window.cpp:572-701]()

## SDL Frontend

The SDL frontend provides a more lightweight implementation focused on simplicity. Unlike the Qt frontend, it runs in a single thread.

### SDL Frontend Architecture

```mermaid
graph TD
    FrontendSDL["FrontendSDL"] --> Emulator["Emulator"]
    FrontendSDL --> SDLWindow["SDL_Window"]
    
    FrontendSDL --> |"initializes"| GLContext["SDL_GLContext"]
    GLContext --> Renderer["Renderer"]
    Emulator --> Renderer
    
    FrontendSDL --> |"polls"| SDLEvents["SDL Events"]
    SDLEvents --> |"keyboard events"| KeyboardInput["Keyboard Input"]
    SDLEvents --> |"mouse events"| MouseInput["Mouse Input"]
    SDLEvents --> |"controller events"| ControllerInput["Controller Input"]
    
    KeyboardInput --> HIDService["HID Service"]
    MouseInput --> HIDService
    ControllerInput --> HIDService
    
    Emulator --> HIDService
    FrontendSDL --> |"main loop"| RunFrame["emu.runFrame()"]
    FrontendSDL --> |"swap buffers"| SwapWindow["SDL_GL_SwapWindow"]
```

The SDL frontend employs a simpler single-threaded design where:

1. The main thread handles both the UI and emulation
2. SDL events are polled and processed in the same loop as the emulation
3. The window is refreshed directly after each emulation frame

Sources: [include/panda_sdl/frontend_sdl.hpp:10-42](), [src/panda_sdl/frontend_sdl.cpp:9-446]()

### Input Handling

The SDL frontend handles input directly in its main loop:

1. SDL events are polled after each emulation frame
2. Keyboard, mouse, and controller inputs are mapped to HID service calls
3. There's no need for thread-safe message passing

Sources: [src/panda_sdl/frontend_sdl.cpp:137-400](), [src/panda_sdl/frontend_sdl.cpp:434-445]()

## Libretro Core

The Libretro core interface allows Panda3DS to be used with libretro-compatible frontends like RetroArch, providing a standardized way to handle emulation.

### Libretro Architecture

```mermaid
graph TD
    RetroArch["RetroArch or other\nlibretro frontend"]
    
    subgraph "Panda3DS Libretro Core"
        RetroAPI["Libretro API\nImplementation"]
        Emulator["Emulator"]
        OpenGLRenderer["OpenGL Renderer"]
        HIDService["HID Service"]
        AudioDevice["Audio Device"]
    end
    
    RetroArch --> |"calls"| RetroAPI
    RetroAPI --> |"retro_init()"| Init["Initialize Core"]
    RetroAPI --> |"retro_load_game()"| LoadGame["Load ROM"]
    RetroAPI --> |"retro_run()"| RunFrame["Run Frame"]
    
    Init --> Emulator
    LoadGame --> Emulator
    RunFrame --> Emulator
    
    Emulator --> OpenGLRenderer
    Emulator --> HIDService
    Emulator --> AudioDevice
    
    RetroArch --> |"provides input via\nretro_input_state_t"| InputMapping["Input Mapping"]
    InputMapping --> HIDService
    
    OpenGLRenderer --> |"outputs to\nrenderbuffer"| RetroArch
    AudioDevice --> |"outputs via\nretro_audio_sample_batch_t"| RetroArch
```

The Libretro core implementation:

1. Maps libretro functions to Panda3DS emulator functions
2. Translates libretro inputs to 3DS inputs
3. Renders to a framebuffer provided by the libretro frontend
4. Provides batched audio samples to the frontend

Sources: [src/libretro_core.cpp:11-446]()

### Configuration 

Libretro configuration is handled through the libretro variables system:

1. Variables are defined by the core in `configInit()`
2. The frontend exposes these settings to the user
3. The core reads updated settings in `configCheckVariables()`

Sources: [src/libretro_core.cpp:170-236]()

## Configuration System

All frontends share a common configuration system based on the `EmulatorConfig` class, which handles:

1. Loading and saving settings from a TOML file
2. Providing default values for various settings
3. Exposing configuration options to the frontends

Key configuration categories include:

| Category | Description | Settings |
|----------|-------------|----------|
| General  | General emulator settings | Discord RPC, App data paths, System language |
| Window   | UI window settings | Size, position, appearance |
| GPU      | Graphics settings | Renderer type, shader options, VSync |
| Audio    | Audio settings | DSP emulation, volume, mute |
| Battery  | Emulated battery settings | Battery percentage, charger status |
| SD       | SD card emulation | Virtual SD, write protection |
| UI       | Frontend UI settings | Theme, icon, language |

Sources: [include/config.hpp:10-126](), [src/config.cpp:18-268]()

## Frontend Comparison

| Feature | Qt Frontend | SDL Frontend | Libretro Core |
|---------|-------------|--------------|---------------|
| **Architecture** | Multi-threaded | Single-threaded | Callback-based |
| **User Interface** | Full GUI with menus, dialogs | Basic window | Provided by libretro frontend |
| **Input Handling** | Qt events + SDL controllers | SDL events | libretro input API |
| **Configuration** | GUI config dialog | Config file | libretro variables |
| **Advanced Features** | Shader editor, cheat editor, Lua scripting | Basic ROM loading | Depends on frontend |
| **Primary Use Case** | Desktop users wanting full features | Lightweight usage | Integration with RetroArch |

Sources: [src/panda_qt/main_window.cpp](), [src/panda_sdl/frontend_sdl.cpp](), [src/libretro_core.cpp]()

---

# Page: Qt Frontend

# Qt Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitfield.hpp](include/bitfield.hpp)
- [include/panda_qt/main_window.hpp](include/panda_qt/main_window.hpp)
- [include/panda_qt/screen.hpp](include/panda_qt/screen.hpp)
- [include/panda_sdl/frontend_sdl.hpp](include/panda_sdl/frontend_sdl.hpp)
- [src/panda_qt/main.cpp](src/panda_qt/main.cpp)
- [src/panda_qt/main_window.cpp](src/panda_qt/main_window.cpp)
- [src/panda_qt/screen.cpp](src/panda_qt/screen.cpp)
- [src/panda_sdl/frontend_sdl.cpp](src/panda_sdl/frontend_sdl.cpp)
- [src/panda_sdl/main.cpp](src/panda_sdl/main.cpp)

</details>



This page documents the Qt-based graphical user interface (GUI) frontend for Panda3DS. The Qt Frontend provides a feature-rich user experience with multiple windows, menus, and interactive components. For information about alternative frontends, see [SDL Frontend](#7.2) and [Libretro Core](#7.3).

## Overview

The Qt Frontend is built using the Qt framework and serves as the primary GUI for Panda3DS. It implements a multi-threaded architecture where the emulator runs in a dedicated thread while the UI remains responsive in the main thread. Communication between threads is managed through a message queue system.

```mermaid
graph TD
    subgraph "Qt Frontend Architecture"
        QtApp["QApplication"]
        MainW["MainWindow"]
        Screen["ScreenWidget"]
        EmulatorT["Emulator Thread"]
        MsgQueue["Message Queue"]
        
        QtApp --> MainW
        MainW --> Screen
        MainW --> EmulatorT
        MainW --> MsgQueue
        EmulatorT <--> MsgQueue
        MsgQueue --> MainW
    end
```

Sources: [src/panda_qt/main.cpp:6-11](), [src/panda_qt/main_window.cpp:16-159](), [src/panda_qt/main_window.cpp:271-275]()

## Thread Management

The Qt Frontend employs a multi-threaded architecture to ensure UI responsiveness. The main window initializes the emulator in the main thread but runs the actual emulation in a separate thread.

```mermaid
sequenceDiagram
    participant Main as "Main Thread (UI)"
    participant Emu as "Emulator Thread"
    participant GPU as "Renderer"
    
    Main->>Main: Create MainWindow
    Main->>Main: Set up UI
    Main->>Emu: Start emulator thread
    
    Emu->>GPU: Initialize graphics context
    Emu->>Emu: Initialize controllers
    
    loop Main Loop
        Emu->>Emu: Process message queue
        Emu->>Emu: Run emulation frame
        Emu->>Emu: Poll controllers
        Emu->>Emu: Update HID inputs
        Emu->>GPU: Swap buffers
    end
    
    Main->>Emu: Send messages (ROM load, keys, etc.)
```

The emulator thread runs continuously, processing messages from the UI thread and running emulation frames. It also handles input polling and graphics rendering.

Sources: [src/panda_qt/main_window.cpp:130-158](), [src/panda_qt/main_window.cpp:161-198]()

## Message Queue System

Communication between the UI thread and emulator thread is handled through a message queue system. Messages are passed as tagged unions with a type field and associated data.

```mermaid
classDiagram
    class MessageType {
        <<enumeration>>
        LoadROM
        Reset
        Pause
        Resume
        TogglePause
        PressKey
        ReleaseKey
        SetCirclePadX
        SetCirclePadY
        LoadLuaScript
        EditCheat
        PressTouchscreen
        ReleaseTouchscreen
        ReloadUbershader
        SetScreenSize
        UpdateConfig
    }
    
    class EmulatorMessage {
        MessageType type
        union {
            path
            key
            circlepad
            string
            cheat
            touchscreen
            screenSize
        }
    }
    
    MainWindow "1" --> "*" EmulatorMessage : uses
    EmulatorMessage --> MessageType : has
```

The UI thread sends messages by adding them to the queue, and the emulator thread processes them during its main loop. This approach ensures thread safety and prevents race conditions.

Sources: [include/panda_qt/main_window.hpp:36-92](), [src/panda_qt/main_window.cpp:271-275](), [src/panda_qt/main_window.cpp:356-431]()

## Main Window

The `MainWindow` class is the central component of the Qt Frontend. It manages the UI layout, menu bar, screen widget, and various dialog windows.

### Menu Structure

The main window provides a menu bar with the following categories:

| Menu | Description | Notable Actions |
|------|-------------|----------------|
| File | File operations | Load game, Load Lua script, Open Panda3DS folder |
| Emulation | Emulation control | Pause, Resume, Reset, Configure |
| Tools | Additional tools | Dump RomFS, Lua Editor, Cheats Editor, Patch Window, Shader Editor |
| About | Information about Panda3DS | About Panda3DS |

Sources: [src/panda_qt/main_window.cpp:32-82]()

### Screen Widget

The `ScreenWidget` class is a custom QWidget that handles rendering of the emulated 3DS screen. It creates an OpenGL context and provides the surface for drawing.

```mermaid
classDiagram
    class ScreenWidget {
        +u32 surfaceWidth
        +u32 surfaceHeight
        +WindowInfo windowInfo
        -std::unique_ptr~GL::Context~ glContext
        +resizeEvent(QResizeEvent*)
        +resizeSurface(u32, u32)
        +GL::Context* getGLContext()
    }
    
    class QWidget {
        <<external>>
    }
    
    ScreenWidget --|> QWidget : inherits
```

The screen widget handles:
- Creating and managing the OpenGL context
- Handling window resize events
- Supporting high DPI displays
- Providing the rendering surface for the emulator

Sources: [include/panda_qt/screen.hpp:10-42](), [src/panda_qt/screen.cpp:21-85]()

## Input Handling

The Qt Frontend supports multiple input methods including keyboard, mouse for touchscreen, and gamepads via SDL integration.

### Keyboard Input

Keyboard input is mapped to 3DS buttons using `InputMappings`. The frontend intercepts key press and release events and sends them to the emulator thread through the message queue.

```mermaid
flowchart TD
    subgraph "Keyboard Input Flow"
        KeyEvent["QKeyEvent"]
        GetMapping["Get HID key mapping"]
        SendMsg["Send message to queue"]
        EmuReceive["Emulator receives input"]
        
        KeyEvent --> GetMapping
        GetMapping --> SendMsg
        SendMsg --> EmuReceive
    end
```

Special keys like F4 and F5 are used for emulator control (pause/resume and reset, respectively).

Sources: [src/panda_qt/main_window.cpp:434-489]()

### Touchscreen Emulation

Mouse events are used to emulate the 3DS touchscreen. The frontend maps mouse coordinates to the touchscreen area and sends appropriate messages to the emulator.

```mermaid
flowchart TD
    subgraph "Touchscreen Input Flow"
        MouseEvent["QMouseEvent"]
        CheckArea["Check if in touchscreen area"]
        ConvertCoords["Convert to 3DS coordinates"]
        SendMsg["Send touchscreen message"]
        
        MouseEvent --> CheckArea
        CheckArea -->|Yes| ConvertCoords
        CheckArea -->|No| SendRelease["Send release message"]
        ConvertCoords --> SendMsg
    end
```

Sources: [src/panda_qt/main_window.cpp:491-534]()

### Gamepad Support

The Qt Frontend integrates SDL for gamepad support. It initializes gamepads, handles connect/disconnect events, and maps gamepad buttons to 3DS inputs.

```mermaid
flowchart TD
    subgraph "Gamepad Input Flow"
        InitSDL["Initialize SDL"]
        OpenController["Open game controller"]
        SetupSensors["Set up controller sensors"]
        PollEvents["Poll SDL events"]
        ProcessButton["Process button events"]
        UpdateAnalog["Update analog stick"]
        UpdateSensors["Update gyro/accelerometer"]
        
        InitSDL --> OpenController
        OpenController --> SetupSensors
        PollEvents --> ProcessButton
        PollEvents --> UpdateAnalog
        PollEvents --> UpdateSensors
    end
```

The frontend also supports motion controls by utilizing the gamepad's gyroscope and accelerometer sensors if available.

Sources: [src/panda_qt/main_window.cpp:572-701]()

## Graphics Rendering

The Qt Frontend primarily uses OpenGL for rendering the emulated screen. The rendering context is created in the emulator thread to ensure proper OpenGL context handling.

```mermaid
flowchart TD
    subgraph "Rendering Pipeline"
        CreateGLContext["Create GL context"]
        MakeCurrent["Make context current for emulator thread"]
        SetVSync["Set VSync according to config"]
        InitGraphics["Initialize graphics context"]
        RunFrame["Run emulation frame"]
        SwapBuffers["Swap GL buffers"]
        
        CreateGLContext --> MakeCurrent
        MakeCurrent --> SetVSync
        SetVSync --> InitGraphics
        InitGraphics --> RunFrame
        RunFrame --> SwapBuffers
        SwapBuffers --> RunFrame
    end
```

The frontend also supports window resizing, which is communicated to the emulator through the message queue to adjust rendering resolution.

Sources: [src/panda_qt/main_window.cpp:130-158](), [src/panda_qt/main_window.cpp:192-198](), [src/panda_qt/screen.cpp:21-85]()

## Additional Windows and Features

The Qt Frontend provides several additional windows for various features:

### Configuration Window

The `ConfigWindow` allows users to modify emulator settings. Changes are sent to the emulator thread through the message queue when applied.

Sources: [src/panda_qt/main_window.cpp:97-104]()

### Lua Editor

The `TextEditorWindow` provides a simple editor for creating and editing Lua scripts that can interact with the emulator.

Sources: [src/panda_qt/main_window.cpp:90](), [src/panda_qt/main_window.cpp:536-542]()

### Cheats Editor

The `CheatsWindow` allows users to create, edit, and manage cheat codes.

Sources: [src/panda_qt/main_window.cpp:88](), [src/panda_qt/main_window.cpp:552-562]()

### Shader Editor

The `ShaderEditorWindow` provides an interface for editing and reloading GPU shaders in real-time.

Sources: [src/panda_qt/main_window.cpp:92-96](), [src/panda_qt/main_window.cpp:544-550]()

## ROM and File Operations

The Qt Frontend supports loading various ROM formats, Lua scripts, and other files through file dialogs or drag-and-drop.

```mermaid
flowchart TD
    subgraph "ROM Loading Process"
        SelectFile["Select ROM file"]
        CreatePath["Create filesystem path"]
        SendLoadMsg["Send LoadROM message"]
        EmuLoadROM["Emulator loads ROM"]
        
        SelectFile --> CreatePath
        CreatePath --> SendLoadMsg
        SendLoadMsg --> EmuLoadROM
    end
```

The frontend supports the following ROM formats: .3ds, .cci, .cxi, .app, .ncch, .3dsx, .elf, and .axf.

Sources: [src/panda_qt/main_window.cpp:200-213]()

## Window Events and Cleanup

The Qt Frontend handles window events like closing properly by:
1. Stopping the emulator thread
2. Saving window position and size settings
3. Cleaning up resources

Sources: [src/panda_qt/main_window.cpp:244-269]()

## Comparison with SDL Frontend

While both the Qt and SDL frontends provide similar functionality, they have distinct differences:

| Feature | Qt Frontend | SDL Frontend |
|---------|-------------|--------------|
| UI | Feature-rich with menus and multiple windows | Minimal, single window |
| Threading | Multi-threaded (UI and emulator threads) | Single-threaded |
| Communication | Message queue system | Direct function calls |
| Graphics | Currently limited to OpenGL | Supports OpenGL, Vulkan, Metal |
| Additional tools | Includes editors and debugging tools | Basic functionality only |

Sources: [src/panda_qt/main_window.cpp](), [src/panda_sdl/frontend_sdl.cpp]()

## Summary

The Qt Frontend provides a comprehensive GUI for Panda3DS with support for all major emulator features. Its multi-threaded architecture ensures a responsive UI while the message queue system provides safe communication between threads. While more complex than the SDL frontend, it offers additional tools and features for users who prefer a full-featured interface.

---

# Page: SDL Frontend

# SDL Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitfield.hpp](include/bitfield.hpp)
- [include/panda_qt/main_window.hpp](include/panda_qt/main_window.hpp)
- [include/panda_qt/screen.hpp](include/panda_qt/screen.hpp)
- [include/panda_sdl/frontend_sdl.hpp](include/panda_sdl/frontend_sdl.hpp)
- [src/panda_qt/main.cpp](src/panda_qt/main.cpp)
- [src/panda_qt/main_window.cpp](src/panda_qt/main_window.cpp)
- [src/panda_qt/screen.cpp](src/panda_qt/screen.cpp)
- [src/panda_sdl/frontend_sdl.cpp](src/panda_sdl/frontend_sdl.cpp)
- [src/panda_sdl/main.cpp](src/panda_sdl/main.cpp)

</details>



The SDL Frontend is a lightweight, minimal user interface for Panda3DS that uses the Simple DirectMedia Layer (SDL) library. It provides window management, input handling, and rendering capabilities with fewer dependencies than the Qt Frontend. For the more feature-rich Qt-based interface, see [Qt Frontend](#7.1).

## Overview

The SDL Frontend creates a simple window for displaying emulated content and handles user inputs through keyboard, mouse, and game controllers. It supports multiple rendering backends (OpenGL, Vulkan, Metal) and provides essential functionality like ROM loading and emulated controller support.

```mermaid
graph TD
    subgraph "SDL Frontend"
        FrontendSDL["FrontendSDL Class"]
        SDLWindow["SDL_Window"]
        GLContext["SDL_GLContext"]
        InputHandling["Input Handling"]
        ControllerSupport["Controller Support"]
    end
    
    subgraph "Core Emulation"
        Emulator["Emulator Instance"]
        Renderer["Renderer"]
        HIDService["HID Service"]
    end
    
    FrontendSDL --> SDLWindow
    FrontendSDL --> GLContext
    FrontendSDL --> InputHandling
    FrontendSDL --> ControllerSupport
    
    FrontendSDL --> Emulator
    SDLWindow --> Renderer
    InputHandling --> HIDService
    ControllerSupport --> HIDService
```

Sources: [include/panda_sdl/frontend_sdl.hpp:1-42](), [src/panda_sdl/frontend_sdl.cpp:1-121]()

## Initialization Process

The SDL Frontend follows a specific initialization sequence to set up the emulation environment:

```mermaid
flowchart TD
    Start["SDL Frontend Start"] --> InitSDL["Initialize SDL\n(Video, Events)"]
    InitSDL --> InitGamepad["Initialize GameController\nAPI"]
    InitGamepad --> DetermineRenderer["Determine Required\nRenderer Type"]
    DetermineRenderer --> SetupWindow["Create SDL Window\nwith Appropriate Flags"]
    
    SetupWindow --> NeedOpenGL{{"Need OpenGL?"}}
    NeedOpenGL -->|"Yes"| SetupGL["Set OpenGL Attributes\n(Core Profile, Version)"]
    SetupGL --> CreateGLContext["Create OpenGL Context"]
    
    CreateGLContext --> GLSuccess{{"Context\nCreated?"}}
    GLSuccess -->|"No"| FallbackGLES["Try OpenGL ES\n(3.1)"]
    GLSuccess -->|"Yes"| InitGLAD["Initialize GLAD"]
    FallbackGLES --> GLESSuccess{{"GLES Context\nCreated?"}}
    GLESSuccess -->|"No"| Panic["Panic: OpenGL\nInit Failed"]
    GLESSuccess -->|"Yes"| InitGLADES["Initialize GLAD\nfor GLES"]
    
    NeedOpenGL -->|"No"| NeedVulkan{{"Need Vulkan?"}}
    NeedVulkan -->|"Yes"| CreateVkWindow["Create Vulkan\nWindow"]
    NeedVulkan -->|"No"| NeedMetal{{"Need Metal?"}}
    NeedMetal -->|"Yes"| CreateMetalWindow["Create Metal\nWindow"]
    
    InitGLAD --> SetVSync["Set VSync\nAccording to Config"]
    InitGLADES --> SetupGLES["Set up GLES\nfor Renderer"]
    SetupGLES --> SetVSync
    CreateVkWindow --> InitGraphics["Initialize Graphics\nContext in Emulator"]
    CreateMetalWindow --> InitGraphics
    SetVSync --> InitGraphics
```

Sources: [src/panda_sdl/frontend_sdl.cpp:9-121]()

## Main Loop

The `run()` method implements the main emulation loop, which continuously processes input events, executes emulation frames, and updates the display:

```mermaid
flowchart TD
    Start["FrontendSDL::run()"] --> WhileRunning["While programRunning = true"]
    
    subgraph "Main Loop"
        WhileRunning --> ProcessHTTP["Process HTTP Server\n(if enabled)"]
        ProcessHTTP --> RunFrame["emu.runFrame()"]
        RunFrame --> PollEvents["Poll SDL Events"]
        
        PollEvents --> EventSwitch{"Event Type?"}
        EventSwitch -->|"SDL_QUIT"| SaveWindowPos["Save Window\nPosition & Size"]
        EventSwitch -->|"SDL_KEYDOWN\nSDL_KEYUP"| HandleKeys["Handle Keyboard\nInput"]
        EventSwitch -->|"SDL_MOUSEBUTTONDOWN\nSDL_MOUSEBUTTONUP"| HandleMouse["Handle Mouse\nInput & Touchscreen"]
        EventSwitch -->|"SDL_MOUSEMOTION"| HandleMotion["Handle Mouse Motion\n& Gyroscope"]
        EventSwitch -->|"SDL_CONTROLLER*"| HandleController["Handle Controller\nInput & Sensors"]
        EventSwitch -->|"SDL_DROPFILE"| HandleDrop["Handle Drag & Drop\n(ROM, Amiibo, Lua)"]
        EventSwitch -->|"SDL_WINDOWEVENT"| HandleResize["Handle Window\nResize"]
        
        HandleKeys --> UpdateCirclePad["Update CirclePad\n(Analog Stick)"]
        HandleMouse --> UpdateTouchscreen["Update Touchscreen\nState"]
        HandleMotion --> UpdateGyroscope["Update Gyroscope\nValues"]
        HandleController --> UpdateControllerState["Update Controller\nState"]
        
        PollEvents --> UpdateController["Update Controller\nAnalog Sticks"]
        UpdateController --> UpdateHID["Update HID Service\nInputs"]
        UpdateHID --> SwapBuffers["SDL_GL_SwapWindow"]
        SwapBuffers --> WhileRunning
    end
    
    SaveWindowPos --> End["Return from run()"]
```

Sources: [src/panda_sdl/frontend_sdl.cpp:125-432]()

## Input Handling

The SDL Frontend maps various input devices to the 3DS controls:

### Keyboard Input

Keyboard keys are mapped to 3DS buttons through the `InputMappings` class. Special keys like F4 and F5 are used for emulator functions like pause and reset.

```
Key mapping examples:
- Arrow keys → D-pad
- A/S/Z/X → A/B/X/Y buttons
- Q/W → L/R buttons
- Enter/Backspace → Start/Select
- I/J/K/L → CirclePad (analog stick)
```

Sources: [src/panda_sdl/frontend_sdl.cpp:155-227]()

### Mouse Input

The mouse is primarily used to interact with the bottom touchscreen of the 3DS:

1. Left clicks are mapped to touchscreen presses
2. Right-click + mouse movement emulates gyroscope input
3. Mouse movement while the touchscreen is pressed updates the touch position

Sources: [src/panda_sdl/frontend_sdl.cpp:229-352]()

### Controller Support

Game controllers are supported through SDL's GameController API:

```mermaid
graph LR
    Controller["SDL_GameController"] --> ButtonMapping["Button Mapping"]
    Controller --> AnalogSticks["Analog Sticks"]
    Controller --> Sensors["Controller Sensors"]
    
    ButtonMapping --> HIDKeys["HID Service Keys"]
    AnalogSticks --> CirclePad["CirclePad Values"]
    Sensors --> MotionControls["Motion Controls\n(Gyro/Accel)"]
    
    subgraph "Button Mappings"
        AButton["A Button → B"]
        BButton["B Button → A"]
        XButton["X Button → Y"]
        YButton["Y Button → X"]
        LButton["L Shoulder → L"]
        RButton["R Shoulder → R"]
        DPad["D-Pad → D-Pad"]
        BackButton["Back → Select"]
        StartButton["Start → Start"]
    end
```

Sources: [src/panda_sdl/frontend_sdl.cpp:267-369](), [src/panda_sdl/frontend_sdl.cpp:434-445]()

## Graphics Context Setup

The SDL Frontend supports multiple rendering backends:

| Renderer Type | Window Flag      | Context Setup               | Notes                                 |
|---------------|------------------|-----------------------------|-----------------------------------------|
| OpenGL        | SDL_WINDOW_OPENGL| GL 4.1 Core (3.3 fallback)  | Falls back to GLES 3.1 if needed      |
| Vulkan        | SDL_WINDOW_VULKAN| None (handled by emulator)  | Only if PANDA3DS_ENABLE_VULKAN defined|
| Metal         | SDL_WINDOW_METAL | None (handled by emulator)  | Only if PANDA3DS_ENABLE_METAL defined |
| Software      | SDL_WINDOW_OPENGL| GL 3.3 Core                 | Uses OpenGL for rendering              |
| Null          | SDL_WINDOW_OPENGL| GL 3.3 Core                 | Uses OpenGL for rendering              |

The choice of renderer is determined by the emulator configuration.

Sources: [src/panda_sdl/frontend_sdl.cpp:31-120]()

## ROM Loading and Drag-and-Drop Support

The SDL Frontend supports loading ROMs via:

1. Command line arguments: `./panda3ds_sdl path/to/rom.3ds`
2. Drag-and-drop: Dropping files onto the SDL window

Additionally, Amiibo files (`.amiibo`) and Lua scripts (`.lua`) can be loaded via drag-and-drop.

Sources: [src/panda_sdl/frontend_sdl.cpp:123](), [src/panda_sdl/frontend_sdl.cpp:372-389](), [src/panda_sdl/main.cpp:3-17]()

## Motion Controls

The SDL Frontend provides two methods for motion control input:

1. **Mouse-based emulation**: Right-click + mouse movement is used to emulate gyroscope rotation
2. **Controller sensors**: For controllers with built-in gyroscope and accelerometer sensors (like DualSense/DualShock controllers)

The `setupControllerSensors` method enables sensors when available, and controller sensor data is converted to appropriate 3DS motion control values.

Sources: [src/panda_sdl/frontend_sdl.cpp:338-352](), [src/panda_sdl/frontend_sdl.cpp:354-369](), [src/panda_sdl/frontend_sdl.cpp:434-445]()

## Compared to Other Frontends

The SDL Frontend differs from other Panda3DS frontends in several key ways:

| Feature                | SDL Frontend            | Qt Frontend                 | Libretro Frontend        |
|------------------------|--------------------------|-----------------------------|--------------------------|
| **UI Complexity**      | Minimal                  | Full GUI with menus         | Depends on host frontend |
| **Dependencies**       | SDL2 only                | Qt + SDL2                   | Libretro API             |
| **Configuration**      | Config file only         | GUI configuration           | Libretro options         |
| **Visual Style**       | Single window            | Multiple windows            | Integrated in host       |
| **Special Features**   | Lightweight, portable    | Shader editor, Lua editor   | Integration with frontends |
| **Threading Model**    | Single thread            | Emulator in separate thread | Controlled by host       |

Sources: [src/panda_sdl/frontend_sdl.cpp:1-445](), [src/panda_qt/main_window.cpp:1-702]()

---

# Page: Libretro Core

# Libretro Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/config.hpp](include/config.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [src/config.cpp](src/config.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/renderer.cpp](src/renderer.cpp)

</details>



## Purpose and Scope

This document details the Libretro Core implementation in Panda3DS, which allows the emulator to be loaded as a core in Libretro-compatible frontends such as RetroArch. The Libretro Core provides a standardized interface for handling input, video output, audio output, and configuration, enabling Panda3DS to operate within the Libretro ecosystem.

For information about other user interfaces, see the [Qt Frontend](#7.1) and [SDL Frontend](#7.2) documentation.

## Architecture Overview

The Panda3DS Libretro Core serves as a bridge between the Libretro frontend (e.g., RetroArch) and the Panda3DS emulator core. It translates Libretro API calls into appropriate actions within the emulator.

### Libretro Integration Architecture

```mermaid
flowchart TD
    subgraph "Libretro Frontend"
        retro_run["retro_run()"]
        retro_load["retro_load_game()"]
        input["Input Callbacks"]
        video["Video Callbacks"]
        audio["Audio Callbacks"]
        config["Configuration Variables"]
    end

    subgraph "Panda3DS Libretro Core"
        libCore["Libretro Interface Implementation"]
        configManager["Configuration Management"]
        inputHandler["Input Handler"]
        videoInit["Video Context Initialization"]
    end

    subgraph "Panda3DS Emulator Core"
        emulator["Emulator Class"]
        renderer["OpenGL Renderer"]
        hid["HID Service"]
        audioDevice["Audio Device"]
        memory["Memory System"]
    end

    retro_load --> libCore
    retro_run --> libCore
    input --> inputHandler
    video --> libCore
    audio --> libCore
    config --> configManager

    libCore --> emulator
    inputHandler --> hid
    videoInit --> renderer
    configManager --> emulator
    
    emulator --> renderer
    emulator --> audioDevice
    emulator --> memory
    
    renderer --> video
    audioDevice --> audio
```

Sources: [src/libretro_core.cpp:300-315](), [src/libretro_core.cpp:327-394]()

### Lifecycle and Data Flow

```mermaid
sequenceDiagram
    participant Frontend as Libretro Frontend
    participant Core as Panda3DS Libretro Core
    participant Emulator as Panda3DS Emulator
    
    Frontend->>Core: retro_init()
    Core->>Emulator: Create Emulator instance
    
    Frontend->>Core: retro_load_game()
    Core->>Core: configInit() & configUpdate()
    Core->>Core: inputInit() & videoInit()
    Core->>Emulator: loadROM()
    
    loop Every Frame
        Frontend->>Core: retro_run()
        Core->>Core: configCheckVariables()
        Core->>Core: Process input
        Core->>Emulator: Update HID state
        Core->>Emulator: runFrame()
        Emulator->>Core: Render frame
        Core->>Frontend: Send frame via video callback
        Core->>Frontend: Send audio via audio callback
    end
    
    Frontend->>Core: retro_unload_game()
    Frontend->>Core: retro_deinit()
```

Sources: [src/libretro_core.cpp:280-294](), [src/libretro_core.cpp:327-394]()

## Libretro API Implementation

The Panda3DS Libretro Core implements all the required Libretro API functions to interface with Libretro frontends.

### Core Lifecycle Functions

| Function | Purpose |
|----------|---------|
| `retro_init` | Creates the emulator instance and sets up the environment |
| `retro_deinit` | Destroys the emulator instance |
| `retro_run` | Runs a single frame of emulation |
| `retro_reset` | Resets the emulator |
| `retro_load_game` | Loads a ROM file |
| `retro_unload_game` | Unloads the current ROM |

Sources: [src/libretro_core.cpp:280-294](), [src/libretro_core.cpp:300-315](), [src/libretro_core.cpp:319-326](), [src/libretro_core.cpp:327-394]()

### System Information

The core provides system information to the frontend through the `retro_get_system_info` and `retro_get_system_av_info` functions:

```
Valid Extensions: 3ds, 3dsx, elf, axf, cci, cxi, app
Library Name: Panda3DS
Block Extract: false
Need Fullpath: true
```

The AV information specifies:
- Screen resolution: Equal to the emulator's width/height
- Aspect ratio: 5:6
- FPS: 60.0
- Sample rate: 32768 Hz

Sources: [src/libretro_core.cpp:238-256]()

## Configuration System

### Configuration Variables

The Libretro Core exposes various configuration options to the frontend. These are defined in the `configInit` function and processed in `configUpdate`.

Key configuration variables include:

| Variable | Purpose | Default |
|----------|---------|---------|
| `panda3ds_use_shader_jit` | Enable PICA shader JIT | Platform-dependent |
| `panda3ds_accelerate_shaders` | Run 3DS shaders on GPU | Platform-dependent |
| `panda3ds_use_ubershader` | Use ubershaders | Platform-dependent |
| `panda3ds_use_vsync` | Enable VSync | Enabled |
| `panda3ds_system_language` | System language | English |
| `panda3ds_dsp_emulation` | DSP emulation mode | HLE |
| `panda3ds_use_audio` | Enable audio | Enabled for Libretro |
| `panda3ds_audio_volume` | Audio volume | 100 |
| `panda3ds_mute_audio` | Mute audio | Disabled |
| `panda3ds_use_virtual_sd` | Enable virtual SD card | Enabled |
| `panda3ds_battery_level` | Battery percentage | 5 |
| `panda3ds_use_charger` | Charger plugged | Enabled |

Sources: [src/libretro_core.cpp:170-195](), [src/libretro_core.cpp:198-227](), [include/config.hpp:52-56]()

### Configuration Handling

The configuration flow works as follows:

1. `configInit` defines the configuration variables available to the frontend
2. `configUpdate` reads the current values and updates the emulator's configuration
3. `configCheckVariables` is called every frame to detect changes in configuration

The configuration is stored in the emulator's `EmulatorConfig` object, which is saved to a file in the save directory.

Sources: [src/libretro_core.cpp:198-236](), [src/config.cpp:152-214]()

## Input Handling

### Button Mapping

The Libretro Core maps standard Libretro input controls to 3DS controls:

| Libretro Input | 3DS Input |
|----------------|-----------|
| JOYPAD_A | A Button |
| JOYPAD_B | B Button |
| JOYPAD_X | X Button |
| JOYPAD_Y | Y Button |
| JOYPAD_L | L Button |
| JOYPAD_R | R Button |
| JOYPAD_START | Start Button |
| JOYPAD_SELECT | Select Button |
| JOYPAD_UP | D-Pad Up |
| JOYPAD_DOWN | D-Pad Down |
| JOYPAD_LEFT | D-Pad Left |
| JOYPAD_RIGHT | D-Pad Right |
| ANALOG_LEFT_X | Circle Pad X |
| ANALOG_LEFT_Y | Circle Pad Y |

Sources: [src/libretro_core.cpp:106-138](), [src/libretro_core.cpp:335-356]()

### Touchscreen Emulation

The Libretro Core emulates the 3DS touchscreen using the mouse and pointer devices:

1. The frontend provides pointer coordinates and pressed state
2. The core transforms these coordinates to match the 3DS bottom screen
3. Touch input is sent to the emulator's HID service

Touchscreen input is active when either:
- The mouse left button is pressed within the bottom screen area
- A pointer (e.g., touchscreen on mobile devices) is pressed within the bottom screen area

Sources: [src/libretro_core.cpp:358-386]()

## Graphics System

### OpenGL Context Initialization

The Libretro Core uses OpenGL for rendering. It attempts to initialize different OpenGL contexts in the following order:

1. Use the frontend's preferred context type
2. OpenGL Core (v4.1)
3. OpenGL (v3.1)
4. OpenGL ES 3 (v3.1)

This ensures compatibility with a wide range of platforms, including those that only support OpenGL ES.

```mermaid
flowchart TD
    start["videoInit()"]
    checkPreferred{"Has Frontend\nPreferred\nContext?"}
    tryPreferred["Try Frontend Preferred Context"]
    tryGLCore["Try OpenGL Core 4.1"]
    tryGL["Try OpenGL 3.1"]
    tryGLES["Try OpenGL ES 3.1"]
    setNone["Set Context = NONE"]
    
    start --> checkPreferred
    checkPreferred -->|Yes| tryPreferred
    checkPreferred -->|No| tryGLCore
    tryPreferred -->|Success| finish["Return"]
    tryPreferred -->|Failure| tryGLCore
    tryGLCore -->|Success| finish
    tryGLCore -->|Failure| tryGL
    tryGL -->|Success| finish
    tryGL -->|Failure| tryGLES
    tryGLES -->|Success| finish
    tryGLES -->|Failure| setNone --> finish
```

Sources: [src/libretro_core.cpp:60-101]()

### OpenGL Function Loading

After a context is created, the core loads OpenGL functions using GLAD, a loader-generator for OpenGL:

- For OpenGL, it uses `gladLoadGLLoader`
- For OpenGL ES, it uses `gladLoadGLES2Loader`

The function addresses are obtained from the Libretro frontend using `hwRender.get_proc_address`.

Sources: [src/libretro_core.cpp:34-58]()

### Frame Rendering

During each `retro_run` call, the rendering process works as follows:

1. Set the current framebuffer to the one provided by the frontend
2. Reset the OpenGL state manager
3. Process inputs
4. Run a frame of emulation
5. Send the rendered frame to the frontend via the video callback

The frame is rendered directly to the framebuffer provided by the frontend, which eliminates the need for copying the rendered image.

Sources: [src/libretro_core.cpp:327-394]()

## Audio System

The Libretro Core handles audio through batch processing:

1. The emulator generates audio samples during emulation
2. After rendering a frame, `audioDevice.renderBatch` is called
3. This function passes the audio samples to the frontend via the audio batch callback

For the Libretro Core, audio is enabled by default, unlike other frontends:

```c++
#if defined(__LIBRETRO__)
static constexpr bool audioEnabledDefault = true;
#else
static constexpr bool audioEnabledDefault = false;
#endif
```

Sources: [src/libretro_core.cpp:393](), [include/config.hpp:52-56]()

## Additional Features

### Cheat Support

The Libretro Core supports cheats through the standard Libretro cheat interface:

- `retro_cheat_reset`: Resets all cheats
- `retro_cheat_set`: Enables or disables a cheat

Cheats are processed as hexadecimal code sequences. The core removes all non-hexadecimal characters from the cheat code before parsing.

Sources: [src/libretro_core.cpp:425-445]()

### Memory Access

The core provides access to the emulator's FCRAM (main memory) through the memory interface:

- `retro_get_memory_data`: Returns a pointer to FCRAM
- `retro_get_memory_size`: Returns the size of FCRAM (0x4000000 bytes)

This allows frontends to access the emulator's memory for features like memory viewers and RAM search.

Sources: [src/libretro_core.cpp:409-423]()

### Save Data Handling

The Libretro Core uses the save directory provided by the frontend for:

1. Emulator configuration file
2. Emulator data files (stored in "Emulator Files" subdirectory)
3. Save data for games

These paths are determined through the `Emulator::getConfigPath` and `Emulator::getAppDataRoot` functions.

Sources: [src/libretro_core.cpp:26-32](), [src/libretro_core.cpp:284-291]()

## Limitations

- Save states are not currently implemented (the `retro_serialize` and `retro_unserialize` functions return false)
- Only the OpenGL renderer is supported in the Libretro core
- Some features available in other frontends may not be accessible through the Libretro interface

Sources: [src/libretro_core.cpp:398-404](), [src/libretro_core.cpp:201]()

---

# Page: ROM Loading

# ROM Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [docs/img/KirbyAndroid.png](docs/img/KirbyAndroid.png)
- [docs/img/KirbyRobobot.png](docs/img/KirbyRobobot.png)
- [include/crypto/aes_engine.hpp](include/crypto/aes_engine.hpp)
- [include/helpers.hpp](include/helpers.hpp)
- [include/loader/3dsx.hpp](include/loader/3dsx.hpp)
- [include/loader/ncch.hpp](include/loader/ncch.hpp)
- [include/loader/ncsd.hpp](include/loader/ncsd.hpp)
- [readme.md](readme.md)
- [src/core/crypto/aes_engine.cpp](src/core/crypto/aes_engine.cpp)
- [src/core/loader/3dsx.cpp](src/core/loader/3dsx.cpp)
- [src/core/loader/elf.cpp](src/core/loader/elf.cpp)
- [src/core/loader/ncch.cpp](src/core/loader/ncch.cpp)
- [src/core/loader/ncsd.cpp](src/core/loader/ncsd.cpp)

</details>



This document describes the ROM loading system in Panda3DS, which is responsible for parsing various ROM/executable formats, decrypting them if necessary, and mapping their contents into the emulated 3DS memory. This process is a crucial initial step in the emulation pipeline that prepares the environment for execution.

## Supported ROM Formats

Panda3DS supports multiple ROM and executable formats, each with its own loading mechanism:

| Format | File Extensions | Description |
|--------|----------------|-------------|
| NCSD | .3ds, .cci | Nintendo 3DS ROM format containing multiple partitions |
| NCCH | .cxi, .app, .ncch | Nintendo 3DS executable format |
| 3DSX | .3dsx | Homebrew executable format |
| ELF | .elf, .axf | Standard executable format |

Sources: [readme.md:69-73]()

## ROM Loading Flow

### ROM Format Detection and Loading Process

```mermaid
flowchart TD
    subgraph "ROM Loading Process"
        Start["User Input ROM File"] --> CheckFormat{"Determine Format"}
        
        CheckFormat -->|".3ds, .cci"| LoadNCSD["Memory::loadNCSD"]
        CheckFormat -->|".cxi, .app, .ncch"| LoadCXI["Memory::loadCXI"]
        CheckFormat -->|".3dsx"| Load3DSX["Memory::load3DSX"]
        CheckFormat -->|".elf, .axf"| LoadELF["Memory::loadELF"]
        
        LoadNCSD --> ParseNCSD["Parse NCSD Header<br>and Partitions"]
        ParseNCSD --> CheckNCSDEncryption{"Is Encrypted?"}
        
        LoadCXI --> ParseNCCH["Parse NCCH Header"]
        ParseNCCH --> CheckCXIEncryption{"Is Encrypted?"}
        
        CheckNCSDEncryption -->|"Yes"| NeedKeysNCSD{"Have AES Keys?"}
        NeedKeysNCSD -->|"No"| ErrorNoKeys["Error: Missing Keys"]
        NeedKeysNCSD -->|"Yes"| DecryptNCSD["Decrypt with AESEngine"]
        CheckNCSDEncryption -->|"No"| MapCXI["Memory::mapCXI"]
        DecryptNCSD --> MapCXI
        
        CheckCXIEncryption -->|"Yes"| NeedKeysCXI{"Have AES Keys?"}
        NeedKeysCXI -->|"No"| ErrorNoKeys
        NeedKeysCXI -->|"Yes"| DecryptCXI["Decrypt with AESEngine"]
        CheckCXIEncryption -->|"No"| MapCXI
        DecryptCXI --> MapCXI
        
        Load3DSX --> Parse3DSX["Parse 3DSX Header"]
        Parse3DSX --> Map3DSX["Memory::map3DSX"]
        
        LoadELF --> ParseELF["Parse ELF with ELFIO"]
        ParseELF --> MapELF["Map ELF Segments"]
        
        MapCXI --> SetEntryPoint["Set CPU Entry Point"]
        Map3DSX --> SetEntryPoint
        MapELF --> SetEntryPoint
        
        SetEntryPoint --> End["Begin Emulation"]
    end
```

Sources: [src/core/loader/ncsd.cpp:86-157](), [src/core/loader/ncsd.cpp:159-207](), [src/core/loader/3dsx.cpp:234-288](), [src/core/loader/elf.cpp:8-69]()

## Format-Specific Loading Mechanisms

### NCSD Loading (.3ds, .cci)

NCSD files are Nintendo 3DS ROM containers with up to 8 partitions. The loading process:

1. Opens and validates the file by checking for "NCSD" magic at offset 0x100
2. Parses the header to get the media size
3. Reads the partition table at offset 0x120, which contains offsets and lengths for up to 8 partitions
4. For each partition, initializes the corresponding NCCH structure
5. Focuses on partition 0 (the CXI partition), which contains the executable
6. Maps the CXI to memory by calling `mapCXI()`

Sources: [src/core/loader/ncsd.cpp:86-157]()

### NCCH/CXI Loading (.cxi, .app, .ncch)

CXI files are directly loadable NCCH executables. The emulator:

1. Creates a dummy NCSD structure with a single partition
2. Sets up the CXI partition's information
3. Loads the NCCH header and validates it
4. Maps the executable to memory using the same `mapCXI()` function used for NCSD files

Sources: [src/core/loader/ncsd.cpp:159-207]()

### 3DSX Loading (.3dsx)

3DSX is a homebrew executable format. The loading process:

1. Opens and validates the file by checking for "3DSX" magic
2. Reads the 3DSX header to get segment sizes and relocation information
3. Loads code, rodata, and data segments
4. Processes relocations to fix addresses
5. Optionally initializes a PRM (parameter) structure for homebrew applications
6. Maps segments to memory with appropriate permissions

Sources: [src/core/loader/3dsx.cpp:234-288](), [src/core/loader/3dsx.cpp:28-232]()

### ELF Loading (.elf, .axf)

ELF is a standard executable format. The emulator:

1. Uses the ELFIO library to parse the ELF file
2. Iterates through ELF segments
3. Maps each segment to memory with permissions based on ELF flags
4. Sets the region to USA by default (ELF doesn't specify regions)

Sources: [src/core/loader/elf.cpp:8-69]()

## Decryption Process

For encrypted ROMs, Panda3DS uses the `Crypto::AESEngine` class:

```mermaid
flowchart TD
    subgraph "Decryption Process"
        Start["Encrypted NCCH/NCSD"] --> LoadKeys["Load AES Keys<br>from aes_keys.txt"]
        LoadKeys --> CheckKeyType{"Encryption Type?"}
        
        CheckKeyType -->|"Fixed Key"| UseZeroKey["Use Zero Key"]
        CheckKeyType -->|"Normal"| UseKeySlot["Use Normal Keyslot"]
        CheckKeyType -->|"Seed-based"| CheckSeed{"Have Seed?"}
        
        CheckSeed -->|"No"| SeedError["Error: Missing Seed"]
        CheckSeed -->|"Yes"| CalculateSeedKey["Calculate Key<br>from Seed & KeyY"]
        
        UseZeroKey --> DecryptSections["Decrypt Necessary Sections"]
        UseKeySlot --> DecryptSections
        CalculateSeedKey --> DecryptSections
        
        DecryptSections --> DecryptedNCCH["Decrypted NCCH/NCSD"]
    end
```

Key aspects of the decryption process:

1. AES keys are loaded from "aes_keys.txt" in the emulator's sysdata directory
2. For seed-based encryption, seeds are loaded from "seeddb.bin"
3. The NCCH header contains flags indicating encryption type
4. Different sections (ExeFS, RomFS) may use different keys
5. CryptoPP library is used for the actual AES-CTR decryption

Sources: [src/core/loader/ncch.cpp:14-274](), [src/core/crypto/aes_engine.cpp:13-153](), [include/crypto/aes_engine.hpp:15-178]()

## Memory Mapping

After loading and decryption (if needed), the ROM segments must be mapped into the emulated 3DS memory:

```mermaid
flowchart TD
    subgraph "Memory Mapping Process"
        ROM["ROM File Contents"] --> ExtractSections["Extract Code Sections"]
        
        ExtractSections --> TextSeg["Text Segment"]
        ExtractSections --> RodataSeg["Rodata Segment"]
        ExtractSections --> DataSeg["Data Segment"]
        ExtractSections --> BSSSeg["BSS Segment<br>(Initialize to 0)"]
        
        AllocateStack["Allocate Stack"] --> StackMem["Stack Memory"]
        
        TextSeg --> VirtualMap["Map to Virtual Memory"]
        RodataSeg --> VirtualMap
        DataSeg --> VirtualMap
        BSSSeg --> VirtualMap
        StackMem --> VirtualMap
        
        VirtualMap --> SetPermissions["Set Memory Permissions"]
        
        SetPermissions --> TextPerms["Text: Read+Execute"]
        SetPermissions --> RodataPerms["Rodata: Read-only"]
        SetPermissions --> DataPerms["Data: Read+Write"]
        SetPermissions --> BSSPerms["BSS: Read+Write"]
        SetPermissions --> StackPerms["Stack: Read+Write"]
        
        TextPerms --> SetEntryPoint["Set CPU Entry Point<br>to Text Start"]
    end
```

The memory mapping process involves:

1. Extracting code, rodata, data, and BSS sections from the ROM
2. Calculating required memory sizes (aligned to page boundaries)
3. Allocating stack space for the main thread
4. Finding physical address space in FCRAM
5. Copying the ROM segments to that physical space
6. Setting up virtual memory mappings with appropriate permissions:
   - Text segment (code) → Read+Execute
   - Rodata segment (constants) → Read-only
   - Data segment (initialized variables) → Read+Write
   - BSS segment (uninitialized variables) → Read+Write (zeroed)
7. Setting the CPU entry point to the start of the text segment

Sources: [src/core/loader/ncsd.cpp:8-84](), [src/core/loader/3dsx.cpp:28-232](), [src/core/loader/elf.cpp:8-69]()

## Region Detection

During ROM loading, Panda3DS also detects the intended region for the game:

1. For NCCH files, it reads the SMDH (icon) file in the ExeFS
2. It extracts the region lockout information from the SMDH
3. It sets the emulated console region accordingly
4. If no region is detected, it defaults to USA for CXI files

Region detection affects system behavior and service initialization to match the expected environment for the game.

Sources: [src/core/loader/ncch.cpp:276-320](), [src/core/loader/ncsd.cpp:8-84]()

## Encryption Key Management

To load encrypted ROMs, users must provide encryption keys:

1. Create a `sysdata` folder in the emulator's app data directory
2. Add a file called `aes_keys.txt` containing the necessary keys
3. For seed-based encryption, add a `seeddb.bin` file with title seeds
4. The key file format uses lines like `slot0x2CKeyX=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`
5. The generator constant is required in the format `generator=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`

The AESEngine supports various key slots used by the 3DS, including:
- NCCHKey0 (0x2C)
- NCCHKey1 (0x25)
- NCCHKey2 (0x18)
- NCCHKey3 (0x1B)

Sources: [include/crypto/aes_engine.hpp:88-93](), [src/core/crypto/aes_engine.cpp:13-153]()

## CXI Mapping Process

The CXI mapping process (the final stage for commercial games) includes:

1. Extracting text, rodata, data, and BSS segment information
2. Allocating stack for the main thread
3. Calculating memory requirements and finding available FCRAM space
4. Copying ROM segments to FCRAM
5. Setting up virtual memory mappings with appropriate permissions
6. Setting the entrypoint to the start of the text segment
7. Detecting and setting the game's region

Sources: [src/core/loader/ncsd.cpp:8-84]()

---

# Page: NCSD and NCCH Formats

# NCSD and NCCH Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/crypto/aes_engine.hpp](include/crypto/aes_engine.hpp)
- [include/helpers.hpp](include/helpers.hpp)
- [include/loader/ncch.hpp](include/loader/ncch.hpp)
- [include/loader/ncsd.hpp](include/loader/ncsd.hpp)
- [src/core/crypto/aes_engine.cpp](src/core/crypto/aes_engine.cpp)
- [src/core/loader/elf.cpp](src/core/loader/elf.cpp)
- [src/core/loader/ncch.cpp](src/core/loader/ncch.cpp)
- [src/core/loader/ncsd.cpp](src/core/loader/ncsd.cpp)

</details>



## Purpose and Scope

This document explains the Nintendo Card Secure Data (NCSD) and Nintendo Card Content Header (NCCH) formats used in Nintendo 3DS ROM files, and how Panda3DS loads and processes these formats. NCSD is the container format used for complete 3DS ROM images (.3ds, .cci files), while NCCH is the format used for executable content, which can exist either as partitions within an NCSD file or as standalone files (.cxi, .app, .ncch).

For information about loading other ROM formats like 3DSX homebrew files, see [3DSX Format](#8.2).

## File Format Overview

```mermaid
graph TD
    subgraph "NCSD Format (.3ds/.cci)"
        NCSD_Header["NCSD Header"]
        NCSD_PartitionTable["Partition Table"]
        
        NCSD_Header --> NCSD_PartitionTable
        NCSD_PartitionTable --> Partition0["Partition 0 (CXI)"]
        NCSD_PartitionTable --> Partition1["Partition 1 (Manual)"]
        NCSD_PartitionTable --> Partition2["Partition 2 (Download Play)"]
        NCSD_PartitionTable --> OtherPartitions["Partitions 3-7"]
    end
    
    subgraph "NCCH Format (.cxi/.app/.ncch)"
        NCCH_Header["NCCH Header"]
        NCCH_ExtHeader["Extended Header"]
        ExeFS["ExeFS (Executable FS)"]
        RomFS["RomFS (Read-only FS)"]
        
        NCCH_Header --> NCCH_ExtHeader
        NCCH_Header --> ExeFS
        NCCH_Header --> RomFS
        
        ExeFS --> CodeFile[".code file"]
        ExeFS --> IconFile[".icon file (SMDH)"]
        ExeFS --> OtherFiles["Other files"]
    end
    
    Partition0 --> NCCH_Format["NCCH Format"]
    NCCH_Format -.-> NCCH_Header
```

Sources: [include/loader/ncsd.hpp](), [include/loader/ncch.hpp](), [src/core/loader/ncsd.cpp](), [src/core/loader/ncch.cpp]()

## NCSD Format Details

The NCSD format is a container format for 3DS ROM files, typically with extensions `.3ds` or `.cci`. It consists of a header followed by up to 8 partitions.

### NCSD Header Structure

The NCSD header starts at offset 0x100 in the file and contains:
- Magic value "NCSD" (used for format identification)
- Size of the entire image (in media units of 0x200 bytes)
- Partition table starting at offset 0x120 (containing offset and length for each partition)

Each partition in an NCSD file is an NCCH container. The first partition (Partition 0) is typically the CXI (executable) partition that contains the actual game code.

```mermaid
classDiagram
    class NCSD {
        +mediaUnit: 0x200
        +size: u64
        +entrypoint: u32
        +partitions[8]: Partition
    }
    
    class Partition {
        +offset: u64
        +length: u64
        +ncch: NCCH
    }
    
    NCSD "1" --> "8" Partition
```

Sources: [include/loader/ncsd.hpp:7-21](), [src/core/loader/ncsd.cpp:86-157]()

## NCCH Format Details

The NCCH format is used for executable content on the 3DS. It can exist either as a partition within an NCSD file or as a standalone file (with extensions like `.cxi`, `.app`, or `.ncch`).

### NCCH Header Structure

The NCCH header starts at the beginning of the NCCH container and includes:
- Magic value "NCCH" at offset 0x100
- Size (in media units of 0x200 bytes)
- Program ID (title ID)
- Flags (at offset 0x188+)
  - Secondary key slot
  - New3DS compatibility flag
  - Fixed crypto key flag
  - Mount RomFS flag
  - Encryption flag
  - Seed crypto flag
- Offsets and sizes for:
  - Extended header
  - ExeFS (Executable File System)
  - RomFS (Read-only File System)

```mermaid
classDiagram
    class NCCH {
        +partitionIndex: u64
        +programID: u64
        +fileOffset: u64
        +size: u64
        +isNew3DS: bool
        +encrypted: bool
        +fixedCryptoKey: bool
        +seedCrypto: bool
        +mountRomFS: bool
        +secondaryKeySlot: u8
        +stackSize: u32
        +bssSize: u32
        +exheaderSize: u32
        +saveDataSize: u64
        +exheaderInfo: FSInfo
        +exeFS: FSInfo
        +romFS: FSInfo
        +text: CodeSetInfo
        +rodata: CodeSetInfo
        +data: CodeSetInfo
        +codeFile: vector~u8~
        +region: optional~Regions~
    }
    
    class FSInfo {
        +offset: u64
        +size: u64
        +hashRegionSize: u64
        +encryptionInfo: optional~EncryptionInfo~
    }
    
    class CodeSetInfo {
        +address: u32
        +pageCount: u32
        +size: u32
    }
    
    class EncryptionInfo {
        +normalKey: AESKey
        +initialCounter: AESKey
    }
    
    NCCH "1" --> "3" FSInfo
    NCCH "1" --> "3" CodeSetInfo
    FSInfo "0..1" --> "1" EncryptionInfo
```

Sources: [include/loader/ncch.hpp:11-89](), [src/core/loader/ncch.cpp:14-274]()

### Extended Header

The extended header contains additional information about the executable:
- Save data size
- Code compression flag
- Stack size
- BSS size
- Code section layout:
  - Text section (code)
  - Rodata section (read-only data)
  - Data section

Sources: [src/core/loader/ncch.cpp:126-189]()

### ExeFS (Executable File System)

The ExeFS contains up to 10 files, including:
- `.code`: The main executable code (may be compressed with LZ77)
- `icon`: The SMDH file containing icon and application metadata
- Other application-specific files

The SMDH file (found in the `icon` entry) contains region information, determining which regions the game is allowed to run in.

Sources: [src/core/loader/ncch.cpp:192-260](), [src/core/loader/ncch.cpp:276-320]()

### RomFS (Read-only File System)

The RomFS contains the game's read-only data, such as assets, textures, and other non-executable content.

Sources: [src/core/loader/ncch.cpp:268-270]()

## Encryption System

NCCH content can be encrypted using AES encryption. The encryption system is complex and involves multiple keys:

```mermaid
flowchart TD
    subgraph "Encryption Process"
        ProgramID["Program ID"] --> SeedCheck{"Seed Crypto?"}
        SeedCheck -->|"Yes"| SeedDB["Seed Database"]
        SeedCheck -->|"No"| PrimaryKeyY["Primary KeyY"]
        
        SeedDB --> Seed["Title-specific Seed"]
        Seed --> SHA256["SHA256 Hash"]
        PrimaryKeyY --> SHA256
        SHA256 --> SecondaryKeyY["Secondary KeyY"]
        
        PrimaryKeyY --> KeySlot["Key Slot Computation"]
        SecondaryKeyY --> KeySlot
        
        KeySlot --> GetPrimaryKey["Get Primary Key"]
        KeySlot --> GetSecondaryKey["Get Secondary Key"]
        
        GetPrimaryKey --> ExheaderKey["Exheader & ExeFS Key"]
        GetSecondaryKey --> RomFSKey["RomFS Key"]
        
        FixedKey{"Fixed Crypto Key?"} -->|"Yes"| ZeroKey["Zero Key"]
        FixedKey -->|"No"| Keyslots["Normal Key Slots"]
        
        ExheaderKey --> DecryptExheader["Decrypt Exheader"]
        ExheaderKey --> DecryptExeFS["Decrypt ExeFS"]
        RomFSKey --> DecryptRomFS["Decrypt RomFS"]
    end
```

Key features of the encryption system:
1. Primary and secondary keys are derived from KeyX, KeyY and a generator constant
2. Different sections use different keys:
   - Exheader and ExeFS (except `.code`) use the primary key
   - The `.code` file and RomFS use the secondary key
3. Seed-based encryption uses a SHA256 hash of the primary key and a title-specific seed
4. Keys are loaded from a key file (`aes_keys.txt`) and seeds from a seed database (`seeddb.bin`)

Sources: [src/core/loader/ncch.cpp:66-124](), [src/core/loader/ncch.cpp:322-386](), [src/core/crypto/aes_engine.cpp:12-154](), [include/crypto/aes_engine.hpp:15-178]()

## Loading Process

The following diagram illustrates how NCSD and NCCH files are loaded in Panda3DS:

```mermaid
flowchart TD
    subgraph "ROM Loading Process"
        LoadROM["Memory::loadNCSD/loadCXI"]
        ReadHeader["Read Header"]
        CheckMagic{"Check Magic"}
        ParsePartitions["Parse Partitions"]
        LoadNCCH["Load NCCH for Each Partition"]
        MapCXI["Map CXI to Memory"]
        
        LoadROM --> ReadHeader
        ReadHeader --> CheckMagic
        CheckMagic -->|"Valid"| ParsePartitions
        CheckMagic -->|"Invalid"| Fail["Return nullopt"]
        ParsePartitions --> LoadNCCH
        LoadNCCH --> MapCXI
        
        subgraph "NCCH Loading"
            LoadNCCHHeader["NCCH::loadFromHeader"]
            CheckNCCHMagic{"Check NCCH Magic"}
            ReadFlags["Read NCCH Flags"]
            SetupEncryption["Setup Encryption"]
            ReadExheader["Read Extended Header"]
            ReadExeFS["Read ExeFS"]
            ExtractCode["Extract .code File"]
            DecompressIfNeeded["Decompress If Needed"]
            
            LoadNCCHHeader --> CheckNCCHMagic
            CheckNCCHMagic -->|"Valid"| ReadFlags
            CheckNCCHMagic -->|"Invalid"| NCCHFail["Return false"]
            ReadFlags --> SetupEncryption
            SetupEncryption --> ReadExheader
            ReadExheader --> ReadExeFS
            ReadExeFS --> ExtractCode
            ExtractCode --> DecompressIfNeeded
        end
        
        subgraph "Memory Mapping"
            AllocateStack["Allocate Stack"]
            AllocateMemory["Allocate Memory for Code"]
            MapSegments["Map Text/Rodata/Data Segments"]
            SetEntrypoint["Set Entrypoint"]
            
            MapCXI --> AllocateStack
            AllocateStack --> AllocateMemory
            AllocateMemory --> MapSegments
            MapSegments --> SetEntrypoint
        end
    end
```

Sources: [src/core/loader/ncsd.cpp:86-207](), [src/core/loader/ncch.cpp:14-274](), [src/core/loader/ncsd.cpp:8-84]()

### NCSD Loading Process

1. Open the ROM file and verify the "NCSD" magic value at offset 0x100
2. Read the NCSD size and partition table
3. For each partition with non-zero length:
   - Create an NCCH::FSInfo with the partition's offset and size
   - Load the NCCH header for that partition
4. Map the CXI (first partition) to memory

Sources: [src/core/loader/ncsd.cpp:86-157]()

### CXI Loading Process

For standalone CXI files, Panda3DS:
1. Opens the file and treats it as a single-partition NCSD (with other partitions empty)
2. Loads the NCCH header
3. Maps the CXI to memory using the same process as for NCSD files

Sources: [src/core/loader/ncsd.cpp:159-207]()

### NCCH Loading Process

1. Read the NCCH header and verify the "NCCH" magic value
2. Read NCCH flags and setup encryption if needed
3. Read the extended header
4. Parse the ExeFS to extract the `.code` file (and decompress it if needed) and SMDH file
5. Determine the region based on the SMDH file's region lockout information

Sources: [src/core/loader/ncch.cpp:14-274]()

## Memory Mapping

After loading an NCSD or NCCH file, Panda3DS maps the executable content to memory:

```mermaid
flowchart TD
    subgraph "Memory Mapping"
        MapCXI["Memory::mapCXI"]
        AllocateStack["Allocate Stack"]
        PrepareCode["Prepare Code"]
        FindPaddr["Find Physical Address"]
        CopyToFCRAM["Copy to FCRAM"]
        
        MapCXI --> AllocateStack
        AllocateStack --> PrepareCode
        PrepareCode --> FindPaddr
        FindPaddr --> CopyToFCRAM
        
        subgraph "Map Memory Segments"
            MapText["Map Text Segment (R-X)"]
            MapRodata["Map Rodata Segment (R--)"]
            MapData["Map Data+BSS Segment (RW-)"]
            SetEntrypoint["Set Entrypoint"]
            
            CopyToFCRAM --> MapText
            MapText --> MapRodata
            MapRodata --> MapData
            MapData --> SetEntrypoint
        end
    end
```

The mapping process involves:
1. Allocating stack space based on the stack size specified in the extended header
2. Preparing the code by merging text, rodata, data, and BSS segments
3. Finding a suitable physical address in FCRAM
4. Copying the code to FCRAM
5. Mapping memory segments with appropriate permissions:
   - Text segment: Read and Execute (R-X)
   - Rodata segment: Read-only (R--)
   - Data+BSS segment: Read and Write (RW-)
6. Setting the entrypoint (initial PC value)

This mapping creates the initial memory layout expected by the 3DS operating system.

Sources: [src/core/loader/ncsd.cpp:8-84]()

## Table of Key Formats and Extensions

| Format | File Extension | Description |
|--------|---------------|-------------|
| NCSD   | .3ds, .cci    | Full ROM image containing multiple partitions |
| NCCH   | .cxi, .app, .ncch | Executable container that can be standalone or part of NCSD |
| ExeFS  | (contained within NCCH) | File system containing executable code and metadata |
| RomFS  | (contained within NCCH) | File system containing read-only game data |
| SMDH   | (part of ExeFS as "icon") | Contains icon, title information and region flags |

Sources: [src/core/loader/ncch.cpp:14-189](), [src/core/loader/ncsd.cpp:86-157]()

---

# Page: 3DSX Format

# 3DSX Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [docs/img/KirbyAndroid.png](docs/img/KirbyAndroid.png)
- [docs/img/KirbyRobobot.png](docs/img/KirbyRobobot.png)
- [include/loader/3dsx.hpp](include/loader/3dsx.hpp)
- [readme.md](readme.md)
- [src/core/loader/3dsx.cpp](src/core/loader/3dsx.cpp)

</details>



This document describes the 3DSX homebrew executable format for Nintendo 3DS and its implementation in Panda3DS. The 3DSX format is designed for homebrew applications developed with libraries like libctru, and it's the primary format supported by the Homebrew Launcher. Unlike commercial formats (NCCH/CXI) described in [NCSD and NCCH Formats](#8.1), 3DSX is simpler and doesn't require cryptographic signing.

## File Structure

The 3DSX file has a specific layout that organizes code, data, and relocation information in a well-defined structure.

```mermaid
graph TD
    FileHeader["File Header (magic + header struct)"]
    RelocHeaders["Relocation Headers (code, rodata, data)"]
    CodeSeg["Code Segment"]
    RodataSeg["Rodata Segment"]
    DataSeg["Data Segment (non-BSS)"]
    CodeReloc["Code Relocation Table"]
    RodataReloc["Rodata Relocation Table"]
    DataReloc["Data Relocation Table"]
    SMDH["SMDH Data (optional)"]
    RomFS["RomFS Data (optional)"]
    
    FileHeader --> RelocHeaders
    RelocHeaders --> CodeSeg
    CodeSeg --> RodataSeg
    RodataSeg --> DataSeg
    DataSeg --> CodeReloc
    CodeReloc --> RodataReloc
    RodataReloc --> DataReloc
    DataReloc --> SMDH
    SMDH --> RomFS
```

Sources: [include/loader/3dsx.hpp:8-16]()

## Header Format

The 3DSX header begins with a magic "3DSX" identifier followed by information about segment sizes and optional data.

| Offset | Size | Description |
|--------|------|-------------|
| 0x00   | 0x04 | Magic "3DSX" |
| 0x04   | 0x02 | Header size (0x20 or 0x2C) |
| 0x06   | 0x02 | Relocation header size |
| 0x08   | 0x04 | Format version |
| 0x0C   | 0x04 | Flags |
| 0x10   | 0x04 | Code segment size |
| 0x14   | 0x04 | Rodata segment size |
| 0x18   | 0x04 | Data segment size |
| 0x1C   | 0x04 | BSS size (uninitialized data) |
| 0x20*  | 0x08 | SMDH offset/size (if headerSize is 0x2C) |
| 0x28*  | 0x04 | RomFS offset (if headerSize is 0x2C) |

\* Only present if header size is 0x2C

Sources: [include/loader/3dsx.hpp:28-38](), [src/core/loader/3dsx.cpp:261-274]()

## Memory Layout

When loaded into memory, the 3DSX executable is arranged with specific segment addresses and permissions.

```mermaid
graph TD
    subgraph "Memory Layout After Loading"
        EntryPoint["Entry Point (0x00100000)"]
        CodeSegMem["Code Segment (R-X)"]
        RodataSegMem["Rodata Segment (R--)"]
        DataSegMem["Data Segment (RW-)"]
        BSSMem["BSS Section (initialized to zero)"]
        ExtraPage["Extra Page (for arglist etc.)"]
    end
    
    EntryPoint --> CodeSegMem
    CodeSegMem --> RodataSegMem
    RodataSegMem --> DataSegMem
    DataSegMem --> BSSMem
    BSSMem --> ExtraPage
```

Sources: [include/loader/3dsx.hpp:18-25](), [src/core/loader/3dsx.cpp:36-39]()

## Relocation System

The 3DSX format uses a relocation system to fix up addresses within the executable when loaded at a specific memory location.

### Relocation Types

There are two types of relocations:
1. **Absolute relocations**: Replace the value with the absolute memory address
2. **Relative relocations**: Replace the value with a relative offset from the current position

### Relocation Headers

Each segment (code, rodata, data) has a relocation header:

```
struct RelocHeader {
    u32 absoluteCount;  // Number of absolute relocations
    u32 relativeCount;  // Number of relative relocations
};
```

### Relocation Entries

Each relocation entry consists of:

```
struct Reloc {
    u16 skip;   // Number of words to skip
    u16 patch;  // Number of words to patch consecutively
};
```

### Relocation Process

```mermaid
flowchart TD
    Start["Start Relocation Process"] --> ReadRelocs["Read All Relocations"]
    ReadRelocs --> ProcessSeg["Process Each Segment"]
    ProcessSeg --> ProcAbs["Process Absolute Relocations"]
    ProcAbs --> ResetPos["Reset to Beginning of Segment"]
    ResetPos --> ProcRel["Process Relative Relocations"]
    
    subgraph "For Each Relocation Entry"
        RelEntry["Relocation Entry (skip, patch)"]
        SkipWords["Skip 'skip' Words"]
        PatchLoop["For each 'patch' Words:"]
        ReadWord["Read 32-bit Value at Current Position"]
        ExtractSubtype["Extract Subtype (high 4 bits)"]
        ExtractAddress["Extract Address (low 28 bits)"]
        TranslateAddr["Translate Address Using segAddrs and segOffs"]
        ApplyReloc["Apply Relocation Based on Type"]
        MoveNext["Move to Next Word"]
    end
    
    ProcAbs --> RelEntry
    ProcRel --> RelEntry
    RelEntry --> SkipWords
    SkipWords --> PatchLoop
    PatchLoop --> ReadWord
    ReadWord --> ExtractSubtype
    ExtractSubtype --> ExtractAddress
    ExtractAddress --> TranslateAddr
    TranslateAddr --> ApplyReloc
    ApplyReloc --> MoveNext
    MoveNext --> PatchLoop
```

Sources: [include/loader/3dsx.hpp:41-59](), [src/core/loader/3dsx.cpp:135-172]()

## _prm Structure

At offset 4 in the code segment, there's a special "_prm" structure used to pass parameters to the program.

| Offset | Size | Description |
|--------|------|-------------|
| 0x00   | 0x04 | Magic "_prm" |
| 0x04   | 0x04 | Service override pointer |
| 0x08   | 0x04 | APT application ID |
| 0x0C   | 0x04 | Heap size |
| 0x10   | 0x04 | Linear heap size |
| 0x14   | 0x04 | Argument list pointer |
| 0x18   | 0x04 | Run flags |

Panda3DS sets up this structure with appropriate values, including:
- Setting heap sizes (24MB heap, 32MB linear heap)
- Setting the RUNFLAG_APTREINIT flag (reinitialize APT)
- Setting up argument list pointers

Sources: [include/loader/3dsx.hpp:62-70](), [src/core/loader/3dsx.cpp:192-222]()

## Loading Process

Panda3DS loads 3DSX files through a multi-step process that handles file verification, memory allocation, and relocation.

```mermaid
sequenceDiagram
    participant Memory as Memory
    participant Load3DSX as Memory::load3DSX
    participant Map3DSX as Memory::map3DSX
    participant FCRAM as FCRAM Memory
    
    Memory->>Load3DSX: Call with file path
    Load3DSX->>Load3DSX: Open file
    Load3DSX->>Load3DSX: Verify magic "3DSX"
    Load3DSX->>Load3DSX: Read header
    Load3DSX->>Load3DSX: Check header size
    
    alt Header Size is 0x2C
        Load3DSX->>Load3DSX: Skip SMDH info
        Load3DSX->>Load3DSX: Read RomFS offset
        Load3DSX->>Load3DSX: Calculate RomFS size
    end
    
    Load3DSX->>Map3DSX: Call with file and header
    Map3DSX->>Map3DSX: Calculate segment sizes with alignment
    Map3DSX->>Map3DSX: Calculate segment addresses
    Map3DSX->>Map3DSX: Allocate stack
    Map3DSX->>Map3DSX: Find FCRAM address for mapping
    Map3DSX->>Map3DSX: Read relocation headers
    Map3DSX->>Map3DSX: Read segment data
    Map3DSX->>Map3DSX: Apply relocations
    Map3DSX->>Map3DSX: Set up _prm structure
    Map3DSX->>FCRAM: Copy segments to FCRAM
    Map3DSX->>Memory: Map memory with permissions
    Map3DSX->>Load3DSX: Return success
    Load3DSX->>Memory: Return entry point (0x00100000)
```

Sources: [src/core/loader/3dsx.cpp:234-288](), [src/core/loader/3dsx.cpp:28-232]()

## RomFS Support

If the header size is 0x2C, the 3DSX file may contain an embedded RomFS filesystem at the specified offset. Panda3DS supports reading from this RomFS through specialized functions.

```mermaid
graph TD
    HB3DSX["HB3DSX Object"] --> RomFSOffset["romFSOffset"]
    HB3DSX --> RomFSSize["romFSSize"]
    HB3DSX --> HasRomFS["hasRomFs() Method"]
    HB3DSX --> ReadRomFS["readRomFSBytes() Method"]
    ReadRomFS --> FSService["FS Service"]
    
    subgraph "RomFS Detection"
        HeaderCheck["Check if headerSize is 0x2C"]
        ReadOffset["Read romFSOffset"]
        CalcSize["Calculate romFSSize"]
    end
    
    HeaderCheck --> ReadOffset
    ReadOffset --> CalcSize
```

Sources: [include/loader/3dsx.hpp:75-79](), [src/core/loader/3dsx.cpp:261-274](), [src/core/loader/3dsx.cpp:290-302]()

## Implementation in Panda3DS

In Panda3DS, 3DSX files are loaded when a file with a ".3dsx" extension is provided to the emulator. The implementation follows these steps:

1. Verifies the file format and magic "3DSX"
2. Reads the header and segment information
3. Checks for optional RomFS data
4. Allocates and maps memory for each segment with proper permissions:
   - Code segment: Read-Execute (R-X)
   - Rodata segment: Read-only (R--)
   - Data segment: Read-Write (RW-)
5. Applies relocations to fix up addresses
6. Sets up the _prm structure with appropriate values
7. Sets the CPU entry point to 0x00100000

All segments are loaded at fixed virtual addresses, with the code segment (entrypoint) always at 0x00100000.

Sources: [readme.md:69-74](), [src/core/loader/3dsx.cpp:234-288]()