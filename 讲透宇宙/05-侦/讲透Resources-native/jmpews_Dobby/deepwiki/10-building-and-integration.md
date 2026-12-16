<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 10 Building and Integration · fetched 2026-11-16 -->

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Builder.yaml](.github/workflows/Builder.yaml)
- [README.md](README.md)
- [builtin-plugin/CMakeLists.txt](builtin-plugin/CMakeLists.txt)
- [cmake/auto_source_group.cmake](cmake/auto_source_group.cmake)
- [cmake/build_environment_check.cmake](cmake/build_environment_check.cmake)
- [cmake/compiler_and_linker.cmake](cmake/compiler_and_linker.cmake)
- [cmake/platform/platform-darwin.cmake](cmake/platform/platform-darwin.cmake)
- [cmake/xcode_generator_helper.cmake](cmake/xcode_generator_helper.cmake)
- [docs/compile.md](docs/compile.md)
- [scripts/Dockerfile](scripts/Dockerfile)
- [scripts/setup_linux_cross_compile.sh](scripts/setup_linux_cross_compile.sh)
- [scripts/setup_macos_cross_compile.sh](scripts/setup_macos_cross_compile.sh)

</details>



This document provides comprehensive instructions for building the Dobby framework from source and integrating it into your projects. It covers various build methods, configuration options, platform support, and integration approaches. For information about the underlying architecture of Dobby, see [Core Architecture](#2).

## Table of Contents

- [Build Requirements](#build-requirements)
- [Building Methods](#building-methods)
- [Platform-Specific Builds](#platform-specific-builds)
- [Build Configuration Options](#build-configuration-options)
- [Integration Methods](#integration-methods)
- [Troubleshooting](#troubleshooting)

## Build Requirements

To build Dobby from source, you'll need the following tools:

- **CMake** (version 3.25.2 recommended)
- **C++ Compiler** (Clang preferred, GCC supported)
- **Platform-specific toolchains**:
  - For iOS/macOS: Xcode
  - For Android: Android NDK (version r25b recommended)
  - For Linux cross-compilation: Various cross-compilers

```mermaid
graph TD
    subgraph "Build Tools"
        A["CMake"] --> B["Build System"]
        C["Compiler (Clang/GCC)"] --> B
        D["Platform Toolchains"] --> B
    end
    
    subgraph "Platform SDKs"
        E["iOS/macOS: Xcode"]
        F["Android: NDK r25b"]
        G["Linux: Cross-compilers"]
        H["Windows SDK"]
    end
    
    B --> I["Dobby Library"]
    E --> D
    F --> D
    G --> D
    H --> D
```

Sources: [README.md:11-13](), [docs/compile.md:1-3](), [.github/workflows/Builder.yaml:9-11]()

## Building Methods

Dobby provides multiple methods for building the framework:

### 1. Using Platform Builder Script

The simplest approach is to use the provided Python script that automates platform-specific builds:

```bash
python3 scripts/platform_builder.py --platform=<platform> --arch=<architecture>
```

Where:
- `<platform>` can be: `iphoneos`, `macos`, `android`, or `linux`
- `<architecture>` can be a specific architecture or `all` for all supported architectures

Sources: [docs/compile.md:25-53](), [.github/workflows/Builder.yaml:42-55](), [.github/workflows/Builder.yaml:87-99]()

### 2. Using CMake Directly

For more control over the build process, you can use CMake directly:

```bash
cd Dobby && mkdir cmake-build-host && cd cmake-build-host
cmake ..
make -j4
```

Sources: [docs/compile.md:55-63]()

## Platform-Specific Builds

Dobby supports cross-compilation for multiple platforms and architectures. Here's how to set up and build for each platform:

### macOS and iOS

```mermaid
flowchart LR
    subgraph "Build Process for macOS/iOS"
        A["Setup Environment"] --> B["Configure CMake"]
        B --> C["Compile Sources"]
        C --> D["Generate Framework"]
    end
    
    A --> |"scripts/setup_macos_cross_compile.sh"| A1["Install CMake & LLVM"]
    B --> |"platform_builder.py"| B1["Set Platform-specific Flags"]
    C --> C1["Build for Target Architecture"]
    D --> D1["Combine Libraries if Multiple Architectures"]
    
    A1 --> B
    B1 --> C
    C1 --> D
```

1. Set up the environment:
   ```bash
   sh scripts/setup_macos_cross_compile.sh
   ```

2. Build for macOS:
   ```bash
   python3 scripts/platform_builder.py --platform=macos --arch=all
   ```

3. Build for iOS:
   ```bash
   python3 scripts/platform_builder.py --platform=iphoneos --arch=all
   ```

For macOS-specific configuration, the build system creates a framework with appropriate properties as defined in [cmake/platform/platform-darwin.cmake:4-22]().

Sources: [scripts/setup_macos_cross_compile.sh:1-23](), [.github/workflows/Builder.yaml:72-100]()

### Linux

1. Set up the cross-compilation environment:
   ```bash
   sh scripts/setup_linux_cross_compile.sh
   ```

2. Build for Linux:
   ```bash
   python3 scripts/platform_builder.py --platform=linux --arch=all --cmake_dir=$HOME/opt/cmake-3.25.2 --llvm_dir=$HOME/opt/llvm-15.0.6
   ```

The script automatically installs necessary cross-compilation tools for different architectures (ARM, ARM64, x86, x86_64).

Sources: [scripts/setup_linux_cross_compile.sh:1-62](), [.github/workflows/Builder.yaml:28-56]()

### Android

1. Set up the environment (same as Linux setup):
   ```bash
   sh scripts/setup_linux_cross_compile.sh
   ```

2. Build for Android:
   ```bash
   python3 scripts/platform_builder.py --platform=android --arch=all --cmake_dir=$HOME/opt/cmake-3.25.2 --llvm_dir=$HOME/opt/llvm-15.0.6 --android_ndk_dir=$HOME/opt/ndk-r25b
   ```

The build system detects and configures for Android-specific requirements, such as different architecture ABIs.

Sources: [scripts/setup_linux_cross_compile.sh:53-62](), [.github/workflows/Builder.yaml:50-56]()

## Build Configuration Options

Dobby provides several CMake options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `DOBBY_GENERATE_SHARED` | Build as shared library instead of static | ON |
| `DOBBY_DEBUG` | Enable debug logging | OFF |
| `NearBranch` | Enable near branch trampoline | ON |
| `FullFloatingPointRegisterPack` | Save and pack all floating-point registers | OFF |
| `Plugin.SymbolResolver` | Enable symbol resolver functionality | ON |
| `Plugin.ImportTableReplace` | Enable import table replacement | OFF |
| `Plugin.Android.BionicLinkerUtil` | Enable Android bionic linker utilities | OFF |
| `DOBBY_BUILD_EXAMPLE` | Build examples | OFF |
| `DOBBY_BUILD_TEST` | Build tests | OFF |

You can set these options when configuring CMake:

```bash
cmake -DDOBBY_GENERATE_SHARED=OFF -DDOBBY_DEBUG=ON ..
```

These options affect compiler flags and the build process, as seen in [cmake/compiler_and_linker.cmake:6-40]().

Sources: [docs/compile.md:3-23](), [cmake/compiler_and_linker.cmake:1-54]()

## Integration Methods

There are several ways to integrate Dobby into your projects:

### CMake Integration (Recommended)

For projects using CMake, you can add Dobby as a subdirectory and link against it:

```cmake
# Add Dobby as a subdirectory
set(DOBBY_DIR path/to/Dobby)
macro(SET_OPTION option value)
  set(${option} ${value} CACHE INTERNAL "" FORCE)
endmacro()
SET_OPTION(DOBBY_DEBUG OFF)
SET_OPTION(DOBBY_GENERATE_SHARED OFF)
add_subdirectory(${DOBBY_DIR} dobby)

# Get Dobby include directories
get_property(DOBBY_INCLUDE_DIRECTORIES
  TARGET dobby
  PROPERTY INCLUDE_DIRECTORIES)

# Include Dobby headers
include_directories(
  ${DOBBY_INCLUDE_DIRECTORIES}
  $<TARGET_PROPERTY:dobby,INCLUDE_DIRECTORIES>
)

# Link against Dobby
target_link_libraries(your_target dobby)
```

```mermaid
graph TD
    subgraph "Your CMake Project"
        A["Your Application"] --> B["CMake Build System"]
        B --> C["Link with Dobby"]
    end
    
    subgraph "Dobby Integration"
        D["Set Dobby Options"]
        E["Include Dobby as Subdirectory"]
        F["Link Against Dobby"]
    end
    
    C --> D
    D --> E
    E --> F
    F --> G["Final Binary with Hooking Capabilities"]
```

Sources: [docs/compile.md:65-89]()

### Android Studio Integration

For Android Studio projects, add to your CMakeLists.txt:

```cmake
if(NOT TARGET dobby)
  set(DOBBY_DIR /path/to/Dobby)
  macro(SET_OPTION option value)
    set(${option} ${value} CACHE INTERNAL "" FORCE)
  endmacro()
  SET_OPTION(DOBBY_DEBUG OFF)
  SET_OPTION(DOBBY_GENERATE_SHARED OFF)
  add_subdirectory(${DOBBY_DIR} dobby)
  get_property(DOBBY_INCLUDE_DIRECTORIES
    TARGET dobby
    PROPERTY INCLUDE_DIRECTORIES)
  include_directories(
    .
    ${DOBBY_INCLUDE_DIRECTORIES}
    $<TARGET_PROPERTY:dobby,INCLUDE_DIRECTORIES>
  )
endif()

add_library(native-lib SHARED
  ${DOBBY_DIR}/examples/socket_example.cc
  native-lib.cpp)
```

Sources: [docs/compile.md:65-89]()

### Pre-built Binary Integration

For simpler integration, you can download pre-built binaries from the [releases page](https://github.com/jmpews/Dobby/releases/tag/latest) and link against them:

1. Download the appropriate release for your platform
2. Include the `dobby.h` header in your project
3. Link against the Dobby library

```mermaid
flowchart TD
    A["Download Pre-built Binary"] --> B["Include dobby.h in Your Code"]
    B --> C["Link Against libdobby.{so,dylib,dll}"]
    C --> D["Use Dobby API in Your Application"]
    
    D --> |"DobbyHook()"| E["Hook Functions"]
    D --> |"DobbyInstrument()"| F["Instrument Functions"]
    D --> |"DobbyCodePatch()"| G["Patch Code"]
```

Sources: [README.md:15-17](), [.github/workflows/Builder.yaml:62-70]()

## Cross-Compilation Support

Dobby's build system automatically handles architecture detection and appropriate compiler flags for cross-compilation. The process is managed through the `build_environment_check.cmake` module which detects:

1. **Compiler**: Clang, GCC, or MSVC
2. **Processor Architecture**: x86, x86_64, ARM, ARM64
3. **Operating System**: Android, Windows, Linux, iOS, macOS

Based on this detection, appropriate compiler and linker flags are set, enabling seamless cross-compilation for different targets.

| Target Platform | Architectures | Toolchain Used |
|-----------------|---------------|----------------|
| iOS | ARM, ARM64 | Xcode + iOS SDK |
| macOS | x86_64, ARM64 | Xcode + macOS SDK |
| Android | ARM, ARM64, x86, x86_64 | Android NDK |
| Linux | ARM, ARM64, x86, x86_64 | GCC/Clang + cross-compilers |
| Windows | x86, x86_64 | MSVC |

Sources: [cmake/build_environment_check.cmake:1-86](), [cmake/compiler_and_linker.cmake:10-33]()

## Troubleshooting

### Common Build Issues

1. **Missing Compiler/Tools**: Ensure you have installed all required tools as described in the setup scripts.

2. **Architecture Support**: Verify that your target architecture is supported by checking [cmake/build_environment_check.cmake:34-54]().

3. **CMake Configuration Errors**: Double-check CMake options and paths to ensure correctness.

4. **Integration Issues**: When integrating with your project, ensure that include directories and linking is properly configured.

For more complex issues, refer to the [Dobby Telegram group](https://t.me/dobby_group) mentioned in the README.

Sources: [README.md:3](), [cmake/build_environment_check.cmake:10-82]()

---

