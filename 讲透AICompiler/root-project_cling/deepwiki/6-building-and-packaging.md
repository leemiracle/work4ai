<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 6 Building and Packaging · fetched 2026-11-17 -->

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Interpreter/CMakeLists.txt](lib/Interpreter/CMakeLists.txt)
- [lib/MetaProcessor/CMakeLists.txt](lib/MetaProcessor/CMakeLists.txt)
- [lib/UserInterface/CMakeLists.txt](lib/UserInterface/CMakeLists.txt)
- [lib/Utils/CMakeLists.txt](lib/Utils/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/Plugins/Simple.C](test/Plugins/Simple.C)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/plugins/CMakeLists.txt](tools/plugins/CMakeLists.txt)
- [tools/plugins/clad/CMakeLists.txt](tools/plugins/clad/CMakeLists.txt)
- [tools/plugins/example/CMakeLists.txt](tools/plugins/example/CMakeLists.txt)
- [tools/plugins/example/DemoPlugin.cpp](tools/plugins/example/DemoPlugin.cpp)

</details>



This document explains how to build Cling from source code and create distribution packages for various platforms. It covers both manual builds using CMake and automated builds using the Cling Packaging Tool (CPT). For information about integrating Cling into your own applications, see [Integration Guide](#7).

## Overview of the Build and Packaging System

Cling uses CMake as its primary build system and offers a specialized Python-based tool called Cling Packaging Tool (CPT) for automating the build and packaging process. The build system supports multiple configurations:

- Building as a standalone project against installed LLVM/Clang
- Building as part of LLVM (e.g., as a Clang tool)
- Building as part of ROOT (where Cling serves as the C++ interpreter)

### Build System Architecture

```mermaid
flowchart TD
    User["User"] --> |"chooses"| BuildMethod["Build Method"]
    
    BuildMethod --> |"manual"| CMake["CMake Build"]
    BuildMethod --> |"automated"| CPT["Cling Packaging Tool (CPT)"]
    
    CMake --> CMakeConfig["cmake -D..."]
    CMakeConfig --> BuildTool["make/ninja/msbuild"]
    BuildTool --> Install["make install"]
    
    CPT --> FetchSource["Fetch Sources"]
    FetchSource --> AutoConfigure["Auto-Configure CMake"]
    AutoConfigure --> AutoBuild["Auto-Build"]
    AutoBuild --> Package["Create Package"]
    
    subgraph "Build Variants"
        Standalone["Standalone Build"]
        LLVM["As LLVM Component"]
        ROOT["As ROOT Component"]
    end
    
    CMakeConfig -.-> Standalone
    CMakeConfig -.-> LLVM
    CMakeConfig -.-> ROOT
    
    AutoConfigure -.-> Standalone
```

Sources: [CMakeLists.txt:12-127](), [tools/packaging/cpt.py:610-655]()

## Prerequisites

Before building Cling, ensure you have the following requirements installed:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| CMake       | 3.5 (Unix), 3.6.2 (Windows) | Required for all build methods |
| C++ Compiler| GCC 5+, Clang 3.9+, MSVC 2015+ | Must support C++17 |
| Python 3    | 3.5+ | Required for CPT and testing |
| Git         | Any recent version | Required for source fetching |
| LLVM/Clang  | Matching version | Either built from source or pre-installed |

Cling requires the NVPTX backend to be enabled in LLVM. This is mandatory for CUDA support in the interpreter.

Sources: [CMakeLists.txt:1-9](), [CMakeLists.txt:129-132](), [tools/packaging/cpt.py:948-973]()

## Building with CMake

This section explains how to build Cling manually using CMake.

### Standalone Build

When building Cling as a standalone project, you need to have LLVM and Clang installed or built separately:

```bash
mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/install/path /path/to/cling/source
cmake --build . --config Release
cmake --install .
```

Key CMake options:

| Option | Description |
|--------|-------------|
| CMAKE_BUILD_TYPE | Set to Release, Debug, RelWithDebInfo |
| LLVM_TARGETS_TO_BUILD | Must include "host;NVPTX" |
| CLING_CXX_HEADERS | Path to C++ standard library headers |
| CLING_CXX_PATH | Path to C++ compiler for runtime use |

Sources: [CMakeLists.txt:12-48](), [lib/Interpreter/CMakeLists.txt:117-242]()

### Building as Part of LLVM

To build Cling as a Clang tool within LLVM:

1. Clone the LLVM project
2. Place Cling in the `clang/tools` directory
3. Build LLVM with Cling enabled

```bash
git clone https://github.com/llvm/llvm-project.git
cd llvm-project/clang/tools
git clone https://github.com/root-project/cling.git
cd ../../..
mkdir build && cd build
cmake -DLLVM_ENABLE_PROJECTS=clang -DLLVM_TARGETS_TO_BUILD="host;NVPTX" ../llvm
cmake --build .
```

Sources: [CMakeLists.txt:104-127]()

## Cling Packaging Tool (CPT)

The Cling Packaging Tool automates the build and packaging process for Cling. It can fetch the required source code, configure and build Cling, and create distribution packages.

### CPT Architecture

```mermaid
flowchart TD
    CPT["cpt.py"] --> CheckReq["Check Requirements"]
    CheckReq --> FetchSrc["Fetch Source Code"]
    FetchSrc --> Configure["Configure Build"]
    Configure --> Compile["Compile"]
    Compile --> Install["Install to Temporary Prefix"]
    Install --> Filter["Filter Distribution Files"]
    Filter --> CreatePkg["Create Package"]
    
    subgraph "Package Types"
        Tarball["tar.bz2"]
        Deb["Debian (.deb)"]
        Windows["Windows Installer"]
        MacOS["macOS Package (.dmg)"]
    end
    
    CreatePkg --> Tarball
    CreatePkg --> Deb
    CreatePkg --> Windows
    CreatePkg --> MacOS
```

Sources: [tools/packaging/cpt.py:201-281](), [tools/packaging/cpt.py:610-655](), [tools/packaging/cpt.py:863-926]()

### Basic Usage

To build and package Cling using CPT:

```bash
cd tools/packaging
python3 cpt.py --current-dev=tar
```

This will build the current development version and create a tarball.

### Common Options

| Option | Description |
|--------|-------------|
| --current-dev=FORMAT | Build current dev version (FORMAT: tar, deb, nsis, dmg) |
| --last-stable=FORMAT | Build last stable version |
| --tarball-tag=TAG | Build specific tag |
| --with-workdir=DIR | Specify working directory |
| --with-cmake-flags=FLAGS | Pass flags to CMake |
| --with-llvm-binary | Use pre-built LLVM binaries |
| --with-llvm-tar | Download and use LLVM tarball |

Sources: [tools/packaging/cpt.py:142-198](), [.travis.yml:145-167]()

## Platform-Specific Considerations

### Linux

On Linux, Cling can be built with GCC or Clang. The CPT script can create Debian packages for easy installation on Debian-based distributions.

```bash
# Build with GCC on Linux
CXX=g++ CC=gcc python3 cpt.py --current-dev=tar

# Create a Debian package
python3 cpt.py --current-dev=deb
```

Debian-specific build processes handle dependencies and create appropriate package metadata.

Sources: [tools/packaging/cpt.py:947-985](), [.github/workflows/ci.yml:52-64]()

### macOS

On macOS, Cling can be built with Apple Clang or GCC installed via Homebrew/MacPorts:

```bash
# Build with Apple Clang
python3 cpt.py --current-dev=tar

# Create a DMG package
python3 cpt.py --current-dev=dmg
```

MacOS builds handle SDK path detection and set appropriate deployment target flags.

Sources: [tools/packaging/cpt.py:252-327](), [lib/Interpreter/CMakeLists.txt:298-310](), [.github/workflows/ci.yml:65-77]()

### Windows

Windows builds require Visual Studio or Ninja:

```batch
# Using Visual Studio generator
python cpt.py --current-dev=tar --with-cmake-flags="-G \"Visual Studio 16 2019\" -A x64"

# Using Ninja generator
python cpt.py --current-dev=tar --with-cmake-flags="-G Ninja"
```

Windows builds require special handling for symbol exports and runtime libraries.

Sources: [tools/driver/CMakeLists.txt:44-104](), [appveyor.yml:42-59]()

## Continuous Integration

Cling uses multiple CI systems to ensure it builds correctly across different platforms:

- **GitHub Actions**: Builds on Ubuntu, macOS with different compilers
- **Travis CI**: Additional Linux and macOS configurations
- **AppVeyor**: Windows builds with Visual Studio

CI configurations use CPT with various options to test different build configurations.

```mermaid
flowchart LR
    PR["Pull Request"] --> CI["CI Systems"]
    
    subgraph "CI Systems"
        GHA["GitHub Actions"]
        Travis["Travis CI"]
        AppVeyor["AppVeyor"]
    end
    
    subgraph "Platforms"
        Linux["Ubuntu 16.04-20.04"]
        MacOS["macOS 10.15+"]
        Windows["Windows/VS2015+"]
    end
    
    subgraph "Compilers"
        GCC["GCC 5-9"]
        Clang["Clang 3.9+"]
        MSVC["MSVC 2015+"]
    end
    
    GHA --> Linux
    GHA --> MacOS
    Travis --> Linux
    Travis --> MacOS
    AppVeyor --> Windows
    
    Linux --> GCC
    Linux --> Clang
    MacOS --> Clang
    MacOS --> GCC
    Windows --> MSVC
```

Sources: [.travis.yml:8-188](), [.github/workflows/ci.yml:1-106](), [appveyor.yml:1-71]()

## Creating Distribution Packages

CPT can create various types of distribution packages:

### Tarballs

```bash
python3 cpt.py --current-dev=tar
```

The resulting tarball contains the Cling interpreter, libraries, and headers according to the filter list in `dist-files.txt`.

Sources: [tools/packaging/cpt.py:863-871](), [tools/packaging/dist-files.txt:1-8]()

### Debian Packages

```bash
python3 cpt.py --current-dev=deb
```

Debian packages include appropriate metadata and dependencies for easy installation on Debian-based systems.

### Windows Installers

```bash
python cpt.py --current-dev=nsis
```

Windows installers are created using NSIS and include the necessary registry settings and file associations.

### macOS Packages

```bash
python3 cpt.py --current-dev=dmg
```

macOS packages are created as .dmg files and include the necessary framework structure.

## Building Cling as a Library

Cling can be built as a library for integration into other applications. The `libcling` target builds a shared or static library that can be linked by other applications.

```bash
cmake -DLIBCLING_BUILD_STATIC=ON  # Optional: build static library too
cmake --build . --target libcling
```

The built library includes all necessary Cling components:
- Interpreter
- MetaProcessor
- UserInterface
- Utils

The library's name is `libcling` on Windows and `cling` on other platforms.

Sources: [tools/libcling/CMakeLists.txt:1-108](), [tools/CMakeLists.txt:9-18]()

## CMake Integration for Consumers

Cling provides CMake configuration files so that other projects can easily find and use Cling as a dependency:

```cmake
find_package(cling REQUIRED)
target_link_libraries(your_target clingInterpreter)
```

The CMake modules are installed to `lib/cmake/cling/` and define the necessary targets and include paths.

An example project demonstrating how to use Cling as a library is provided in the `tools/demo` directory.

Sources: [cmake/modules/CMakeLists.txt:1-70](), [cmake/modules/ClingConfig.cmake.in:1-21](), [tools/demo/CMakeLists.txt:1-43](), [tools/demo/README.md:1-19]()

## Testing the Build

To run the Cling test suite after building:

```bash
cmake --build . --target check-cling
```

This runs a suite of tests to ensure Cling is functioning correctly. The tests are located in the `test` directory and are run using LLVM's lit testing framework.

Sources: [test/CMakeLists.txt:1-66](), [tools/packaging/cpt.py:785-860]()

---

