<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 7 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android.mk](Android.mk)
- [BUILD.gn](BUILD.gn)
- [CMakeLists.txt](CMakeLists.txt)
- [External/CMakeLists.txt](External/CMakeLists.txt)
- [SPIRV/CMakeLists.txt](SPIRV/CMakeLists.txt)
- [StandAlone/CMakeLists.txt](StandAlone/CMakeLists.txt)
- [glslang/CMakeLists.txt](glslang/CMakeLists.txt)
- [glslang/OSDependent/Unix/CMakeLists.txt](glslang/OSDependent/Unix/CMakeLists.txt)
- [glslang/OSDependent/Web/CMakeLists.txt](glslang/OSDependent/Web/CMakeLists.txt)
- [glslang/OSDependent/Windows/CMakeLists.txt](glslang/OSDependent/Windows/CMakeLists.txt)
- [gtests/CMakeLists.txt](gtests/CMakeLists.txt)
- [ndk_test/Android.mk](ndk_test/Android.mk)

</details>



The glslang build system provides infrastructure for compiling the glslang shader compiler library and associated tools. This page describes the build configuration options, supported platforms, and build systems available for compiling glslang from source code. For information about using the compiled binaries, see [Command-Line Interface](#6.1) and [C/C++ Interface](#6.2).

## Overview

The glslang project uses multiple build systems to support different platforms and integration scenarios:

1. **CMake (primary)**: Main build system supporting all platforms (Windows, Linux, macOS)
2. **GN**: Used for integration with Chromium and Fuchsia projects
3. **Android.mk**: Used for building on Android or integrating with Android NDK

The build system allows configuration of various features like HLSL support, SPIR-V optimization, and library type selection (static vs. shared).

```mermaid
flowchart TD
    subgraph "Build Systems"
        CMake["CMake<br>CMakeLists.txt"]
        GN["GN<br>BUILD.gn"]
        Android["Android<br>Android.mk"]
    end

    subgraph "Core Components"
        glslang["glslang library"]
        SPIRV["SPIRV library"]
        SPVRemapper["SPV Remapper library"]
        ResourceLimits["Default Resource Limits"]
    end

    subgraph "Executables"
        Validator["glslangValidator<br>(command-line tool)"]
        SpirvRemap["spirv-remap<br>(command-line tool)"]
    end

    CMake --> CoreDeps
    GN --> CoreDeps
    Android --> CoreDeps

    subgraph "Dependencies"
        CoreDeps["SPIRV-Tools (optional)<br>googletest (for tests)"]
    end

    CoreDeps --> glslang
    CoreDeps --> SPIRV

    glslang --> Validator
    SPIRV --> Validator
    ResourceLimits --> Validator
    
    SPIRV --> SpirvRemap
    SPVRemapper --> SpirvRemap
```

Sources: [CMakeLists.txt:33-401](), [BUILD.gn:33-354](), [Android.mk:33-146]()

## CMake Build System

CMake is the primary build system for glslang. It supports all major platforms and provides the most configuration options.

### Project Structure

The build system is organized hierarchically with a main CMakeLists.txt in the root directory and additional CMakeLists.txt files in subdirectories:

```mermaid
graph TD
    Root["Root CMakeLists.txt"] --> External["External/CMakeLists.txt"]
    Root --> SPIRV["SPIRV/CMakeLists.txt"]
    Root --> glslang["glslang/CMakeLists.txt"]
    Root --> StandAlone["StandAlone/CMakeLists.txt"]
    Root --> gtests["gtests/CMakeLists.txt"]
    
    glslang --> OSWin["glslang/OSDependent/Windows/CMakeLists.txt"]
    glslang --> OSUnix["glslang/OSDependent/Unix/CMakeLists.txt"]
    glslang --> OSWeb["glslang/OSDependent/Web/CMakeLists.txt"]
```

Sources: [CMakeLists.txt:277-323](), [glslang/CMakeLists.txt:33-278](), [SPIRV/CMakeLists.txt:33-136](), [StandAlone/CMakeLists.txt:33-123](), [gtests/CMakeLists.txt:33-114]()

### Key Build Targets

The CMake build system generates several library and executable targets:

| Target | Type | Description | Source |
|--------|------|-------------|--------|
| `glslang` | Library | Core glslang functionality | [glslang/CMakeLists.txt:169-190]() |
| `SPIRV` | Library | SPIR-V generation functionality | [SPIRV/CMakeLists.txt:84-120]() |
| `SPVRemapper` | Library | SPIR-V remapping functionality | [SPIRV/CMakeLists.txt:97-104]() |
| `glslang-default-resource-limits` | Library | Default resource limits | [glslang/CMakeLists.txt:219-230]() |
| `glslang-standalone` | Executable | Command-line compiler (also known as glslangValidator) | [StandAlone/CMakeLists.txt:50-76]() |
| `spirv-remap` | Executable | SPIR-V remapping tool | [StandAlone/CMakeLists.txt:79-85]() |

Sources: [CMakeLists.txt:315-318]()

### Build Configuration Options

The CMake build system provides various options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static libraries |
| `BUILD_EXTERNAL` | ON | Build external dependencies in /External directory |
| `ENABLE_HLSL` | ON | Enable HLSL input support |
| `ENABLE_SPIRV` | ON | Enable SPIR-V output support |
| `ENABLE_OPT` | ON | Enable SPIR-V optimization (requires SPIRV-Tools) |
| `ENABLE_SPVREMAPPER` | ON | Enable building of SPVRemapper |
| `ENABLE_GLSLANG_BINARIES` | ON | Build glslang and spirv-remap executables |
| `GLSLANG_TESTS` | ON | Enable testing |
| `ENABLE_RTTI` | Platform-dependent | Enable run-time type information |
| `ENABLE_EXCEPTIONS` | Platform-dependent | Enable C++ exceptions |
| `ENABLE_PCH` | ON | Enable precompiled headers |
| `GLSLANG_ENABLE_INSTALL` | ON (OFF when included as subdirectory) | Enable installation of libraries and tools |

Sources: [CMakeLists.txt:48-124]()

### Building with CMake

Here's the typical workflow for building glslang with CMake:

1. Configure the build with CMake
2. Build the project
3. Install (optional)

```bash
# Configure
cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local

# Build
cmake --build build --config Release

# Install (optional)
cmake --install build
```

The build system automatically handles platform-specific configurations. For Windows, it adds appropriate debug postfixes, and for both Windows and Unix, it sets the necessary OS include definitions.

Sources: [CMakeLists.txt:133-140](), [CMakeLists.txt:210-214]()

## Alternative Build Systems

### GN Build System

The GN build system is used primarily for integration with Chromium and Fuchsia projects. It defines targets equivalent to those in the CMake build system.

Key features:
- Configuration through `BUILD.gn` 
- Compiler flag management for Chromium/Fuchsia compatibility
- Same component structure as CMake

The GN build system organizes targets in a similar manner to CMake but with GN-specific syntax and configuration.

Sources: [BUILD.gn:33-354]()

### Android Build System

The Android.mk build files enable integration with the Android NDK build system. This allows glslang to be built as part of an Android application project.

Key features:
- Android-specific configuration
- Streamlined component build for Android environments
- Support for cross-compilation targeting Android devices

Sources: [Android.mk:33-146](), [ndk_test/Android.mk:33-46]()

## Build System Architecture

The build system implements a modular architecture that allows components to be built independently or together. Below is a diagram showing the dependencies between the main targets:

```mermaid
graph TD
    subgraph "Core Libraries"
        glslang["glslang<br>Core library"]
        SPIRV["SPIRV<br>SPIR-V generation"]
        SPVRemapper["SPVRemapper<br>SPIR-V remapping"]
        ResourceLimits["glslang-default-resource-limits<br>Default limits"]
    end
    
    subgraph "OS-Dependent Components"
        OSDepWin["OSDependent (Windows)<br>Windows implementation"]
        OSDepUnix["OSDependent (Unix)<br>Unix implementation"]
        OSDepWeb["Web<br>Emscripten support"]
    end
    
    subgraph "Tools"
        Validator["glslangValidator<br>Command-line tool"]
        SpirvRemap["spirv-remap<br>SPIR-V remapping tool"]
    end
    
    subgraph "External Dependencies"
        SPIRVTools["SPIRV-Tools-opt<br>Optimization library"]
        GMock["Google Mock/Test<br>Testing framework"]
    end
    
    glslang --> OSDepWin
    glslang --> OSDepUnix
    glslang --> OSDepWeb
    
    SPIRV --> glslang
    SPIRV -.-> SPIRVTools
    
    Validator --> glslang
    Validator --> SPIRV
    Validator --> ResourceLimits
    
    SpirvRemap --> SPVRemapper
    SpirvRemap --> glslang
    
    Tests --> GMock
    Tests --> glslang
    Tests --> SPIRV
    
    subgraph "Testing"
        Tests["glslangtests<br>Test suite"]
    end
```

Sources: [CMakeLists.txt:277-323](), [glslang/CMakeLists.txt:169-190](), [SPIRV/CMakeLists.txt:113-120](), [StandAlone/CMakeLists.txt:60-85](), [gtests/CMakeLists.txt:68-99]()

## Platform-Specific Configurations

The build system applies different configurations based on the target platform:

### Windows Configuration

For Windows builds:
- Adds debug postfix ("d") to debug builds
- Sets Windows-specific defines (GLSLANG_OSINCLUDE_WIN32)
- Uses MSVC-specific compiler flags when applicable
- Provides special handling for MinGW builds

Sources: [CMakeLists.txt:133-135](), [CMakeLists.txt:177-187](), [glslang/OSDependent/Windows/CMakeLists.txt:33-63]()

### Unix Configuration

For Unix/Linux builds:
- Sets Unix-specific defines (GLSLANG_OSINCLUDE_UNIX)
- Configures GCC/Clang compiler flags
- Links against pthread when needed

Sources: [CMakeLists.txt:136-137](), [CMakeLists.txt:142-160](), [glslang/OSDependent/Unix/CMakeLists.txt:33-49]()

### Android/iOS Configuration

For mobile platforms:
- Disables building of binaries (only builds libraries)
- Disables tests by default
- Has specialized configurations for cross-compilation

Sources: [CMakeLists.txt:67-78]()

### Emscripten Configuration

For WebAssembly/JavaScript builds:
- Adds special optimization flags
- Configures for single-file or multi-file output
- Sets up environment (Node.js or web browser)

Sources: [CMakeLists.txt:98-109](), [glslang/OSDependent/Web/CMakeLists.txt:33-75]()

## Advanced Configuration

### Custom Resource Limits

The build system provides a `glslang-default-resource-limits` library that can be replaced with custom implementations:

Sources: [glslang/CMakeLists.txt:209-230]()

### SPIRV-Tools Integration

When `ENABLE_OPT` is enabled, the build system incorporates the SPIRV-Tools library for optimization:

1. Tries to find external SPIRV-Tools if `ALLOW_EXTERNAL_SPIRV_TOOLS` is enabled
2. Otherwise, uses the version in the External directory if available
3. Disables optimization if SPIRV-Tools is not available

Sources: [CMakeLists.txt:282-310]()

### Testing Infrastructure

The build system configures testing when `GLSLANG_TESTS` is enabled:

1. Builds the glslangtests executable using Google Test
2. Sets up CTest test cases
3. Configures test paths and environment

Sources: [CMakeLists.txt:320-355](), [gtests/CMakeLists.txt:33-114](), [External/CMakeLists.txt:37-69]()

## Installation

When `GLSLANG_ENABLE_INSTALL` is enabled, the build system configures installation of libraries, executables, and headers:

1. Installs libraries with correct version information
2. Installs executables (if enabled)
3. Installs public headers
4. Generates and installs CMake configuration files for find_package compatibility

This allows glslang to be easily consumed by other CMake projects.

Sources: [CMakeLists.txt:357-401](), [glslang/CMakeLists.txt:252-277](), [SPIRV/CMakeLists.txt:127-135](), [StandAlone/CMakeLists.txt:105-122]()

---

