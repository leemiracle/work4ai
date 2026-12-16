<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/decrypt_secret.sh](.github/scripts/decrypt_secret.sh)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/idasdk/README.md](ida/idasdk/README.md)
- [java/build.gradle](java/build.gradle)

</details>



The BinExport build system is designed to compile the project across multiple platforms (Windows, macOS, Linux) and produce plugins for different disassemblers (IDA Pro, Binary Ninja, Ghidra), as well as standalone tools. This page explains how the build system is structured and how to build BinExport from source. For information about building specific components, see [C++ Components](#2.1) and [Java/Ghidra Components](#2.2).

## Build System Architecture

BinExport uses a multi-component build system that supports both C++ and Java codebases:

```mermaid
graph TB
    subgraph "Core Build Systems"
        cmake["CMake Build System"]
        gradle["Gradle Build System"]
    end
    
    subgraph "Configuration Files"
        cmakeRoot["Root CMakeLists.txt"]
        cmakeDeps["BinExportDeps.cmake"]
        cmakeIda["FindIdaSdk.cmake"]
        cmakeOpts["CompileOptions.cmake"]
        cmakeBinOpts["BinExportOptions.cmake"]
        gradleBuild["build.gradle"]
    end
    
    subgraph "CI/CD Pipelines"
        githubCmake[".github/workflows/cmake.yml"]
        githubGradle[".github/workflows/gradle.yml"]
    end
    
    subgraph "Build Outputs"
        idaPlugin["IDA Pro Plugin\n(binexport12_ida)"]
        bnPlugin["Binary Ninja Plugin\n(binexport12_binaryninja)"]
        ghidraPlugin["Ghidra Plugin\n(BinExport.java)"]
        binexport2dump["binexport2dump\n(Command-line Tool)"]
    end
    
    cmake --- cmakeRoot
    cmakeRoot --> cmakeDeps
    cmakeRoot --> cmakeIda
    cmakeRoot --> cmakeOpts
    cmakeRoot --> cmakeBinOpts
    
    gradle --- gradleBuild
    
    githubCmake --> cmake
    githubGradle --> gradle
    
    cmake --> idaPlugin
    cmake --> bnPlugin
    cmake --> binexport2dump
    
    gradle --> ghidraPlugin
```

Sources: [CMakeLists.txt:1-323](), [.github/workflows/cmake.yml:1-70](), [.github/workflows/gradle.yml:1-53](), [ida/CMakeLists.txt:1-88](), [java/build.gradle:1-118]()

## CMake Build System

The CMake build system is the primary mechanism for building BinExport's C++ components. It's configured through a hierarchy of CMake files:

```mermaid
graph TD
    subgraph "Main CMake Configuration"
        rootCMake["CMakeLists.txt\nProject configuration"]
    end
    
    subgraph "CMake Modules"
        compileOpts["CompileOptions.cmake\nCompiler flags"]
        util["Util.cmake\nUtility functions"]
        binExportOpts["BinExportOptions.cmake\nBuild options"]
        deps["BinExportDeps.cmake\nDependency management"]
    end
    
    subgraph "Component-Specific CMake"
        idaCMake["ida/CMakeLists.txt\nIDA plugin build"]
        toolsCMake["tools/CMakeLists.txt\nTools build"]
        bnCMake["binaryninja/CMakeLists.txt\nBinary Ninja plugin"]
    end
    
    rootCMake --> compileOpts
    rootCMake --> util
    rootCMake --> binExportOpts
    rootCMake --> deps
    
    rootCMake --> idaCMake
    rootCMake --> toolsCMake
    rootCMake --> bnCMake
```

The root `CMakeLists.txt` defines:

- Project version and minimum CMake version (3.20)
- Main libraries (`binexport_base`, `binexport_shared`, `binexport_core`, `binexport_reader`)
- Protocol buffer generation for the BinExport format
- Plugin configurations

Important CMake variables include:
- `BINEXPORT_ENABLE_IDAPRO`: Controls building the IDA Pro plugin
- `BINEXPORT_ENABLE_BINARYNINJA`: Controls building the Binary Ninja plugin
- `BINEXPORT_BUILD_TESTING`: Controls building test suites

Sources: [CMakeLists.txt:15-29](), [CMakeLists.txt:35-48](), [CMakeLists.txt:87-160]()

## Dependency Management

BinExport uses CMake's FetchContent module to handle most dependencies automatically. Dependencies are defined in `cmake/BinExportDeps.cmake`:

```mermaid
flowchart TD
    subgraph "External Dependencies"
        abseil["Abseil C++ Libraries\n(Core C++ utilities)"]
        protobuf["Protocol Buffers\n(Data serialization)"]
        googletest["Google Test\n(Testing framework)"]
        benchmark["Google Benchmark\n(Performance testing)"]
        boost["Boost Libraries\n(C++ utilities)"]
        idaSdk["IDA SDK\n(For IDA Pro plugin)"]
        bnApi["Binary Ninja API\n(For BN plugin)"]
    end
    
    subgraph "Dependency Management"
        fetchContent["CMake FetchContent\n(Automated downloads)"]
        findPackage["CMake Find_Package\n(System libraries)"]
        secretDecrypt["Secret Decryption\n(IDA SDK)"]
    end
    
    fetchContent --> abseil
    fetchContent --> protobuf
    fetchContent --> googletest
    fetchContent --> benchmark
    fetchContent --> bnApi
    
    findPackage --> boost
    findPackage --> idaSdk
    
    secretDecrypt --> idaSdk
    
    abseil --> |"Used by"| binexportCore["binexport_core"]
    protobuf --> |"Used by"| binexportShared["binexport_shared"]
    boost --> |"Used by"| binexportBase["binexport_base"]
    
    idaSdk --> |"Used by"| idaPlugin["IDA Plugin"]
    bnApi --> |"Used by"| bnPlugin["Binary Ninja Plugin"]
```

Key dependencies include:
- **Abseil**: Modern C++ utility libraries
- **Protocol Buffers**: For serialization of the BinExport format
- **Google Test**: For unit testing (when testing is enabled)
- **Boost**: Additional C++ utilities
- **IDA SDK**: Required for building the IDA Pro plugin
- **Binary Ninja API**: Required for building the Binary Ninja plugin

The IDA SDK is handled specially because it's proprietary. For CI/CD, an encrypted version is stored in the repository and decrypted during build.

Sources: [cmake/BinExportDeps.cmake:15-156](), [.github/scripts/decrypt_secret.sh:1-13](), [ida/idasdk/README.md:1-5]()

## Build Targets

BinExport defines several libraries and targets in the build system:

| Target | Type | Description | Defined in |
|--------|------|-------------|------------|
| `binexport_base` | Interface library | Provides include paths and common dependencies | CMakeLists.txt |
| `binexport_shared` | Static library | Utility code shared with BinDiff | CMakeLists.txt |
| `binexport_core` | Static library | Core export functionality | CMakeLists.txt |
| `binexport_reader` | Static library | For reading BinExport files | CMakeLists.txt |
| `binexport12_ida` | Plugin | IDA Pro plugin | ida/CMakeLists.txt |
| `binexport12_binaryninja` | Plugin | Binary Ninja plugin | binaryninja/CMakeLists.txt |
| `binexport2dump` | Executable | Command-line tool for inspecting BinExport files | tools/CMakeLists.txt |

Sources: [CMakeLists.txt:94-305](), [ida/CMakeLists.txt:16-87]()

## Gradle Build for Ghidra Plugin

The Ghidra plugin is built using Gradle, with its configuration in `java/build.gradle`:

```mermaid
flowchart TD
    subgraph "Gradle Build System"
        buildGradle["java/build.gradle\nMain build file"]
        protobufPlugin["Protobuf Gradle Plugin\nProto generation"]
    end
    
    subgraph "Dependencies"
        protobufJava["com.google.protobuf:protobuf-java\nProtocol buffer library"]
        protoc["com.google.protobuf:protoc\nProtocol buffer compiler"]
        ghidraExt["Ghidra Extension API\nFrom GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Build Process"
        javac["Java Compilation"]
        protoGen["Proto Generation"]
        jarCreation["JAR Creation"]
        extensionPkg["Extension Packaging"]
    end
    
    buildGradle --> protobufPlugin
    buildGradle --> |"dependencies"| protobufJava
    protobufPlugin --> |"configures"| protoc
    
    buildGradle --> |"references"| ghidraExt
    
    buildGradle --> javac
    buildGradle --> protoGen
    javac --> jarCreation
    protoGen --> jarCreation
    jarCreation --> extensionPkg
    
    extensionPkg --> binexportGhidra["BinExport.jar\nGhidra extension"]
```

Key aspects of the Gradle build:
- Requires Java 21
- Uses the Protobuf Gradle plugin for generating Java classes from `.proto` files
- Embeds Protocol Buffer libraries in the final JAR
- Integrates with Ghidra's extension build system
- Uses the `GHIDRA_INSTALL_DIR` environment variable or Gradle property

Sources: [java/build.gradle:15-118]()

## Continuous Integration

BinExport uses GitHub Actions for CI/CD to automatically build and test all components:

1. **C++ Components** (.github/workflows/cmake.yml):
   - Runs on Ubuntu, macOS, and Windows
   - Decrypts the IDA SDK using a repository secret
   - Configures and builds with CMake
   - Runs tests
   - Uploads artifacts (plugins and tools)

2. **Java Components** (.github/workflows/gradle.yml):
   - Runs on Ubuntu
   - Builds for multiple Ghidra versions (including latest)
   - Uploads the Ghidra extension as an artifact

Sources: [.github/workflows/cmake.yml:1-70](), [.github/workflows/gradle.yml:1-53]()

## Building from Source

### Prerequisites

- CMake 3.20 or newer
- C++17 compatible compiler
- Java 21 JDK (for Ghidra plugin)
- IDA SDK (for IDA Pro plugin)
- Binary Ninja API (for Binary Ninja plugin)
- Ghidra installation (for Ghidra plugin)

### Building C++ Components

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build .
```

Additional CMake options:
- `-DBINEXPORT_ENABLE_IDAPRO=ON|OFF`: Enable/disable IDA Pro plugin (default: ON if SDK found)
- `-DBINEXPORT_ENABLE_BINARYNINJA=ON|OFF`: Enable/disable Binary Ninja plugin (default: ON)
- `-DBINEXPORT_BUILD_TESTING=ON|OFF`: Enable/disable tests (default: ON if BUILD_TESTING is ON)
- `-DIdaSdk_ROOT_DIR=/path/to/idasdk`: Path to IDA SDK

### Building Ghidra Plugin

```bash
cd java
gradle buildExtension -PGHIDRA_INSTALL_DIR=/path/to/ghidra
```

The Ghidra extension will be created in the `java/dist` directory.

Sources: [CMakeLists.txt:15-48](), [java/build.gradle:93-107]()

## Cross-Platform Support

BinExport's build system supports building on:

- **Windows**: Using MSVC compiler
- **macOS**: Using Clang compiler
- **Linux**: Using GCC or Clang compiler

Platform-specific configurations are handled automatically by CMake, with certain adjustments made for different operating systems (like linking with platform-specific libraries).

Sources: [CMakeLists.txt:160-164](), [.github/workflows/cmake.yml:10-17]()

---

