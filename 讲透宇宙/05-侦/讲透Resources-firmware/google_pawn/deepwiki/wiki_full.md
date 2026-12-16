# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [pawn/pawn.cc](pawn/pawn.cc)
- [pawn/version.h.in](pawn/version.h.in)

</details>



## Purpose and Scope

Pawn is a Linux-based tool designed to extract BIOS/UEFI firmware from Intel-based workstations and laptops. It provides direct hardware access to the SPI flash memory where BIOS firmware is typically stored, allowing for reliable extraction of firmware images. This overview page introduces the key components, architecture, and capabilities of the Pawn system, serving as an entry point for understanding the codebase.

For specific information about building and installing Pawn, see [Building and Installation](#2).

Sources: [README.md:10-14](), [pawn/pawn.cc:15-15]()

## Key Capabilities

- Direct extraction of BIOS firmware from SPI flash memory on Intel chipsets
- Support for multiple Intel chipset generations (ICH8, ICH9, ICH10, 6-Series, 7-Series, 8-Series, 9-Series)
- Hardware abstraction layer that provides consistent access across different chipset implementations
- Safe access to hardware using Intel's Hardware Sequencing mechanism
- Complete firmware extraction with detailed progress reporting

Sources: [pawn/pawn.cc:73-80](), [pawn/pawn.cc:177-199](), [README.md:10-14]()

## System Architecture

The following diagram illustrates the high-level architecture of Pawn:

```mermaid
graph TD
    User([User]) --> |"sudo pawn [output_file]"| PawnMain["PawnMain function"]
    
    subgraph "Hardware Abstraction Layer"
        PawnMain --> |creates| PciAccess["Pci object"]
        PawnMain --> |creates| ChipsetObject["Chipset object"]
        PawnMain --> |maps memory| RootComplex["Root Complex"]
        
        ChipsetObject -.-> |inheritance| ChipsetTypes["Specific Chipset\n(ICH8, ICH9, etc.)"]
        ChipsetObject --> |reads registers| SpiRegisters["SPI Registers\n(HSFS, BIOS_CNTL, etc.)"]
        ChipsetObject --> |reads via HW sequencing| SpiFlash["SPI Flash Memory"]
    end
    
    PawnMain --> |writes to| OutputFile[(Output File)]
```

The architecture consists of several key components:

1. **Main Application (`PawnMain`)**: Orchestrates the overall extraction process, handling command-line arguments and coordinating the hardware access components.

2. **Hardware Abstraction Layer**:
   - **PCI Access (`Pci` class)**: Provides access to the PCI configuration space, which is necessary to identify and communicate with the chipset.
   - **Chipset Interface (`Chipset` class)**: Abstract interface for interacting with different Intel chipset generations.
   - **Physical Memory Access (`PhysicalMemory` class)**: Maps physical memory regions (like the Root Complex Base Address) into the process's address space.

3. **Chipset Implementations**: Concrete implementations for different Intel chipset generations that inherit from the `Chipset` base class.

4. **Output Handling**: Manages writing the extracted firmware data to the output file.

Sources: [pawn/pawn.cc:44-201](), [README.md:10-14]()

## Chipset Class Hierarchy

Pawn supports multiple generations of Intel chipsets through an inheritance-based class hierarchy:

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class IntelIch9Chipset {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice()
    }

    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class Intel7SeriesChipset {
        +SupportsDevice()
    }

    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class Intel9SeriesChipset {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

This inheritance structure allows Pawn to handle differences between chipset generations while maintaining a consistent interface. Each chipset implementation overrides specific methods that vary across generations, while inheriting common functionality from parent classes.

Sources: [pawn/pawn.cc:73-80]()

## Operation Flow

The following sequence diagram illustrates the typical operation flow when executing Pawn:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PawnMain as "PawnMain function"
    participant Pci as "Pci object"
    participant Chipset as "Chipset object"
    participant Memory as "PhysicalMemory"
    participant SPI as "SPI Flash"
    
    User->>PawnMain: sudo pawn [output_file]
    
    PawnMain->>Pci: Create()
    Note over Pci: Acquire I/O privileges
    
    PawnMain->>Chipset: Create(pci, hardwareId)
    Chipset-->>PawnMain: Chipset instance for detected hardware
    
    PawnMain->>Chipset: ReadRcbaRegister()
    Chipset-->>PawnMain: RCBA value
    
    PawnMain->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem
    
    PawnMain->>Chipset: ReadGcsRegister()
    Chipset-->>PawnMain: Boot BIOS Straps info
    
    Note over PawnMain: Verify BIOS is in SPI flash
    
    PawnMain->>Chipset: Read chipset registers
    Chipset-->>PawnMain: Register values (BFPR, FRAP, FREG, etc.)
    
    PawnMain->>Chipset: ReadSpiWithHardwareSequencing()
    
    loop For each block of BIOS image
        Chipset->>SPI: Hardware sequencing read
        SPI-->>Chipset: Flash data
        Chipset-->>PawnMain: BIOS data block
        PawnMain->>User: Write to output file
    end
```

The process includes these key steps:

1. **Initialization**: Acquire necessary I/O privileges and detect the chipset.
2. **Memory Mapping**: Map the Root Complex Base Address (RCBA) to access chipset registers.
3. **Configuration Verification**: Ensure the BIOS is stored in SPI flash and accessible.
4. **Register Reading**: Access various chipset registers to determine the flash configuration.
5. **SPI Flash Reading**: Extract the BIOS firmware using hardware sequencing.
6. **Output**: Write the extracted data to the specified output file.

Sources: [pawn/pawn.cc:44-201]()

## System Requirements

Pawn has specific requirements to function correctly:

1. **Linux on x86_64 architecture**: Pawn uses `/dev/mem` to access hardware directly, which is Linux-specific.
2. **Root privileges**: Required to gain I/O port and memory access permissions.
3. **Kernel configuration**: On newer Linux kernels (> 4.8.4), either `CONFIG_IO_DEVMEM=n` must be set or the kernel must be booted with the `iomem=relaxed` option to disable I/O protection.
4. **Supported Intel chipset**: Pawn works with Intel chipsets from ICH8 through 9-Series.

Sources: [README.md:16-24](), [pawn/pawn.cc:62-67](), [pawn/pawn.cc:91-99]()

## Build System

Pawn uses CMake as its build system, with the following structure:

```mermaid
flowchart TD
    Main["CMakeLists.txt\n(Root)"] --> |configures| PawnCMake["pawn/CMakeLists.txt"]
    Main --> |includes| PawnOptions["cmake/PawnOptions.cmake"]
    Main --> |includes| PawnDeps["cmake/PawnDeps.cmake"]
    Main --> |includes| CompileOptions["cmake/CompileOptions.cmake"]
    
    PawnCMake --> pawn_base["pawn_base\n(Interface Library)"]
    PawnCMake --> pawn_bits["pawn_bits\n(Bit Manipulation)"]
    PawnCMake --> pawn_memory["pawn_memory\n(Memory Access)"]
    PawnCMake --> pawn_pci["pawn_pci\n(PCI Access)"]
    PawnCMake --> pawn_chipsets["pawn_chipsets\n(Chipset Implementations)"]
    PawnCMake --> pawn_executable["pawn\n(Main Executable)"]
    
    pawn_executable --> |depends on| pawn_chipsets
    pawn_executable --> |depends on| pawn_memory
    pawn_executable --> |depends on| pawn_pci
    
    pawn_chipsets --> |depends on| pawn_base
    pawn_chipsets --> |depends on| pawn_bits
    pawn_chipsets --> |depends on| pawn_memory
    pawn_chipsets --> |depends on| pawn_pci
```

The build system is organized into several components:

1. **Interface Libraries**:
   - `pawn_base`: Provides common include paths and settings
   - `pawn_bits`: Utilities for bit manipulation
   - `pawn_memory`: Physical memory access functionality
   - `pawn_pci`: PCI configuration space access
   - `pawn_chipsets`: Implementations of various Intel chipsets

2. **Main Executable**:
   - `pawn`: The main application executable that users interact with

The project also includes a continuous integration pipeline that automatically builds and tests the code on changes.

Sources: [CMakeLists.txt:15-77](), [.github/workflows/ubuntu-cmake.yml:1-49]()

## Usage Example

To use Pawn, you run it with root privileges, optionally specifying an output file:

```bash
sudo ./pawn [OUTPUT_FILE]
```

If no output file is specified, the firmware will be written to `bios_via_spi_hs.bin` by default.

During execution, Pawn will:
1. Display version and copyright information
2. Identify the chipset
3. Map chipset configuration space
4. Verify that the BIOS is located in SPI flash
5. Display detailed information about the system's firmware protection settings
6. Extract the BIOS firmware and save it to the specified file

Sources: [README.md:33-44](), [pawn/pawn.cc:43-201]()

---

# Page: Building and Installation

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/PawnOptions.cmake](cmake/PawnOptions.cmake)
- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/version.h.in](pawn/version.h.in)

</details>



This document explains the CMake-based build system used by Pawn, a BIOS firmware extraction tool. It describes the library structure, build targets, and the overall organization of the build system. For information about external dependencies management, see [Dependencies](#2.2). For compilation options and flags, see [Compilation Options](#2.3).

## Overview

Pawn uses CMake as its build system, which provides a cross-platform way to configure, build, and install the project. The build system is organized into a hierarchy of CMake files that define libraries, executables, and their relationships.

```mermaid
flowchart TD
    subgraph "Build System Structure"
        MainCMake["CMakeLists.txt (root)"] --> |"includes"| CMakeModules["CMake Modules"]
        MainCMake --> |"adds subdirectory"| PawnCMake["pawn/CMakeLists.txt"]
        
        CMakeModules --> CompileOptions["CompileOptions.cmake"]
        CMakeModules --> PawnOptions["PawnOptions.cmake"]
        CMakeModules --> PawnDeps["PawnDeps.cmake"]
        
        PawnCMake --> |"defines"| LibTargets["Library Targets"]
        PawnCMake --> |"defines"| ExeTarget["Executable Target"]
        
        LibTargets --> Base["pawn_base"]
        LibTargets --> Bits["pawn_bits"]
        LibTargets --> Memory["pawn_memory"]
        LibTargets --> PCI["pawn_pci"]
        LibTargets --> Chipsets["pawn_chipsets"]
        
        ExeTarget --> |"links against"| Base
        ExeTarget --> |"links against"| Chipsets
        ExeTarget --> |"links against"| Memory
        ExeTarget --> |"links against"| PCI
    end
```

Sources: [CMakeLists.txt:15-78](), [pawn/CMakeLists.txt:15-103]()

## CMake Configuration

The project requires CMake version 3.14 or later and is primarily designed for Linux-based systems. The root CMakeLists.txt establishes basic project parameters and includes necessary CMake modules.

```mermaid
flowchart LR
    subgraph "CMake Configuration Flow"
        Start["cmake_minimum_required(3.14)"] --> ProjectDef["project(pawn VERSION 0.2)"]
        ProjectDef --> OSCheck["OS Check (UNIX only)"]
        OSCheck --> SetupPaths["Setup Paths"]
        SetupPaths --> IncludeModules["Include CMake Modules"]
        IncludeModules --> SetupTesting["Setup Testing"]
        SetupTesting --> GitRevision["Detect Git Revision"]
        GitRevision --> BaseLib["Create Base Interface Library"]
        BaseLib --> BuildSubdirs["Build Subdirectories"]
    end
```

Sources: [CMakeLists.txt:15-32]()

The main CMake configuration steps include:

1. Setting minimum required CMake version to 3.14
2. Defining project name and version
3. Checking for a compatible operating system (UNIX)
4. Setting up CMake module paths
5. Including necessary CMake modules
6. Setting up testing infrastructure
7. Detecting Git revision for versioning
8. Creating base interface libraries
9. Processing subdirectories

Sources: [CMakeLists.txt:15-77]()

## Library Structure

Pawn's codebase is organized into several static libraries, each with a specific responsibility. This modular approach improves maintainability and separates concerns.

| Library | Purpose | Key Source Files | Dependencies |
|---------|---------|------------------|--------------|
| `pawn_base` | Interface library with include paths | N/A (interface only) | None |
| `pawn_bits` | Bit manipulation utilities | bits.h | pawn_base |
| `pawn_memory` | Physical memory access | physical_memory.cc, physical_memory.h | pawn_base, abseil |
| `pawn_pci` | PCI configuration space access | pci.cc, pci.h | pawn_base, pawn_bits, abseil |
| `pawn_chipsets` | Chipset detection and access | chipset.cc, chipset.h, various chipset implementations | pawn_base, pawn_bits, pawn_memory, pawn_pci, abseil |

Sources: [pawn/CMakeLists.txt:17-82](), [CMakeLists.txt:60-65]()

The library dependency structure forms a hierarchy:

```mermaid
flowchart TD
    subgraph "Library Dependencies"
        Base["pawn_base"]
        Bits["pawn_bits"]
        Memory["pawn_memory"]
        PCI["pawn_pci"]
        Chipsets["pawn_chipsets"]
        Executable["pawn executable"]
        
        Base <-- "depends on" --- Bits
        Base <-- "depends on" --- Memory
        Base <-- "depends on" --- PCI
        Bits <-- "depends on" --- PCI
        Base <-- "depends on" --- Chipsets
        Bits <-- "depends on" --- Chipsets
        Memory <-- "depends on" --- Chipsets
        PCI <-- "depends on" --- Chipsets
        
        Base <-- "depends on" --- Executable
        Chipsets <-- "depends on" --- Executable
        Memory <-- "depends on" --- Executable
        PCI <-- "depends on" --- Executable
    end
```

Sources: [pawn/CMakeLists.txt:17-101]()

## Build Targets

The primary build targets defined in the build system are:

1. **Libraries**:
   - `pawn_base`: Interface library providing common include paths
   - `pawn_bits`: Bit manipulation utilities
   - `pawn_memory`: Physical memory access functionality
   - `pawn_pci`: PCI configuration space access
   - `pawn_chipsets`: Chipset detection and interaction

2. **Executable**:
   - `pawn`: The main executable

3. **Test Executables** (when testing is enabled):
   - `pawn_bits_test`: Tests for the bit manipulation utilities
   - Potentially others not shown in the provided files

Sources: [pawn/CMakeLists.txt:17-101](), [CMakeLists.txt:60-74]()

## Version Information Generation

The build system generates a version header file (`version.h`) from a template (`version.h.in`). This process injects the current version number and Git revision information at build time.

```mermaid
flowchart LR
    subgraph "Version Generation"
        VersionTemplate["version.h.in"] --> |"configure_file"| VersionHeader["version.h"]
        GitRevision["Git Revision Detection"] --> |"provides @pawn_REVISION@"| VersionHeader
        ProjectVersion["Project Version (0.2)"] --> |"provides @pawn_VERSION_MAJOR@.@pawn_VERSION_MINOR@"| VersionHeader
    end
```

Sources: [pawn/CMakeLists.txt:15](), [CMakeLists.txt:47-57](), [pawn/version.h.in:25-37]()

The version information is used in the main executable and provides:
- Product name (`kPawnName`)
- Version number (`kPawnRelease`)
- Detailed version with Git revision (`kPawnDetailedVersion`)
- Copyright information (`kPawnCopyright`)

Sources: [pawn/version.h.in:20-40]()

## Testing Infrastructure

The build system includes support for testing using Google Test. Testing is enabled when both the CMake `BUILD_TESTING` and project-specific `PAWN_BUILD_TESTING` options are enabled.

```mermaid
flowchart TD
    subgraph "Testing Setup"
        BuildTesting["BUILD_TESTING (CMake variable)"] --> |"and"| TestingCheck{"Testing Enabled?"}
        PawnBuildTesting["PAWN_BUILD_TESTING (Project option)"] --> |"and"| TestingCheck
        
        TestingCheck -->|"Yes"| EnableGTest["Enable GoogleTest"]
        TestingCheck -->|"Yes"| BuildTests["Build Test Executables"]
        TestingCheck -->|"Yes"| TestBase["Create pawn_test_base Library"]
        
        BuildTests --> DiscoverTests["gtest_discover_tests()"]
    end
```

Sources: [CMakeLists.txt:40-44](), [CMakeLists.txt:67-74](), [pawn/CMakeLists.txt:25-34](), [cmake/PawnOptions.cmake:15-16]()

Test executables are linked against the `pawn_test_base` interface library, which in turn links against Google Test libraries (`gtest_main` and `gmock`).

Sources: [CMakeLists.txt:67-74]()

## Build Process Flow

The overall build process follows this flow:

```mermaid
flowchart TD
    subgraph "Build Process Flow"
        Configure["CMake Configure"] --> GenerateBuildFiles["Generate Build Files"]
        GenerateBuildFiles --> Compile["Compile Libraries and Executable"]
        Compile --> Install["Install (Optional)"]
        
        Configure --> |"Processes"| RootCMake["Root CMakeLists.txt"]
        RootCMake --> |"Includes"| CMakeModules["CMake Modules"]
        RootCMake --> |"Processes"| PawnCMake["pawn/CMakeLists.txt"]
        
        PawnCMake --> |"Builds"| Libraries["Static Libraries"]
        PawnCMake --> |"Builds"| MainExecutable["pawn Executable"]
        
        MainExecutable --> |"Installed to"| SbinDir["${CMAKE_INSTALL_SBINDIR}"]
    end
```

Sources: [CMakeLists.txt:15-77](), [pawn/CMakeLists.txt:15-103]()

The build process starts with CMake configuration, where all CMake files are processed, options are set, and build files are generated. This is followed by the actual compilation and, optionally, installation.

The main executable is installed to the system's sbin directory (`${CMAKE_INSTALL_SBINDIR}`), which is typically `/usr/local/sbin` on most Unix systems.

Sources: [pawn/CMakeLists.txt:103]()

## Summary

The Pawn build system uses CMake to create a flexible, modular build environment. It organizes the code into several libraries with clear dependencies, provides testing infrastructure, and handles version information generation. The system is designed to work on Linux-based platforms and provides a straightforward way to build and install the BIOS firmware extraction tool.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmake/PawnDeps.cmake](cmake/PawnDeps.cmake)

</details>



This page documents the external dependencies required by Pawn and how they are managed within the project. For information about the build system structure itself, see [Build System](#2.1).

## Overview

Pawn uses a small set of carefully selected external dependencies to provide essential functionality while maintaining a clean and manageable codebase. All dependencies are automatically fetched and configured during the build process using CMake's FetchContent mechanism.

```mermaid
graph TD
    subgraph "Pawn Dependencies"
        PawnProject["Pawn Project"]
        CMake["CMake Build System"]
        PawnDeps["PawnDeps.cmake"]
        
        PawnProject --> CMake
        CMake --> PawnDeps
        
        PawnDeps --> FetchContent["FetchContent Module"]
        FetchContent --> |"fetch"| Abseil["abseil-cpp"]
        FetchContent --> |"fetch if BUILD_TESTING=ON"| GoogleTest["GoogleTest"]
        
        Abseil --> |"provides"| CoreLibraries["Core Utilities"]
        GoogleTest --> |"provides"| TestFramework["Testing Framework"]
        
        CoreLibraries --> PawnComponents["Pawn Components"]
        TestFramework --> PawnTests["Pawn Tests"]
    end
```

Sources: [cmake/PawnDeps.cmake:1-49]()

## Core Dependencies

### Abseil C++ Library

Abseil is a collection of C++ libraries designed to augment the C++ standard library. Pawn uses Abseil for various core functionality.

**Version:** Fixed commit (`c1e1b47d989978cde8c5a2a219df425b785a0c47` from 2024-05-03)

**Purpose in Pawn:**
- Standard containers and data structures
- String manipulation utilities
- Error handling mechanisms
- Common utility functions

**Configuration:**
- Uses the same C++ standard as the main Pawn project
- C++ standard is propagated to dependent targets
- Configured to use external GoogleTest when testing is enabled

Sources: [cmake/PawnDeps.cmake:27-36]()

### GoogleTest

GoogleTest is Google's C++ testing and mocking framework. It is only required when building Pawn with testing enabled.

**Version:** Fixed commit (`2d16ed055d09c3689d44b272adc097393de948a0` from 2024-05-03)

**Purpose in Pawn:**
- Unit testing framework for all Pawn components
- Mocking capabilities for hardware interfaces during testing

**Inclusion Condition:**
GoogleTest is only included when both of these conditions are true:
- `BUILD_TESTING` is enabled (CMake standard variable)
- `PAWN_BUILD_TESTING` is enabled (Pawn-specific variable)

Sources: [cmake/PawnDeps.cmake:38-48]()

## Dependency Management System

Pawn uses CMake's FetchContent module to automatically download, configure, and build its dependencies. This approach ensures consistent dependency versions across different build environments.

```mermaid
flowchart TD
    subgraph "Dependency Resolution Process"
        CMake["CMakeLists.txt"]
        PawnDeps["cmake/PawnDeps.cmake"]
        FetchContent["FetchContent_Declare"]
        MakeAvailable["FetchContent_MakeAvailable"]
        CheckTarget["pawn_check_target"]
        
        CMake --> |"include"| PawnDeps
        PawnDeps --> |"find_package"| Git["Git"]
        PawnDeps --> |"include"| FetchContentMod["FetchContent Module"]
        PawnDeps --> FetchContent
        FetchContent --> MakeAvailable
        MakeAvailable --> CheckTarget
        CheckTarget --> |"verify existence"| TargetExists{"Target exists?"}
        TargetExists --> |"yes"| Continue["Continue Build"]
        TargetExists --> |"no"| Error["Fatal Error"]
    end
```

Sources: [cmake/PawnDeps.cmake:15-24](), [cmake/PawnDeps.cmake:36](), [cmake/PawnDeps.cmake:45-47]()

### Dependency Verification

A helper function `pawn_check_target` ensures that required targets are available after dependencies are fetched. If a required target is missing, the build fails with a clear error message.

```
function(pawn_check_target target)
  if(NOT TARGET ${target})
    message(FATAL_ERROR
      "Compiling ${PROJECT_NAME} requires a ${target} CMake "
      "target in your project")
  endif()
endfunction()
```

Sources: [cmake/PawnDeps.cmake:15-21]()

## Dependency Integration with Pawn Components

The following diagram illustrates how the external dependencies integrate with Pawn's component libraries:

```mermaid
graph TD
    subgraph "External Dependencies"
        AbseilLib["absl::core_headers<br/>and other Abseil libraries"]
        GTest["gtest"]
        GTestMain["gtest_main"]
        GMock["gmock"]
    end
    
    subgraph "Pawn Libraries"
        PawnBase["pawn_base"]
        PawnBits["pawn_bits"]
        PawnMemory["pawn_memory"]
        PawnPci["pawn_pci"]
        PawnChipsets["pawn_chipsets"]
        PawnExecutable["pawn executable"]
        
        PawnBase --> |"uses"| AbseilLib
        PawnBits --> |"depends on"| PawnBase
        PawnMemory --> |"depends on"| PawnBase
        PawnPci --> |"depends on"| PawnBase
        PawnPci --> |"depends on"| PawnBits
        
        PawnChipsets --> |"depends on"| PawnBase
        PawnChipsets --> |"depends on"| PawnBits
        PawnChipsets --> |"depends on"| PawnMemory
        PawnChipsets --> |"depends on"| PawnPci
        
        PawnExecutable --> |"depends on"| PawnChipsets
        PawnExecutable --> |"depends on"| PawnMemory
        PawnExecutable --> |"depends on"| PawnPci
    end
    
    subgraph "Test Components"
        BaseTests["pawn_base_tests"]
        BitsTests["pawn_bits_tests"]
        MemoryTests["pawn_memory_tests"]
        PciTests["pawn_pci_tests"]
        ChipsetsTests["pawn_chipsets_tests"]
        
        BaseTests --> |"uses"| GTest
        BaseTests --> |"uses"| GTestMain
        BaseTests --> |"uses"| GMock
        BaseTests --> |"tests"| PawnBase
        
        BitsTests --> |"uses"| GTest
        BitsTests --> |"uses"| GTestMain
        BitsTests --> |"tests"| PawnBits
        
        MemoryTests --> |"uses"| GTest
        MemoryTests --> |"uses"| GTestMain
        MemoryTests --> |"tests"| PawnMemory
        
        PciTests --> |"uses"| GTest
        PciTests --> |"uses"| GTestMain
        PciTests --> |"tests"| PawnPci
        
        ChipsetsTests --> |"uses"| GTest
        ChipsetsTests --> |"uses"| GTestMain
        ChipsetsTests --> |"tests"| PawnChipsets
    end
```

Sources: [cmake/PawnDeps.cmake:27-48]()

## Development Environment Dependencies

Beyond the runtime dependencies that are automatically fetched, developers working with the Pawn codebase may need the following tools installed on their system:

| Dependency | Purpose | Required For |
|------------|---------|-------------|
| CMake      | Build system generator | Building Pawn |
| Git        | Version control and dependency fetching | Fetching dependencies |
| C++ Compiler (GCC/Clang) | Compiles the source code | Building Pawn |
| Linux development headers | Provides necessary system headers | Building Pawn |

The `.gitignore` file indicates that the project expects certain development tools that create artifacts:
- Editor backup files (`*~`, `.*.swp`, `.*.swo`)
- clangd configuration (`.cache/`)
- Build directories (`build/`, `obj-x86_64-linux-gnu/`)

Sources: [.gitignore:1-12]()

## Version Pinning Strategy

Pawn pins its dependencies to specific Git commits rather than using tags or branches. This strategy ensures build reproducibility and prevents unexpected changes when dependencies are updated.

For example, Abseil is pinned to commit `c1e1b47d989978cde8c5a2a219df425b785a0c47` from 2024-05-03, and GoogleTest is pinned to commit `2d16ed055d09c3689d44b272adc097393de948a0` from the same date.

Sources: [cmake/PawnDeps.cmake:30](), [cmake/PawnDeps.cmake:42]()

## Customizing Dependencies

While Pawn's dependency management is designed to work automatically, it can be customized in several ways:

1. **Abseil Configuration Options:**
   - `ABSL_CXX_STANDARD`: Set to match the project's C++ standard
   - `ABSL_PROPAGATE_CXX_STD`: Ensures consistent C++ standard across dependencies
   - `ABSL_USE_EXTERNAL_GOOGLETEST`: Uses the project's GoogleTest instance

2. **Testing Control:**
   - Set `BUILD_TESTING=OFF` to disable testing and avoid fetching GoogleTest
   - Set `PAWN_BUILD_TESTING=OFF` to disable Pawn-specific tests while allowing other tests

Sources: [cmake/PawnDeps.cmake:32-34](), [cmake/PawnDeps.cmake:38]()

---

# Page: Compilation Options

# Compilation Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/CompileOptions.cmake](cmake/CompileOptions.cmake)
- [cmake/PawnOptions.cmake](cmake/PawnOptions.cmake)
- [cmake/Sanitizers.cmake](cmake/Sanitizers.cmake)
- [tools/Makefile](tools/Makefile)

</details>



This page documents the compilation options, compiler flags, and sanitizer configurations available when building the Pawn BIOS firmware extraction tool. These options control how the tool is compiled, which features are enabled, and what diagnostic tools are incorporated into the build. For information about the build system itself, see [Build System](#2.1), and for dependency management, see [Dependencies](#2.2).

## Supported Compilers

Pawn supports compilation with the following compilers:

- GCC (GNU Compiler Collection)
- Clang (including Apple Clang)

When using an unsupported compiler, the build system will emit a warning but will attempt to continue the build process.

```mermaid
flowchart TD
    subgraph "Compiler Support Check"
        start["CMake Configure"]
        check{"Compiler ID?"}
        gcc["Set _pawn_compiler_supported = TRUE"]
        clang["Set _pawn_compiler_supported = TRUE\nInclude Sanitizers"]
        warning["Warning: Unsupported compiler"]
        
        start --> check
        check -->|"GNU"| gcc
        check -->|"Clang or\nApple Clang"| clang
        check -->|"Other"| warning
    end
```

Sources: [cmake/CompileOptions.cmake:16-24]()

## Standard Build Options

Pawn configures several standard build options that affect code generation and linking:

| Option | Value | Description |
|--------|-------|-------------|
| C++ Standard | C++17 | Required for template metaprogramming and other modern features |
| Standard Required | TRUE | Ensures the compiler strictly follows the specified standard |
| Extensions | FALSE | Disables compiler-specific extensions |
| Position Independent Code | TRUE | Enables generation of position-independent code |
| RPATH | Skip build RPATH | Controls runtime library path behavior |
| Exceptions | Disabled | The codebase avoids C++ exceptions |

These settings are applied globally to ensure consistent code generation and ABI compatibility between Pawn and its dependencies.

```mermaid
graph LR
    subgraph "CMake Variables"
        cxx_std["CMAKE_CXX_STANDARD=17"]
        cxx_std_req["CMAKE_CXX_STANDARD_REQUIRED=TRUE"]
        cxx_ext["CMAKE_CXX_EXTENSIONS=FALSE"]
        pic["CMAKE_POSITION_INDEPENDENT_CODE=TRUE"]
        rpath["CMAKE_SKIP_BUILD_RPATH=TRUE"]
    end
    
    subgraph "Compiler Flags"
        no_except["-fno-exceptions"]
    end
    
    cxx_std --> build["Pawn Build"]
    cxx_std_req --> build
    cxx_ext --> build
    pic --> build
    rpath --> build
    no_except --> build
```

Sources: [cmake/CompileOptions.cmake:27-36]()

## Build Types and Sanitizers

Pawn supports several build types, including standard CMake types and sanitizer-enabled builds:

| Build Type | Purpose | 
|------------|---------|
| Debug | Includes debug information, minimal optimization |
| Release | Optimized build for production use |
| RelWithDebInfo | Optimized build with debug information |
| MinSizeRel | Optimized for size rather than speed |
| asan | AddressSanitizer for memory error detection |
| msan | MemorySanitizer for uninitialized memory detection |

### AddressSanitizer (ASan)

AddressSanitizer is a memory error detector that helps find use-after-free, heap/stack/global buffer overflow, use-after-return, and memory leaks. When building with ASan, the following flags are applied:

```
-fsanitize=address
-fno-optimize-sibling-calls
-fsanitize-address-use-after-scope
-fno-omit-frame-pointer
-g
-O1
```

To build with ASan, use:

```
cmake -DCMAKE_BUILD_TYPE=asan ..
```

### MemorySanitizer (MSan)

MemorySanitizer detects uninitialized memory reads. When building with MSan, the following flags are applied:

```
-fsanitize=memory
-fno-optimize-sibling-calls
-fsanitize-memory-track-origins=2
-fno-omit-frame-pointer
-g
-O2
```

To build with MSan, use:

```
cmake -DCMAKE_BUILD_TYPE=msan ..
```

```mermaid
flowchart LR
    subgraph "Build Types"
        debug["Debug"]
        release["Release"]
        relwithdebinfo["RelWithDebInfo"]
        minsizerel["MinSizeRel"]
        asan["ASan"]
        msan["MSan"]
    end
    
    subgraph "ASan Flags"
        asanf1["-fsanitize=address"]
        asanf2["-fno-optimize-sibling-calls"]
        asanf3["-fsanitize-address-use-after-scope"]
        asanf4["-fno-omit-frame-pointer"]
        asanf5["-g"]
        asanf6["-O1"]
    end
    
    subgraph "MSan Flags"
        msanf1["-fsanitize=memory"]
        msanf2["-fno-optimize-sibling-calls"]
        msanf3["-fsanitize-memory-track-origins=2"]
        msanf4["-fno-omit-frame-pointer"]
        msanf5["-g"]
        msanf6["-O2"]
    end
    
    asan --> asanf1
    asan --> asanf2
    asan --> asanf3
    asan --> asanf4
    asan --> asanf5
    asan --> asanf6
    
    msan --> msanf1
    msan --> msanf2
    msan --> msanf3
    msan --> msanf4
    msan --> msanf5
    msan --> msanf6
```

Sources: [cmake/Sanitizers.cmake:15-46]()

## Testing Options

Pawn provides an option to control whether tests are built along with the main application:

| Option | Default | Description |
|--------|---------|-------------|
| PAWN_BUILD_TESTING | ON | Builds Pawn's own tests when enabled |

To disable building tests during compilation, use:

```
cmake -DPAWN_BUILD_TESTING=OFF ..
```

Sources: [cmake/PawnOptions.cmake:15-16]()

## Option Relationships in Build System

The following diagram illustrates how compilation options relate to the overall build system:

```mermaid
graph TD
    subgraph "CMake Configuration"
        main["CMakeLists.txt"]
        comp_opts["CompileOptions.cmake"]
        deps["PawnDeps.cmake"]
        pawn_opts["PawnOptions.cmake"]
        sanitizers["Sanitizers.cmake"]
    end
    
    subgraph "Build Variables"
        cxx_std["C++ Standard (17)"]
        build_type["CMAKE_BUILD_TYPE"]
        san_flags["Sanitizer Flags"]
        test_opt["PAWN_BUILD_TESTING"]
    end
    
    subgraph "Libraries"
        pawn_base["pawn_base"]
        pawn_bits["pawn_bits"]
        pawn_memory["pawn_memory"]
        pawn_pci["pawn_pci"]
        pawn_chipsets["pawn_chipsets"]
    end
    
    subgraph "Executables"
        pawn_main["pawn"]
        tests["test executables"]
    end
    
    main --> comp_opts
    main --> deps
    main --> pawn_opts
    comp_opts --> sanitizers
    
    comp_opts --> cxx_std
    sanitizers --> san_flags
    pawn_opts --> test_opt
    
    build_type --> san_flags
    
    cxx_std --> pawn_base
    cxx_std --> pawn_bits
    cxx_std --> pawn_memory
    cxx_std --> pawn_pci
    cxx_std --> pawn_chipsets
    cxx_std --> pawn_main
    
    test_opt --> tests
    
    san_flags -.->|"if asan/msan"| pawn_base
    san_flags -.->|"if asan/msan"| pawn_bits
    san_flags -.->|"if asan/msan"| pawn_memory
    san_flags -.->|"if asan/msan"| pawn_pci
    san_flags -.->|"if asan/msan"| pawn_chipsets
    san_flags -.->|"if asan/msan"| pawn_main
```

Sources: [cmake/CompileOptions.cmake](), [cmake/Sanitizers.cmake](), [cmake/PawnOptions.cmake]()

## Compilation Process Flow

The following diagram illustrates the compilation process flow with the various options:

```mermaid
flowchart TD
    start["CMake Configure"]
    check_compiler["Check Compiler Support"]
    setup_std["Set C++17 Standard"]
    setup_build["Set Build Type"]
    san_check{"Sanitizer\nBuild?"}
    setup_san["Configure Sanitizer Flags"]
    test_check{"Build Tests?"}
    setup_test["Configure Test Targets"]
    compile["Compile Sources"]
    test_compile["Compile Tests"]
    package["Generate Package"]
    
    start --> check_compiler
    check_compiler --> setup_std
    setup_std --> setup_build
    setup_build --> san_check
    
    san_check -->|"Yes (asan/msan)"| setup_san
    san_check -->|"No"| test_check
    setup_san --> test_check
    
    test_check -->|"Yes"| setup_test
    test_check -->|"No"| compile
    setup_test --> compile
    
    compile --> test_check2{"Tests\nEnabled?"}
    test_check2 -->|"Yes"| test_compile
    test_check2 -->|"No"| package
    test_compile --> package
```

Sources: [cmake/CompileOptions.cmake](), [cmake/Sanitizers.cmake](), [cmake/PawnOptions.cmake](), [tools/Makefile]()

## Packaging Options

For Debian packaging, Pawn provides several make targets in the tools directory:

| Target | Description |
|--------|-------------|
| deb | Build Debian package |
| debclean | Remove packaging artifacts |
| debsource | Create source tarball for packaging |
| updatesourcemeta | Update copyright years |

These targets are primarily used in the CI/CD pipeline, but can also be manually invoked. For more information about the CI/CD process, see [CI/CD Pipeline](#2.4).

Sources: [tools/Makefile:28-68]()

## Summary

Pawn offers a flexible build system with multiple compilation options tailored for different use cases:
- Standard builds with C++17, position-independent code, and no exceptions
- Sanitizer builds for debugging memory issues
- Test inclusion control
- Packaging options for distribution

These options can be combined as needed to create customized builds of the Pawn tool for development, testing, or deployment purposes.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [README.md](README.md)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented for the Pawn BIOS Firmware Extraction Tool. It focuses on how automated build and test processes are executed using GitHub Actions to ensure code quality and reliability.

For information about the CMake-based build system structure, see [Build System](#2.1). For details about dependency management, see [Dependencies](#2.2). For documentation on compilation options and compiler flags, see [Compilation Options](#2.3).

## GitHub Actions Workflow Overview

Pawn uses GitHub Actions to implement its CI/CD pipeline. The workflow automatically builds and tests the project on Ubuntu 22.04 whenever code is pushed to the repository or a pull request is created.

### Workflow Sequence Diagram

```mermaid
graph TD
    A["Push or Pull Request"] --> B["Start Workflow"]
    B --> C["Set Up Environment"]
    C --> D["Install Ninja"]
    D --> E["Create Build Directory"]
    E --> F["Configure CMake"]
    F --> G["Build Project"]
    G --> H["Run Tests"]
    H --> I["Upload Artifacts"]
    I --> J["Workflow Complete"]
```

Sources: [.github/workflows/ubuntu-cmake.yml:1-49]()

## Workflow Configuration

The CI/CD pipeline is defined in the GitHub Actions workflow file. The workflow is named "linux-build" and triggers on both push and pull request events:

```yaml
name: linux-build
on: [push, pull_request]
env:
  BUILD_TYPE: Release
```

The pipeline uses a matrix strategy to run on Ubuntu 22.04:

```yaml
jobs:
  build:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-22.04]
    runs-on: ${{ matrix.os }}
```

Sources: [.github/workflows/ubuntu-cmake.yml:1-14]()

## Build Process

The build process consists of several steps that prepare the environment, configure and build the project, run tests, and collect artifacts.

### Build Steps Diagram

```mermaid
flowchart TD
    A["Checkout Code"] --> B["Install Ninja"]
    B --> C["Create Build Directory"]
    C --> D["Configure CMake"]
    D --> E["Build Project"]
    E --> F["Run Tests"]
    F --> G["Upload Artifacts"]
```

Sources: [.github/workflows/ubuntu-cmake.yml:16-48]()

### Step Details

1. **Checkout Code**: The workflow uses `actions/checkout@v4` to retrieve the source code.

2. **Install Ninja Build Tool**: The `turtlesec-no/get-ninja@1.1.0` action installs the Ninja build system.

3. **Create Build Environment**: A build directory is created in the runner workspace:
   ```bash
   cmake -E make_directory "${RUNNER_WORKSPACE}/build"
   ```

4. **Configure CMake**: CMake is configured with the Ninja generator and Release build type:
   ```bash
   cmake "${GITHUB_WORKSPACE}" -G Ninja "-DCMAKE_BUILD_TYPE=${BUILD_TYPE}"
   ```

5. **Build Project**: The project is built using CMake:
   ```bash
   cmake --build . --config "${BUILD_TYPE}"
   ```

Sources: [.github/workflows/ubuntu-cmake.yml:17-37]()

## Testing

After building, the pipeline runs tests using CTest:

```bash
ctest --build-config "${BUILD_TYPE}" --output-on-failure
```

This executes all configured tests and provides detailed output for any failures.

Sources: [.github/workflows/ubuntu-cmake.yml:39-41]()

## Artifacts

The CI/CD pipeline uploads the pawn executable as a build artifact, making it available for download directly from the GitHub Actions interface.

### Artifacts Flow

```mermaid
graph LR
    A["Build Process"] --> B["pawn/pawn executable"]
    B --> C["Upload Artifact"]
    C --> D["Artifact Available in GitHub Actions"]
```

The artifact upload configuration:

```yaml
- name: Upload Build Artifacts
  uses: actions/upload-artifact@v4
  with:
    name: pawn-${{ runner.os }}
    path: |
      ${{ runner.workspace }}/build/pawn/pawn
```

Sources: [.github/workflows/ubuntu-cmake.yml:43-48]()

## CI/CD Integration with Repository Structure

The following diagram illustrates how the CI/CD pipeline integrates with the codebase structure:

```mermaid
graph TD
    subgraph "Repository Structure"
        R1[".github/workflows/ubuntu-cmake.yml"] --> |"Defines"| W1["GitHub Actions Workflow"]
        R2["CMakeLists.txt"] --> |"Defines"| B1["Main Build Rules"]
        R3["pawn/CMakeLists.txt"] --> |"Defines"| B2["Pawn Build Rules"]
        R4["cmake/PawnDeps.cmake"] --> |"Defines"| D1["Dependencies"]
        R5["cmake/CompileOptions.cmake"] --> |"Defines"| O1["Compile Options"]
    end

    subgraph "CI/CD Pipeline"
        W1 --> |"Runs"| P1["Configure CMake"]
        P1 --> P2["Build Project"]
        P2 --> P3["Run Tests"]
        P3 --> P4["Upload Artifacts"]
    end

    subgraph "Artifacts"
        P4 --> A1["pawn-Linux"]
        A1 --> |"Contains"| F1["pawn/pawn"]
    end

    R2 --> |"Used by"| P1
    R3 --> |"Used by"| P1
    R4 --> |"Used by"| P1
    R5 --> |"Used by"| P1
    P2 --> |"Creates"| F1
```

Sources: [.github/workflows/ubuntu-cmake.yml:1-49](), [README.md:5-5]()

## Build Components and Workflow Interaction

This diagram shows how the GitHub Actions workflow interacts with the Pawn build components:

```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        GH1["actions/checkout@v4"] --> |"Clone Repository"| GH2["turtlesec-no/get-ninja@1.1.0"]
        GH2 --> |"Install Ninja"| GH3["Create Build Directory"]
        GH3 --> GH4["Configure CMake"]
        GH4 --> GH5["Build Project"]
        GH5 --> GH6["Run Tests"]
        GH6 --> GH7["Upload Artifacts"]
    end

    subgraph "CMake Build System"
        CM1["CMakeLists.txt"] --> |"Configure"| CM2["pawn/CMakeLists.txt"]
        CM2 --> CM3["Build pawn_base"]
        CM2 --> CM4["Build pawn_bits"]
        CM2 --> CM5["Build pawn_memory"]
        CM2 --> CM6["Build pawn_pci"]
        CM2 --> CM7["Build pawn_chipsets"]
        CM3 --> CM8["Build pawn executable"]
        CM4 --> CM8
        CM5 --> CM8
        CM6 --> CM8
        CM7 --> CM8
    end

    GH4 -->|"Executes"| CM1
    GH5 -->|"Builds"| CM8
    GH6 -->|"Tests"| CM8
    GH7 -->|"Uploads"| CM8
```

Sources: [.github/workflows/ubuntu-cmake.yml:1-49]()

## CI/CD Status Badge

The CI/CD workflow status is displayed in the README.md file using a GitHub Actions badge:

```markdown
[![Linux Build Status](https://github.com/google/pawn/workflows/linux-build/badge.svg)]
```

This badge shows whether the current build is passing or failing and links to the workflow results.

Sources: [README.md:5-5]()

## Artifact Details

| Artifact Name | Contents | Location | Purpose |
|---------------|----------|----------|---------|
| pawn-Linux    | Pawn executable | $RUNNER_WORKSPACE/build/pawn/pawn | Compiled binary for distribution and testing |

Sources: [.github/workflows/ubuntu-cmake.yml:43-48]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [README.md](README.md)
- [pawn/pawn.cc](pawn/pawn.cc)

</details>



This document provides comprehensive instructions on how to use the Pawn tool to extract BIOS firmware from Intel-based workstations and laptops. For information about building and installing Pawn, see [Building and Installation](#2).

## Prerequisites

Before using Pawn, ensure you have:

- Linux operating system on x86_64 architecture
- Root (sudo) privileges
- If running Linux kernel > 4.8.4:
  - Either `CONFIG_IO_DEVMEM=n` kernel configuration 
  - Or boot with the `iomem=relaxed` kernel parameter

Sources: [README.md:42-44](), [pawn/pawn.cc:91-97]()

## Basic Command Usage

The basic syntax for using Pawn is:

```bash
sudo path/to/pawn [OPTIONS] [OUTPUT_FILE]
```

If `OUTPUT_FILE` is not specified, Pawn defaults to saving the firmware as "bios_via_spi_hs.bin".

### Command-line Options

| Option        | Description                                   | Default |
|---------------|-----------------------------------------------|---------|
| `--logo`      | Display version and copyright information     | true    |
| `--nologologo` | Hide version and copyright information        | -       |

Sources: [pawn/pawn.cc:39](), [pawn/pawn.cc:53-54](), [README.md:35-40]()

## Extraction Process Flow

The diagram below shows the typical flow of BIOS extraction using Pawn:

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Pawn" as pawn
    participant "Hardware" as hw
    participant "Output File" as file
    
    user->>pawn: Execute with sudo
    pawn->>hw: Acquire I/O port permissions
    pawn->>hw: Read chipset identification
    Note over pawn,hw: Vendor ID, Device ID, Revision
    pawn->>hw: Map chipset configuration space
    pawn->>hw: Read Boot BIOS Straps (BBS)
    
    alt BIOS not in SPI
        pawn->>user: "Error: BIOS not located in SPI flash"
    else BIOS in SPI
        pawn->>hw: Read flash regions and protection
        pawn->>hw: Verify flash descriptor validity
        
        alt Invalid descriptor
            pawn->>user: "Error: System not in descriptor mode"
        else Valid descriptor
            pawn->>hw: Read SPI flash data (with progress indication)
            pawn->>file: Write firmware to output file
            pawn->>user: Extraction complete
        end
    end
```

Sources: [pawn/pawn.cc:44-201]()

## Detailed Extraction Steps

### 1. Acquiring I/O Permissions

Pawn first needs to access the PCI configuration space, requiring ring-3 I/O privileges:

```mermaid
flowchart TD
    A["Start Pawn"] --> B["Acquire I/O port permissions"]
    B --> C["Create Pci object"]
    C --> D["Read chipset device identification"]
    D --> E["Create appropriate Chipset object"]
```

Sources: [pawn/pawn.cc:63-80]()

### 2. Mapping Chipset Configuration

Pawn maps the chipset configuration space to access necessary registers:

```mermaid
flowchart TD
    E["Create Chipset object"] --> F["Read RCBA Register"]
    F --> G["Map 16KiB chipset configuration space"]
    G --> H["Access mapped memory via /dev/mem"]
```

Sources: [pawn/pawn.cc:84-99]()

### 3. Verifying BIOS Location

The tool verifies that the BIOS is located in SPI flash:

```mermaid
flowchart TD
    H["Access mapped memory"] --> I["Read GCS Register"]
    I --> J{"Check Boot BIOS Straps (BBS)"}
    J -->|"Not SPI"| K["Error: BIOS not in SPI flash"]
    J -->|"SPI"| L["Continue extraction"]
```

Sources: [pawn/pawn.cc:101-109]()

### 4. Reading Flash Information

Pawn reads various registers to gather information about the flash memory:

```mermaid
flowchart TD
    L["Continue extraction"] --> M["Read BFPR Register"]
    M --> N["Read FRAP Register"]
    N --> O["Read FREG and PR Registers"]
    O --> P["Display BIOS protection mechanisms"]
```

Sources: [pawn/pawn.cc:111-155]()

### 5. Extracting Firmware

Finally, Pawn reads the SPI flash and saves it to the output file:

```mermaid
flowchart TD
    P["Display BIOS protection"] --> Q["Verify Flash Descriptor Valid (FDV)"]
    Q -->|"Invalid"| R["Error: System not in descriptor mode"]
    Q -->|"Valid"| S["Open output file"]
    S --> T["Read SPI flash with hardware sequencing"]
    T --> U["Write data to output file"]
    U --> V["Display progress (dots)"]
    V --> W["Close file when complete"]
```

Sources: [pawn/pawn.cc:157-199]()

## Understanding the Output

During extraction, Pawn displays detailed information about the chipset and BIOS:

1. **Chipset Identification**:
   - Vendor ID (VID): Intel is 0x8086
   - Device ID (DID): Identifies specific chipset model
   - Revision ID (RID): Hardware revision number

2. **Boot BIOS Straps (BBS)**:
   - Indicates where the BIOS is located (LPC, PCI, or SPI)
   - Pawn requires BBS to be "SPI"

3. **Flash Regions and Protection Information**:
   - BIOS Flash Primary Region (BFPR)
   - Flash Regions (FREG0-FREG4)
   - Protection Registers (PR0-PR4)

4. **Progress Indication**:
   - Each dot (.) represents 16KiB blocks (256 blocks = 4MiB)

Sources: [pawn/pawn.cc:73-79](), [pawn/pawn.cc:102-105](), [pawn/pawn.cc:123-155](), [pawn/pawn.cc:177-199]()

## Troubleshooting Common Issues

### Memory Mapping Failures

```
Error: mmap /dev/mem failed: Operation not permitted
       Check if your kernel was compiled with IO_STRICT_DEVMEM=y.
       On Debian kernels > 4.8.4, boot with iomem=relaxed to
       temporarily disable /dev/mem IO protection.
```

**Solution**: Reboot with kernel parameter `iomem=relaxed`

### BIOS Location Errors

```
Boot BIOS Straps (BBS): LPC
Error: BIOS not located in SPI flash.
```

**Solution**: None. Pawn only works with SPI-based BIOS storage.

### Descriptor Mode Errors

```
Flash Descriptor Valid (FDV): 0
Error: System not in descriptor mode!
```

**Solution**: None. Pawn requires descriptor mode (typically systems after 2009).

### Permission Errors

```
Acquiring I/O port read permissions, this may fail...
```

**Solution**: Run Pawn with sudo or as root.

Sources: [pawn/pawn.cc:91-97](), [pawn/pawn.cc:106-109](), [pawn/pawn.cc:161-164](), [pawn/pawn.cc:64-66]()

## Hardware Interaction Diagram

The following diagram shows how Pawn interacts with hardware components:

```mermaid
flowchart TD
    subgraph "Pawn Tool Components"
        Main["PawnMain()"]
        Chipset["Chipset Class"]
        PCI["Pci Class"]
        Memory["PhysicalMemory"]
    end
    
    subgraph "Hardware Components"
        PCICfgSpace["PCI Configuration Space"]
        DevMem["/dev/mem"]
        SPI["SPI Flash Memory"]
        RCBA["Root Complex Base Address"]
    end
    
    Main --> PCI
    Main --> Chipset
    Chipset --> Memory
    
    PCI --> PCICfgSpace
    Memory --> DevMem
    DevMem --> RCBA
    RCBA --> SPI
    
    Main --> |"ReadSpiWithHardwareSequencing()"| SPI
    SPI --> |"BIOS Firmware Data"| Main
```

Sources: [pawn/pawn.cc:34-37](), [pawn/pawn.cc:65-80](), [pawn/pawn.cc:84-97](), [pawn/pawn.cc:186-199]()

## Next Steps

After successfully extracting the BIOS firmware, you can:

1. Analyze the firmware with tools like [UEFITool](https://github.com/LongSoft/UEFITool)
2. Examine firmware components and structure
3. Look for security vulnerabilities or perform forensic analysis

Sources: [README.md:46-48]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/chipset.h](pawn/chipset.h)
- [pawn/pawn.cc](pawn/pawn.cc)

</details>



This document provides a detailed overview of the Pawn system architecture, focusing on the core components and their interactions for extracting BIOS firmware from Intel-based systems. This page explains the layered design of Pawn, from command-line interface to low-level hardware access. For information about building the system, see [Building and Installation](#2), and for specific usage instructions, see [Usage Guide](#3).

## System Overview

Pawn is structured as a layered system that progressively abstracts hardware access, with each layer building upon lower-level components to provide a cohesive firmware extraction tool.

```mermaid
graph TD
    subgraph "Application Layer"
        PawnExecutable["Pawn Executable"]
    end

    subgraph "Hardware Abstraction Layer"
        ChipsetAbstraction["Chipset Abstraction"]
        PciAccess["PCI Access"]
        MemoryAccess["Physical Memory Access"]
    end

    subgraph "Hardware Interface"
        SpiFlash["SPI Flash Memory"]
        PciConfigSpace["PCI Configuration Space"]
        PhysicalMem["/dev/mem"]
    end

    PawnExecutable --> ChipsetAbstraction
    PawnExecutable --> PciAccess
    PawnExecutable --> MemoryAccess
    
    ChipsetAbstraction --> PciAccess
    ChipsetAbstraction --> MemoryAccess
    
    PciAccess --> PciConfigSpace
    MemoryAccess --> PhysicalMem
    
    ChipsetAbstraction --> SpiFlash
```

Sources: [pawn/CMakeLists.txt:16-103](), [pawn/pawn.cc:44-202]()

## Core Components

Pawn is organized into several modular components, each with specific responsibilities:

| Component | Library | Purpose |
|-----------|---------|---------|
| Bit Manipulation | `pawn_bits` | Utilities for manipulating hardware register bits |
| Physical Memory Access | `pawn_memory` | Maps and accesses physical memory regions |
| PCI Access | `pawn_pci` | Interfaces with PCI configuration space |
| Chipset Abstraction | `pawn_chipsets` | Provides a unified interface to various Intel chipsets |
| Main Application | `pawn` | Orchestrates the firmware extraction process |

Sources: [pawn/CMakeLists.txt:16-103]()

### Execution Flow

The main execution flow of Pawn follows these steps:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "PawnMain" as Main
    participant "Pci" as Pci
    participant "Chipset" as Chipset
    participant "PhysicalMemory" as Memory
    participant "SPI Flash" as SPI

    User->>Main: Execute pawn command
    Main->>Pci: Create()
    Note over Pci: Acquire I/O port permissions
    Main->>Pci: Read hardware IDs
    Main->>Chipset: Create(pci, hw_id)
    Note over Chipset: Select appropriate chipset implementation
    Main->>Chipset: ReadRcbaRegister()
    Chipset-->>Main: RCBA value
    Main->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem
    Main->>Chipset: ReadGcsRegister()
    Note over Main: Verify BIOS in SPI flash
    Main->>Chipset: ReadBfprRegister()
    Main->>Chipset: ReadFrapRegister()
    Main->>Chipset: Read SPI protection registers
    Main->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each block
        Chipset->>Memory: Access SPI registers
        Memory->>SPI: Read flash data
        Memory-->>Chipset: Return data
        Chipset-->>Main: Return block
        Main->>User: Write to output file
    end
```

Sources: [pawn/pawn.cc:44-202]()

## Chipset Abstraction Layer

The chipset abstraction layer is a core component that provides a uniform interface to interact with different Intel chipset generations, abstracting away hardware-specific details.

### Chipset Class Hierarchy

```mermaid
classDiagram
    class "Chipset" {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class "IntelIch8Chipset" {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class "IntelIch9Chipset" {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class "IntelIch10Chipset" {
        +SupportsDevice()
    }

    class "Intel6SeriesChipset" {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class "Intel7SeriesChipset" {
        +SupportsDevice()
    }

    class "Intel8SeriesChipset" {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class "Intel9SeriesChipset" {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    "Chipset" <|-- "IntelIch8Chipset"
    "IntelIch8Chipset" <|-- "IntelIch9Chipset"
    "IntelIch9Chipset" <|-- "IntelIch10Chipset"
    "IntelIch10Chipset" <|-- "Intel6SeriesChipset"
    "Intel6SeriesChipset" <|-- "Intel7SeriesChipset"
    "Intel7SeriesChipset" <|-- "Intel8SeriesChipset"
    "Intel8SeriesChipset" <|-- "Intel9SeriesChipset"
```

Sources: [pawn/chipset.h:50-271](), [pawn/CMakeLists.txt:58-82]()

### Chipset Interface

The `Chipset` class defines a common interface for accessing chipset-specific registers and functionality. It includes:

- Hardware identification structures
- Register access methods
- SPI flash access methods

Key structures and enums include:

| Structure/Enum | Purpose |
|----------------|---------|
| `HardwareId` | Stores vendor, device, and revision information |
| `BiosCntl` | BIOS Control Register fields |
| `Rcba` | Root Complex Base Address Register fields |
| `Gcs` | General Control Status Register fields |
| `Hsfs` | Hardware Sequencing Flash Status Register fields |
| `Hsfc` | Hardware Sequencing Flash Control Register fields |
| `Faddr` | Flash Address Register fields |
| `Frap` | Flash Regions Access Permissions Register fields |

Sources: [pawn/chipset.h:50-271]()

## Hardware Access Components

### PCI Access

The PCI access component provides an interface to the PCI configuration space, allowing Pawn to:

1. Identify the chipset vendor and device ID
2. Read chipset-specific configuration registers
3. Determine the location of memory-mapped registers

This component requires elevated privileges (root access) to operate, as it needs to use I/O port operations.

### Physical Memory Access

The Physical Memory Access component provides a way to:

1. Map physical memory regions into the process address space
2. Read and write to memory-mapped chipset registers
3. Access the SPI controller registers located in the chipset configuration space

This component maps `/dev/mem` to access the physical memory, which also requires root privileges.

Sources: [pawn/CMakeLists.txt:36-44]()

## Firmware Extraction Process

The firmware extraction process combines all components to read the BIOS firmware from SPI flash:

```mermaid
flowchart TD
    Start["Start Pawn"] --> CheckArgs["Process arguments"]
    CheckArgs --> InitPCI["Initialize PCI access"]
    InitPCI --> DetectChipset["Detect chipset"]
    DetectChipset --> MapRCBA["Map Root Complex Base Address"]
    MapRCBA --> ReadGCS["Read GCS register"]
    
    ReadGCS --> CheckBBS{"Check Boot BIOS Straps"}
    CheckBBS -->|"BBS = SPI"| ReadRegs["Read SPI registers"]
    CheckBBS -->|"BBS ≠ SPI"| Error1["Error: BIOS not in SPI flash"]
    
    ReadRegs --> CheckFDV{"Check Flash Descriptor Valid"}
    CheckFDV -->|"Valid"| ReadBIOS["Read SPI with Hardware Sequencing"]
    CheckFDV -->|"Invalid"| Error2["Error: System not in descriptor mode"]
    
    ReadBIOS --> WriteFile["Write to output file"]
    WriteFile --> End["End"]

    Error1 --> End
    Error2 --> End
```

Sources: [pawn/pawn.cc:100-185]()

### SPI Flash Reading Algorithm

The firmware is read from SPI flash using hardware sequencing:

1. Set the Flash Address Register (`FADDR`) to the starting address
2. Set the Hardware Sequencing Flash Control Register (`HSFC`) to initiate a read operation
3. Wait for the Hardware Sequencing Flash Status Register (`HSFS`) to indicate completion
4. Read the data from the Flash Data Registers (`FDATA0-15`)
5. Repeat for each block until the entire firmware image is read

Sources: [pawn/pawn.cc:186-199](), [pawn/chipset.h:239-243]()

## Hardware Register Interaction

Pawn interacts with several key chipset registers to perform firmware extraction:

| Register | Acronym | Purpose |
|----------|---------|---------|
| BIOS Control | BIOS_CNTL | Controls BIOS write protection |
| Root Complex Base Address | RCBA | Defines the base address for chipset configuration space |
| General Control Status | GCS | Contains Boot BIOS Straps information |
| BIOS Flash Primary Region | BFPR | Defines the BIOS region in SPI flash |
| Hardware Sequencing Flash Status | HSFS | Indicates SPI flash operation status |
| Hardware Sequencing Flash Control | HSFC | Controls SPI flash operations |
| Flash Address | FADDR | Specifies the SPI flash address to access |
| Flash Data | FDATA0-15 | Contains data read from SPI flash |

Sources: [pawn/chipset.h:65-173]()

## Memory Map and Security Mechanisms

The tool also checks the security mechanisms that might prevent firmware reading:

1. BIOS Lock Enable (BLE) status
2. SMM BIOS Write Protect Disable (SMM_BWP) status
3. Flash Configuration Lock-Down (FLOCKDN) status
4. Protected Range Registers (PR0-PR4) settings

These mechanisms may restrict access to certain SPI flash regions, but Pawn uses the same hardware interface that the CPU itself would use to read the firmware, allowing it to bypass some protections.

Sources: [pawn/pawn.cc:131-155]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/pawn.cc](pawn/pawn.cc)

</details>



This page details the main components of the Pawn BIOS firmware extraction tool and their execution flow. It focuses on the architectural building blocks that enable Pawn to detect the chipset, access hardware registers, and extract firmware from SPI flash. For information about hardware abstraction specifics, see [Hardware Abstraction Layer](#4.2).

## Overview of Core Components

Pawn is built as a collection of specialized libraries that handle different aspects of hardware interaction, with a main executable that orchestrates the extraction process.

```mermaid
graph TD
    subgraph "Main Application"
        PawnMain["PawnMain function"]
    end
    
    subgraph "Core Libraries"
        ChipsetLib["pawn_chipsets library"]
        PciLib["pawn_pci library"]
        MemoryLib["pawn_memory library"]
        BitsLib["pawn_bits library"]
    end
    
    PawnMain --> ChipsetLib
    PawnMain --> PciLib
    PawnMain --> MemoryLib
    
    ChipsetLib --> PciLib
    ChipsetLib --> MemoryLib
    ChipsetLib --> BitsLib
    
    PciLib --> BitsLib
```

Sources: [pawn/CMakeLists.txt:16-102]()

The core components of Pawn include:

1. **pawn_bits**: Provides utilities for bit manipulation when reading/writing hardware registers
2. **pawn_memory**: Handles physical memory mapping to access memory-mapped registers
3. **pawn_pci**: Manages access to the PCI configuration space
4. **pawn_chipsets**: Implements chipset-specific functionality via a hardware abstraction layer
5. **pawn executable**: The main application that orchestrates the firmware extraction process

## Component Dependencies

The following table shows the dependencies between the core libraries:

| Component | Depends On |
|-----------|------------|
| pawn_bits | pawn_base |
| pawn_memory | pawn_base |
| pawn_pci | pawn_base, pawn_bits |
| pawn_chipsets | pawn_base, pawn_bits, pawn_memory, pawn_pci |
| pawn executable | pawn_chipsets, pawn_memory, pawn_pci |

Sources: [pawn/CMakeLists.txt:16-102]()

## Firmware Extraction Process

The main executable initiates a sequence of operations to extract the BIOS firmware from SPI flash. The diagram below shows the high-level execution flow:

```mermaid
sequenceDiagram
    participant Main as "PawnMain()"
    participant PCI as "Pci class"
    participant Chipset as "Chipset class"
    participant Memory as "PhysicalMemory class"
    participant Output as "Output File"
    
    Main->>PCI: Create()
    Note over PCI: Acquires I/O privileges
    
    Main->>Chipset: Create(*pci, hw_id)
    Note over Chipset: Detects chipset model
    
    Main->>Chipset: ReadRcbaRegister()
    Chipset-->>Main: Returns RCBA address
    
    Main->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Maps chipset registers
    Note over Memory: Maps /dev/mem
    
    Main->>Chipset: ReadGcsRegister()
    Chipset-->>Main: Returns Boot BIOS Straps
    
    Main->>Chipset: ReadBfprRegister()
    Main->>Chipset: ReadFrapRegister()
    Main->>Chipset: Read multiple FregN & PrN registers
    Main->>Chipset: ReadHsfsRegister()
    Main->>Chipset: ReadBiosCntlRegister()
    
    Note over Main: Verifies BIOS is in SPI flash
    
    Main->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each block of SPI flash
        Chipset->>Memory: Hardware Sequencing to read SPI
        Memory-->>Chipset: Returns data block
        Chipset-->>Main: Returns data block
        Main->>Output: Writes data block
    end
```

Sources: [pawn/pawn.cc:44-201]()

## Key Component Details

### PawnMain Function

The `PawnMain` function is the central orchestrator that:
1. Parses command-line arguments
2. Creates necessary objects
3. Performs chipset detection and validation
4. Extracts and saves the firmware

This function follows a linear progression from hardware detection to firmware extraction, with several validation steps to ensure the process can succeed.

Sources: [pawn/pawn.cc:44-201]()

### Pci Class

The `Pci` class provides access to the PCI configuration space, which is essential for:
- Identifying the Intel chipset (vendor/device IDs)
- Reading chipset-specific registers
- Enabling access to hardware functions

The class requires privileged execution to obtain I/O port access permissions.

Sources: [pawn/pawn.cc:65-66](), [pawn/CMakeLists.txt:46-56]()

### Chipset Class Hierarchy

The `Chipset` class serves as an abstract base class for chipset-specific implementations. It provides:
- Factory method (`Create`) to instantiate the appropriate chipset handler
- Common interface for accessing chipset registers
- Methods for SPI flash access using Hardware Sequencing

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&) static
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }
    
    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
    }
    
    class IntelIch9Chipset {
        +SupportsDevice()
    }
    
    class IntelIch10Chipset {
        +SupportsDevice()
    }
    
    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }
    
    class Intel7SeriesChipset {
        +SupportsDevice()
    }
    
    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
    }
    
    class Intel9SeriesChipset {
        +SupportsDevice()
    }
    
    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

Sources: [pawn/CMakeLists.txt:58-82](), [pawn/pawn.cc:73-80]()

### PhysicalMemory Class

The `PhysicalMemory` class provides a safe interface to interact with physical memory-mapped registers:
- Maps portions of `/dev/mem` into the process's address space
- Provides read/write methods for different register widths
- Requires privileged execution to map physical memory

Sources: [pawn/CMakeLists.txt:36-44](), [pawn/pawn.cc:91-99]()

## SPI Flash Access Workflow

The process of extracting firmware from SPI flash follows a specific sequence of hardware interactions:

```mermaid
graph TD
    subgraph "SPI Flash Extraction"
        Start["Initialize extraction"] --> CheckBBS["Check Boot BIOS Straps"]
        CheckBBS --> |"BIOS in SPI"| ReadFlashDesc["Read Flash Descriptor"]
        CheckBBS --> |"BIOS not in SPI"| Error1["Error: Not in SPI"]
        
        ReadFlashDesc --> |"Valid"| SetupRead["Setup for SPI read"]
        ReadFlashDesc --> |"Invalid"| Error2["Error: Invalid descriptor"]
        
        SetupRead --> ReadBlock["Read flash block with Hardware Sequencing"]
        ReadBlock --> WriteOutput["Write block to output file"]
        WriteOutput --> |"More blocks"| ReadBlock
        WriteOutput --> |"Complete"| End["End extraction"]
    end
    
    subgraph "Hardware Sequencing"
        ReadBlock --> WriteAddress["Write FADDR register"]
        WriteAddress --> WriteControl["Write HSFC register"]
        WriteControl --> PollStatus["Poll HSFS register"]
        PollStatus --> ReadData["Read FDATA registers"]
    end
```

Sources: [pawn/pawn.cc:161-199]()

## Register Access Flow

The following diagram illustrates how Pawn accesses and interprets chipset registers to perform firmware extraction:

```mermaid
flowchart LR
    subgraph "Register Access"
        RCBA["RCBA (Root Complex\nBase Address)"] --> |"Maps"| RootComplex["Root Complex\nRegister Space"]
        
        RootComplex --> GCS["GCS (General Control\nand Status)"]
        RootComplex --> BFPR["BFPR (BIOS Flash\nPrimary Region)"]
        RootComplex --> FRAP["FRAP (Flash Regions\nAccess Permissions)"]
        RootComplex --> FREG["FREG (Flash Region)"]
        RootComplex --> HSFS["HSFS (Hardware\nSequencing Flash Status)"]
        RootComplex --> HSFC["HSFC (Hardware\nSequencing Flash Control)"]
        RootComplex --> FADDR["FADDR (Flash Address)"]
        RootComplex --> FDATA["FDATA (Flash Data)"]
        
        BIOS_CNTL["BIOS_CNTL (BIOS Control)"] --> |"Controls"| BIOSWE["BIOSWE (BIOS Write Enable)"]
        BIOS_CNTL --> |"Controls"| BLE["BLE (BIOS Lock Enable)"]
        BIOS_CNTL --> |"Controls"| SMM_BWP["SMM_BWP (SMM BIOS\nWrite Protect)"]
    end
```

Sources: [pawn/pawn.cc:85-135]()

## Execution Error Handling

Pawn implements several validation checks to ensure the firmware extraction can proceed safely:

1. Verifies the process has I/O port read permissions
2. Confirms memory mapping of RCBA succeeds
3. Checks that BIOS is located in SPI flash
4. Confirms flash descriptor is valid
5. Verifies SPI cycle is not already in progress
6. Handles output file write errors

If any of these checks fail, the program will exit with an appropriate error message.

Sources: [pawn/pawn.cc:64-184]()

## Binary Output

The final output of Pawn is a binary file containing the extracted BIOS firmware:
- Default output filename: "bios_via_spi_hs.bin"
- Custom filename can be provided as a command-line argument
- Maximum size: 16MiB (configurable via `kMaxFlash` constant)
- Read in 64-byte blocks (configurable via `kBlockSize` constant)

Sources: [pawn/pawn.cc:166-199]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset.cc](pawn/chipset.cc)
- [pawn/chipset.h](pawn/chipset.h)
- [pawn/pci.h](pawn/pci.h)
- [pawn/physical_memory.h](pawn/physical_memory.h)

</details>



## Purpose and Scope

The Hardware Abstraction Layer (HAL) in Pawn provides a uniform interface for interacting with different Intel chipsets. Its main purpose is to abstract away the differences between various chipset generations, allowing the BIOS extraction logic to work across a wide range of hardware without needing to handle specific chipset details.

The HAL consists of three main components:
1. The **Chipset Interface**: Provides methods for interacting with chipset-specific registers and functions
2. The **PCI Access Layer**: Allows reading from the PCI configuration space
3. The **Physical Memory Access Layer**: Provides methods for mapping and accessing physical memory

For more details about specific chipset implementations, see [Supported Chipsets](#4.3), and for the individual interface components, see [Chipset Interface](#4.2.1), [PCI Access](#4.2.2), and [Physical Memory Access](#4.2.3).

Sources: [pawn/chipset.h:15-34](), [pawn/chipset.cc:36-71]()

## Architecture Overview

The Hardware Abstraction Layer bridges the gap between the application code and the physical hardware, enabling the firmware extraction process to work transparently across various Intel chipset generations.

Diagram: Hardware Abstraction Layer Architecture

```mermaid
graph TD
    App["Application Code"] --> HAL["Hardware Abstraction Layer"]
    HAL --> Chipset["Chipset Interface"]
    HAL --> PCI["PCI Access"]
    HAL --> PhysMem["Physical Memory Access"]
    
    Chipset --> Chip1["IntelIch8Chipset"]
    Chipset --> Chip2["IntelIch9Chipset"]
    Chipset --> Chip3["IntelIch10Chipset"]
    Chipset --> Chip4["Intel6SeriesChipset"]
    Chipset --> Chip5["Intel7SeriesChipset"]
    Chipset --> Chip6["Intel8SeriesChipset"]
    Chipset --> Chip7["Intel9SeriesChipset"]
    
    Chip1 --> HW["Hardware"]
    Chip2 --> HW
    Chip3 --> HW
    Chip4 --> HW
    Chip5 --> HW
    Chip6 --> HW
    Chip7 --> HW
    
    PCI --> HW
    PhysMem --> HW
```

Sources: [pawn/chipset.h:50-271](), [pawn/pci.h:65-88](), [pawn/physical_memory.h:27-61]()

## Key Components

### Chipset Interface

The `Chipset` class is an abstract base class that defines the interface for interacting with different Intel chipsets. It provides methods for reading various chipset registers and accessing the SPI flash memory where the BIOS firmware is stored.

The `Chipset` class defines several structures that represent registers in the chipset:

| Structure | Description | Purpose |
|-----------|-------------|---------|
| `BiosCntl` | BIOS Control Register | Controls BIOS write protection and read configuration |
| `Rcba` | Root Complex Base Address Register | Contains the base address of the Root Complex |
| `Gcs` | General Control Status Register | Contains boot BIOS straps and lockdown information |
| `Bfpr` | BIOS Flash Primary Region Register | Defines the primary region of the BIOS flash |
| `Hsfs` | Hardware Sequencing Flash Status Register | Status register for hardware sequencing operations |
| `Hsfc` | Hardware Sequencing Flash Control Register | Control register for hardware sequencing operations |
| `Faddr` | Flash Address Register | Contains the flash linear address for SPI operations |

Diagram: Chipset Class Key Methods

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +hardware_id()
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }
```

Sources: [pawn/chipset.h:50-271]()

The `Create` static method is used to create a chipset instance based on the detected hardware. It probes the PCI bus and returns an appropriate chipset implementation if the hardware is supported.

### PCI Access

The PCI access layer provides methods for reading from the PCI configuration space, which is used to discover and communicate with PCI devices, including the chipset's LPC (Low Pin Count) interface device.

The `Pci` class provides methods for reading from the PCI configuration space in various data sizes (8-bit, 16-bit, 32-bit). The class handles the initialization of I/O privileges needed to access the PCI configuration registers.

Diagram: PCI Access Class

```mermaid
classDiagram
    class Pci {
        +Create()
        +ReadConfigUint8(uint32_t)
        +ReadConfigUint16(uint32_t)
        +ReadConfigUint32(uint32_t)
        +ReadConfigUint8(bus, device, function, offset)
        +ReadConfigUint16(bus, device, function, offset)
        +ReadConfigUint32(bus, device, function, offset)
    }
```

Sources: [pawn/pci.h:65-88]()

The PCI configuration space provides access to critical chipset registers like the Vendor ID, Device ID, and Revision ID, which are used to identify the chipset.

### Physical Memory Access

The Physical Memory access layer provides methods for mapping and accessing physical memory, which is necessary for reading from memory-mapped registers in the chipset.

The `PhysicalMemory` class maps regions of physical memory using `/dev/mem` and provides methods for reading from and writing to these regions in various data sizes.

Diagram: Physical Memory Class

```mermaid
classDiagram
    class PhysicalMemory {
        +Create(physical_offset, length)
        +GetAt(offset)
        +ReadUint8(offset)
        +ReadUint16(offset)
        +ReadUint32(offset)
        +ReadUint64(offset)
        +WriteUint8(offset, value)
        +WriteUint16(offset, value)
        +WriteUint32(offset, value)
        +WriteUint64(offset, value)
    }
```

Sources: [pawn/physical_memory.h:27-61]()

The Physical Memory access layer is primarily used to access the Root Complex Base Address (RCBA) and SPI Controller registers that are memory-mapped.

## Hardware Access Flow

The typical flow for using the HAL to extract BIOS firmware follows these steps:

1. Create a PCI instance to access the PCI configuration space
2. Use the `Chipset::Create` method to create a chipset instance based on the detected hardware
3. Read the Root Complex Base Address (RCBA) register
4. Map the Root Complex using `MapRootComplex`
5. Read various SPI registers to verify BIOS is in SPI flash
6. Read the SPI flash using hardware sequencing via `ReadSpiWithHardwareSequencing`

Diagram: Hardware Access Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Chipset as "Chipset"
    participant PCI as "PCI"
    participant PhysMem as "PhysicalMemory"
    participant Hardware as "Hardware"
    
    App->>PCI: Create()
    PCI->>Hardware: Acquire I/O privileges (iopl)
    PCI-->>App: PCI instance
    
    App->>Chipset: Create(pci, hw_id)
    Chipset->>PCI: ReadConfigUint16/32()
    PCI->>Hardware: Read PCI configuration space
    PCI-->>Chipset: Configuration data
    Chipset-->>App: Chipset instance
    
    App->>Chipset: ReadRcbaRegister()
    Chipset->>PCI: ReadConfigUint32()
    PCI->>Hardware: Read RCBA register
    PCI-->>Chipset: RCBA value
    Chipset-->>App: RCBA value
    
    App->>Chipset: MapRootComplex(rcba)
    Chipset->>PhysMem: Create(rcba.base_address, 0x4000)
    PhysMem->>Hardware: mmap(/dev/mem)
    PhysMem-->>Chipset: PhysicalMemory instance
    Chipset-->>App: Status
    
    App->>Chipset: ReadSpiWithHardwareSequencing()
    Chipset->>PhysMem: WriteUint32(FADDR/HSFC registers)
    Chipset->>PhysMem: ReadUint32(HSFS/FDATA registers)
    PhysMem->>Hardware: Write/Read physical memory
    PhysMem-->>Chipset: Register values/SPI data
    Chipset-->>App: BIOS data blocks
```

Sources: [pawn/chipset.cc:36-71](), [pawn/chipset.cc:77-92](), [pawn/chipset.cc:98-175]()

## Implementation Details

### Chipset Detection and Creation

The `Chipset::Create` method detects the hardware by reading the PCI configuration space for the vendor ID, device ID, and revision ID. If an Intel chipset is detected (vendor ID 0x8086), it attempts to create an appropriate chipset implementation based on the device ID.

The current implementation supports several generations of Intel chipsets:
- ICH8 series
- ICH9 series
- ICH10 series
- 6 series
- 7 series
- 8 series
- 9 series

Sources: [pawn/chipset.cc:36-71]()

### Root Complex Mapping

The Root Complex Base Address (RCBA) is a memory-mapped region that contains various chipset configuration registers. The `MapRootComplex` method maps this region using the `PhysicalMemory` class:

```mermaid
graph TD
    RCBA["RCBA Register"] --> |"physical_offset"| PhysMem["PhysicalMemory::Create()"]
    PhysMem --> |"mmap(/dev/mem)"| PhysicalMem["Physical Memory Access"]
    PhysicalMem --> |"Read/Write"| Registers["Chipset Registers"]
```

Sources: [pawn/chipset.cc:77-92]()

### SPI Flash Reading

The `ReadSpiWithHardwareSequencing` method reads the SPI flash using hardware sequencing. This involves:

1. Setting up the flash address register (FADDR)
2. Setting up the hardware sequencing flash control register (HSFC)
3. Initiating a flash read cycle
4. Waiting for the cycle to complete
5. Reading the data from the flash data registers (FDATA)

This process is repeated for each block of the BIOS firmware.

Sources: [pawn/chipset.cc:98-175]()

## Chipset Class Hierarchy

The Chipset abstract class is implemented by several concrete classes for different chipset generations. The hierarchy reflects the evolution of Intel chipsets, with newer generations inheriting from older ones to reuse common functionality.

Diagram: Chipset Class Hierarchy

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class IntelIch9Chipset {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice()
    }

    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class Intel7SeriesChipset {
        +SupportsDevice()
    }

    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class Intel9SeriesChipset {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

Sources: [pawn/chipset.h:50-271](), [pawn/chipset.cc:36-71]()

Each chipset class implements the abstract methods defined in the `Chipset` base class according to the specific details of that chipset generation. This allows the main firmware extraction logic to work transparently across different chipsets.

## Summary

The Hardware Abstraction Layer in Pawn provides a clean interface for interacting with different Intel chipsets, enabling the BIOS firmware extraction functionality to work across a wide range of hardware. The layered design with the Chipset interface, PCI access, and Physical Memory access components creates a flexible and extensible architecture.

The HAL handles the complexities of:
- Detecting and identifying the chipset
- Accessing PCI configuration space
- Mapping and accessing physical memory
- Reading SPI flash memory using hardware sequencing

This abstraction allows the main application code to focus on the high-level task of extracting and processing the BIOS firmware without needing to deal with the low-level hardware details.

Sources: [pawn/chipset.h:15-34](), [pawn/chipset.h:50-271](), [pawn/pci.h:65-88](), [pawn/physical_memory.h:27-61]()

---

# Page: Chipset Interface

# Chipset Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset.cc](pawn/chipset.cc)
- [pawn/chipset.h](pawn/chipset.h)

</details>



## Purpose and Scope

The Chipset Interface provides an abstraction layer for interacting with Intel chipsets in the Pawn BIOS firmware extraction tool. It handles the complexities of different chipset generations through a unified interface, allowing the tool to work with various Intel chipset models while abstracting away the hardware-specific details.

This page documents the abstract `Chipset` class, its interface, and how it enables access to SPI flash memory for BIOS firmware extraction. For information about specific PCI access mechanisms, see [PCI Access](#4.2.2), and for details on physical memory mapping, see [Physical Memory Access](#4.2.3).

Sources: [pawn/chipset.h:15-34]()

## Class Hierarchy

The `Chipset` interface is implemented through a class hierarchy that represents different generations of Intel chipsets. The base `Chipset` class is abstract, with concrete implementations for specific chipset families.

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&) static
        +ReadBiosCntlRegister() abstract
        +ReadRcbaRegister() abstract
        +MapRootComplex(Rcba&)
        +UnMapRootComplex()
        +ReadGcsRegister() abstract
        +ReadBfprRegister() abstract
        +ReadHsfsRegister() abstract
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
    }

    class IntelIch9Chipset {
        +SupportsDevice()
    }

    class IntelIch10Chipset {
        +SupportsDevice()
    }

    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class Intel7SeriesChipset {
        +SupportsDevice()
    }

    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class Intel9SeriesChipset {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

Sources: [pawn/chipset.h:36-271](), [pawn/chipset.cc:36-71]()

## Key Structures and Registers

The `Chipset` class defines numerous structures that represent hardware registers used for interacting with the SPI flash memory controller. These structures map directly to the bit fields in the physical hardware registers.

```mermaid
classDiagram
    class HardwareId {
        +uint16_t vendor
        +uint16_t device
        +uint8_t revision
    }

    class BiosCntl {
        +bool smm_bios_write_protect_disable
        +bool top_swap_status
        +SpiReadConfiguration spi_read_configuration
        +bool bios_lock_enable
        +bool bios_write_enable
    }

    class Rcba {
        +uint32_t base_address
        +bool enable
    }

    class Gcs {
        +BootBiosStraps boot_bios_straps
        +bool bios_interface_lockdown
    }

    class Hsfs {
        +bool flash_configuration_lockdown
        +bool flash_descriptor_valid
        +bool spi_cycle_in_progress
        +BlockSectorEraseSize blocksector_erase_size
        +bool access_error_log
        +bool flash_cycle_error
        +bool flash_cycle_done
    }

    class Hsfc {
        +bool flash_spi_smi_enable
        +uint32_t flash_data_byte_count
        +FlashCycle flash_cycle
        +bool flash_cycle_go
    }

    class Faddr {
        +uint32_t flash_linear_address
    }
```

Key register structures include:

| Structure | Purpose |
|-----------|---------|
| `HardwareId` | Identifies the chipset vendor, device ID, and revision |
| `BiosCntl` | Controls BIOS write protection and read configuration |
| `Rcba` | Contains the Root Complex Base Address for memory mapping |
| `Gcs` | General control status register with boot BIOS straps |
| `Hsfs` | Hardware sequencing flash status register |
| `Hsfc` | Hardware sequencing flash control register |
| `Faddr` | Flash address register for SPI operations |

Sources: [pawn/chipset.h:52-190]()

## Factory Pattern Implementation

The `Chipset` class uses a factory pattern to create the appropriate chipset implementation based on the detected hardware.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "Chipset::Create"
    participant PCI as "Pci Instance"
    participant Derived as "Derived Chipset"
    
    Client->>PCI: Create()
    PCI-->>Client: Pci instance
    Client->>Factory: Create(pci, hardware_id)
    Factory->>PCI: ReadConfigUint16(pci::kVidRegister)
    PCI-->>Factory: Vendor ID
    Factory->>PCI: ReadConfigUint16(pci::kDidRegister)
    PCI-->>Factory: Device ID
    Factory->>PCI: ReadConfigUint8(pci::kRidRegister)
    PCI-->>Factory: Revision ID
    
    Note over Factory: Check Intel vendor ID (0x8086)
    
    Factory->>Factory: Try each chipset implementation
    Factory->>Derived: SupportsDevice(hardware_id)
    Derived-->>Factory: true/false
    
    Note over Factory: Create appropriate instance
    
    Factory-->>Client: Concrete chipset implementation
```

The `Create` method:
1. Reads the PCI configuration space to obtain the chipset hardware ID
2. Verifies the vendor is Intel (vendor ID 0x8086)
3. Tries each chipset implementation to find one that supports the detected hardware
4. Returns the appropriate concrete implementation or an error

Sources: [pawn/chipset.cc:36-71]()

## Memory Mapping

The `Chipset` class provides methods for mapping the Root Complex Register Block (RCRB) in physical memory, which contains the SPI flash controller registers.

```mermaid
graph TD
    subgraph "Memory Mapping Flow"
        Client["Client Code"]
        ReadRcba["ReadRcbaRegister()"]
        MapRootComplex["MapRootComplex(rcba)"]
        PhysMemCreate["PhysicalMemory::Create()"]
        rcrb_mem["rcrb_mem_ (memory mapping)"]
    end

    Client -->|"1. Get RCBA"| ReadRcba
    ReadRcba -->|"2. Return Rcba structure"| Client
    Client -->|"3. Pass Rcba"| MapRootComplex
    MapRootComplex -->|"4. Check enable bit"| MapRootComplex
    MapRootComplex -->|"5. Map physical memory"| PhysMemCreate
    PhysMemCreate -->|"6. Store memory mapping"| rcrb_mem
    MapRootComplex -->|"7. Return status"| Client
```

The memory mapping process:
1. The RCBA register is read from PCI configuration space
2. The value is passed to `MapRootComplex()` which:
   - Verifies the enable bit is set
   - Maps the physical memory region starting at the base address (typically 16 KB)
   - Stores the memory mapping for use by other methods

Sources: [pawn/chipset.cc:77-96](), [pawn/chipset.h:210-212]()

## SPI Flash Access

The key functionality of the `Chipset` interface is reading the SPI flash memory to extract BIOS firmware. This is done through hardware sequencing.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Chipset as "Chipset Implementation"
    participant Memory as "Physical Memory"
    participant Flash as "SPI Flash"
    
    Client->>Chipset: ReadSpiWithHardwareSequencing(addr, size, block_size, callbacks)
    Chipset->>Chipset: ReadHsfsRegister()
    
    Note over Chipset: Check if SPI cycle in progress
    
    loop For each block
        Chipset->>Chipset: ReadHsfsRegister()
        Chipset->>Chipset: Clear status bits
        Chipset->>Memory: WriteHsfsRegister(hsfs)
        
        Chipset->>Chipset: ReadFaddrRegister()
        Chipset->>Chipset: Set flash linear address
        Chipset->>Memory: WriteFaddrRegister(faddr)
        
        Chipset->>Chipset: ReadHsfcRegister()
        Chipset->>Chipset: Set data byte count, cycle type
        Chipset->>Memory: WriteHsfcRegister(hsfc)
        
        Note over Chipset, Flash: Hardware performs SPI read
        
        loop Until flash_cycle_done
            Chipset->>Memory: Read HSFS register
            Memory-->>Chipset: HSFS value
        end
        
        alt Flash cycle error
            Chipset->>Client: Call block_read_error callback
        else No error
            loop For each 32-bit word
                Chipset->>Memory: ReadFdataNRegister(i)
                Memory-->>Chipset: Flash data
            end
            Chipset->>Client: Call block_read callback
        end
    end
    
    Chipset->>Client: Call block_read_done callback
    Chipset-->>Client: Return status
```

The `ReadSpiWithHardwareSequencing` method:
1. Checks if an SPI cycle is already in progress
2. For each block to be read:
   - Clears status bits in the HSFS register
   - Sets the flash address in the FADDR register
   - Configures and initiates the read cycle in the HSFC register
   - Polls the HSFS register until the cycle completes
   - Reads data from the FDATA registers
   - Calls the appropriate callback with the read data
3. Calls the completion callback when all blocks are read

Sources: [pawn/chipset.cc:98-175](), [pawn/chipset.h:229-243]()

## Register Interface

The `Chipset` class defines a comprehensive interface for reading and writing various chipset registers. These are implemented by the derived chipset-specific classes.

| Category | Methods |
|----------|---------|
| PCI Configuration Space | `ReadBiosCntlRegister()`, `ReadRcbaRegister()` |
| Root Complex | `ReadGcsRegister()` |
| SPI Flash | `ReadBfprRegister()`, `ReadHsfsRegister()`, `ReadHsfcRegister()`, `ReadFaddrRegister()`, `ReadFdataNRegister()`, `ReadFrapRegister()`, `ReadFregNRegister()`, `ReadPrNRegister()`, `ReadSsfsRegister()`, `ReadSsfcRegister()` |
| Register Writing | `WriteHsfsRegister()`, `WriteHsfcRegister()`, `WriteFaddrRegister()`, `WriteSsfsRegister()`, `WriteSsfcRegister()` |

These methods abstract the details of register layout and bit manipulation, providing a clean interface for the client code.

Sources: [pawn/chipset.h:206-228](), [pawn/chipset.h:261-265]()

## Usage Example

```mermaid
graph TD
    subgraph "Typical Usage Flow"
        Init["1. Initialize Pci"]
        CreateChipset["2. Create chipset instance"]
        ReadRcba["3. Read RCBA register"]
        MapMem["4. Map root complex"]
        ReadGcs["5. Read GCS register"]
        CheckBios["6. Check Boot BIOS Straps"]
        ReadSpi["7. Read SPI flash"]
        SaveData["8. Save BIOS firmware"]
    end
    
    Init --> CreateChipset
    CreateChipset --> ReadRcba
    ReadRcba --> MapMem
    MapMem --> ReadGcs
    ReadGcs --> CheckBios
    CheckBios --> ReadSpi
    ReadSpi --> SaveData
```

A typical usage pattern for the `Chipset` interface:

```
// Get access to PCI
auto pci = Pci::Create();

// Get an instance of Chipset for the current hardware
Chipset::HardwareId hw_id;
auto chipset = Chipset::Create(*pci, hw_id);

// Read the RCBA register and map the root complex
auto rcba = chipset->ReadRcbaRegister();
chipset->MapRootComplex(rcba);

// Read the GCS register to determine if BIOS is in SPI flash
auto gcs = chipset->ReadGcsRegister();
if (gcs.boot_bios_straps != Chipset::BootBiosStraps::kBbsSpi) {
  // BIOS is not in SPI flash
  return;
}

// Read the SPI flash with hardware sequencing
chipset->ReadSpiWithHardwareSequencing(
    0,                  // Flash address
    bios_size,          // Size to read
    64,                 // Block size
    ProcessData,        // Data callback
    HandleReadError,    // Error callback
    ReadComplete);      // Completion callback
```

Sources: [pawn/chipset.h:15-34](), [pawn/chipset.cc:36-71](), [pawn/chipset.cc:98-175]()

---

# Page: PCI Access

# PCI Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/pci.cc](pawn/pci.cc)
- [pawn/pci.h](pawn/pci.h)

</details>



This page documents the PCI (Peripheral Component Interconnect) access subsystem within the Pawn BIOS extraction tool. This component provides direct access to the PCI configuration space, which is essential for identifying and interacting with Intel chipsets. For information about how chipsets use this PCI functionality, see [Chipset Interface](#4.2.1).

## Purpose and Overview

The PCI access subsystem serves as a foundational layer in Pawn's hardware abstraction hierarchy. It provides a uniform interface for:

1. Reading from the PCI configuration space
2. Managing I/O port access privileges
3. Creating properly formatted PCI configuration addresses
4. Supporting different data width accesses (8-bit, 16-bit, 32-bit)

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:41-54]()

## PCI Access Architecture

The following diagram illustrates how the PCI access component fits within Pawn's architecture:

```mermaid
graph TD
    subgraph "PCI Access Architecture"
        User["User"] --> |"sudo execution"| Pawn["Pawn Main"]
        Pawn --> |"Create()"| PciObj["Pci object"]
        PciObj --> |"iopl(3)"| IOPrivileges["I/O Privileges"]
        PciObj --> |"ReadConfigUintXX()"| ConfigSpace["PCI Configuration Space"]
        ConfigSpace --> |"inb/inw/inl"| Hardware["Hardware Registers"]
        
        Chipsets["Chipset Classes"] --> |"Uses"| PciObj
        HardwareId["HardwareId"] --> |"Read by"| Chipsets
    end
```

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:41-54]()

## Core Components

### Pci Class

The `Pci` class is the main interface for PCI configuration space access. It encapsulates the complexity of I/O port operations and privilege management.

```mermaid
classDiagram
    class Pci {
        -bool iopl_done_
        +static StatusOr~Pci~ Create()
        +ReadConfigUint8(bus, device, function, offset) uint8_t
        +ReadConfigUint8(config_address) uint8_t
        +ReadConfigUint16(bus, device, function, offset) uint16_t
        +ReadConfigUint16(config_address) uint16_t
        +ReadConfigUint32(bus, device, function, offset) uint32_t
        +ReadConfigUint32(config_address) uint32_t
    }
```

Key features:
- Factory creation pattern with `Create()` method
- Move semantics (no copy operations)
- RAII pattern for privilege management
- Multiple reading interfaces (by components or pre-calculated address)

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:25-54]()

### PCI Address Creation

The PCI configuration address is created according to the PCI specification format:

| Bits    | Purpose                     |
|---------|----------------------------|
| 31      | Enable Bit                 |
| 23-16   | Bus Number                 |
| 15-11   | Device Number              |
| 10-8    | Function Number            |
| 7-0     | Register Number            |

The `pci::MakeConfigAddress` function constructs this 32-bit address value:

```mermaid
graph LR
    subgraph "PCI Configuration Address Format"
        BIT31["Enable Bit [31]"] --- BUS["Bus Number [23:16]"]
        BUS --- DEVICE["Device Number [15:11]"]
        DEVICE --- FUNCTION["Function Number [10:8]"]
        FUNCTION --- REGISTER["Register Number [7:0]"]
    end
```

Sources: [pawn/pci.h:29-43]()

## PCI Configuration Access Flow

The following diagram illustrates the process of reading from the PCI configuration space:

```mermaid
sequenceDiagram
    participant Application as "Pawn Application"
    participant PciClass as "Pci Class"
    participant IOPorts as "I/O Ports"
    participant Hardware as "Hardware (PCI Bus)"
    
    Application->>PciClass: Create()
    PciClass->>IOPorts: iopl(3) to get I/O privileges
    IOPorts-->>PciClass: Grant privileges
    PciClass-->>Application: Return Pci object
    
    Application->>PciClass: ReadConfigUint32(bus, device, function, offset)
    PciClass->>PciClass: MakeConfigAddress()
    PciClass->>IOPorts: outl(address, 0xCF8)
    PciClass->>IOPorts: inl(0xCFC)
    IOPorts->>Hardware: Access PCI bus
    Hardware-->>IOPorts: Return requested data
    IOPorts-->>PciClass: Return raw data
    PciClass-->>Application: Return configuration value
```

Sources: [pawn/pci.cc:56-83](), [pawn/pci.h:76-82]()

## Implementation Details

### I/O Privileges Management

Pawn requires elevated privileges to access I/O ports directly. This is managed through:

1. The `iopl(3)` system call to request ring 3 access to all I/O ports
2. Automatic privilege reset in the destructor via `iopl(0)`
3. A boolean flag `iopl_done_` to track if privileges have been acquired

Sources: [pawn/pci.cc:35-54]()

### Config Space Access Constants

The PCI access uses two standard I/O ports:

| Constant | Value | Purpose |
|----------|-------|---------|
| `kConfigAddress` | 0xCF8 | Configuration space address port |
| `kConfigData` | 0xCFC | Configuration space data port |

Sources: [pawn/pci.cc:56-60]()

### Reading Configuration Values

The class provides methods to read 8-bit, 16-bit, and 32-bit values from the PCI configuration space using a macro-generated implementation:

```
DEFINE_READCONFIGUINT(Pci::ReadConfigUint8, uint8_t, inb);
DEFINE_READCONFIGUINT(Pci::ReadConfigUint16, uint16_t, inw);
DEFINE_READCONFIGUINT(Pci::ReadConfigUint32, uint32_t, inl);
```

This macro handles the complexity of:
1. Preserving reserved bits in the configuration address register
2. Offsetting the read operation according to data width
3. Supporting both component-based addressing and direct configuration address

Sources: [pawn/pci.cc:62-82]()

### Important PCI Registers

The system defines constants for commonly accessed PCI registers:

| Register Constant | Description | Size |
|-------------------|-------------|------|
| `kVidRegister` | Vendor Identification Register | 16-bit |
| `kDidRegister` | Device Identification Register | 16-bit |
| `kRidRegister` | Revision Identification Register | 8-bit |
| `kBiosDecEn1Register` | BIOS Decode Enable Register | 16-bit |

Sources: [pawn/pci.h:47-60]()

## Platform Limitations

The PCI access implementation is Linux-specific and requires root privileges. This is explicitly checked in the code:

- Platform check: `#ifndef __linux__ #error "Unsupported operating system." #endif`
- Privilege check: The `Create()` method returns an error if it cannot acquire necessary I/O privileges

Sources: [pawn/pci.h:18-20](), [pawn/pci.cc:41-49]()

## Usage Example

The `Pci` class is typically used by chipset detection code and chipset implementations:

1. Create a PCI object: `auto pci_result = Pci::Create();`
2. Use it to read chipset identification registers: `uint16_t vendor_id = pci.ReadConfigUint16(pci::kVidRegister);`
3. Based on identified hardware, use more specific registers for further operations

Sources: [pawn/pci.h:76-82]()

---

# Page: Physical Memory Access

# Physical Memory Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/physical_memory.cc](pawn/physical_memory.cc)
- [pawn/physical_memory.h](pawn/physical_memory.h)

</details>



This document details the Physical Memory Access system within the Pawn BIOS firmware extraction tool. The system provides direct, memory-mapped access to hardware registers and memory regions at specified physical addresses on Linux systems. This functionality is essential for reading chipset registers, accessing SPI flash controllers, and other low-level hardware interactions required for firmware extraction.

For information about the higher-level chipset abstraction that uses this system, see [Chipset Interface](#4.2.1). For details on PCI configuration space access, which complements physical memory access, see [PCI Access](#4.2.2).

## Overview

The Physical Memory Access subsystem provides a safe, object-oriented interface for mapping and accessing arbitrary physical memory regions on Linux systems. It primarily utilizes Linux's `/dev/mem` device to establish memory-mapped I/O (MMIO) regions that correspond to hardware registers and memory spaces.

```mermaid
flowchart TD
    subgraph "PhysicalMemory Class"
        Create["Create(physical_offset, length)"] --> Init["Init()"]
        Init --> mmap["mmap(/dev/mem)"]
        
        subgraph "Memory Access Methods"
            ReadUint8["ReadUint8(offset)"]
            ReadUint16["ReadUint16(offset)"]
            ReadUint32["ReadUint32(offset)"]
            ReadUint64["ReadUint64(offset)"]
            WriteUint8["WriteUint8(offset, value)"]
            WriteUint16["WriteUint16(offset, value)"]
            WriteUint32["WriteUint32(offset, value)"]
            WriteUint64["WriteUint64(offset, value)"]
            GetAt["GetAt(offset)"]
        end
        
        Cleanup["~PhysicalMemory()"] --> munmap["munmap() & close()"]
    end
    
    Client["Chipset Implementation"] --> Create
    Client --> ReadUint32
    Client --> WriteUint32
```

Sources: [pawn/physical_memory.h:26-61](), [pawn/physical_memory.cc:32-45]()

## System Architecture

The Physical Memory Access system functions as a foundational layer in Pawn's hardware interaction stack. It sits between the chipset-specific code and the actual hardware memory regions, providing an abstraction that safely maps and accesses physical memory.

```mermaid
graph TD
    subgraph "Application Layer"
        PawnMain["PawnMain"]
    end
    
    subgraph "Chipset Layer"
        Chipset["Chipset Base Class"]
        IntelIch9["IntelIch9Chipset"]
        Intel8Series["Intel8SeriesChipset"]
        
        Chipset --- IntelIch9
        Chipset --- Intel8Series
    end
    
    subgraph "Hardware Access Layer"
        PCI["PCI Access"]
        PhysicalMemory["PhysicalMemory"]
    end
    
    subgraph "Hardware"
        DevMem["/dev/mem"]
        PCIConfigSpace["PCI Config Space"]
        ChipsetRegisters["Chipset Registers"]
        SpiController["SPI Flash Controller"]
    end
    
    PawnMain --> Chipset
    IntelIch9 --> PCI
    IntelIch9 --> PhysicalMemory
    Intel8Series --> PCI
    Intel8Series --> PhysicalMemory
    
    PCI --> PCIConfigSpace
    PhysicalMemory --> DevMem
    DevMem --> ChipsetRegisters
    DevMem --> SpiController
```

Sources: [pawn/physical_memory.h:26-36]()

## Core Components

### PhysicalMemory Class

The `PhysicalMemory` class encapsulates all functionality for accessing physical memory:

```mermaid
classDiagram
    class PhysicalMemory {
        -int mem_fd_
        -void* mem_
        -size_t length_
        
        +~PhysicalMemory()
        +static StatusOr~unique_ptr~PhysicalMemory~~ Create(uintptr_t, size_t)
        -PhysicalMemory()
        -Status Init(uintptr_t, size_t)
        
        +void* GetAt(int)
        +uint8_t ReadUint8(int) const
        +uint16_t ReadUint16(int) const
        +uint32_t ReadUint32(int) const
        +uint64_t ReadUint64(int) const
        +void WriteUint8(int, uint8_t)
        +void WriteUint16(int, uint16_t)
        +void WriteUint32(int, uint32_t)
        +void WriteUint64(int, uint64_t)
    }
```

Sources: [pawn/physical_memory.h:26-61]()

### Key Methods

The class provides methods for:

1. **Creation and Initialization**:
   - Static factory method `Create()` that returns a `StatusOr<unique_ptr<PhysicalMemory>>`
   - Private initialization method that establishes the memory mapping

2. **Memory Operations**:
   - Type-safe read methods: `ReadUint8()`, `ReadUint16()`, `ReadUint32()`, `ReadUint64()`
   - Type-safe write methods: `WriteUint8()`, `WriteUint16()`, `WriteUint32()`, `WriteUint64()`
   - Direct memory access via `GetAt()`

3. **Resource Management**:
   - Proper cleanup in the destructor to unmap memory and close file descriptors

Sources: [pawn/physical_memory.h:37-51](), [pawn/physical_memory.cc:72-110]()

## Implementation Details

### Memory Mapping

The Physical Memory Access system maps regions of `/dev/mem` using Linux's memory mapping facilities:

```
memory_fd = open("/dev/mem", O_RDWR)
mapped_memory = mmap(nullptr, length, PROT_READ | PROT_WRITE, MAP_SHARED, memory_fd, physical_offset)
```

This creates a virtual memory mapping in the process's address space that directly corresponds to the physical memory starting at `physical_offset` and extending for `length` bytes.

Sources: [pawn/physical_memory.cc:48-66]()

### Memory Access

Once mapped, memory can be accessed through various read and write methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| `ReadUint8(offset)` | Reads an 8-bit value | Casts pointer with offset to `uint8_t*` and dereferences |
| `ReadUint16(offset)` | Reads a 16-bit value | Casts pointer with offset to `uint16_t*` and dereferences |
| `ReadUint32(offset)` | Reads a 32-bit value | Casts pointer with offset to `uint32_t*` and dereferences |
| `ReadUint64(offset)` | Reads a 64-bit value | Casts pointer with offset to `uint64_t*` and dereferences |
| `WriteUint8(offset, value)` | Writes an 8-bit value | Casts pointer with offset to `uint8_t*` and assigns value |
| `WriteUint16(offset, value)` | Writes a 16-bit value | Casts pointer with offset to `uint16_t*` and assigns value |
| `WriteUint32(offset, value)` | Writes a 32-bit value | Casts pointer with offset to `uint32_t*` and assigns value |
| `WriteUint64(offset, value)` | Writes a 64-bit value | Casts pointer with offset to `uint64_t*` and assigns value |
| `GetAt(offset)` | Gets raw pointer at offset | Returns pointer to memory at specified offset |

Sources: [pawn/physical_memory.cc:68-110]()

### Resource Management

The class properly handles resource cleanup:

```cpp
PhysicalMemory::~PhysicalMemory() {
  if (mem_) {
    munmap(mem_, length_);
    close(mem_fd_);
  }
}
```

This ensures that memory mappings are properly released and file descriptors are closed when a `PhysicalMemory` instance is destroyed.

Sources: [pawn/physical_memory.cc:32-37]()

## Usage in Firmware Extraction

The Physical Memory Access system plays a critical role in the BIOS firmware extraction process:

```mermaid
sequenceDiagram
    participant Main as "PawnMain"
    participant Chipset as "Chipset Class"
    participant PhysMem as "PhysicalMemory"
    participant DevMem as "/dev/mem"
    participant HW as "Hardware Registers"
    
    Main->>Chipset: ReadRcbaRegister()
    Chipset->>Main: RCBA value
    
    Main->>Chipset: MapRootComplex(rcba)
    Chipset->>PhysMem: Create(rcba, length)
    PhysMem->>DevMem: open("/dev/mem", O_RDWR)
    PhysMem->>DevMem: mmap(physical_offset=rcba, length)
    PhysMem-->>Chipset: PhysicalMemory instance
    
    Main->>Chipset: ReadGcsRegister()
    Chipset->>PhysMem: ReadUint32(GCS_OFFSET)
    PhysMem->>HW: Read from mapped memory
    HW-->>PhysMem: Register value
    PhysMem-->>Chipset: GCS register value
    Chipset-->>Main: GCS register value
    
    Main->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each block of BIOS
        Chipset->>PhysMem: WriteUint32(FADDR_OFFSET, address)
        PhysMem->>HW: Write to mapped memory
        Chipset->>PhysMem: WriteUint32(HSFC_OFFSET, command)
        PhysMem->>HW: Write to mapped memory
        
        Chipset->>PhysMem: ReadUint32(HSFS_OFFSET)
        PhysMem->>HW: Read from mapped memory
        HW-->>PhysMem: HSFS value
        PhysMem-->>Chipset: HSFS value
        
        Note over Chipset,HW: Poll until FDONE bit is set
        
        Chipset->>PhysMem: ReadUint32(FDATA_OFFSET + n)
        PhysMem->>HW: Read from mapped memory
        HW-->>PhysMem: FDATA value
        PhysMem-->>Chipset: FDATA value
        Chipset-->>Main: BIOS data block
    end
```

Sources: [pawn/physical_memory.h:26-52](), [pawn/physical_memory.cc:32-110]()

## Requirements and Limitations

### Root Access Requirement

Since the system accesses `/dev/mem`, it requires root privileges to operate. Without sufficient privileges, the `open()` call will fail, resulting in a `FailedPreconditionError`.

Sources: [pawn/physical_memory.cc:51-56]()

### Offset Boundary Safety

The class does not enforce boundary checking for offset parameters passed to read and write methods. As noted in the header file:

> Note: No attempt is made to restrict offset in any way. Accesses beyond physical_offset + length - 1 will result in SIGSEGV or worse.

Clients of this class must ensure they don't access memory beyond the mapped region.

Sources: [pawn/physical_memory.h:41-44]()

### Alignment Considerations

When using the read/write methods, proper alignment should be considered. For example, using `ReadUint32()` on an unaligned address might cause performance issues or, on some architectures, crashes.

## Integration with Other Subsystems

The Physical Memory Access system is primarily used by the Chipset abstraction layer to access hardware registers. The common pattern involves:

1. Identifying a physical address through PCI configuration space access
2. Creating a PhysicalMemory instance to map that region
3. Reading/writing to registers at specific offsets within that region

This pattern can be seen in the implementation of various chipset classes that map the Root Complex Base Address (RCBA) and access SPI flash controller registers.

Sources: [pawn/physical_memory.h:26-61]()

---

# Page: Supported Chipsets

# Supported Chipsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset_intel_6_series.cc](pawn/chipset_intel_6_series.cc)
- [pawn/chipset_intel_6_series.h](pawn/chipset_intel_6_series.h)
- [pawn/chipset_intel_7_series.h](pawn/chipset_intel_7_series.h)
- [pawn/chipset_intel_8_series.cc](pawn/chipset_intel_8_series.cc)
- [pawn/chipset_intel_8_series.h](pawn/chipset_intel_8_series.h)
- [pawn/chipset_intel_9_series.h](pawn/chipset_intel_9_series.h)
- [pawn/chipset_intel_ich10.h](pawn/chipset_intel_ich10.h)
- [pawn/chipset_intel_ich8.cc](pawn/chipset_intel_ich8.cc)
- [pawn/chipset_intel_ich8.h](pawn/chipset_intel_ich8.h)
- [pawn/chipset_intel_ich9.h](pawn/chipset_intel_ich9.h)

</details>



This page provides a comprehensive overview of Intel chipsets supported by the Pawn BIOS firmware extraction tool. It documents the chipset detection mechanism, specific implementation details for each chipset family, and how Pawn interfaces with these chipsets to extract BIOS firmware. For information about the general hardware abstraction layer that interacts with these chipsets, see [Hardware Abstraction Layer](#4.2).

## Chipset Support Hierarchy

Pawn implements support for Intel chipsets through a class inheritance hierarchy that mirrors the evolution of Intel's chipset families. Each class implements specific functionality required to interact with a particular chipset generation.

### Chipset Class Hierarchy Diagram

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class IntelIch9Chipset {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice()
    }

    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class Intel7SeriesChipset {
        +SupportsDevice()
    }

    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class Intel9SeriesChipset {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

Sources: [pawn/chipset_intel_ich8.h](), [pawn/chipset_intel_ich9.h](), [pawn/chipset_intel_ich10.h](), [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h]()

## Chipset Detection Process

Pawn detects supported chipsets by examining the PCI configuration space to identify the vendor ID (0x8086 for Intel) and specific device IDs associated with each chipset family. Each chipset class implements a static `SupportsDevice()` method that validates whether a given hardware ID is supported.

### Chipset Detection Flow

```mermaid
flowchart TD
    Start["PCI Device Detection"] --> ReadPCI["Read PCI Vendor/Device ID"]
    ReadPCI --> VendorCheck{"Vendor == 0x8086?"}
    VendorCheck -->|"No"| Unsupported["Unsupported Chipset"]
    VendorCheck -->|"Yes"| DeviceCheck["Check Device ID"]
    
    DeviceCheck --> ICH8Check{"IntelIch8Chipset\nSupportsDevice()"}
    ICH8Check -->|"Yes"| CreateICH8["Create IntelIch8Chipset"]
    ICH8Check -->|"No"| ICH9Check
    
    ICH9Check{"IntelIch9Chipset\nSupportsDevice()"}
    ICH9Check -->|"Yes"| CreateICH9["Create IntelIch9Chipset"]
    ICH9Check -->|"No"| ICH10Check
    
    ICH10Check{"IntelIch10Chipset\nSupportsDevice()"}
    ICH10Check -->|"Yes"| CreateICH10["Create IntelIch10Chipset"]
    ICH10Check -->|"No"| Series6Check
    
    Series6Check{"Intel6SeriesChipset\nSupportsDevice()"}
    Series6Check -->|"Yes"| Create6["Create Intel6SeriesChipset"]
    Series6Check -->|"No"| Series7Check
    
    Series7Check{"Intel7SeriesChipset\nSupportsDevice()"}
    Series7Check -->|"Yes"| Create7["Create Intel7SeriesChipset"]
    Series7Check -->|"No"| Series8Check
    
    Series8Check{"Intel8SeriesChipset\nSupportsDevice()"}
    Series8Check -->|"Yes"| Create8["Create Intel8SeriesChipset"]
    Series8Check -->|"No"| Series9Check
    
    Series9Check{"Intel9SeriesChipset\nSupportsDevice()"}
    Series9Check -->|"Yes"| Create9["Create Intel9SeriesChipset"]
    Series9Check -->|"No"| Unsupported
    
    CreateICH8 --> Success["Chipset Detected"]
    CreateICH9 --> Success
    CreateICH10 --> Success
    Create6 --> Success
    Create7 --> Success
    Create8 --> Success
    Create9 --> Success
```

Sources: [pawn/chipset_intel_ich8.h:53-61](), [pawn/chipset_intel_ich9.h:30-40](), [pawn/chipset_intel_ich10.h:28-37](), [pawn/chipset_intel_6_series.h:28-39](), [pawn/chipset_intel_7_series.h:28-41](), [pawn/chipset_intel_8_series.h:39-52](), [pawn/chipset_intel_9_series.h:43-49]()

## Supported Chipset Families

### ICH8 Chipsets

The Intel ICH8 (I/O Controller Hub 8) family is the earliest chipset generation supported by Pawn.

| Device ID | Description |
|-----------|-------------|
| 0x2810    | ICH8/ICH8R  |
| 0x2812    | ICH8DH      |
| 0x2814    | ICH8DO      |
| 0x2811    | ICH8M-E     |

Key implementation details:
- SPI BAR offset: 0x3020
- Reference documentation: Intel I/O Controller Hub 8 Family Datasheet (document number 313056-004)

Sources: [pawn/chipset_intel_ich8.h:53-61](), [pawn/chipset_intel_ich8.h:83-85]()

### ICH9 Chipsets

The Intel ICH9 (I/O Controller Hub 9) family succeeded the ICH8 chipsets.

| Device ID | Description |
|-----------|-------------|
| 0x2912    | ICH9DH      |
| 0x2914    | ICH9DO      |
| 0x2916    | ICH9R       |
| 0x2918    | ICH9        |
| 0x2917    | ICH9M-E     |
| 0x2919    | ICH9M       |

Key implementation details:
- SPI BAR offset: 0x3800 (changed from ICH8)
- Reference documentation: Intel I/O Controller Hub 9 Family Datasheet (document number 316972-004)

Sources: [pawn/chipset_intel_ich9.h:30-40](), [pawn/chipset_intel_ich9.h:47-49]()

### ICH10 Chipsets

The Intel ICH10 (I/O Controller Hub 10) family succeeded the ICH9 chipsets.

| Device ID | Description |
|-----------|-------------|
| 0x3A14    | ICH10DO     |
| 0x3A1A    | ICH10D      |
| 0x3A16    | ICH10R      |
| 0x3A18    | ICH10 (Consumer Base) |

Reference documentation: Intel I/O Controller Hub 10 Family Datasheet (document number 319973-003)

Sources: [pawn/chipset_intel_ich10.h:28-37]()

### 6 Series Chipsets

The Intel 6 Series chipsets (also known as Cougar Point) marked a shift from ICH to PCH (Platform Controller Hub) architecture.

| Device ID | Description |
|-----------|-------------|
| 0x1C44-0x1C5C | Various 6 Series chipsets |
| 0x1D40    | X79 Express |
| 0x1D41    | X79 Express (HP z240) |

Key implementation changes:
- Includes support for the SMM_BWP bit in the BIOS Control Register
- Direct mapping of BBS (Boot BIOS Straps) bits in the GCS register
- Reference documentation: Intel 6 Series / C200 Chipset Datasheet (document number 324645-006)

Sources: [pawn/chipset_intel_6_series.h:28-39](), [pawn/chipset_intel_6_series.cc:23-42]()

### 7 Series Chipsets

The Intel 7 Series chipsets (also known as Panther Point) succeeded the 6 Series family.

| Device ID | Description |
|-----------|-------------|
| 0x1E44    | Z77         |
| 0x1E46    | Z75         |
| 0x1E47    | Q77         |
| 0x1E48    | Q75         |
| 0x1E49    | B75         |
| 0x1E4A    | H77         |
| 0x1E53    | C216        |
| 0x1E55-0x1E5F | Various mobile chipsets (QM77, HM77, etc.) |

Reference documentation: Intel 7 Series / C216 Chipset Datasheet (document number 326776-003)

Sources: [pawn/chipset_intel_7_series.h:28-41]()

### 8 Series Chipsets

The Intel 8 Series chipsets (also known as Lynx Point) introduced support for both traditional PCH and processor-integrated I/O configurations.

| Device ID | Description |
|-----------|-------------|
| 0x8C41    | Mobile Engineering Sample |
| 0x8C42    | Desktop Engineering Sample |
| 0x8C44    | Z87         |
| 0x8C46    | Z85         |
| 0x8C49-0x8C5C | Various desktop chipsets (H87, Q87, etc.) |
| 0x9C41    | Integrated I/O Engineering Sample |
| 0x9C43    | QM87 Premium (HP EliteBook 840 G1) |
| 0x9C45    | Integrated I/O Base SKU |

Key implementation details:
- Introduces the `IsIntegratedIo()` method to detect processor-integrated chipsets
- Different Boot BIOS Straps interpretation for traditional vs. integrated variants
- Reference documentation: Intel 8 Series/C220 Series Chipset Datasheet (document number 328904-003) and Mobile 4th Generation Intel Core Processor Family I/O Datasheet (document number 329003)

Sources: [pawn/chipset_intel_8_series.h:32-52](), [pawn/chipset_intel_8_series.cc:23-38]()

### 9 Series Chipsets

The Intel 9 Series chipsets (also known as Wildcat Point) are the most recent chipset family supported by Pawn.

| Device ID | Description |
|-----------|-------------|
| 0x8CC2    | Full featured engineering sample |
| 0x8CC4    | Z97         |
| 0x8CC6    | H97         |
| 0x9CC1-0x9CC9 | Various integrated I/O variants (U-Processor and M-Processor) |

Reference documentation: Intel 9 Series Chipset Datasheet (document number 330550-001) and Mobile 5th Generation Intel Core Processor Family I/O Datasheet (document number 330837-003)

Sources: [pawn/chipset_intel_9_series.h:32-49]()

## Chipset Register Access Flow

Each chipset class implements methods to access hardware registers required for SPI flash operations. This diagram shows the sequence of register access operations performed by Pawn when extracting BIOS firmware.

```mermaid
sequenceDiagram
    participant Pawn as "PawnMain"
    participant Chipset as "Chipset Implementation"
    participant PCI as "PCI Access Layer"
    participant Memory as "Physical Memory Access"
    
    Pawn->>PCI: Detect chipset via PCI data
    Note over PCI: Read vendor/device ID
    PCI-->>Pawn: Return hardware ID
    
    Pawn->>Chipset: Create appropriate chipset object
    
    Pawn->>Chipset: ReadRcbaRegister()
    Chipset->>PCI: ReadConfigUint32(kRcbaRegister)
    PCI-->>Chipset: Return raw RCBA value
    Chipset-->>Pawn: Return parsed RCBA structure
    
    Pawn->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map physical memory at RCBA address
    
    Pawn->>Chipset: ReadGcsRegister()
    Chipset->>Memory: ReadUint32(kGcsRegister)
    Memory-->>Chipset: Return raw GCS value
    Chipset-->>Pawn: Return parsed GCS structure
    
    Pawn->>Chipset: ReadBfprRegister()
    Chipset->>Memory: ReadUint32(SpiBar(kBfprRegisterOffset))
    Memory-->>Chipset: Return BFPR value
    Chipset-->>Pawn: Return parsed BFPR structure
    
    Pawn->>Chipset: ReadHsfsRegister()
    Chipset->>Memory: ReadUint16(SpiBar(kHsfsRegisterOffset))
    Memory-->>Chipset: Return HSFS value
    
    Note over Pawn, Memory: SPI read sequence
    
    Pawn->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each flash block
        Chipset->>Memory: Program SPI registers
        Chipset->>Memory: Poll for completion
        Memory-->>Chipset: Return flash data
    end
    Chipset-->>Pawn: Return complete BIOS image
```

Sources: [pawn/chipset_intel_ich8.cc:24-162](), [pawn/chipset_intel_6_series.cc:23-42](), [pawn/chipset_intel_8_series.cc:23-38]()

## Key Chipset Implementation Differences

While all chipset implementations share a common interface through the abstract `Chipset` class, there are several important differences in their implementation:

### SPI Base Address Register (BAR) Locations

| Chipset Family | SPI BAR Offset | Implementation |
|----------------|----------------|----------------|
| ICH8           | 0x3020         | [pawn/chipset_intel_ich8.h:83-85]() |
| ICH9/ICH10 and later | 0x3800   | [pawn/chipset_intel_ich9.h:47-49]() |

### Boot BIOS Straps (BBS) Implementation

| Chipset Family | BBS Implementation | Source File |
|----------------|-------------------|-------------|
| ICH8           | Fixed mapping using array | [pawn/chipset_intel_ich8.cc:41-48]() |
| 6 Series       | Direct mapping from register bits | [pawn/chipset_intel_6_series.cc:35-42]() |
| 8/9 Series     | Different mappings for desktop vs. integrated I/O | [pawn/chipset_intel_8_series.cc:23-38]() |

### BIOS Control Register Structure

| Chipset Family | SMM_BWP Bit | Source File |
|----------------|-------------|-------------|
| ICH8/ICH9/ICH10 | Not present (reserved bit) | [pawn/chipset_intel_ich8.cc:24-34]() |
| 6 Series and later | Present (bit 5) | [pawn/chipset_intel_6_series.cc:23-33]() |

## Desktop vs. Integrated I/O Chipsets

Starting with the 8 Series, Intel's chipset architecture diverged into two variants:

1. **Traditional PCH** (Platform Controller Hub) chipsets - separate from the CPU
2. **Integrated I/O** chipsets - integrated within the CPU package

The main architectural differences that affect Pawn's implementation are:

1. **Device ID ranges**:
   - Traditional PCH: 0x8xxx range (e.g., 0x8C44 for Z87)
   - Integrated I/O: 0x9xxx range (e.g., 0x9C43 for QM87 Premium)

2. **Boot BIOS Straps (BBS) interpretation**:
   - Traditional PCH: Uses 2 bits (bits 10-11) in the GCS register
   - Integrated I/O: Uses only 1 bit (bit 10) in the GCS register

The `IsIntegratedIo()` method in the 8 and 9 Series chipset classes determines which variant is present and adjusts register access accordingly.

Sources: [pawn/chipset_intel_8_series.h:32-37](), [pawn/chipset_intel_8_series.cc:23-38](), [pawn/chipset_intel_9_series.h:32-41]()

## Summary

Pawn supports Intel chipsets spanning from the ICH8 family (circa 2006) to the 9 Series family (circa 2014-2015). The implementation uses a class hierarchy that models the evolutionary development of Intel chipsets, with each generation inheriting and extending the functionality of its predecessor.

For more detailed information about specific components:

- For details on the Chipset Interface, see [Chipset Interface](#4.2.1)
- For ICH-specific implementations, see [ICH Chipsets](#4.3.1)
- For Series chipset implementations, see [Series Chipsets](#4.3.2)
- For information about PCI access mechanisms, see [PCI Access](#4.2.2)

---

# Page: ICH Chipsets

# ICH Chipsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset_intel_6_series.h](pawn/chipset_intel_6_series.h)
- [pawn/chipset_intel_7_series.h](pawn/chipset_intel_7_series.h)
- [pawn/chipset_intel_9_series.h](pawn/chipset_intel_9_series.h)
- [pawn/chipset_intel_ich10.h](pawn/chipset_intel_ich10.h)
- [pawn/chipset_intel_ich8.cc](pawn/chipset_intel_ich8.cc)
- [pawn/chipset_intel_ich8.h](pawn/chipset_intel_ich8.h)
- [pawn/chipset_intel_ich9.h](pawn/chipset_intel_ich9.h)

</details>



This page documents the support for Intel ICH (I/O Controller Hub) chipsets in pawn, specifically covering the ICH8, ICH9, and ICH10 series. These chipsets are the earlier generations of Intel's southbridge controllers that provide access to the system's SPI flash memory where the BIOS firmware is stored. For information about newer Intel chipsets, see [Series Chipsets](#4.3.2).

## Overview of ICH Chipsets

The Intel ICH chipsets are I/O controller hubs that were commonly used in Intel-based systems from approximately 2007 to 2010. They provide the interface between the CPU and various I/O devices, including the SPI flash memory that stores the system's BIOS firmware.

In the pawn architecture, the ICH chipset classes provide the implementation for accessing and reading BIOS firmware from the SPI flash on systems equipped with these chipsets.

```mermaid
graph TD
    subgraph "ICH Chipset Support in Pawn"
        User["User"] --> |executes| Pawn["Pawn Tool"]
        Pawn --> ChipsetDetection["Chipset Detection"]
        ChipsetDetection --> |creates| ICHChipset["ICH Chipset Handler"]
        ICHChipset --> |reads registers| SPI["SPI Flash Controller"]
        SPI --> |extracts| BIOS["BIOS Firmware"]
        BIOS --> |written to| OutputFile["Output File"]
    end
```

Sources: [pawn/chipset_intel_ich8.h:1-96](), [pawn/chipset_intel_ich9.h:1-54](), [pawn/chipset_intel_ich10.h:1-46]()

## Supported Chipset Variants

Pawn supports three generations of ICH chipsets, each with multiple variants:

| Chipset | Supported Variants | Device IDs | Implementation Class |
|---------|-------------------|------------|---------------------|
| ICH8    | ICH8/ICH8R, ICH8DH, ICH8DO, ICH8M-E | 0x2810, 0x2812, 0x2814, 0x2811 | `IntelIch8Chipset` |
| ICH9    | ICH9DH, ICH9DO, ICH9R, ICH9, ICH9M-E, ICH9M | 0x2912, 0x2914, 0x2916, 0x2918, 0x2917, 0x2919 | `IntelIch9Chipset` |
| ICH10   | ICH10DO, ICH10D, ICH10R, ICH10 | 0x3A14, 0x3A1A, 0x3A16, 0x3A18 | `IntelIch10Chipset` |

Sources: [pawn/chipset_intel_ich8.h:53-61](), [pawn/chipset_intel_ich9.h:30-40](), [pawn/chipset_intel_ich10.h:28-37]()

## Class Hierarchy

The ICH chipset support in pawn is implemented using inheritance, reflecting the evolutionary nature of these chipsets. Each newer ICH chipset class inherits from the previous generation, overriding only the functionality that differs.

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +SupportsDevice(HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadHsfcRegister()
        +ReadFaddrRegister()
    }

    class IntelIch9Chipset {
        +SupportsDevice(HardwareId&)
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice(HardwareId&)
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
```

Sources: [pawn/chipset_intel_ich8.h:28-92](), [pawn/chipset_intel_ich9.h:28-50](), [pawn/chipset_intel_ich10.h:26-42]()

## Key Registers and Memory Regions

ICH chipsets use a set of registers to control access to the SPI flash memory. The following are the primary registers used by pawn for BIOS firmware extraction:

### PCI Configuration Space Registers

| Register | Offset | Purpose |
|----------|--------|---------|
| BIOS Control Register (BIOS_CNTL) | 0xDC | Controls access to the BIOS flash memory |
| Root Complex Base Address Register (RCBA) | 0xF0 | Points to the memory-mapped register space for the Root Complex |

Sources: [pawn/chipset_intel_ich8.h:31-35]()

### Memory Mapped Registers

| Register | Offset | Purpose |
|----------|--------|---------|
| General Control and Status (GCS) | 0x3410 | Contains Boot BIOS Straps indicating boot device |
| BIOS Flash Primary Region (BFPR) | SpiBar + 0x00 | Defines the primary BIOS region in flash |
| Hardware Sequencing Flash Status (HSFS) | SpiBar + 0x04 | Reports status of flash operations |
| Hardware Sequencing Flash Control (HSFC) | SpiBar + 0x06 | Controls flash operations |
| Flash Address (FADDR) | SpiBar + 0x08 | Address in flash memory to read/write |
| Flash Data (FDATA0-15) | SpiBar + 0x10 | Data read from flash memory |
| Flash Region Access Permissions (FRAP) | SpiBar + 0x50 | Access permissions to flash regions |
| Flash Region (FREG0-4) | SpiBar + 0x54 | Defines regions in flash memory |
| Protected Range (PR0-4) | SpiBar + 0x74 | Defines protected ranges in flash memory |

Sources: [pawn/chipset_intel_ich8.h:37-51](), [pawn/chipset_intel_ich8.cc:41-162]()

Note: The `SpiBar` base address differs between chipset generations:
- ICH8: 0x3020
- ICH9/ICH10: 0x3800

Sources: [pawn/chipset_intel_ich8.h:83-85](), [pawn/chipset_intel_ich9.h:47-49]()

## Register Access and SPI Flash Operations

The ICH chipset classes implement methods to read and write the various SPI controller registers. These operations are critical for accessing the BIOS firmware stored in SPI flash.

```mermaid
sequenceDiagram
    participant Pawn as "Pawn Main"
    participant Chipset as "ICH Chipset"
    participant Memory as "Physical Memory"
    participant SPI as "SPI Flash"
    
    Pawn->>Chipset: ReadRcbaRegister()
    Chipset->>Memory: Read PCI config space
    Memory-->>Chipset: RCBA value
    Chipset-->>Pawn: RCBA value
    
    Pawn->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem at RCBA
    
    Pawn->>Chipset: ReadGcsRegister()
    Chipset->>Memory: Read GCS register
    Memory-->>Chipset: GCS value
    Chipset-->>Pawn: Boot BIOS Straps info
    
    Note over Pawn,Chipset: Verify BIOS is in SPI flash
    
    Pawn->>Chipset: ReadBfprRegister()
    Chipset->>Memory: Read BFPR register
    Memory-->>Chipset: BFPR value
    Chipset-->>Pawn: BIOS flash primary region
    
    loop For each block of BIOS firmware
        Pawn->>Chipset: ReadSpiWithHardwareSequencing()
        Chipset->>Memory: Write FADDR register
        Chipset->>Memory: Write HSFC register
        
        Chipset->>Memory: Poll HSFS register
        Memory-->>Chipset: HSFS value
        
        Chipset->>Memory: Read FDATA registers
        Memory-->>Chipset: SPI flash data
        Chipset-->>Pawn: BIOS data block
    end
```

Sources: [pawn/chipset_intel_ich8.cc:24-162]()

## Hardware Sequencing Process

The ICH chipsets support a "hardware sequencing" method for reading the SPI flash. This process involves:

1. Setting up the flash memory address in the FADDR register
2. Configuring the Hardware Sequencing Flash Control (HSFC) register with:
   - The operation type (read)
   - The number of bytes to read
   - The "flash cycle go" bit to start the operation
3. Polling the Hardware Sequencing Flash Status (HSFS) register for operation completion
4. Reading the data from the FDATA registers
5. Repeating for each block of the BIOS firmware

This hardware sequencing approach is implemented in the `ReadSpiWithHardwareSequencing()` method inherited from the base `Chipset` class.

Sources: [pawn/chipset_intel_ich8.cc:52-74](), [pawn/chipset_intel_ich8.cc:92-101](), [pawn/chipset_intel_ich8.cc:114-124]()

## Register Decoding Example

As an example of how register values are decoded, the BIOS Control Register (BIOS_CNTL) is processed as follows:

```
auto bios_cntl = pci().ReadConfigUint8(kBiosCntlRegister);
return {
    0,                         // Reserved, SMM_BWP on PCH platforms.
    bits::Test<4>(bios_cntl),  // TSS
    static_cast<Chipset::SpiReadConfiguration>(bits::Value<3, 2>(bios_cntl)),  // SRC
    bits::Test<1>(bios_cntl),  // BLE
    bits::Test<0>(bios_cntl),  // BWE
};
```

This extracts individual bits and bit fields from the register value:
- TSS (Top Swap Status): Bit 4
- SRC (SPI Read Configuration): Bits 3:2
- BLE (BIOS Lock Enable): Bit 1
- BWE (BIOS Write Enable): Bit 0

Sources: [pawn/chipset_intel_ich8.cc:24-34]()

## Differences Between ICH Generations

While the ICH8, ICH9, and ICH10 chipsets share much functionality, there are some key differences:

1. **SPI Base Address**: 
   - ICH8: 0x3020
   - ICH9/ICH10: 0x3800

2. **Supported Device IDs**: Each generation supports a different set of device IDs.

3. **Register Layout**: The register layout is largely consistent across generations, but there may be subtle differences in how certain bits are interpreted.

The inheritance hierarchy in the code allows these differences to be isolated to the specific chipset classes, with common functionality shared through the parent classes.

Sources: [pawn/chipset_intel_ich8.h:83-85](), [pawn/chipset_intel_ich9.h:47-49]()

---

# Page: Series Chipsets

# Series Chipsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset_intel_6_series.cc](pawn/chipset_intel_6_series.cc)
- [pawn/chipset_intel_6_series.h](pawn/chipset_intel_6_series.h)
- [pawn/chipset_intel_7_series.h](pawn/chipset_intel_7_series.h)
- [pawn/chipset_intel_8_series.cc](pawn/chipset_intel_8_series.cc)
- [pawn/chipset_intel_8_series.h](pawn/chipset_intel_8_series.h)
- [pawn/chipset_intel_9_series.h](pawn/chipset_intel_9_series.h)
- [pawn/chipset_intel_ich10.h](pawn/chipset_intel_ich10.h)
- [pawn/chipset_intel_ich8.h](pawn/chipset_intel_ich8.h)
- [pawn/chipset_intel_ich9.h](pawn/chipset_intel_ich9.h)

</details>



This document provides detailed technical information about Intel's 6, 7, 8, and 9 Series chipsets as implemented in the pawn codebase. It covers the class hierarchy, supported devices, register interfaces, and implementation details specific to these modern Intel chipset families. For information about older Intel chipsets (ICH8, ICH9, ICH10), see [ICH Chipsets](#4.3.1).

## Class Hierarchy

The Series chipsets in pawn follow an inheritance pattern that reflects Intel's incremental architectural evolution, with each newer chipset class inheriting from its predecessor:

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +ReadBfprRegister()
    }
    
    class IntelIch8Chipset {
        +SpiBar(offset)
    }
    
    class IntelIch9Chipset {
        +SpiBar(offset)
    }
    
    class IntelIch10Chipset
    
    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
    }
    
    class Intel7SeriesChipset
    
    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +IsIntegratedIo()
    }
    
    class Intel9SeriesChipset {
        +IsIntegratedIo()
    }
    
    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

Sources: [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h]()

## Supported Device IDs

Each chipset class implements the static `SupportsDevice()` method to identify the specific Intel chipset models it supports:

```mermaid
graph TD
    subgraph "Series Chipsets Support"
        Intel6["Intel6SeriesChipset"] --> |supports| ID6["Device IDs:<br/>1C44-1C56, 1C5C,<br/>1D40, 1D41 (X79)"]
        Intel7["Intel7SeriesChipset"] --> |supports| ID7["Device IDs:<br/>1E44-1E4A (Desktop),<br/>1E53-1E5F (Mobile)"]
        Intel8["Intel8SeriesChipset"] --> |supports| ID8["Device IDs:<br/>8C41-8C56, 8C5C (Desktop),<br/>9C41-9C4F (Mobile/Integrated)"]
        Intel9["Intel9SeriesChipset"] --> |supports| ID9["Device IDs:<br/>8CC2-8CC6 (Desktop),<br/>9CC1-9CC9 (Mobile/Integrated)"]
    end
```

Sources: [pawn/chipset_intel_6_series.h:28-39](), [pawn/chipset_intel_7_series.h:28-41](), [pawn/chipset_intel_8_series.h:39-52](), [pawn/chipset_intel_9_series.h:43-49]()

## Intel 6 Series Chipset

The Intel 6 Series chipset represents Intel's move to a more integrated platform design. This implementation inherits from the ICH10 chipset but overrides key register access methods.

Key features:
- Supports various 6 Series models including Z68, P67, H67, and X79 Express
- Redefines the BIOS Control and GCS register access methods
- Aligns with Intel's May 2011 datasheet (document number 324645-006)

### BIOS Control Register

```c
Chipset::BiosCntl Intel6SeriesChipset::ReadBiosCntlRegister() {
  auto bios_cntl = pci().ReadConfigUint8(kBiosCntlRegister);
  return {
      bits::Test<5>(bios_cntl),  // SMM_BWP
      bits::Test<4>(bios_cntl),  // TSS
      static_cast<Chipset::SpiReadConfiguration>(bits::Value<3, 2>(
          bios_cntl)),           // SRC, these bits map directly for 6 Series
      bits::Test<1>(bios_cntl),  // BLE
      bits::Test<0>(bios_cntl),  // BWE
  };
}
```

Sources: [pawn/chipset_intel_6_series.cc:23-33](), [pawn/chipset_intel_6_series.h:45-46]()

### General Control and Status (GCS) Register

```c
Chipset::Gcs Intel6SeriesChipset::ReadGcsRegister() {
  auto gcs = rcrb_mem()->ReadUint32(kGcsRegister);
  return {
      static_cast<Chipset::BootBiosStraps>(
          bits::Value<11, 10>(gcs)),  // BBS, 6-Series, these bits map directly.
      bits::Test<0>(gcs),             // BILD
  };
}
```

Sources: [pawn/chipset_intel_6_series.cc:35-42](), [pawn/chipset_intel_6_series.h:46]()

## Intel 7 Series Chipset

The Intel 7 Series chipset represents an evolutionary update to the 6 Series. In the pawn implementation, it inherits all functionality from the 6 Series chipset without overriding any methods.

Key features:
- Supports Z77, Z75, H77, Q77, Q75, B75 (desktop models)
- Supports QM77, QS77, HM77, HM76, HM75, HM70, UM77, NM70 (mobile models)
- Based on Intel 7 Series / C216 Chipset Datasheet (document number 326776-003)

Sources: [pawn/chipset_intel_7_series.h:28-46]()

## Intel 8 Series Chipset

The Intel 8 Series chipset introduced support for Integrated I/O on processor packages, requiring special handling for various register layouts.

### Integrated I/O Detection

The 8 Series chipset implementation adds methods to detect and handle integrated I/O variations:

```c
static constexpr bool IsIntegratedIo(uint16_t device) {
  // Device ids were taken from the mobile datasheet, page 63.
  return (device == 0x9C41 /* Engineering Sample */ ||
          device == 0x9C43 /* QM87 Premium (i.e. HP EliteBook 840 G1) */ ||
          device == 0x9C45 /* Base SKU */);
}
```

This is used by the overridden `ReadGcsRegister()` method to handle different register layouts:

```mermaid
flowchart TD
    Start["ReadGcsRegister()"] --> ReadGcs["Read GCS register from RCRB"]
    ReadGcs --> CheckIntegrated{"IsIntegratedIo()?"}
    CheckIntegrated -->|"Yes (Mobile)"| Integrated["Use 1-bit BBS mapping<br/>from bit 10 only"]
    CheckIntegrated -->|"No (Desktop)"| Desktop["Use 2-bit BBS mapping<br/>from bits 10-11"]
    Integrated --> ReturnGcs["Return GCS structure"]
    Desktop --> ReturnGcs
```

Sources: [pawn/chipset_intel_8_series.h:32-37](), [pawn/chipset_intel_8_series.h:60-62](), [pawn/chipset_intel_8_series.cc:23-38]()

### Boot BIOS Straps (BBS) Handling

The 8 Series implementation contains special handling for Boot BIOS Straps (BBS) interpretation based on whether the chipset is integrated or discrete:

```c
Chipset::Gcs Intel8SeriesChipset::ReadGcsRegister() {
  auto gcs = rcrb_mem()->ReadUint32(kGcsRegister);
  constexpr Chipset::BootBiosStraps kBootBiosStraps[] = {
      Chipset::kBbsLpc, Chipset::kBbsReserved, Chipset::kBbsReserved,
      Chipset::kBbsSpi};
  constexpr Chipset::BootBiosStraps kIntegratedIoBootBiosStrap[] = {
      Chipset::kBbsSpi, Chipset::kBbsLpc};
  return {
      // Integrated on-processor chipsets only use 1-bit for BBS.
      IsIntegratedIo()
          ? kIntegratedIoBootBiosStrap[bits::Value<10>(
                gcs)] /* See Mobile p. 351 */
          : kBootBiosStraps[bits::Value<11, 10>(gcs)] /* See p. 358 */,
      bits::Test<0>(gcs),  // BILD
  };
}
```

Sources: [pawn/chipset_intel_8_series.cc:23-38]()

## Intel 9 Series Chipset

The Intel 9 Series chipset continues the evolution with additional integrated I/O variants. In the pawn implementation, it inherits from the 8 Series chipset and extends the `IsIntegratedIo()` method to support 9 Series device IDs.

Key features:
- Supports Z97, H97, and engineering samples (desktop models)
- Supports various U-Processor and M-Processor integrated variants
- Based on Intel 9 Series Chipset Datasheet (document number 330550-001)

### Extended Integrated I/O Detection

```c
static constexpr bool IsIntegratedIo(uint16_t device) {
  // Device ids were taken from the mobile datasheet, page 63.
  return (device == 0x9CC1 /* Engineering Sample, U-Processor */ ||
          device == 0x9CC2 /* Engineering Sample, U-Processor */ ||
          device == 0x9CC3 /* Premium SKU, U-Processor */ ||
          device == 0x9CC5 /* Base SKU, U-Processor */ ||
          device == 0x9CC6 /* Engineering Sample, M-Processor */ ||
          device == 0x9CC7 /* Premium SKU, M-Processor */ ||
          device == 0x9CC9 /* Base SKU, M-Processor */);
}
```

Sources: [pawn/chipset_intel_9_series.h:32-41](), [pawn/chipset_intel_9_series.h:56-60]()

## Series Chipset Implementation Patterns

The Series chipsets follow several implementation patterns in the pawn codebase:

1. **Incremental Inheritance**: Each chipset builds upon its predecessor, overriding only the methods that need modification
2. **Static Device Detection**: Each chipset class provides a static `SupportsDevice()` method to identify supported hardware
3. **Register Access Abstraction**: Methods like `ReadBiosCntlRegister()` and `ReadGcsRegister()` abstract register access details
4. **Specialized Handling**: Later chipsets implement special cases for integrated I/O variants

```mermaid
graph TD
    subgraph "BIOS Firmware Extraction Flow"
        Detect["Detect Chipset<br/>via PCI vendor/device ID"] --> Create["Create appropriate<br/>chipset instance"]
        Create --> ReadRegs["Read chipset registers<br/>BIOS_CNTL, RCBA, GCS"]
        ReadRegs --> CheckBBS["Check Boot BIOS Straps<br/>in GCS register"]
        CheckBBS --> CheckSPI["Verify BIOS is in SPI"]
        CheckSPI --> Extract["Extract firmware using<br/>Hardware Sequencing"]
    end

    subgraph "Register Access Patterns"
        Intel6Regs["Intel6SeriesChipset<br/>ReadBiosCntlRegister()<br/>ReadGcsRegister()"] --> Intel7Regs["Intel7SeriesChipset<br/>(inherits register access)"]
        Intel7Regs --> Intel8Regs["Intel8SeriesChipset<br/>ReadGcsRegister()<br/>(specialized for integrated IO)"]
        Intel8Regs --> Intel9Regs["Intel9SeriesChipset<br/>(inherits register access)"]
    end
```

Sources: [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc](), [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h]()

## Register Layout Differences

Series chipsets show some key differences in register layouts and interpretations:

| Register | 6/7 Series | 8 Series (Desktop) | 8/9 Series (Integrated) |
|----------|------------|--------------------|-----------------------|
| GCS (Boot BIOS Straps) | Bits 11-10 | Bits 11-10 | Bit 10 only |
| BIOS Control | Standard layout | Standard layout | Standard layout |
| SPI BAR offset | Same as ICH9/10 | Same as ICH9/10 | Same as ICH9/10 |

Sources: [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc]()

## Summary

The Intel Series chipsets (6, 7, 8, and 9 Series) form a natural evolution in the pawn codebase's chipset support, building upon the older ICH chipsets. The implementation leverages inheritance to minimize code duplication while handling special cases for newer integrated variants. The class hierarchy and method overrides reflect Intel's architectural changes across chipset generations, particularly the shift toward integrated I/O controllers within the processor package in later generations.

Sources: [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h](), [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/bits.h](pawn/bits.h)
- [pawn/bits_test.cc](pawn/bits_test.cc)
- [pawn/chipset.h](pawn/chipset.h)

</details>



This guide provides essential information for developers who want to contribute to or extend the Pawn BIOS firmware extraction tool. It covers the codebase structure, key abstractions, and how to implement new features such as support for additional chipsets.

For a high-level overview of Pawn's architecture, refer to the [Architecture](#4) page. If you need information on building and installing Pawn, see the [Building and Installation](#2) guide.

## Codebase Organization

Pawn is organized into distinct libraries, each with a specific responsibility in the firmware extraction process. Understanding this modular structure is essential for working with the codebase.

### Library Structure

```mermaid
graph TD
    subgraph "Library Organization"
        pawn_base["pawn_base"]
        pawn_bits["pawn_bits"]
        pawn_memory["pawn_memory"]
        pawn_pci["pawn_pci"]
        pawn_chipsets["pawn_chipsets"]
        pawn_executable["pawn (executable)"]
        
        pawn_bits --> pawn_base
        pawn_memory --> pawn_base
        pawn_pci --> pawn_base
        pawn_pci --> pawn_bits
        
        pawn_chipsets --> pawn_base
        pawn_chipsets --> pawn_bits
        pawn_chipsets --> pawn_memory
        pawn_chipsets --> pawn_pci
        
        pawn_executable --> pawn_chipsets
        pawn_executable --> pawn_memory
        pawn_executable --> pawn_pci
    end
```

Sources: [pawn/CMakeLists.txt:17-101]()

The diagram shows the dependency relationships between Pawn's libraries:

| Library | Purpose | Key Files |
|---------|---------|-----------|
| pawn_base | Common utilities and base functionality | - |
| pawn_bits | Bit manipulation utilities | bits.h |
| pawn_memory | Physical memory access | physical_memory.h, physical_memory.cc |
| pawn_pci | PCI configuration space access | pci.h, pci.cc |
| pawn_chipsets | Chipset abstraction and implementations | chipset.h, chipset_*.h, chipset_*.cc |
| pawn (executable) | Main application entry point | pawn.cc |

## Core Abstractions

### Chipset Abstraction

The `Chipset` class provides a unified interface for interacting with different Intel chipsets. This abstraction is the core of Pawn's extensibility, allowing support for new chipsets to be added without changing the main extraction logic.

```mermaid
classDiagram
    class "Chipset" {
        <<abstract>>
        +static Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadSpiWithHardwareSequencing()
        #SpiBar(int) virtual
    }
    
    class "IntelIch8Chipset" {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
    }
    
    class "IntelIch9Chipset" {
        +SupportsDevice()
    }
    
    class "Other Chipsets" {
        +Implementation specific methods
    }
    
    Chipset <|-- "IntelIch8Chipset"
    "IntelIch8Chipset" <|-- "IntelIch9Chipset"
    "IntelIch9Chipset" <|-- "Other Chipsets"
```

Sources: [pawn/chipset.h:15-275]()

The `Chipset` class exposes methods for:
- Reading and writing hardware registers
- Mapping memory regions
- Extracting SPI flash content
- Handling chipset-specific behaviors

Each chipset implementation inherits from the base `Chipset` class and adds specific functionality based on the chipset's features and register layouts.

### Hardware Register Access Pattern

```mermaid
sequenceDiagram
    participant "Main Code" as main
    participant "Chipset" as chipset
    participant "PCI" as pci
    participant "Physical Memory" as mem
    
    main->>chipset: Create(pci, &hwId)
    chipset->>pci: Check device ID
    pci-->>chipset: Device information
    
    main->>chipset: ReadRcbaRegister()
    chipset->>pci: Read from PCI config space
    pci-->>chipset: RCBA value
    
    main->>chipset: MapRootComplex(rcba)
    chipset->>mem: Create(physical_offset, length)
    mem-->>chipset: Memory mapping handle
    
    main->>chipset: ReadGcsRegister()
    chipset->>mem: ReadUint32(offset)
    mem-->>chipset: Register value
    chipset-->>main: Parsed struct
```

Sources: [pawn/chipset.h:196-248]()

## Working with Hardware Registers and Bits

### Bit Manipulation Utilities

Pawn provides template-based bit manipulation utilities in `bits.h` that are safer and more readable than traditional macro-based approaches. These utilities are used throughout the codebase to handle hardware registers.

```mermaid
graph TD
    subgraph "bits Namespace Functions"
        raw["Raw<MSB, LSB>()
        Extract raw bit pattern"]
        value["Value<MSB, LSB>()
        Extract shifted bit value"]
        test["Test<BIT>()
        Test if bit is set"]
        set["Set<MSB, LSB>()
        Construct bit pattern"]
    end
    
    register["Hardware Register (uint32_t)"] --> |"Extract fields"| raw
    register --> |"Get field value"| value
    register --> |"Check flag"| test
    
    fieldValue["Field Value"] --> |"Create register value"| set
    set --> updatedRegister["Updated Register Value"]
```

Sources: [pawn/bits.h:15-71](), [pawn/bits_test.cc:1-32]()

The bit manipulation utilities include:

| Function | Purpose | Example |
|----------|---------|---------|
| `Raw<MSB, LSB>()` | Extract the raw (unshifted) bit pattern | `bits::Raw<15>(0xFFFF) == 0x8000` |
| `Value<MSB, LSB>()` | Extract shifted bit value | `bits::Value<6, 2>(0xFF) == 0x1F` |
| `Test<BIT>()` | Test if specific bit is set | `bits::Test<15>(0xFFFF) == true` |
| `Set<MSB, LSB>()` | Construct a bit pattern | `bits::Set<6, 2>(0x1F) == 0x7C` |

These utilities make the code more readable when working with hardware registers. For example, instead of writing:

```
uint32_t value = (register_value >> 2) & 0x1F;  // Extract bits 6:2
```

You can write:

```
uint32_t value = bits::Value<6, 2>(register_value);
```

## Adding Support for New Chipsets

To add support for a new Intel chipset, follow these steps:

1. Create a new chipset implementation class that inherits from the appropriate base class
2. Implement the required virtual methods
3. Update the factory method in `chipset.cc` to detect and instantiate your new chipset

### Chipset Implementation Pattern

```mermaid
flowchart TD
    subgraph "Adding New Chipset Support"
        start["Identify chipset PCI IDs"]
        create["Create new chipset_*.h/cc files"]
        inherit["Inherit from closest existing chipset"]
        implement["Implement virtual methods"]
        factory["Update Chipset::Create factory method"]
        test["Test with actual hardware"]
    end
    
    start --> create --> inherit --> implement --> factory --> test
```

Sources: [pawn/chipset.h:50-271](), [pawn/CMakeLists.txt:58-82]()

When implementing a new chipset, you'll need to:

1. Define register layouts specific to your chipset
2. Implement methods to read/write those registers
3. Handle any quirks or special behaviors

### Key Methods to Implement

When adding a new chipset class, you'll need to implement these key methods:

| Method | Purpose |
|--------|---------|
| `SupportsDevice()` | Determine if this chipset implementation supports the detected hardware |
| `SpiBar()` | Return the SPI BAR offset for your chipset |
| `ReadXxxRegister()` | Implement register-specific read methods |
| `WriteXxxRegister()` | Implement register-specific write methods |

## Testing Chipset Implementations

Testing your chipset implementation is critical. Pawn uses GoogleTest for unit testing, but testing chipset implementations often requires actual hardware.

```mermaid
flowchart TD
    subgraph "Testing Strategy"
        unit["Unit tests
        For bit manipulation"]
        
        hardware["Hardware testing
        With actual chipsets"]
        
        simulation["Optional: Register simulation
        For basic testing"]
    end
    
    unit --> integration["Integration testing"]
    simulation --> integration
    integration --> hardware
```

Sources: [pawn/bits_test.cc:1-32](), [pawn/CMakeLists.txt:25-34]()

## BIOS Extraction Flow

Understanding the full extraction flow is essential when extending Pawn:

```mermaid
sequenceDiagram
    participant "Pawn Main" as main
    participant "Chipset" as chipset
    participant "Hardware" as hw
    
    main->>chipset: Create()
    main->>chipset: ReadRcbaRegister()
    main->>chipset: MapRootComplex()
    main->>chipset: ReadGcsRegister()
    
    Note over main,chipset: Verify BIOS is in SPI flash
    
    main->>chipset: Read SPI registers (HSFS, BFPR, etc.)
    
    main->>chipset: ReadSpiWithHardwareSequencing()
    
    loop For each block
        chipset->>hw: Set up registers (FADDR, HSFC)
        chipset->>hw: Initiate read
        chipset->>hw: Poll for completion
        hw-->>chipset: Flash data
        chipset-->>main: Block data
        main->>main: Write to output file
    end
```

Sources: [pawn/chipset.h:229-243]()

## Contribution Guidelines

When contributing to Pawn:

1. Follow the existing code style
2. Add appropriate comments, especially for hardware-specific behavior
3. Add tests where possible
4. Document register layouts and behaviors based on Intel datasheets
5. Be explicit about which chipsets your code supports

### Handling Hardware-Specific Register Layouts

Always reference the appropriate Intel datasheets when implementing register access code:

| Chipset Family | Example Datasheet |
|----------------|-------------------|
| ICH8/9/10 | "Intel I/O Controller Hub 9 (ICH9) Family Datasheet" |
| 6/7 Series | "Intel 7 Series Chipset Family Platform Controller Hub (PCH)" |
| 8/9 Series | "Intel 8 Series/C220 Series Chipset Family Platform Controller Hub (PCH)" |

## Debugging Techniques

When debugging chipset interactions:

1. Use the `--verbose` flag to enable detailed logging
2. Check hardware datasheets for register behaviors
3. Compare with known-working chipsets for similar behavior
4. Use binary tools to verify extracted firmware images

Remember that working with hardware registers requires careful attention to detail, as incorrect access patterns can cause system instability.

---

# Page: Bit Manipulation Utilities

# Bit Manipulation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/bits.h](pawn/bits.h)
- [pawn/bits_test.cc](pawn/bits_test.cc)

</details>



## Purpose and Overview

The Bit Manipulation Utilities module provides a set of template functions for manipulating bits in hardware registers. These utilities are fundamental for the Pawn tool's interaction with hardware components, allowing for precise control over register operations when extracting BIOS firmware. Unlike traditional C/C++ bit manipulation which often relies on macros, Pawn implements these utilities as `constexpr` templates for improved type safety, compile-time evaluation, and self-documenting code.

These utilities are specifically designed for little-endian systems, with zero-based bit offsets, making them suitable for Intel chipset register manipulation. For hardware abstraction layer and chipset-specific implementation details, see [Hardware Abstraction Layer](#4.2).

Sources: [pawn/bits.h:15-19]()

## Core Utilities

The Bit Manipulation module provides four primary template functions, each designed to handle specific bit manipulation tasks:

| Function | Purpose | Example Usage |
|----------|---------|--------------|
| `Raw<kMsb, kLsb>` | Extracts the unshifted bit pattern between specified bits | Reading specific flag bits from a register |
| `Value<kMsb, kLsb>` | Extracts and right-shifts a bit pattern to get its value | Converting bit fields to usable numeric values |
| `Test<kTest>` | Tests whether a specific bit is set | Checking status flags |
| `Set<kMsb, kLsb>` | Constructs a new value with bits set in specific positions | Preparing values to write to hardware registers |

Sources: [pawn/bits.h:27-69]()

## Core Functions Visualization

```mermaid
graph TD
    subgraph "Bit Manipulation Functions"
        Raw["Raw&lt;MSB, LSB&gt;(bits)"] --> |"Extract raw bit pattern"| A[("Unshifted bits from\npositions LSB to MSB")]
        Value["Value&lt;MSB, LSB&gt;(bits)"] --> |"Extract and shift"| B[("Value contained in\nbit positions LSB to MSB")]
        Test["Test&lt;POS&gt;(bits)"] --> |"Check if bit is set"| C[("Boolean result:\ntrue if bit POS is 1")]
        Set["Set&lt;MSB, LSB&gt;(value)"] --> |"Position bits"| D[("New value with bits\npositioned from LSB to MSB")]
    end
```

Sources: [pawn/bits.h:27-69](), [pawn/bits_test.cc:12-29]()

## Bit Position Notation

The utilities use a consistent bit position notation where:
- Bit positions are zero-based (rightmost bit is position 0)
- MSB (Most Significant Bit) and LSB (Least Significant Bit) define a range of bits
- When a single bit is targeted, MSB and LSB are the same value

```mermaid
graph LR
    subgraph "16-bit Register Representation"
        direction LR
        B15["Bit 15"] --- B14["Bit 14"] --- B13["..."] --- B2["Bit 2"] --- B1["Bit 1"] --- B0["Bit 0"]
    end
    
    subgraph "Bit Range Examples"
        direction TB
        Example1["Raw&lt;15&gt;(0xFFFF)"] --> |"Targets bit 15 only"| R1["0x8000"]
        Example2["Raw&lt;6,2&gt;(0xFF)"] --> |"Targets bits 2-6"| R2["0x7C"]
        Example3["Value&lt;6,2&gt;(0xFF)"] --> |"Value in bits 2-6"| R3["0x1F"]
    end
```

Sources: [pawn/bits.h:27-49]()

## Detailed Function Descriptions

### Raw Bit Pattern Extraction

The `Raw` template function extracts the unshifted bit pattern between specified positions:

```cpp
template <int kMsb, int kLsb = kMsb, typename IntT>
constexpr IntT Raw(IntT bits);
```

This function maintains the original position of the bits in the result, making it useful when you need to preserve bit positions for further operations.

Example:
- `bits::Raw<15>(0xFFFF)` returns `0x8000` (bit 15 only)
- `bits::Raw<6, 2>(0xFF)` returns `0x7C` (bits 2-6)

Sources: [pawn/bits.h:27-37](), [pawn/bits_test.cc:12-15]()

### Value Extraction

The `Value` template function extracts and right-shifts a bit pattern to its value:

```cpp
template <int kMsb, int kLsb = kMsb, typename IntT>
constexpr IntT Value(IntT bits);
```

This function is equivalent to right-shifting `Raw<kMsb, kLsb>(bits)` by `kLsb` positions, making it useful for extracting multi-bit values from registers.

Example:
- `bits::Value<15>(0xFFFF)` returns `1` (bit 15 is set)
- `bits::Value<6, 2>(0xFF)` returns `0x1F` (bits 2-6 shifted right by 2)

Sources: [pawn/bits.h:39-49](), [pawn/bits_test.cc:17-20]()

### Bit Testing

The `Test` template function checks whether a specific bit is set:

```cpp
template <int kTest, typename IntT>
constexpr bool Test(IntT bits);
```

This function returns a boolean result, making it ideal for checking flag bits.

Example:
- `bits::Test<15>(0xFFFF)` returns `true` (bit 15 is set)

Sources: [pawn/bits.h:51-56](), [pawn/bits_test.cc:22-24]()

### Bit Setting

The `Set` template function constructs a new value with bits positioned at specified locations:

```cpp
template <int kMsb, int kLsb = kMsb, typename IntT, typename OutT = decltype(1u << kMsb)>
constexpr OutT Set(IntT value);
```

This function is particularly useful for preparing values to write into hardware registers.

Example:
- `bits::Set<15>(1)` returns `0x8000` (1 at bit position 15)
- `bits::Set<6, 2>(0x1F)` returns `0x7C` (0x1F shifted left by 2)

Sources: [pawn/bits.h:58-69](), [pawn/bits_test.cc:26-29]()

## Integration With Hardware Access

The bit manipulation utilities are critical components that bridge software abstractions with hardware registers. The following diagram illustrates how these utilities fit into the Pawn system's register access mechanism:

```mermaid
flowchart TD
    HardwareReg["Hardware Register\n(PCI/SPI/MMIO)"] <--> |"Read/Write operations"| PhysicalAccess["Physical Access Layer\n(Memory/PCI classes)"]
    
    subgraph "Chipset Access Layer"
        PhysicalAccess <--> |"Raw register values"| ChipsetImplementation["Chipset Implementation\n(e.g., IntelIch9Chipset)"]
    end
    
    subgraph "Register Processing"
        ChipsetImplementation <--> |"Register processing"| BitFunctions["Bit Manipulation Functions\n(Raw, Value, Test, Set)"]
    end
    
    subgraph "Application Layer"
        BitFunctions <--> |"Processed values"| Firmware["Firmware Extraction Logic"]
    end
```

Sources: [pawn/bits.h:15-19]()

## Usage Patterns

### Reading Hardware Registers

When reading from hardware registers, the typical pattern is:

1. Read the raw register value using memory-mapped I/O or PCI configuration space access
2. Extract specific fields using `Raw` or `Value` templates
3. Test flag bits using the `Test` template

Example pattern for reading a configuration register:
```cpp
// Read BIOS control register through PCI
uint32_t bios_cntl = pci_.ReadConfig32(kBiosCntlRegister);

// Extract write enable bit
bool write_enabled = bits::Test<0>(bios_cntl);

// Extract lock bit
bool locked = bits::Test<1>(bios_cntl);

// Extract prefix type (bits 2-3)
uint8_t prefix_type = bits::Value<3, 2>(bios_cntl);
```

### Writing Hardware Registers

When writing to hardware registers, the typical pattern is:

1. Read the current register value (for read-modify-write operations)
2. Modify specific fields using `Set` and bitwise operations
3. Write the new value back to the register

Example pattern for updating a control register:
```cpp
// Read current register value
uint32_t control_reg = memory_->ReadUint32(register_offset);

// Clear existing bits in positions 4-6
uint32_t masked_reg = control_reg & ~bits::Raw<6, 4>(0xFFFFFFFF);

// Set new value in positions 4-6
uint32_t new_value = masked_reg | bits::Set<6, 4>(mode);

// Write back to register
memory_->WriteUint32(register_offset, new_value);
```

## Type Safety and Performance

The bit manipulation utilities offer several advantages over traditional macro-based approaches:

1. **Type Safety**: Templates enforce compile-time type checking
2. **Compile-Time Evaluation**: `constexpr` enables compile-time evaluation where possible
3. **Self-Documenting**: Template parameters clearly identify the bits being manipulated
4. **No Macro Side-Effects**: Avoids common macro-related issues like multiple evaluation

These characteristics are particularly important when interacting with hardware registers, where precision is critical.

Sources: [pawn/bits.h:15-19]()

## Related Components

The bit manipulation utilities are primarily used by the chipset abstraction layer to interpret and modify hardware registers. For more information about:

- How these utilities interact with PCI configuration space, see [PCI Access](#4.2.2)
- How physical memory mapping is used with these utilities, see [Physical Memory Access](#4.2.3)
- Chipset-specific register definitions, see [Chipset Interface](#4.2.1)