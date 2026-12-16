<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 7 Build System and Cross-Platform Support · fetched 2026-11-12 -->

# Build System and Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CMakeLists.txt
- android/build.gradle
- android/gradle/gradle-mvn-push.gradle
- android/gradle/wrapper/gradle-wrapper.jar
- android/gradle/wrapper/gradle-wrapper.properties
- android/gradlew
- android/gradlew.bat
- android/samples/README.md
- build.sh
- build/android/build.sh
- build/common/build-common.sh
- build/ios/build.sh
- build/linux/build.sh
- build/mac/build.sh
- build/toolchain-aarch64-linux-android.cmake
- build/toolchain-arm7-linux-android.cmake
- build/toolchain-x86-linux-android.cmake
- build/toolchain-x86_64-linux-android.cmake

</details>



This page documents Filament's CMake-based build system, cross-compilation toolchains, and platform-specific build configurations.

## Build System Overview

Filament uses CMake 3.22.1+ [CMakeLists.txt:4]() with the TNT project defined in [CMakeLists.txt:29](), orchestrating compiler configuration, backend selection, and material compilation. The `build.sh` wrapper script provides platform-specific build logic and simplified command-line flags for common workflows [build.sh:1-118]().

### Build System Architecture

**Diagram: CMake Build System Flow**

```mermaid
graph TD
    buildsh["build.sh<br/>build_desktop_target()"]
    androidBuild["build.sh<br/>build_android()"]
    iosBuild["build.sh<br/>build_ios()"]
    webglBuild["build.sh<br/>build_webgl()"]
    
    cmakeRoot["CMakeLists.txt<br/>project(TNT)"]
    
    toolchainAarch64["build/toolchain-aarch64-linux-android.cmake"]
    toolchainIOS["third_party/clang/ios.cmake"]
    
    generator["CMAKE_GENERATOR<br/>(Ninja/Unix Makefiles/Xcode)"]
    
    addSubdirs["add_subdirectory()"]
    filamentLib["libs/filament/CMakeLists.txt"]
    backendLib["libs/backend/CMakeLists.txt"]
    toolsDir["tools/*/CMakeLists.txt"]
    samplesDir["samples/CMakeLists.txt"]
    
    filamentTarget["add_library(filament)"]
    matcTarget["add_executable(matc)"]
    sampleTarget["add_executable(gltf_viewer)"]
    
    ninjaOut["ninja<br/>out/cmake-{platform}-{type}"]
    
    artifacts["libfilament.a<br/>matc<br/>gltf_viewer.apk"]
    
    buildsh --> cmakeRoot
    androidBuild --> |"CMAKE_TOOLCHAIN_FILE"| toolchainAarch64
    iosBuild --> |"CMAKE_TOOLCHAIN_FILE"| toolchainIOS
    
    toolchainAarch64 --> cmakeRoot
    toolchainIOS --> cmakeRoot
    
    cmakeRoot --> generator
    cmakeRoot --> addSubdirs
    
    addSubdirs --> filamentLib
    addSubdirs --> backendLib
    addSubdirs --> toolsDir
    addSubdirs --> samplesDir
    
    filamentLib --> filamentTarget
    toolsDir --> matcTarget
    samplesDir --> sampleTarget
    
    generator --> ninjaOut
    ninjaOut --> artifacts
```

Sources: [CMakeLists.txt:1-29](), [build.sh:5-118](), [build/toolchain-aarch64-linux-android.cmake:18-63]()

## Supported Platforms and Backends

Filament is designed to work across a wide range of platforms and graphics APIs, making it highly versatile for different deployment environments.

### Platform and Backend Matrix

```mermaid
graph TD
    subgraph "Platforms"
        linuxOS["Linux"]
        macOS["macOS"]
        windowsOS["Windows"]
        androidOS["Android"]
        iOSPlatform["iOS"]
        webPlatform["Web"]
    end

    subgraph "Graphics Backends"
        openglAPI["OpenGL/OpenGL ES"]
        vulkanAPI["Vulkan"]
        metalAPI["Metal"]
        webglAPI["WebGL"]
        webgpuAPI["WebGPU (Experimental)"]
    end

    linuxOS --- openglAPI
    linuxOS --- vulkanAPI
    
    macOS --- openglAPI
    macOS --- metalAPI
    macOS --- vulkanAPI
    
    windowsOS --- openglAPI
    windowsOS --- vulkanAPI
    
    androidOS --- openglAPI
    androidOS --- vulkanAPI
    
    iOSPlatform --- openglAPI
    iOSPlatform --- metalAPI
    
    webPlatform --- webglAPI
    webPlatform --- webgpuAPI
```

Sources: [BUILDING.md:72-83](), [build.sh:36-59]()

### Platforms

