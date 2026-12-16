<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 5 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinDiffDeps.cmake](cmake/BinDiffDeps.cmake)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)
- [main_portable.cc](main_portable.cc)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page documents the build system used by BinDiff, explaining how it is configured, the key components, dependencies, and how to build the project on different platforms. The build system is based on CMake and supports multiple platforms including Windows, macOS, and Linux.

## Overview

BinDiff uses CMake as its build system, with a minimum required version of 3.20. The project relies on several external dependencies, most notably BinExport, which is used extensively throughout the codebase. The build system is designed to create the following primary artifacts:

1. The BinDiff command-line tool
2. IDA Pro plugins for both 32-bit and 64-bit platforms
3. Configuration utility tools
4. Supporting libraries

The build system also handles code generation, dependency management, testing, and platform-specific configurations.

Sources: [CMakeLists.txt:15-18]()

## Architecture

The build system follows a modular structure with the main CMakeLists.txt file at the root of the project and additional CMake configuration files in the `cmake` directory and subdirectories.

```mermaid
flowchart TD
    subgraph "Main Configuration"
        CM["CMakeLists.txt"]
    end

    subgraph "Module Includes"
        CO["CompileOptions.cmake"]
        BO["BinDiffOptions.cmake"]
        BD["BinDiffDeps.cmake"]
    end

    subgraph "Subdirectory Builds"
        IDA["ida/CMakeLists.txt"]
        TOOLS["tools/CMakeLists.txt"]
    end

    subgraph "Platform Scripts"
        WIN["kokoro/windows/build.bat"]
        MAC["kokoro/macos/build.sh"]
        LIN["kokoro/ubuntu/build.sh"]
    end

    CM --> CO
    CM --> BO
    CM --> BD
    CM --> IDA
    CM --> TOOLS
    
    WIN --> CM
    MAC --> CM
    LIN --> CM
```

The main CMakeLists.txt file orchestrates the build process by:
1. Setting the project version and configuring the environment
2. Including build modules for options and dependencies
3. Defining the main libraries and executables
4. Adding subdirectories for IDA plugins and tools

Sources: [CMakeLists.txt:17-46](), [CMakeLists.txt:384-389]()

## Key Components

The build system is organized into several components, each responsible for different aspects of the build process:

