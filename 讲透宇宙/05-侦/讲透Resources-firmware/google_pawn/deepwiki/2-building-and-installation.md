<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · page 2 Building and Installation · fetched 2026-11-16 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/CompileOptions.cmake](cmake/CompileOptions.cmake)
- [cmake/Sanitizers.cmake](cmake/Sanitizers.cmake)
- [pawn/version.h.in](pawn/version.h.in)
- [tools/Makefile](tools/Makefile)

</details>



This document provides comprehensive instructions for building and installing the Pawn BIOS firmware extraction tool. It covers system requirements, build dependencies, compilation options, and installation procedures. For information about using the tool after installation, see [Usage Guide](#3).

## System Requirements

Pawn is designed to run on x86_64 Linux systems and requires direct hardware access to extract BIOS firmware from Intel-based systems.

- **Operating System**: Linux on x86_64 architecture (FreeBSD may also work)
- **Kernel Requirements**: 
  - For Linux kernel > 4.8.4, either set `CONFIG_IO_DEVMEM=n` or boot with the `iomem=relaxed` option
  - The tool requires access to `/dev/mem` for physical memory mapping

**Note**: Pawn will only work on Intel-based systems with supported chipsets. The tool itself can be built on any x86_64 Linux system, but will only function when run on compatible hardware.

Sources: [README.md:18-20](), [README.md:42-44]()

## Build Dependencies

Before building Pawn, ensure you have the following dependencies installed:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| GCC or Clang | GCC ≥ 7 or Clang ≥ 7 | C++ compiler with C++17 support |
| CMake | ≥ 3.14 | Build system |
| Ninja or GNU Make | Recent version | Build tool |

The build system will automatically fetch and build other required dependencies:
- abseil-cpp: Google's C++ utility libraries
- GoogleTest: Testing framework (if building with tests enabled)

Sources: [README.md:18-22](), [CMakeLists.txt:15-16](), [cmake/CompileOptions.cmake:16-24]()

## Build Process Overview

The Pawn build system is based on CMake and follows a standard CMake build workflow. The project is organized into several components that are compiled into separate libraries and then linked together to form the final executable.

### Build Architecture

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMakeLists["CMakeLists.txt"] --> CompileOpts["CompileOptions.cmake"]
        CMakeLists --> PawnOpts["PawnOptions.cmake"]
        CMakeLists --> PawnDeps["PawnDeps.cmake"]
        CMakeLists --> SubDir["pawn/CMakeLists.txt"]
        
        CompileOpts --> Sanitizers["Sanitizers.cmake"]
    end
    
    subgraph "Libraries and Dependencies"
        PawnDeps --> |"FetchContent"| Abseil["abseil-cpp"]
        PawnDeps --> |"FetchContent"| GTest["GoogleTest"]
        
        SubDir --> Base["pawn_base interface library"]
        SubDir --> Bits["pawn_bits library"]
        SubDir --> Memory["pawn_memory library"]
        SubDir --> PCI["pawn_pci library"]
        SubDir --> Chipsets["pawn_chipsets library"]
        SubDir --> Executable["pawn executable"]
    end
    
    subgraph "Dependency Flow"
        Base --> Bits
        Base --> Memory
        Base --> PCI
        
        Bits --> Chipsets
        Memory --> Chipsets
        PCI --> Chipsets
        
        Chipsets --> Executable
        Memory --> Executable
        PCI --> Executable
    end
```

Sources: [CMakeLists.txt:31-45](), [CMakeLists.txt:59-65]()

## Basic Build Instructions

To build Pawn, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/google/pawn.git
   cd pawn
   ```

2. Create a build directory and configure the build:
   ```
   mkdir -p build && cmake -S . -B build
   ```

3. Build the project:
   ```
   cmake --build build/
   ```

4. The resulting binary will be located at `build/pawn/pawn`

Sources: [README.md:26-31]()

### Build Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant Builder as "Ninja/Make"
    participant Libs as "Libraries"
    participant Bin as "pawn executable"
    
    User->>CMake: "cmake -S . -B build"
    CMake->>CMake: "Check system requirements"
    CMake->>CMake: "Configure build options"
    CMake->>CMake: "Generate build files"
    
    User->>Builder: "cmake --build build/"
    Builder->>Libs: "Build libraries (base, bits, memory, pci, chipsets)"
    Libs-->>Builder: "Libraries built"
    Builder->>Bin: "Build pawn executable"
    Bin-->>Builder: "Executable built"
    Builder-->>User: "Build complete"
    
    Note over User, Bin: "Executable available at build/pawn/pawn"
```

Sources: [README.md:26-31](), [CMakeLists.txt:76-77]()

## Build Options and Configuration

### Compiler Options

The build system enforces C++17 and sets several compiler options:

- C++17 standard is required (no extensions)
- Position-independent code is enabled
- C++ exceptions are disabled

Supported compilers include GCC (version 7 or newer) and Clang (version 7 or newer).

Sources: [cmake/CompileOptions.cmake:26-36]()

### Build Types

Pawn supports the following build types, which can be specified using `-DCMAKE_BUILD_TYPE=<type>`:

| Build Type | Description |
|------------|-------------|
| Debug | Build with debug information and minimal optimization |
| Release | Optimized build for production use |
| RelWithDebInfo | Optimized build with debug information |
| MinSizeRel | Optimized for binary size |
| asan | Build with AddressSanitizer for detecting memory errors |
| msan | Build with MemorySanitizer for detecting uninitialized reads |

Example of building with AddressSanitizer:
```
cmake -S . -B build -DCMAKE_BUILD_TYPE=asan
cmake --build build/
```

Sources: [cmake/Sanitizers.cmake:16-46]()

### Testing

To build and run tests (if available):

```
cmake -S . -B build -DBUILD_TESTING=ON
cmake --build build/
cd build && ctest
```

Sources: [CMakeLists.txt:40-44]()

## Installation

Pawn does not require formal installation - the binary can be run directly after building. However, you must have root privileges (sudo) to execute the tool since it requires access to hardware.

To extract BIOS firmware after building:

```
sudo build/pawn/pawn bios_image.bin
```

This command will extract the BIOS firmware from your system and save it to the file `bios_image.bin`.

Sources: [README.md:38-40]()

## Packaging

For package maintainers, Pawn includes support for creating Debian packages:

```
cd tools
make deb      # Build Debian package
make debclean # Clean packaging artifacts
```

Sources: [tools/Makefile:31-34](), [tools/Makefile:77-84]()

## CI/CD Pipeline

Pawn includes a GitHub Actions workflow for continuous integration that:

1. Builds the project on Ubuntu 22.04
2. Runs all tests
3. Uploads the built binary as an artifact

```mermaid
flowchart TD
    Push["Push/Pull Request"] --> GHActions["GitHub Actions"]
    GHActions --> Setup["Setup Environment"]
    Setup --> Configure["Configure CMake"]
    Configure --> Build["Build Project"]
    Build --> Test["Run Tests"]
    Test --> Upload["Upload Artifacts"]
    
    subgraph "Build Environment"
        Setup --> |"Install"| Ninja["Ninja Build Tool"]
        Setup --> |"Create"| BuildDir["Build Directory"]
    end
    
    subgraph "Artifacts"
        Upload --> Binary["pawn binary"]
    end
```

Sources: [.github/workflows/ubuntu-cmake.yml:1-49]()

## Troubleshooting

If you encounter issues accessing hardware when running Pawn, verify:

1. You are running with root privileges (using `sudo`)
2. If using Linux kernel > 4.8.4:
   - Either set `CONFIG_IO_DEVMEM=n` in your kernel configuration
   - Or boot with the `iomem=relaxed` option

If compilation fails:
- Ensure you have a C++17 compatible compiler (GCC ≥ 7 or Clang ≥ 7)
- Check that CMake version is at least 3.14
- Verify that you have sufficient permissions in your build directory

Sources: [README.md:42-44](), [cmake/CompileOptions.cmake:16-24]()

---

