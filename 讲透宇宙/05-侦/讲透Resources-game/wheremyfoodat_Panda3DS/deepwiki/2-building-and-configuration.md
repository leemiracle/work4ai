<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 2 Building and Configuration · fetched 2026-11-16 -->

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