| Component | File | Purpose |
|-----------|------|---------|
| Main Configuration | CMakeLists.txt | Defines project, includes modules, sets build targets |
| Dependency Management | cmake/BinDiffDeps.cmake | Handles external dependencies like SQLite |
| Compile Options | cmake/CompileOptions.cmake | Sets compiler flags and options |
| BinDiff Options | cmake/BinDiffOptions.cmake | Project-specific build options |
| IDA Plugin Build | ida/CMakeLists.txt | Builds the IDA Pro plugin |
| Utility Tools | tools/CMakeLists.txt | Builds configuration utilities |
| Platform Scripts | kokoro/* | Platform-specific build scripts |

Sources: [CMakeLists.txt:46-51](), [cmake/BinDiffDeps.cmake:15-35]()

## Build Targets and Libraries

The build system creates several libraries and executables:

```mermaid
flowchart TD
    subgraph "Main Executable"
        EXEC["bindiff\n(main_portable.cc)"]
    end

    subgraph "Core Libraries"
        BASE["bindiff_base\n(interface library)"]
        VERSION["bindiff_version\n(version info)"]
        CONFIG["bindiff_config\n(configuration)"]
        SHARED["bindiff_shared\n(core functionality)"]
    end

    subgraph "IDA Plugin"
        IDA["bindiff_ida_plugin"]
    end

    subgraph "Utility Tools"
        CFGSET["bindiff_config_setup"]
        MACOS["bindiff_launcher_macos\n(macOS only)"]
    end

    BASE --> SHARED
    VERSION --> SHARED
    CONFIG --> SHARED
    
    SHARED --> EXEC
    SHARED --> IDA
    
    CONFIG --> CFGSET
    BASE --> CFGSET
    
    BASE --> MACOS
```

### Main Libraries

1. **bindiff_base**: Interface library with include paths used by all BinDiff components
2. **bindiff_version**: Contains version information
3. **bindiff_config**: Handles configuration parsing and management
4. **bindiff_shared**: Core functionality shared between the main executable and the IDA plugin

### Executables and Plugins

1. **bindiff**: Main command-line executable
2. **bindiff_ida_plugin**: IDA Pro integration plugin
3. **bindiff_config_setup**: Configuration utility
4. **bindiff_launcher_macos**: macOS-specific launcher (macOS only)

Sources: [CMakeLists.txt:98-131](), [CMakeLists.txt:142-160](), [CMakeLists.txt:162-254](), [CMakeLists.txt:366-380](), [tools/CMakeLists.txt:15-36](), [ida/CMakeLists.txt:23-70]()

## Dependencies

BinDiff relies on several external dependencies that are managed through the build system:

```mermaid
flowchart TD
    BINDIFF["BinDiff"]

    subgraph "Primary Dependencies"
        BINEXP["BinExport\n(Binary export library)"]
        ABSL["Abseil\n(Google C++ library)"]
        SQLITE["SQLite\n(Embedded database)"]
        BOOST["Boost\n(C++ utility library)"]
        PROTO["Protobuf\n(Serialization)"]
    end

    subgraph "Build Dependencies"
        GTEST["GoogleTest\n(Testing framework)"]
        CMAKE["CMake\n(Build system)"]
    end

    subgraph "Plugin Dependencies"
        IDASDK["IDA SDK\n(For IDA plugin)"]
    end

    BINDIFF --> BINEXP
    BINDIFF --> ABSL
    BINDIFF --> SQLITE
    BINDIFF --> BOOST
    BINDIFF --> PROTO
    
    BINDIFF -.-> GTEST
    BINDIFF -.-> CMAKE
    
    BINDIFF -.-> IDASDK
```

### Key Dependencies Management

1. **BinExport**: The BinDiff build system expects BinExport to be in a sibling directory, which is added as a subdirectory to the CMake configuration.

2. **SQLite**: Downloaded and built automatically using CMake's FetchContent mechanism.

3. **Boost, Abseil, Protobuf**: Expected to be provided externally or through the build environment.

4. **IDA SDK**: Optional dependency required only for building the IDA plugin. The path can be specified through the `IdaSdk_ROOT_DIR` variable.

Sources: [CMakeLists.txt:34-40](), [cmake/BinDiffDeps.cmake:16-29](), [cmake/BinDiffDeps.cmake:31-34]()

## Build Configuration Options

The build system provides several configuration options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| BINDIFF_ENABLE_IPO | Enabled for non-debug builds | Enable interprocedural optimization |
| BINDIFF_BUILD_TESTING | ON if BUILD_TESTING is ON | Enable building and running tests |
| BINDIFF_BUILD_BENCHMARK | OFF | Enable building benchmarks |
| CMAKE_BUILD_TYPE | Not set | Build type (Debug, Release, etc.) |
| CMAKE_INSTALL_PREFIX | System-specific | Installation directory |

Sources: [CMakeLists.txt:54-62](), [CMakeLists.txt:64-68]()

## Building on Different Platforms

The build system supports all major platforms (Windows, macOS, and Linux) with platform-specific build scripts located in the `kokoro` directory.

### Common Build Process

Regardless of the platform, the general build process follows these steps:

1. Configure the build environment
2. Specify dependency paths
3. Run CMake to generate build files
4. Build the project
5. Run tests
6. Install the built artifacts

### Platform-Specific Considerations

#### Windows

The Windows build uses Ninja as the generator and Visual Studio's compiler. The build script sets up the Visual Studio environment before calling CMake.

```bash
cmake -G "Ninja" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/windows/build.bat:26-43]()

#### macOS

The macOS build supports universal binaries (both x86_64 and arm64 architectures) and includes code signing for release builds.

```bash
cmake \
  -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/macos/build.sh:41-56](), [kokoro/macos/build.sh:62-72]()

#### Linux

The Linux build uses Docker to create a consistent build environment.

```bash
cmake \
  -G "Ninja" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/ubuntu/build.sh:21-37](), [kokoro/ubuntu/dockerized_build.sh:13-22]()

## Testing Framework

The build system integrates with CTest for running tests. Tests are enabled when both `BUILD_TESTING` and `BINDIFF_BUILD_TESTING` are ON.

The main test targets include:
- `call_graph_test`
- `change_classifier_test`
- `database_writer_test`
- `match_tests`
- `prime_signature_test` 
- `sqlite_test`
- `writer_test`

Each test is registered with CTest using `gtest_discover_tests()` to automatically discover test cases.

Sources: [CMakeLists.txt:274-347]()

## Build Process Flow

The following diagram illustrates the overall build process flow:

```mermaid
flowchart TD
    subgraph "1. Configuration"
        INIT["Initialize CMake"]
        DEPS["Resolve Dependencies"]
        OPT["Apply Build Options"]
    end

    subgraph "2. Library Builds"
        BVER["Build bindiff_version"]
        BCFG["Build bindiff_config"]
        BSHR["Build bindiff_shared"]
    end

    subgraph "3. Executable Builds"
        MAIN["Build bindiff executable"]
        TOOL["Build utility tools"]
    end

    subgraph "4. Plugin Build (Optional)"
        IDA["Build IDA plugin\n(if IdaSdk found)"]
    end

    subgraph "5. Testing (Optional)"
        TEST["Run tests\n(if testing enabled)"]
    end

    subgraph "6. Installation"
        INST["Install artifacts"]
    end

    INIT --> DEPS --> OPT
    OPT --> BVER --> BCFG --> BSHR
    BSHR --> MAIN
    BSHR --> TOOL
    BSHR --> IDA
    MAIN --> TEST
    TOOL --> TEST
    IDA --> TEST
    TEST --> INST
```

Sources: [CMakeLists.txt:15-389]()

## Installation and Packaging

The build system installs the built artifacts to the directory specified by `CMAKE_INSTALL_PREFIX`, with all BinDiff components placed in the `bindiff-prefix` subdirectory. 

For release builds on macOS, there's additional code signing performed after the build process.

Sources: [CMakeLists.txt:380](), [tools/CMakeLists.txt:27-36](), [ida/CMakeLists.txt:67-70](), [kokoro/macos/build.sh:62-72]()

## Troubleshooting Common Issues

### Missing Dependencies

If CMake fails to find dependencies, ensure you've specified the correct paths:

```bash
cmake \
  -DBOOST_ROOT=<path-to-boost> \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBINDIFF_BINEXPORT_DIR=<path-to-binexport> \
  <path-to-source>
```

### IDA Plugin Not Building

The IDA plugin is only built if the IDA SDK is found. Make sure to specify the correct path:

```bash
cmake -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> <path-to-source>
```

Sources: [CMakeLists.txt:384-385]()

### Platform-Specific Issues

For platform-specific issues, refer to the build scripts in the `kokoro` directory for the expected build environment setup.

Sources: [kokoro/windows/build.bat](), [kokoro/macos/build.sh](), [kokoro/ubuntu/build.sh]()

---

