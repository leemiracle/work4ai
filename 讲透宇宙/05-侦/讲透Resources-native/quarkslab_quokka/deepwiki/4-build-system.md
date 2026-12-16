<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



The Quokka build system is responsible for compiling the C++ plugin components, generating Python bindings through Protocol Buffers, integrating with the IDA SDK, and producing the final IDA plugin and supporting libraries. This document covers all aspects of the build system configuration, dependencies, and build process.

For information about the CI/CD workflows specifically, see [CI/CD Workflows](#2.1).

## Overview

Quokka uses CMake as its primary build system with a minimum required version of 3.13. The project is configured to use C++17 and produces position-independent code. The build system supports multiple platforms (Windows, macOS, Linux) and IDA SDK versions ranging from 7.4 to 9.1.

### Build System Architecture

```mermaid
graph TD
    subgraph "Core Build Configuration"
        CMake["CMakeLists.txt"] --> ProjectConfig["Project Configuration<br>Version: 0.6.0<br>C++17<br>Position Independent Code"]
        CMake --> BuildOptions["Build Options<br>BUILD_TEST<br>NO_BUILD<br>NO_DEPRECATED<br>ENABLE_SANITIZER"]
        CMake --> Dependencies["Dependencies"]
    end
    
    subgraph "IDA SDK Integration"
        FindIdaSdk["cmake/FindIdaSdk.cmake"] --> SDKLocator["SDK Locator"]
        SDKLocator --> SDKVerifier["SDK Verifier"]
        FindIdaSdk --> IdaFunctions["IDA Helper Functions"]
        SDKFetch["SDK Fetch Scripts"] --> SDKDownload["Download IDA SDKs"]
    end
    
    subgraph "Build Targets"
        SrcCMake["src/CMakeLists.txt"] --> QuokkaPlugin["quokka_plugin<br>(IDA Plugin)"]
        SrcCMake --> QuokkaShared["quokka_shared<br>(Core Library)"]
        ProtoCMake["proto/CMakeLists.txt"] --> ProtobufGen["Protocol Buffer<br>Code Generation"]
    end
    
    Dependencies --> ExternalLibs["External Libraries<br>abseil v20220623.1<br>protobuf v3.11.4"]
    Dependencies --> IdaSDK["IDA SDK"]
    
    IdaSDK --> FindIdaSdk
    SDKFetch --> SDKVerifier
    
    IdaFunctions --> SrcCMake
    ProtobufGen --> SrcCMake
    
    SrcCMake --> InstallTargets["Install Targets"]
    InstallTargets --> IdaPluginsDir["$HOME/.idapro/plugins"]
    InstallTargets --> CustomInstallDir["Custom Install Location"]
```

Sources: [CMakeLists.txt:11-45](), [cmake/FindIdaSdk.cmake:19-31](), [src/CMakeLists.txt:18-82]()

## Dependencies

Quokka depends on several external libraries and components:

1. **Abseil**: A collection of C++ library code (version 20220623.1)
   - Automatically fetched using CMake's FetchContent

2. **Protocol Buffers**: Used for data serialization (version 3.11.4)
   - Automatically fetched using CMake's FetchContent

3. **IDA SDK**: Required for building the IDA plugin
   - Must be downloaded separately using provided scripts
   - Supports versions: 7.4, 7.7, 8.0, 8.1, 8.2, 8.3, 8.4, 9.0, 9.0sp1, 9.1

Sources: [CMakeLists.txt:76-97]()

## IDA SDK Integration

The build system integrates with the IDA SDK through the custom CMake module `FindIdaSdk.cmake`. This module provides comprehensive support for building IDA plugins across platforms.

### SDK Detection and Platform Support

```mermaid
flowchart TD
    FindIdaSdk["FindIdaSdk.cmake"] --> SDKLocate["find_path(IdaSdk_DIR)"]
    SDKLocate --> PlatformCheck["Detect Platform"]
    
    PlatformCheck --> Windows["Windows (__NT__)<br>win_vc_32/64"]
    PlatformCheck --> MacOS["macOS (__MAC__)<br>mac_clang_32/64"]
    PlatformCheck --> Linux["Linux (__LINUX__)<br>linux_gcc_32/64"]
    
    Windows --> WinLibs["Find Windows libraries<br>(ida.lib)"]
    MacOS --> MacLibs["Find macOS libraries<br>(libida.dylib/libida64.dylib)"]
    Linux --> LinuxLibs["Find Linux libraries<br>(libida.so/libida64.so)"]
    
    WinLibs --> ImportedLibs["Create Imported Libraries"]
    MacLibs --> ImportedLibs
    LinuxLibs --> ImportedLibs
    
    ImportedLibs --> ida32["ida32 Library Target"]
    ImportedLibs --> ida64["ida64 Library Target"]
    
    ida32 --> HelperFuncs["IDA Helper Functions"]
    ida64 --> HelperFuncs
    
    HelperFuncs --> add_ida_plugin["add_ida_plugin()"]
    HelperFuncs --> add_ida_library["add_ida_library()"]
    HelperFuncs --> add_ida_loader["add_ida_loader()"]
    HelperFuncs --> ida_target_link["ida_target_link_libraries()"]
    HelperFuncs --> ida_target_include["ida_target_include_directories()"]
```

Sources: [cmake/FindIdaSdk.cmake:70-282](), [cmake/FindIdaSdk.cmake:284-464]()

### IDA Helper Functions

The FindIdaSdk module provides several helper functions to simplify building IDA plugins:

| Function | Description |
|----------|-------------|
| `add_ida_plugin(name [NOEA32] [NOEA64] sources...)` | Creates an IDA plugin with both 32-bit and 64-bit variants (unless disabled) |
| `add_ida_library(name [NOEA32] [NOEA64] ...)` | Creates a library compatible with IDA |
| `add_ida_loader(name [NOEA32] [NOEA64] ...)` | Creates an IDA loader plugin |
| `ida_target_link_libraries(name ...)` | Links libraries to all relevant targets |
| `ida_target_include_directories(name ...)` | Adds include directories to all relevant targets |
| `set_ida_target_properties(name ...)` | Sets properties for all relevant targets |

Sources: [cmake/FindIdaSdk.cmake:354-364](), [cmake/FindIdaSdk.cmake:386-395](), [cmake/FindIdaSdk.cmake:398-408]()

## SDK Fetching

To simplify the acquisition of the IDA SDK, which is required for building, Quokka provides scripts that automatically download the supported SDK versions:

```mermaid
flowchart LR
    FetchScript["SDK Fetch Scripts"] --> Unix["fetch_sdk.sh (Unix)"]
    FetchScript --> Windows["fetch_sdk.bat (Windows)"]
    
    Unix --> DownloadSDKs["Download SDK Versions:<br>7.4, 7.7, 8.0, 8.1, 8.2, 8.3, 8.4, 9.0, 9.0sp1, 9.1"]
    Windows --> DownloadSDKs
    
    DownloadSDKs --> ThirdParty["Store in third_party/"]
    ThirdParty --> Verification["Verify against sdk_lockfile"]
    
    Verification --> CMakeFind["FindIdaSdk.cmake locates SDK"]
```

Sources: [scripts/fetch_sdk.sh:1-13](), [scripts/fetch_sdk.bat:1-17](), [sdk_lockfile:1-11]()

## Build Configuration Options

The build system provides several customization options:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TEST` | OFF | Build C++ test binaries (requires Google Test) |
| `NO_BUILD` | OFF | Don't build the plugin (useful for just building Python components) |
| `NO_DEPRECATED` | OFF | Don't use deprecated functions from IDA SDK |
| `ENABLE_SANITIZER` | OFF | Enable address sanitizer for debugging |

These options can be specified during CMake configuration:

```
cmake -DBUILD_TEST=ON -DNO_DEPRECATED=ON ..
```

Sources: [CMakeLists.txt:41-44]()

## Build Targets

The main build targets in Quokka are:

### IDA Plugin Target

```mermaid
flowchart TD
    add_ida_plugin["add_ida_plugin(quokka_plugin ...)"] --> Conditional["IDA SDK Version Check"]
    
    Conditional --> IDAPre9["IDA SDK < 9.0"] 
    Conditional --> IDAPost9["IDA SDK >= 9.0"]
    
    IDAPre9 --> BothTargets["Create both 32-bit and 64-bit targets"]
    IDAPost9 --> Only64["Create only 64-bit target (NOEA32)"]
    
    BothTargets --> Plugin32["quokka_plugin.dll/so"]
    BothTargets --> Plugin64["quokka_plugin64.dll/so"]
    Only64 --> Plugin64
    
    Plugin32 --> LinkLibraries["Link libraries:<br>quokka_shared<br>protobuf<br>abseil"] 
    Plugin64 --> LinkLibraries
    
    LinkLibraries --> Install["Install to IDA plugins directory"]
```

Sources: [src/CMakeLists.txt:49-56](), [src/CMakeLists.txt:62-75]()

### Core Library Target

The `quokka_shared` target is a static library that contains the core functionality used by the plugin:

```
add_ida_library(quokka_shared STATIC
        "Block.cpp"
        "Comment.cpp"
        "Data.cpp"
        "FileMetadata.cpp"
        "Function.cpp"
        "Imports.cpp"
        "Instruction.cpp"
        "Layout.cpp"
        "Reference.cpp"
        "Segment.cpp"
        "Util.cpp"
        "Writer.cpp")
```

Sources: [src/CMakeLists.txt:20-32]()

### Protocol Buffer Target

The `quokka_proto` target generates both C++ and Python code from the protobuf definition:

```
add_library(quokka_proto OBJECT "${CMAKE_CURRENT_LIST_DIR}/quokka.proto")

protobuf_generate(
        TARGET quokka_proto
        LANGUAGE cpp)

protobuf_generate(
        TARGET quokka_proto
        LANGUAGE python)
```

Sources: [proto/CMakeLists.txt:5-15]()

## Building the Project

### Prerequisites

Before building Quokka, ensure you have:

1. CMake (version 3.13 or higher)
2. A C++ compiler with C++17 support
3. Python 3 development libraries

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/quarkslab/quokka.git
   cd quokka
   ```

2. Fetch the IDA SDK:
   ```
   # On Unix systems
   scripts/fetch_sdk.sh
   
   # On Windows
   scripts/fetch_sdk.bat
   ```

3. Configure and build:
   ```
   mkdir build && cd build
   cmake ..
   cmake --build .
   ```

4. The built plugin will be installed to your IDA plugins directory (`$HOME/.idapro/plugins` by default).

Sources: [CMakeLists.txt:1-124](), [src/CMakeLists.txt:73-85]()

## Version Management

The project version is defined in two places:

1. In the main `CMakeLists.txt` for the C++ components: version 0.6.0
2. In `bindings/python/quokka/version.py` for the Python package: __version__ = "0.6.0"

When updating the version, both files need to be modified to maintain consistency.

Sources: [CMakeLists.txt:13-16](), [bindings/python/quokka/version.py:15]()

---