| Platform | Supported Backends | Minimum Requirements |
|----------|-------------------|----------------|
| Linux    | OpenGL 4.1+, Vulkan 1.0 | Clang 17.0+, libglu1-mesa-dev [BUILDING.md:98-111]() |
| macOS    | OpenGL 4.1+, Metal, Vulkan | Xcode, macOS 11.0+ [CMakeLists.txt:16]() |
| Windows  | OpenGL 4.1+, Vulkan 1.0 | Visual Studio 2019+, Python 3.7 [BUILDING.md:189-196]() |
| Android  | OpenGL ES 3.0+, Vulkan 1.0 | API 21, NDK 25.1+ [BUILDING.md:14-19]() |
| iOS      | OpenGL ES 3.0+, Metal | iOS 11.0+, Xcode [CMakeLists.txt:39-41]() |
| Web      | WebGL 2.0, WebGPU | EMSDK, Emscripten [BUILDING.md:26]() |

Sources: [BUILDING.md:1-200](), [CMakeLists.txt:13-46]()

## Build Configuration Options

Filament's build system provides extensive configuration via CMake cache variables and `build.sh` flags. For a detailed guide on all flags and their effects, see [Build Configuration and Options](#7.1).

### Core Build Options

| Option | build.sh Flag | CMake Variable | Default | Description |
|--------|---------------|----------------|---------|-------------|
| Platform | `-p` | - | desktop | [desktop\|android\|ios\|wasm\|all] [build.sh:36-38]() |
| Build Type | `release\|debug` | `CMAKE_BUILD_TYPE` | - | Build type selection [build.sh:87-92]() |
| Clean | `-c` | - | OFF | Clean build directories [build.sh:18-19]() |
| Exceptions | `-E` | `FILAMENT_ENABLE_EXCEPTIONS` | ON (OFF for iOS) | Toggle C++ exceptions [CMakeLists.txt:41-46]() |
| LTO | - | `FILAMENT_ENABLE_LTO` | OFF | Link-time optimizations [CMakeLists.txt:50]() |
| Arena Size | - | `FILAMENT_PER_RENDER_PASS_ARENA_SIZE_IN_MB` | 3 | Memory arena sizing [CMakeLists.txt:93-95]() |

Sources: [build.sh:8-118](), [CMakeLists.txt:34-115]()

## Cross-Compilation and Tool Management

Filament uses a "host tools" strategy where native executables (like `matc` and `resgen`) are built first on the host machine to process assets for the target platform. For details on toolchains and split-build strategies, see [Cross-Compilation and Tool Management](#7.2).

### Android Cross-Compilation Flow

Android builds utilize specific toolchain files (e.g., `build/toolchain-aarch64-linux-android.cmake`) to configure the Clang cross-compiler from the NDK [build/toolchain-aarch64-linux-android.cmake:48-62]().

**Diagram: Android Build Pipeline**

```mermaid
graph TD
    subgraph "Phase 1: Host Tools"
        hostTools["build.sh -y release"]
        matc["matc (Host)"]
        resgen["resgen (Host)"]
    end
    
    subgraph "Phase 2: Native Libraries (NDK)"
        toolchain["toolchain-aarch64-linux-android.cmake"]
        nativeBuild["cmake -DCMAKE_TOOLCHAIN_FILE"]
        libfilament["libfilament.so (Target)"]
    end
    
    subgraph "Phase 3: Android SDK"
        gradle["android/build.gradle"]
        aar["filament-android.aar"]
    end
    
    hostTools --> matc
    hostTools --> resgen
    matc --> nativeBuild
    toolchain --> nativeBuild
    nativeBuild --> libfilament
    libfilament --> gradle
    gradle --> aar
```

Sources: [build.sh:5-7](), [build/toolchain-aarch64-linux-android.cmake:17-62](), [android/build.gradle:131-143]()

## Asset Processing Pipeline

The build system integrates several custom tools to process materials, textures, and meshes into optimized binary formats. For a deep dive into the processing pipeline, see [Asset Processing Pipeline](#7.3).

| Tool | Purpose | Source File |
|------|---------|-------------|
| `matc` | Material compiler (GLSL to SPIR-V/Metal/ESSL) | [build.sh:5]() |
| `cmgen` | Image-based lighting (IBL) generator | [build.sh:5]() |
| `resgen` | Resource to C++ header generator | [build.sh:5]() |
| `mipgen` | Mipmap generator for textures | [build.sh:6]() |
| `filamesh` | Mesh converter for optimized loading | [build.sh:5]() |

Sources: [build.sh:5-6](), [BUILDING.md:66-69]()

## Platform Integration

Once built, Filament must be integrated into the target application environment. This varies significantly between Android (AAR/Gradle), iOS (XCFrameworks/CocoaPods), and Web (WASM/NPM).

- For WebAssembly and JavaScript integration, see [Web and JavaScript Integration](#8.1).
- For Android Gradle and JNI details, see [Android Integration](#8.2).
- For iOS CocoaPods and Metal setup, see [iOS Integration](#8.3).

Sources: [android/build.gradle:1-58](), [android/samples/README.md:83-92](), [BUILDING.md:176-185]()

---

