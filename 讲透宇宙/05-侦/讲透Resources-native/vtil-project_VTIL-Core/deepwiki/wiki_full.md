# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



VTIL-Core is the foundational framework for the Virtual-machine Translation Intermediate Language (VTIL) Project, an optimizing compiler designed specifically for binary de-obfuscation and de-virtualization. This document provides a comprehensive overview of the core architecture, components, and design principles that underpin the VTIL ecosystem.

Unlike traditional optimizing compilers such as LLVM, VTIL maintains a versatile intermediate representation that preserves native ISA concepts including physical registers, stack semantics, and non-SSA architecture. This design enables seamless lifting from any architecture, including stack machines, while supporting direct emission of native instructions within the IL stream.

For detailed information about specific subsystems, see [Getting Started](#2) for build instructions, [Core Architecture](#3) for IR fundamentals, [Symbolic Execution System](#4) for analysis capabilities, and [Compiler Framework](#6) for optimization components.

## High-Level Architecture

VTIL-Core is organized into four primary layers that build upon each other to provide a complete binary analysis and optimization framework:

```mermaid
graph TB
    subgraph "VTIL-Core Framework"
        subgraph "Foundation Layer"
            COMMON["VTIL-Common<br/>• Cross-platform utilities<br/>• Math & bitwise operations<br/>• I/O and formatting<br/>• Memory management"]
        end
        
        subgraph "Core Architecture Layer"
            ARCH["VTIL-Architecture<br/>• basic_block<br/>• instruction<br/>• routine<br/>• register_desc"]
            SYMEX["VTIL-SymEx<br/>• Symbolic expressions<br/>• Expression simplification<br/>• Directive system"]
        end
        
        subgraph "Optimization Layer"
            COMPILER["VTIL-Compiler<br/>• Optimization passes<br/>• Branch correction<br/>• Dead code elimination<br/>• Virtual machine interface"]
        end
        
        subgraph "External Dependencies"
            CAPSTONE["Capstone<br/>Disassembly Engine"]
            KEYSTONE["Keystone<br/>Assembly Engine"]
        end
    end
    
    COMMON --> ARCH
    COMMON --> SYMEX
    ARCH --> COMPILER
    SYMEX --> COMPILER
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    
    style COMMON fill:#f9f9f9
    style ARCH fill:#f9f9f9
    style SYMEX fill:#f9f9f9
    style COMPILER fill:#f9f9f9
```

**Sources:** [CMakeLists.txt:22-34](), [VTIL-Common/VTIL-Common.vcxproj:79-94](), [README.md:28-34]()

## Core Components

### VTIL-Common: Foundation Services

The foundation layer provides essential cross-platform utilities and services required by all other components. Key capabilities include:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Architecture Support** | Cross-platform CPU architecture abstractions | `arch/amd64/`, `arch/x86/`, `arch/arm64/` |
| **Mathematical Operations** | Bitwise operations and symbolic math | `math/bitwise.hpp`, `math/operators.hpp` |
| **Memory Management** | Copy-on-write and object pooling | `util/copy_on_write.hpp`, `util/object_pool.hpp` |
| **I/O and Formatting** | Logging, string formatting, file operations | `io/logger.hpp`, `io/formatting.hpp` |
| **Utility Classes** | Container helpers, type traits, threading | `util/range.hpp`, `util/hashable.hpp` |

**Sources:** [VTIL-Common/VTIL-Common.vcxproj:227-289](), [VTIL-Common/includes/vtil/utility:1-32]()

### VTIL-Architecture: Intermediate Representation

The core IR layer defines the fundamental data structures and instruction set for VTIL programs:

```mermaid
graph LR
    subgraph "Control Flow Graph"
        ROUTINE["routine<br/>• Architecture ID<br/>• Entry point<br/>• Path cache"]
        BB1["basic_block<br/>VIP: 0x1000"]
        BB2["basic_block<br/>VIP: 0x2000"]
        BB3["basic_block<br/>VIP: 0x3000"]
    end
    
    subgraph "Instruction Components"
        INST["instruction<br/>• instruction_desc*<br/>• operands vector<br/>• VIP address"]
        IDESC["instruction_desc<br/>• Name & properties<br/>• Operand types<br/>• Memory access info"]
        REG["register_desc<br/>• Bit count/offset<br/>• Physical/Virtual<br/>• Architecture flags"]
    end
    
    ROUTINE ||--o{ BB1
    ROUTINE ||--o{ BB2
    ROUTINE ||--o{ BB3
    BB1 ||--o{ INST
    BB2 ||--o{ INST
    BB3 ||--o{ INST
    INST --> IDESC
    INST --> REG
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:61-283](), [VTIL-Architecture/routine/instruction.hpp:49-137](), [VTIL-Architecture/arch/register_desc.hpp:92-340]()

### VTIL-SymEx: Symbolic Expression Engine

The symbolic execution layer provides expression representation, analysis, and simplification capabilities essential for optimization and deobfuscation.

### VTIL-Compiler: Optimization Framework

The top layer implements optimization passes, virtual machine interfaces, and the overall compilation pipeline for transforming VTIL programs.

## Key Data Structures

The following diagram illustrates the relationship between VTIL's primary data structures and their responsibilities:

```mermaid
graph TD
    subgraph "Program Representation"
        ROUTINE["routine<br/>• architecture_identifier<br/>• explored_blocks<br/>• entry_point"]
        BASIC_BLOCK["basic_block<br/>• entry_vip<br/>• instruction list<br/>• sp_index/sp_offset<br/>• prev/next blocks"]
        INSTRUCTION["instruction<br/>• instruction_desc*<br/>• operands vector<br/>• vip<br/>• sp_context"]
    end
    
    subgraph "Instruction Definition"
        INSTRUCTION_DESC["instruction_desc<br/>• name<br/>• operand_types<br/>• symbolic_operator<br/>• memory_operand_index"]
        OPERAND["operand<br/>• register_desc | immediate_t<br/>• bit_count"]
        REGISTER_DESC["register_desc<br/>• flags<br/>• combined_id<br/>• bit_count/bit_offset"]
    end
    
    ROUTINE ||--o{ BASIC_BLOCK
    BASIC_BLOCK ||--o{ INSTRUCTION
    INSTRUCTION --> INSTRUCTION_DESC
    INSTRUCTION ||--o{ OPERAND
    OPERAND --> REGISTER_DESC
    
    style ROUTINE fill:#f9f9f9
    style BASIC_BLOCK fill:#f9f9f9
    style INSTRUCTION fill:#f9f9f9
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:244-276](), [VTIL-Architecture/routine/instruction.hpp:49-78](), [VTIL-Architecture/arch/operands.hpp:40-147](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Instruction Set Architecture

VTIL defines a comprehensive instruction set organized into functional categories:

| Category | Instructions | Example Operations |
|----------|-------------|-------------------|
| **Data/Memory** | `mov`, `movsx`, `str`, `ldd` | Register moves, memory operations |
| **Arithmetic** | `add`, `sub`, `mul`, `div`, `neg` | Mathematical operations |
| **Bitwise** | `and`, `or`, `xor`, `shl`, `shr` | Bit manipulation |
| **Conditional** | `tg`, `te`, `tl`, `ifs` | Comparison and conditional operations |
| **Control Flow** | `jmp`, `js`, `vexit`, `vxcall` | Branching and external calls |
| **Special** | `nop`, `sfence`, `lfence`, `vemit` | Virtual machine and utility operations |

Each instruction is defined by an `instruction_desc` structure that specifies operand types, memory access patterns, and symbolic operators for optimization.

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:41-201]()

## Build System and Dependencies

VTIL-Core uses CMake for cross-platform builds with the following dependency structure:

```mermaid
graph TD
    subgraph "External Dependencies"
        CAPSTONE["Capstone<br/>Disassembly Engine"]
        KEYSTONE["Keystone<br/>Assembly Engine"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>• Cross-platform builds<br/>• Dependency management<br/>• Test integration"]
        CI["GitHub Actions<br/>• Windows/Linux/macOS<br/>• Automated testing"]
    end
    
    subgraph "Project Structure"
        COMMON["VTIL-Common"]
        ARCH["VTIL-Architecture"]
        SYMEX["VTIL-SymEx"]
        COMPILER["VTIL-Compiler"]
        TESTS["VTIL-Tests"]
        INTERFACE["VTIL<br/>Unified Interface"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    COMMON --> ARCH
    COMMON --> SYMEX
    ARCH --> COMPILER
    SYMEX --> COMPILER
    COMMON --> INTERFACE
    ARCH --> INTERFACE
    SYMEX --> INTERFACE
    COMPILER --> INTERFACE
    INTERFACE --> TESTS
    CMAKE --> COMMON
    CMAKE --> ARCH
    CMAKE --> SYMEX
    CMAKE --> COMPILER
    CMAKE --> INTERFACE
    CMAKE --> TESTS
    CI --> CMAKE
```

The build system supports multiple platforms (Windows, Linux, macOS) with both Visual Studio and Ninja generators. Dependencies are managed through CMake's FetchContent for automated retrieval and building.

**Sources:** [CMakeLists.txt:1-42](), [.github/workflows/build.yml:1-43](), [VTIL-Common/VTIL-Common.vcxproj:77-104]()

## Design Principles

VTIL-Core is designed around several key principles that distinguish it from traditional compiler infrastructures:

1. **Architecture Preservation**: Unlike SSA-based IRs, VTIL maintains the concept of physical registers, stack operations, and native instruction semantics
2. **Bidirectional Translation**: Support for both lifting from native code and emitting back to native formats at arbitrary virtual addresses
3. **Versatile Lifting**: Capable of representing any architecture including stack machines and virtualized instruction sets
4. **Optimization Focus**: Built specifically for binary deobfuscation with symbolic execution and expression simplification at its core

These principles enable VTIL to serve as an effective intermediate representation for analyzing and transforming obfuscated binaries while preserving the semantic fidelity required for accurate decompilation and devirtualization.

**Sources:** [README.md:30-34](), [VTIL-Architecture/routine/basic_block.hpp:48-60]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Architecture/CMakeLists.txt](VTIL-Architecture/CMakeLists.txt)
- [VTIL-Common/CMakeLists.txt](VTIL-Common/CMakeLists.txt)
- [VTIL-Compiler/CMakeLists.txt](VTIL-Compiler/CMakeLists.txt)
- [VTIL-SymEx/CMakeLists.txt](VTIL-SymEx/CMakeLists.txt)
- [VTIL-Tests/CMakeLists.txt](VTIL-Tests/CMakeLists.txt)
- [VTIL/CMakeLists.txt](VTIL/CMakeLists.txt)

</details>



This document provides instructions for building, installing, and getting started with VTIL-Core. It covers build requirements, cross-platform compilation, and an overview of the project structure to help new users understand how the components fit together.

For detailed information about the build system configuration, see [Build System](#2.1). For an overview of the individual components and their purposes, see [Project Structure](#2.2).

## Prerequisites

VTIL-Core requires the following dependencies and build tools:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| CMake | Version 3.14.5 or later | Build system with FetchContent support |
| C++ Compiler | C++20 standard support | Core language features |
| Capstone | Fetched automatically | Disassembly engine for native code |
| Keystone | Fetched automatically | Assembly engine for code generation |
| Threads | System threading library | Concurrent operations support |

The build system automatically handles external dependencies through CMake's FetchContent mechanism, so manual installation of Capstone and Keystone is not required.

Sources: [CMakeLists.txt:1-2](), [VTIL-Common/CMakeLists.txt:17-18](), [VTIL-Common/CMakeLists.txt:24-25]()

## Build Process

### Windows Build

```bash
cmake -B build
```

This generates a Visual Studio solution file at `build\VTIL-Core.sln` that can be opened in Visual Studio or any CMake-compatible IDE (Visual Studio, CLion, Qt Creator, VS Code).

### Linux/macOS Build

```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Apple Silicon Compatibility

For Apple Silicon Macs, x86_64 architecture must be explicitly specified:

```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=x86_64
cmake --build build
```

### Build Configuration Flow

```mermaid
flowchart TD
    START["Start Build Process"] --> CMAKE["CMake Configuration"]
    CMAKE --> DEPS["Fetch Dependencies"]
    DEPS --> CAPSTONE["Build Capstone"]
    DEPS --> KEYSTONE ["Build Keystone"]
    CAPSTONE --> COMMON["Build VTIL-Common"]
    KEYSTONE --> COMMON
    COMMON --> SYMEX["Build VTIL-SymEx"]
    COMMON --> ARCH["Build VTIL-Architecture"] 
    SYMEX --> ARCH
    ARCH --> COMPILER["Build VTIL-Compiler"]
    SYMEX --> COMPILER
    COMMON --> COMPILER
    COMPILER --> INTERFACE["Build VTIL Interface"]
    ARCH --> INTERFACE
    SYMEX --> INTERFACE
    COMMON --> INTERFACE
    INTERFACE --> TESTS["Build VTIL-Tests (Optional)"]
    TESTS --> END["Build Complete"]
    INTERFACE --> END
```

Sources: [CMakeLists.txt:18-34](), [README.md:44-57]()

## Component Dependencies

VTIL-Core follows a strict dependency hierarchy to ensure clean module separation:

```mermaid
graph TB
    subgraph "External Dependencies"
        CAPSTONE["capstone-static"]
        KEYSTONE["keystone"]
        THREADS["Threading Library"]
    end
    
    subgraph "VTIL Components"
        COMMON["VTIL-Common<br/>• Platform utilities<br/>• Math operations<br/>• I/O and formatting"]
        SYMEX["VTIL-SymEx<br/>• Expression system<br/>• Simplification engine<br/>• Symbolic mathematics"]
        ARCH["VTIL-Architecture<br/>• IR definitions<br/>• Instructions and blocks<br/>• Symbolic execution"]
        COMPILER["VTIL-Compiler<br/>• Optimization passes<br/>• Virtual machine<br/>• Code generation"]
        INTERFACE["VTIL Interface<br/>• Unified API<br/>• Header aggregation<br/>• External integration"]
        TESTS["VTIL-Tests<br/>• Unit tests<br/>• Integration tests<br/>• Pass validation"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    THREADS --> COMMON
    
    COMMON --> SYMEX
    COMMON --> ARCH
    COMMON --> COMPILER
    SYMEX --> ARCH  
    SYMEX --> COMPILER
    ARCH --> COMPILER
    
    COMMON --> INTERFACE
    SYMEX --> INTERFACE
    ARCH --> INTERFACE
    COMPILER --> INTERFACE
    
    INTERFACE --> TESTS
```

Sources: [CMakeLists.txt:23-29](), [VTIL-Common/CMakeLists.txt:17-18](), [VTIL-Architecture/CMakeLists.txt:16](), [VTIL-Compiler/CMakeLists.txt:16](), [VTIL/CMakeLists.txt:15]()

## Compiler Configuration

The build system applies platform-specific compiler settings automatically:

| Platform | Key Configurations |
|----------|-------------------|
| Windows (MSVC) | WIN32_LEAN_AND_MEAN, NOMINMAX, /permissive-, /STACK:67108864 |
| GCC | -fpermissive, -Wno-narrowing, -Wno-format-security, -Wvolatile |
| Clang | -Wno-unknown-attributes, -Wno-narrowing, -Wno-format-security |

The `VTIL-Common` target propagates these compiler flags to all dependent components, ensuring consistent build behavior across platforms.

Sources: [VTIL-Common/CMakeLists.txt:27-57](), [VTIL/CMakeLists.txt:17-21]()

## Testing

Tests are built automatically when VTIL-Core is compiled as the root project. To explicitly control test building:

```bash
# Enable tests
cmake -B build -DVTIL_BUILD_TESTS=ON

# Disable tests  
cmake -B build -DVTIL_BUILD_TESTS=OFF
```

Run tests using CTest:

```bash
ctest --version
cd build
ctest . -C Release --verbose
```

Sources: [CMakeLists.txt:16](), [CMakeLists.txt:37-41](), [.github/workflows/build.yml:38-42]()

## Project Structure Overview

VTIL-Core is organized into distinct libraries with specific responsibilities:

```mermaid
graph LR
    subgraph "Foundation"
        COMMON["VTIL-Common<br/>includes/vtil/common"]
    end
    
    subgraph "Core Systems"  
        SYMEX["VTIL-SymEx<br/>includes/vtil/symex"]
        ARCH["VTIL-Architecture<br/>includes/vtil/arch"]
    end
    
    subgraph "High-Level"
        COMPILER["VTIL-Compiler<br/>includes/vtil/compiler"] 
        INTERFACE["VTIL<br/>includes/vtil"]
    end
    
    subgraph "Development"
        TESTS["VTIL-Tests<br/>Test executables"]
    end
    
    COMMON --> SYMEX
    COMMON --> ARCH
    SYMEX --> COMPILER
    ARCH --> COMPILER  
    COMMON --> COMPILER
    
    COMMON --> INTERFACE
    SYMEX --> INTERFACE
    ARCH --> INTERFACE
    COMPILER --> INTERFACE
    
    INTERFACE --> TESTS
```

Each component provides a public include directory under `includes/` that exposes its API through header files. The `VTIL` interface target aggregates all components and provides a single entry point for external projects.

Sources: [VTIL-Common/CMakeLists.txt:15](), [VTIL-SymEx/CMakeLists.txt:15](), [VTIL-Architecture/CMakeLists.txt:15](), [VTIL-Compiler/CMakeLists.txt:15](), [VTIL/CMakeLists.txt:11]()

## Next Steps

After successfully building VTIL-Core:

1. **Explore the API**: The `VTIL` interface target provides access to all components through `#include <vtil/vtil.hpp>`
2. **Run Tests**: Execute the test suite to verify your build is working correctly
3. **Study Examples**: Review the [VTIL-Samples](https://github.com/vtil-project/VTIL-Samples) repository for usage examples
4. **Understand Core Concepts**: Read about the fundamental IR structures in [Core Architecture](#3)

The build system generates static libraries that can be linked into your own projects by adding VTIL-Core as a CMake subdirectory and linking against the `VTIL` target.

Sources: [CMakeLists.txt:32](), [VTIL-Tests/CMakeLists.txt:13]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Architecture/CMakeLists.txt](VTIL-Architecture/CMakeLists.txt)
- [VTIL-Common/CMakeLists.txt](VTIL-Common/CMakeLists.txt)
- [VTIL-Compiler/CMakeLists.txt](VTIL-Compiler/CMakeLists.txt)
- [VTIL-SymEx/CMakeLists.txt](VTIL-SymEx/CMakeLists.txt)
- [VTIL-Tests/CMakeLists.txt](VTIL-Tests/CMakeLists.txt)
- [VTIL/CMakeLists.txt](VTIL/CMakeLists.txt)

</details>



This document explains the CMake-based build system used by VTIL-Core, including project structure, dependencies, cross-platform configuration, and continuous integration setup. For information about the overall project organization and component purposes, see [Project Structure](#2.2).

## Overview

VTIL-Core uses CMake as its primary build system, requiring version 3.14.5 or later. The build system is designed to support cross-platform compilation on Windows, Linux, and macOS, with automated dependency management and testing integration.

The build system follows a hierarchical structure where each major component is built as a static library, with a unified interface target that aggregates all components for external consumption.

### CMake Target Architecture

```mermaid
graph TD
    subgraph "External Dependencies"
        CAPSTONE["capstone-static"]
        KEYSTONE["keystone"]
        THREADS["CMAKE_THREAD_LIBS_INIT"]
    end
    
    subgraph "VTIL Core Libraries"
        COMMON["VTIL-Common<br/>(Static Library)"]
        SYMEX["VTIL-SymEx<br/>(Static Library)"]
        ARCH["VTIL-Architecture<br/>(Static Library)"]
        COMPILER["VTIL-Compiler<br/>(Static Library)"]
    end
    
    subgraph "Interface and Testing"
        VTIL["VTIL<br/>(Interface Library)"]
        TESTS["VTIL-Tests<br/>(Executable)"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    THREADS --> COMMON
    
    COMMON --> SYMEX
    COMMON --> ARCH
    COMMON --> COMPILER
    SYMEX --> ARCH
    SYMEX --> COMPILER
    ARCH --> COMPILER
    
    COMMON --> VTIL
    SYMEX --> VTIL
    ARCH --> VTIL
    COMPILER --> VTIL
    
    VTIL --> TESTS
```

Sources: [CMakeLists.txt:1-42](), [VTIL-Common/CMakeLists.txt:1-61](), [VTIL-Architecture/CMakeLists.txt:1-17](), [VTIL-SymEx/CMakeLists.txt:1-21](), [VTIL-Compiler/CMakeLists.txt:1-17](), [VTIL/CMakeLists.txt:1-22](), [VTIL-Tests/CMakeLists.txt:1-14]()

## Project Configuration

### Root Project Settings

The main [CMakeLists.txt:1-42]() defines the VTIL-Core project with several key configurations:

| Setting | Value | Purpose |
|---------|-------|---------|
| `cmake_minimum_required` | 3.14.5 | Required for FetchContent and modern CMake features |
| `VTIL_ROOT_PROJECT` | Detected automatically | Enables solution folders and tests when building standalone |
| `VTIL_BUILD_TESTS` | Optional (default: ON for root project) | Controls test compilation |
| `USE_FOLDERS` | ON | Organizes targets in IDE solution folders |

The build follows a specific dependency chain order as documented in [CMakeLists.txt:23-24]():
```
Common > Architecture + SymEx > Compiler
```

### Component Libraries

Each VTIL component follows a standardized CMake pattern:

```mermaid
flowchart LR
    subgraph "Standard Component Pattern"
        EXTRACT["get_filename_component()<br/>Extract project name from folder"]
        GLOB["file(GLOB_RECURSE)<br/>Find sources and includes"]
        LIBRARY["add_library()<br/>Create static library target"]
        INCLUDE["target_include_directories()<br/>Add public includes"]
        LINK["target_link_libraries()<br/>Link dependencies"]
    end
    
    EXTRACT --> GLOB
    GLOB --> LIBRARY
    LIBRARY --> INCLUDE
    INCLUDE --> LINK
```

Sources: [VTIL-Common/CMakeLists.txt:1-11](), [VTIL-Architecture/CMakeLists.txt:1-16](), [VTIL-SymEx/CMakeLists.txt:1-16](), [VTIL-Compiler/CMakeLists.txt:1-16]()

## Dependencies and Requirements

### External Dependencies

VTIL-Core has two primary external dependencies managed through the Dependencies subdirectory:

| Dependency | Purpose | Link Target |
|------------|---------|-------------|
| Capstone | Disassembly engine | `capstone-static` |
| Keystone | Assembly engine | `keystone` |

These dependencies are linked exclusively to `VTIL-Common`, which then propagates them to other components as needed.

### System Dependencies

The build system also requires system threading support, configured in [VTIL-Common/CMakeLists.txt:60-61]():
```cmake
find_package(Threads REQUIRED)
target_link_libraries(${PROJECT_NAME} PUBLIC ${CMAKE_THREAD_LIBS_INIT})
```

## Cross-Platform Configuration

### Compiler Standards and Features

VTIL-Core requires C++20 standard, configured in [VTIL-Common/CMakeLists.txt:25]():
```cmake
target_compile_features(${PROJECT_NAME} PUBLIC cxx_std_20)
```

### Platform-Specific Settings

#### Windows Configuration
- Defines `WIN32_LEAN_AND_MEAN` and `NOMINMAX` to prevent Windows.h macro conflicts
- Sets `/permissive-` for MSVC compatibility
- Increases stack size to 64MB for the VTIL interface target

#### Linux/macOS Configuration
For Clang and GCC compilers, specific warning suppressions are applied:

| Warning Flag | Purpose |
|--------------|---------|
| `-Wno-narrowing` | Allow implicit narrowing conversions |
| `-Wno-format-security` | Disable format string security warnings |
| `-Wno-unused-value` | Allow unused expression results |
| `-Wno-uninitialized` | Allow potentially uninitialized variables |
| `-Wno-parentheses` | Allow ambiguous parentheses in expressions |

Additional GCC-specific flags include `-fpermissive`, `-Wvolatile`, and various attribute-related warning suppressions.

### Special Build Requirements

#### VTIL-SymEx Big Object Support
Due to the large symbol tables generated by the symbolic execution system, MSVC builds require the `/bigobj` flag as specified in [VTIL-SymEx/CMakeLists.txt:19-21]().

Sources: [VTIL-Common/CMakeLists.txt:24-58](), [VTIL-SymEx/CMakeLists.txt:18-21](), [VTIL/CMakeLists.txt:17-21]()

## Build Targets and Interface

### Primary Build Targets

```mermaid
graph LR
    subgraph "Build Targets"
        STATIC_LIBS["Static Libraries<br/>• VTIL-Common<br/>• VTIL-SymEx<br/>• VTIL-Architecture<br/>• VTIL-Compiler"]
        INTERFACE["VTIL Interface<br/>Header-only aggregation"]
        EXECUTABLE["VTIL-Tests<br/>Test executable"]
    end
    
    STATIC_LIBS --> INTERFACE
    INTERFACE --> EXECUTABLE
```

### VTIL Interface Target

The `VTIL` target serves as a unified interface library that:
- Provides no source files (interface-only)
- Aggregates all VTIL static libraries
- Includes a unified header directory
- Sets platform-specific linker options

This design allows external projects to link against a single `VTIL` target instead of managing individual component dependencies.

Sources: [VTIL/CMakeLists.txt:1-22]()

## Continuous Integration Pipeline

### Build Matrix

The CI system tests across multiple platforms using GitHub Actions:

```mermaid
graph TD
    subgraph "CI Build Matrix"
        TRIGGER["Push/PR Trigger"]
        
        WIN["Windows 2019<br/>MSVC + Ninja"]
        LINUX["Ubuntu 20.04<br/>GCC 11 + Ninja"]
        MACOS["macOS 11<br/>Clang + Ninja"]
    end
    
    TRIGGER --> WIN
    TRIGGER --> LINUX
    TRIGGER --> MACOS
    
    WIN --> WINTEST["Windows Tests"]
    LINUX --> LINUXTEST["Linux Tests"] 
    MACOS --> MACOSTEST["macOS Tests"]
```

### Build Process

The automated build process follows these steps:
1. **Setup**: Install Ninja build tool and configure compiler toolchain
2. **Configure**: Run CMake with Ninja generator and enable tests
3. **Build**: Parallel compilation using all available cores
4. **Test**: Execute CTest with verbose output

Build commands used in CI:
```bash
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DVTIL_BUILD_TESTS=ON
cmake --build build --config Release --parallel
ctest . -C Release --verbose
```

Sources: [.github/workflows/build.yml:1-43]()

## Build Commands

### Windows (Visual Studio)

Generate Visual Studio solution:
```bash
cmake -B build
```
Then open `build\VTIL-Core.sln` in Visual Studio.

### Linux/macOS (Ninja)

Configure and build:
```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Apple Silicon Note

For Apple Silicon Macs, specify x86_64 architecture:
```bash
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=x86_64
```

### Testing

When `VTIL_BUILD_TESTS` is enabled, tests can be run with:
```bash
ctest --test-dir build
```

Sources: [README.md:44-60]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



This document provides an overview of the VTIL-Core project organization, explaining the purpose and structure of each major component library within the codebase. It covers the high-level architecture, dependency relationships, and build system organization.

For detailed information about the CMake build system and compilation process, see [Build System](#2.1). For architectural concepts and core IR structures, see [Core Architecture](#3).

## Project Organization

VTIL-Core is organized as a multi-library project with clear separation of concerns and well-defined dependency relationships. The project follows a layered architecture where foundational components support higher-level analysis and optimization systems.

### Top-Level Directory Structure

```mermaid
graph TD
    ROOT["VTIL-Core Repository Root"]
    
    ROOT --> COMMON["VTIL-Common/"]
    ROOT --> ARCH["VTIL-Architecture/"]
    ROOT --> SYMEX["VTIL-SymEx/"]
    ROOT --> COMPILER["VTIL-Compiler/"]
    ROOT --> INTERFACE["VTIL/"]
    ROOT --> TESTS["VTIL-Tests/"]
    ROOT --> DEPS["Dependencies/"]
    ROOT --> BUILD["CMakeLists.txt"]
    ROOT --> CI[".github/workflows/"]
    
    COMMON --> COMMON_DESC["Foundation utilities, I/O, math operations"]
    ARCH --> ARCH_DESC["Core IR: instructions, basic blocks, routines"]
    SYMEX --> SYMEX_DESC["Symbolic expressions and simplification"]
    COMPILER --> COMPILER_DESC["Optimization passes and virtual machine"]
    INTERFACE --> INTERFACE_DESC["Unified API and header aggregation"]
    TESTS --> TESTS_DESC["Unit tests and integration testing"]
    DEPS --> DEPS_DESC["External dependencies: Capstone, Keystone"]
```

Sources: [CMakeLists.txt:22-34](), [VTIL-Common/VTIL-Common.vcxproj](), [.github/workflows/build.yml]()

## Core Components and Dependencies

The VTIL-Core framework consists of five primary libraries with a clear dependency hierarchy that enables modular development and testing.

### Component Dependency Graph

```mermaid
graph TB
    subgraph "External Dependencies"
        CAPSTONE["capstone.lib"]
        KEYSTONE["keystone.lib"]
    end
    
    subgraph "VTIL-Core Libraries"
        COMMON["VTIL-Common"]
        ARCH["VTIL-Architecture"]
        SYMEX["VTIL-SymEx"]
        COMPILER["VTIL-Compiler"]
        INTERFACE["VTIL Interface Target"]
        TESTS["VTIL-Tests"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    
    COMMON --> ARCH
    COMMON --> SYMEX
    ARCH --> COMPILER
    SYMEX --> COMPILER
    
    COMMON --> INTERFACE
    ARCH --> INTERFACE
    SYMEX --> INTERFACE
    COMPILER --> INTERFACE
    
    INTERFACE --> TESTS
```

Sources: [CMakeLists.txt:23-29](), [VTIL-Common/VTIL-Common.vcxproj:128-129,154-155,188-189,223-224]()

## Component Details

### VTIL-Common: Foundation Library

VTIL-Common provides the foundational utilities and cross-platform support that all other components depend on. It includes architecture-specific assemblers and disassemblers, mathematical operations, I/O utilities, and memory management.

| Category | Components | Key Files |
|----------|------------|-----------|
| **Architecture Support** | x86, AMD64, ARM64 assemblers/disassemblers | `arch/x86/`, `arch/amd64/`, `arch/arm64/` |
| **I/O & Formatting** | Logging, formatting utilities, file operations | `io/logger.hpp`, `io/formatting.hpp`, `io/fileio.hpp` |
| **Math Operations** | Bitwise operations, operator system, bit vectors | `math/bitwise.hpp`, `math/operable.hpp`, `math/operators.hpp` |
| **Utility Classes** | Memory management, containers, type helpers | `util/copy_on_write.hpp`, `util/variant.hpp`, `util/range.hpp` |
| **Binary Formats** | PE file parsing, image descriptors | `formats/winpe.hpp`, `formats/image_descriptor.hpp` |

Sources: [VTIL-Common/VTIL-Common.vcxproj.filters:4-31](), [VTIL-Common/includes/vtil/utility:1-32]()

### VTIL-Architecture: Core IR Framework

VTIL-Architecture defines the core intermediate representation structures including instructions, basic blocks, routines, and the register system that forms the foundation of the VTIL language.

### VTIL-SymEx: Symbolic Expression System

VTIL-SymEx implements the symbolic execution engine, including symbolic expressions, variables, pointer analysis, and the expression simplification system with directive-based optimization rules.

### VTIL-Compiler: Optimization Framework

VTIL-Compiler contains the optimization pass framework, including branch correction, dead code elimination, register propagation, and the virtual machine interface for symbolic rewriting.

### VTIL Interface Target

The VTIL interface target provides a unified API that aggregates all other components into a single, easy-to-use library for external projects. This is the primary target that external applications should link against.

Sources: [CMakeLists.txt:31-34]()

### VTIL-Tests: Testing Framework

VTIL-Tests contains unit tests and integration tests for validating the functionality of all components, with support for automated testing through the CI/CD pipeline.

## Build System Structure

The project uses CMake as its primary build system with support for multiple platforms and build configurations. The build system is organized to handle dependencies automatically and support both standalone compilation and integration into larger projects.

### Build Configuration

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `VTIL_ROOT_PROJECT` | Detects if compiled as root project | Auto-detected |
| `VTIL_BUILD_TESTS` | Controls test compilation | `ON` when root project |
| `CMAKE_FOLDER` | Organizes targets in IDE | Set per component |

The dependency chain order defined in the build system is: **Common → Architecture + SymEx → Compiler**, ensuring proper compilation order and dependency resolution.

Sources: [CMakeLists.txt:7-16](), [CMakeLists.txt:23-29](), [CMakeLists.txt:36-41]()

### External Dependencies

VTIL-Core depends on two external libraries for low-level architecture support:

- **Capstone**: Disassembly engine for converting machine code to assembly
- **Keystone**: Assembly engine for converting assembly to machine code

These dependencies are managed through the `Dependencies/` subdirectory and are automatically linked into the VTIL-Common library.

Sources: [VTIL-Common/VTIL-Common.vcxproj:79-80,93-94](), [CMakeLists.txt:19-20]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/misc/debug.hpp](VTIL-Architecture/misc/debug.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Architecture/routine/routine.cpp](VTIL-Architecture/routine/routine.cpp)
- [VTIL-Architecture/routine/routine.hpp](VTIL-Architecture/routine/routine.hpp)
- [VTIL-Architecture/routine/routine_helpers.hpp](VTIL-Architecture/routine/routine_helpers.hpp)
- [VTIL-Architecture/routine/serialization.cpp](VTIL-Architecture/routine/serialization.cpp)
- [VTIL-Architecture/routine/serialization.hpp](VTIL-Architecture/routine/serialization.hpp)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)

</details>



This document provides a comprehensive overview of the fundamental VTIL intermediate representation (IR) structures and their relationships. The core architecture defines how VTIL represents programs as a graph of basic blocks containing instructions that operate on registers and immediate values.

For detailed information about specific components, see [Instructions and Basic Blocks](#3.1), [Routines and Control Flow](#3.2), and [Registers and Architecture](#3.3).

## Architecture Overview

VTIL's core architecture follows a hierarchical structure where a `routine` contains multiple `basic_block` instances, each containing a sequence of `instruction` objects that operate on `operand` values.

```mermaid
graph TD
    routine["routine<br/>• Architecture identifier<br/>• Entry point<br/>• Block management<br/>• Path analysis"]
    
    bb1["basic_block<br/>entry_vip: 0x1000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    bb2["basic_block<br/>entry_vip: 0x2000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    bb3["basic_block<br/>entry_vip: 0x3000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    
    ins1["instruction<br/>• base: instruction_desc*<br/>• operands: vector<br/>• vip: uint64_t<br/>• stack context"]
    ins2["instruction"]
    ins3["instruction"]
    
    op1["operand<br/>register_desc"]
    op2["operand<br/>immediate_t"]
    op3["operand<br/>register_desc"]
    
    routine --> bb1
    routine --> bb2
    routine --> bb3
    
    bb1 --> ins1
    bb1 --> ins2
    bb2 --> ins3
    
    ins1 --> op1
    ins1 --> op2
    ins1 --> op3
    
    bb1 -.-> bb2
    bb1 -.-> bb3
    bb2 -.-> bb3
```

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/instruction.hpp:49-138]()

## Core Component Relationships

The VTIL architecture centers around several key classes that work together to represent executable code:

```mermaid
classDiagram
    class routine {
        +architecture_identifier arch_id
        +basic_block* entry_point
        +unordered_map explored_blocks
        +path_map path_cache
        +call_convention routine_convention
        +create_block(vip_t) basic_block*
        +get_path(src, dst) path_set
        +for_each(fn) void
    }
    
    class basic_block {
        +routine* owner
        +vip_t entry_vip
        +vector~basic_block*~ prev
        +vector~basic_block*~ next
        +intptr_t sp_offset
        +uint32_t sp_index
        +iterator begin()
        +iterator end()
        +fork(vip_t) basic_block*
        +emplace_back(...) instruction&
    }
    
    class instruction {
        +instruction_desc* base
        +vector~operand~ operands
        +vip_t vip
        +intptr_t sp_offset
        +uint32_t sp_index
        +bool sp_reset
        +is_valid() bool
        +access_size() bitcnt_t
        +memory_location() pair
    }
    
    class operand {
        +variant~immediate_t, register_t~ descriptor
        +is_register() bool
        +is_immediate() bool
        +bit_count() bitcnt_t
        +size() size_t
        +reg() register_desc&
        +imm() immediate_t&
    }
    
    class register_desc {
        +register_flag flags
        +uint64_t combined_id
        +bitcnt_t bit_count
        +bitcnt_t bit_offset
        +is_physical() bool
        +is_virtual() bool
        +is_stack_pointer() bool
        +overlaps(other) bool
    }
    
    class instruction_desc {
        +string name
        +vector~operand_type~ operand_types
        +math::operator_id symbolic_operator
        +bool is_volatile
        +vector~int~ branch_operands_vip
        +int memory_operand_index
        +is_branching() bool
        +accesses_memory() bool
    }
    
    routine ||--o{ basic_block : "explored_blocks"
    basic_block ||--o{ instruction : "instruction list"
    instruction ||--o{ operand : "operands"
    operand ||--|| register_desc : "register_t"
    instruction ||--|| instruction_desc : "base"
    basic_block }o--o{ basic_block : "next/prev"
```

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/instruction.hpp:49-138](), [VTIL-Architecture/arch/operands.hpp:40-149](), [VTIL-Architecture/arch/register_desc.hpp:92-340](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Instructions and Operands

Instructions are the fundamental units of computation in VTIL. Each `instruction` references a static `instruction_desc` that defines its behavior and contains a vector of `operand` objects.

### Instruction Structure

- **Base Descriptor**: Points to a static `instruction_desc` defining the instruction's properties
- **Operands**: Vector of `operand` objects that can be registers or immediate values  
- **Virtual Instruction Pointer (VIP)**: Original address this instruction represents
- **Stack Context**: Stack pointer offset and index for tracking stack operations

### Operand Types

Operands use a `std::variant` to represent either:
- **Immediate Values**: Constant integers with specified bit width
- **Register Descriptors**: References to virtual or physical registers

**Sources:** [VTIL-Architecture/routine/instruction.hpp:49-138](), [VTIL-Architecture/arch/operands.hpp:40-149](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Basic Blocks

A `basic_block` represents a sequence of instructions with a single entry point and potentially multiple exit points. Basic blocks form the nodes of the control flow graph.

### Key Features

- **Custom Linked List**: Implements a specialized instruction container with modification tracking
- **Control Flow Links**: Maintains `prev` and `next` vectors for graph connectivity  
- **Stack Management**: Tracks stack pointer state and provides stack manipulation helpers
- **Iterator Interface**: Provides bidirectional iteration with path restriction capabilities

### Block Management

The `basic_block` class provides methods for instruction manipulation:
- `emplace_back()`, `push_back()`, `insert()` for adding instructions
- `erase()`, `pop_front()`, `pop_back()` for removing instructions  
- Custom iterators that support cross-block traversal with path restrictions

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/basic_block.cpp:33-406]()

## Routines

A `routine` represents a complete function or procedure, managing the collection of basic blocks and their relationships. It serves as the top-level container for VTIL IR.

### Routine Responsibilities

- **Block Management**: Creates, stores, and manages basic blocks in `explored_blocks` map
- **Path Analysis**: Maintains path cache for efficient reachability queries
- **Architecture Binding**: Associates the routine with a specific target architecture
- **Calling Conventions**: Manages function call interfaces and parameter passing

### Control Flow Graph

Routines maintain the control flow graph through:
- Path caching system for efficient reachability analysis
- Depth-ordered traversal for optimization passes
- Thread-safe block creation and linking

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/routine.cpp:33-529]()

## Instruction Set Architecture

VTIL defines a comprehensive instruction set covering arithmetic, memory, control flow, and special operations. Instructions are categorized into several groups:

```mermaid
graph LR
    subgraph "VTIL Instruction Set"
        mem["Memory Operations<br/>• mov, movsx<br/>• ldd, str"]
        arith["Arithmetic<br/>• add, sub, mul, div<br/>• neg, rem"]
        bitwise["Bitwise<br/>• and, or, xor<br/>• shl, shr, rol, ror<br/>• bsf, bsr, popcnt"]
        compare["Conditional<br/>• tg, tge, te, tne<br/>• tl, tle, tug, tuge<br/>• ifs (conditional select)"]
        control["Control Flow<br/>• jmp, js (conditional)<br/>• vexit, vxcall"]
        special["Special<br/>• nop, vemit<br/>• sfence, lfence<br/>• vpinr, vpinw"]
    end
```

### Instruction Properties

Each instruction descriptor defines:
- **Operand Types**: Expected operand kinds and access patterns
- **Memory Access**: Whether and how the instruction accesses memory
- **Branching Behavior**: Control flow modification characteristics  
- **Symbolic Operator**: Mathematical operation for symbolic execution
- **Volatility**: Whether the instruction has side effects

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:41-202](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153](), [VTIL-Architecture/arch/instruction_desc.cpp:32-81]()

## Register System

VTIL uses a flexible register system that supports both virtual and physical registers with various special properties:

### Register Categories

- **Virtual Registers**: Unlimited temporary registers for IR generation
- **Physical Registers**: Target architecture registers (x86/AMD64/ARM64)
- **Special Registers**: Stack pointer, flags, image base, undefined values
- **Local Registers**: Temporary registers scoped to a basic block

### Register Properties

Registers are described by `register_desc` with:
- **Architecture Association**: Links to specific target architectures
- **Bit Layout**: Configurable bit count and offset for register aliasing
- **Access Flags**: Read-only, volatile, and special register markings
- **Overlap Detection**: Determines when registers reference the same storage

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:92-340](), [VTIL-Common/arch/arch_size.hpp:43-48]()

## Integration and Serialization

The core architecture supports persistent storage and cross-system communication through a comprehensive serialization system. This enables VTIL routines to be saved, loaded, and transmitted while preserving all structural relationships and metadata.

### Serialization Features

- **Binary Format**: Efficient binary serialization with magic headers and validation
- **Reference Resolution**: Automatic resolution of block and instruction pointers during deserialization  
- **Architecture Preservation**: Maintains target architecture information and calling conventions
- **Integrity Checking**: Validates instruction and operand correctness after loading

**Sources:** [VTIL-Architecture/routine/serialization.hpp:42-236](), [VTIL-Architecture/routine/serialization.cpp:34-333]()

---

# Page: Instructions and Basic Blocks

# Instructions and Basic Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)

</details>



This document covers the fundamental building blocks of the VTIL intermediate representation: instructions and basic blocks. These components form the core data structures that represent virtualized program execution at the lowest level of the VTIL architecture.

For information about how basic blocks are organized into larger control flow structures, see [Routines and Control Flow](#3.2). For details about the register system and architecture identifiers, see [Registers and Architecture](#3.3).

## Overview

VTIL represents programs as a collection of basic blocks, where each basic block contains a linear sequence of instructions. Instructions operate on operands (registers or immediate values) and follow a simplified RISC-like instruction set designed for analysis and optimization.

```mermaid
graph TD
    subgraph "Basic Block Structure"
        BB["basic_block"]
        BB --> ENTRY["entry_vip: vip_t"]
        BB --> INSTLIST["instruction list"]
        BB --> STACKCTX["stack context"]
        BB --> LINKS["prev/next links"]
    end
    
    subgraph "Instruction Components"
        INST["instruction"]
        INST --> DESC["base: instruction_desc*"]
        INST --> OPS["operands: vector<operand>"]
        INST --> VIP["vip: vip_t"]
        INST --> SP["sp_offset/sp_index"]
    end
    
    subgraph "Operand Types"
        OP["operand"]
        OP --> REG["register_desc"]
        OP --> IMM["immediate_t"]
    end
    
    INSTLIST --> INST
    OPS --> OP
    
    style BB fill:#f9f9f9
    style INST fill:#f9f9f9
    style OP fill:#f9f9f9
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/instruction.hpp:49-137](), [VTIL-Architecture/arch/operands.hpp:40-148]()

## Instruction Structure

The `instruction` struct represents individual operations in the VTIL instruction stream. Each instruction consists of an instruction descriptor, operands, and execution context information.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `base` | `const instruction_desc*` | Points to the instruction descriptor defining the operation |
| `operands` | `std::vector<operand>` | List of operands (registers/immediates) used by the instruction |
| `vip` | `vip_t` | Virtual instruction pointer of the original instruction |
| `sp_offset` | `intptr_t` | Stack pointer offset from the last stack reset |
| `sp_index` | `uint32_t` | Stack instance index for tracking multiple stack contexts |
| `sp_reset` | `bool` | Whether this instruction resets the stack pointer |

```mermaid
graph LR
    subgraph "Instruction Composition"
        INST_STRUCT["instruction"]
        DESC_PTR["base: instruction_desc*"]
        OPERANDS["operands[0..n]"]
        
        subgraph "instruction_desc"
            NAME["name: string"]
            OPTYPES["operand_types[]"]
            VOLATILE["is_volatile: bool"]
            SYMOP["symbolic_operator"]
            MEMACCESS["memory_operand_index"]
        end
        
        subgraph "operand variants"
            REG_OP["register_desc"]
            IMM_OP["immediate_t"]
        end
    end
    
    INST_STRUCT --> DESC_PTR
    INST_STRUCT --> OPERANDS
    DESC_PTR --> NAME
    DESC_PTR --> OPTYPES
    DESC_PTR --> VOLATILE
    DESC_PTR --> SYMOP
    DESC_PTR --> MEMACCESS
    OPERANDS --> REG_OP
    OPERANDS --> IMM_OP
```

**Sources:** [VTIL-Architecture/routine/instruction.hpp:49-137](), [VTIL-Architecture/arch/instruction_desc.hpp:74-152]()

### Instruction Validation

Instructions undergo validation through the `is_valid()` method, which verifies:

- Valid instruction descriptor assignment
- Correct operand count matching the descriptor
- Proper operand types (register/immediate) according to the descriptor
- Valid memory access patterns for memory operations
- Correct branching operand specifications

**Sources:** [VTIL-Architecture/routine/instruction.cpp:35-77]()

## Basic Block Structure

The `basic_block` struct represents a sequence of instructions with a single entry point and no internal branches. Basic blocks form the nodes of the control flow graph in VTIL routines.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `owner` | `routine*` | Parent routine containing this block |
| `entry_vip` | `vip_t` | Virtual instruction pointer of the block's first instruction |
| `prev`/`next` | `std::vector<basic_block*>` | Control flow predecessors and successors |
| `sp_index`/`sp_offset` | Stack context tracking |
| `last_temporary_index` | `uint32_t` | Counter for generating unique temporary registers |

### Custom Linked List Implementation

Basic blocks implement a custom doubly-linked list for instruction storage with specialized features:

- **Copy-on-Write semantics**: Iterator dereferencing tracks modifications
- **Path restriction**: Iterators can be constrained to specific control flow paths  
- **Invalid iterator safety**: Comparison with invalid iterators is well-defined
- **Modification tracking**: Epoch-based change detection for external optimization passes

```mermaid
graph TD
    subgraph "Custom Linked List Structure"
        BB["basic_block"]
        HEAD["head: list_entry*"]
        TAIL["tail: list_entry*"]
        COUNT["instruction_count: size_t"]
        
        subgraph "list_entry nodes"
            ENTRY1["list_entry"]
            ENTRY2["list_entry"] 
            ENTRY3["list_entry"]
            
            ENTRY1 --> PREV1["prev: list_entry*"]
            ENTRY1 --> NEXT1["next: list_entry*"] 
            ENTRY1 --> VAL1["value: instruction"]
        end
        
        subgraph "Iterator System"
            ITER["base_iterator<is_const>"]
            BLOCK_REF["block: basic_block*"]
            ENTRY_REF["entry: list_entry*"]
            PATH_RESTRICT["path restrictions"]
        end
    end
    
    BB --> HEAD
    BB --> TAIL  
    BB --> COUNT
    HEAD --> ENTRY1
    ENTRY1 --> ENTRY2
    ENTRY2 --> ENTRY3
    TAIL --> ENTRY3
    
    ITER --> BLOCK_REF
    ITER --> ENTRY_REF
    ITER --> PATH_RESTRICT
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:78-231](), [VTIL-Architecture/routine/basic_block.hpp:394-516]()

### Instruction Insertion and Management

Basic blocks provide comprehensive instruction management through container-like interfaces:

- **Standard insertion**: `push_back()`, `push_front()`, `emplace()`, `insert()`
- **No-processing variants**: `np_push_back()`, `np_emplace()` that skip stack context updates
- **Instruction wrappers**: Direct methods for each VTIL instruction (e.g., `mov()`, `add()`, `jmp()`)
- **Stack operations**: High-level `push()` and `pop()` operations with automatic alignment

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:349-391](), [VTIL-Architecture/routine/basic_block.hpp:417-437]()

## Operands and Register System

### Operand Structure

The `operand` struct uses a `std::variant` to represent either register references or immediate values:

```mermaid
graph TB
    subgraph "Operand Variant System"
        OP["operand"]
        VAR["std::variant<immediate_t, register_t>"]
        
        subgraph "immediate_t"
            IVAL["ival/uval: intptr_t/uintptr_t"]
            BITS["bit_count: bitcnt_t"]
        end
        
        subgraph "register_desc (register_t)"
            FLAGS["flags: register_flag"]
            ID["combined_id: uint64_t"]
            BITCNT["bit_count: bitcnt_t"]
            OFFSET["bit_offset: bitcnt_t"]
        end
    end
    
    OP --> VAR
    VAR --> IVAL
    VAR --> BITS
    VAR --> FLAGS
    VAR --> ID
    VAR --> BITCNT
    VAR --> OFFSET
```

**Sources:** [VTIL-Architecture/arch/operands.hpp:40-148](), [VTIL-Architecture/arch/register_desc.hpp:92-340]()

### Register Descriptor Properties

Register descriptors encode rich metadata about register usage:

| Flag | Purpose |
|------|---------|
| `register_physical` | Hardware register vs. virtual register |
| `register_local` | Temporary register local to the current basic block |
| `register_flags` | CPU flags register |
| `register_stack_pointer` | Stack pointer register |
| `register_volatile` | Register value can change spontaneously |
| `register_readonly` | Register cannot be written |

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:41-88]()

## VTIL Instruction Set

VTIL implements a RISC-like instruction set with the following categories:

### Instruction Categories

| Category | Instructions | Purpose |
|----------|-------------|---------|
| **Data/Memory** | `mov`, `movsx`, `str`, `ldd` | Data movement and memory access |
| **Arithmetic** | `add`, `sub`, `mul`, `div`, `neg` | Mathematical operations |
| **Bitwise** | `and`, `or`, `xor`, `shl`, `shr` | Bit manipulation |
| **Conditional** | `tg`, `te`, `tl`, `ifs` | Comparison and conditional assignment |
| **Control Flow** | `jmp`, `js`, `vexit`, `vxcall` | Branch and call operations |
| **Special** | `nop`, `vemit`, `sfence`, `vpinr` | Utility and virtualization support |

```mermaid
graph TD
    subgraph "VTIL Instruction Set Architecture"
        subgraph "Data Movement"
            MOV["mov: reg ← reg/imm"]
            MOVSX["movsx: reg ← sx(reg/imm)"]
            STR["str: [reg+imm] ← reg/imm"]
            LDD["ldd: reg ← [reg+imm]"]
        end
        
        subgraph "Arithmetic Operations"
            ADD["add: reg ← reg + reg/imm"]
            SUB["sub: reg ← reg - reg/imm"]
            MUL["mul: reg ← reg * reg/imm"]
            DIV["div: reg ← reg / reg/imm"]
        end
        
        subgraph "Control Flow"
            JMP["jmp: goto reg/imm"]
            JS["js: goto reg ? reg/imm : reg/imm"]
            VEXIT["vexit: exit to reg/imm"]
            VXCALL["vxcall: call reg/imm"]
        end
        
        subgraph "Special Instructions"
            VEMIT["vemit: emit raw opcode"]
            VPINR["vpinr: pin register read"]
            SFENCE["sfence: memory barrier"]
        end
    end
```

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:41-185]()

### Instruction Restrictions

VTIL instructions follow two fundamental restrictions:
1. **Single Write Operation**: Each instruction may perform at most one write operation (register or memory)
2. **Single Memory Access**: Each instruction may access at most one memory location

These restrictions simplify analysis and optimization by ensuring predictable side effects.

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:36-40]()

## Iterator System and Path Analysis

Basic block iterators support advanced traversal patterns for cross-block analysis:

### Path Restriction Features

- **Unrestricted traversal**: Iterator can follow any control flow path
- **Path-restricted traversal**: Iterator constrained to paths leading to/from specific blocks
- **Cross-block enumeration**: Automatic traversal across basic block boundaries
- **Modification tracking**: Iterator invalidation on instruction stream changes

```mermaid
graph LR
    subgraph "Iterator Path Traversal"
        START["start_block"]
        TARGET["target_block"]
        
        subgraph "Path Enumeration"
            ITER["base_iterator"]
            RESTRICT["restrict_path(target, fwd)"]
            ENUM["enum_paths(fwd, callback)"]
        end
        
        subgraph "Control Flow"
            BB1["basic_block 1"]
            BB2["basic_block 2"]
            BB3["basic_block 3"]
            BB4["basic_block 4"]
        end
    end
    
    START --> BB1
    BB1 --> BB2
    BB1 --> BB3
    BB2 --> BB4
    BB3 --> BB4
    BB4 --> TARGET
    
    ITER --> RESTRICT
    RESTRICT --> ENUM
    ENUM --> BB2
    ENUM --> BB3
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:163-212]()

The iterator system enables sophisticated analysis patterns such as:
- Forward/backward data flow analysis
- Cross-block variable liveness tracking  
- Path-sensitive symbolic execution
- Optimization pass validation

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:88-231]()

---

# Page: Routines and Control Flow

# Routines and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/misc/debug.hpp](VTIL-Architecture/misc/debug.hpp)
- [VTIL-Architecture/routine/routine.cpp](VTIL-Architecture/routine/routine.cpp)
- [VTIL-Architecture/routine/routine.hpp](VTIL-Architecture/routine/routine.hpp)
- [VTIL-Architecture/routine/routine_helpers.hpp](VTIL-Architecture/routine/routine_helpers.hpp)
- [VTIL-Architecture/routine/serialization.cpp](VTIL-Architecture/routine/serialization.cpp)
- [VTIL-Architecture/routine/serialization.hpp](VTIL-Architecture/routine/serialization.hpp)

</details>



This section covers the VTIL routine system, which represents complete functions or procedures as control flow graphs. A routine contains basic blocks connected by control flow edges, manages calling conventions, provides path analysis capabilities, and supports serialization. For information about individual instructions and basic blocks, see [Instructions and Basic Blocks](#3.1). For details on symbolic execution across routines, see [Tracing and Analysis](#4.2).

## Routine Structure

The `routine` struct serves as the top-level container for a function's control flow graph. Each routine represents a complete procedure with an entry point, basic blocks, and inter-block connections.

```mermaid
graph TD
    routine["routine"]
    routine --> arch_id["architecture_identifier arch_id"]
    routine --> entry_point["basic_block* entry_point"]
    routine --> explored_blocks["unordered_map<vip_t, basic_block*> explored_blocks"]
    routine --> path_cache["path_map path_cache"]
    routine --> conventions["call_convention structures"]
    routine --> mutex["recursive_mutex mutex"]
    
    explored_blocks --> bb1["basic_block VIP:0x1000"]
    explored_blocks --> bb2["basic_block VIP:0x2000"]
    explored_blocks --> bb3["basic_block VIP:0x3000"]
    
    bb1 --> bb2
    bb1 --> bb3
    bb2 --> bb3
```

**Core Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `arch_id` | `architecture_identifier` | Physical architecture (x86, AMD64, ARM64, virtual) |
| `entry_point` | `basic_block*` | First block executed in the routine |
| `explored_blocks` | `unordered_map<vip_t, basic_block*>` | Maps virtual instruction pointers to blocks |
| `mutex` | `recursive_mutex` | Thread-safety for concurrent access |
| `path_cache` | `path_map` | Cached reachability information between blocks |

Sources: [VTIL-Architecture/routine/routine.hpp:59-110]()

## Control Flow Graph Management

The routine manages basic blocks as nodes in a directed graph, where edges represent possible control flow transfers. Each block maintains forward (`next`) and backward (`prev`) references to connected blocks.

### Block Creation and Lookup

```mermaid
graph LR
    create_block["routine::create_block()"] --> check_exists["Check explored_blocks map"]
    check_exists --> exists["Block exists?"]
    exists -->|Yes| return_existing["Return existing block"]
    exists -->|No| allocate["Allocate new basic_block"]
    allocate --> set_entry["Set entry_point if first"]
    set_entry --> link_blocks["Link to source block"]
    link_blocks --> explore_paths["Call explore_paths()"]
    explore_paths --> return_new["Return new block"]
```

The `create_block()` method implements block creation with automatic linking:

- Checks `explored_blocks` map for existing block at VIP
- Creates new `basic_block` instance if not found
- Sets `entry_point` for first block created
- Establishes bidirectional links between source and target blocks
- Updates path cache through `explore_paths()`

**Key Methods**

| Method | Purpose |
|--------|---------|
| `create_block(vip_t, basic_block* src)` | Creates or finds block, links from source |
| `find_block(vip_t)` | Returns block pointer or nullptr |
| `get_block(vip_t)` | Returns block pointer, throws if not found |
| `delete_block(basic_block*)` | Removes block and updates caches |

Sources: [VTIL-Architecture/routine/routine.cpp:172-212](), [VTIL-Architecture/routine/routine.cpp:214-268]()

## Path Analysis and Caching

The routine maintains a comprehensive path cache to optimize reachability queries between basic blocks. This cache supports both forward and backward path analysis for optimization passes and symbolic execution.

### Path Cache Structure

```mermaid
graph TD
    path_map["path_map path_cache"]
    path_map --> src1["basic_block* src1"]
    path_map --> src2["basic_block* src2"]
    path_map --> src3["basic_block* src3"]
    
    src1 --> dst_map1["map<basic_block*, path_set>"]
    src2 --> dst_map2["map<basic_block*, path_set>"]
    src3 --> dst_map3["map<basic_block*, path_set>"]
    
    dst_map1 --> dst1["dst1 -> {blocks on path}"]
    dst_map1 --> dst2["dst2 -> {blocks on path}"]
    dst_map2 --> dst3["dst3 -> {blocks on path}"]
```

The cache structure `path_map` maps each source block to destinations, where each destination maps to the set of all blocks reachable on paths between source and destination.

**Path Operations**

| Method | Purpose |
|--------|---------|
| `get_path(src, dst)` | Returns set of blocks on paths from src to dst |
| `has_path(src, dst)` | Checks if path exists between blocks |
| `is_looping(block)` | Detects if block is part of a loop |
| `explore_paths(block)` | Updates cache for new block connections |
| `flush_paths()` | Rebuilds entire path cache |

The `explore_paths()` method implements transitive closure updates when new edges are added to the control flow graph, ensuring the cache remains consistent.

Sources: [VTIL-Architecture/routine/routine.cpp:33-148]()

## Calling Conventions

Routines maintain multiple calling convention specifications to handle different call types within the same procedure.

```mermaid
graph LR
    routine_convention["routine_convention"] --> main_entry["Main routine entry point"]
    subroutine_convention["subroutine_convention"] --> default_calls["Default VXCALL convention"]
    spec_conventions["spec_subroutine_conventions"] --> specialized_calls["VIP-specific VXCALL conventions"]
    
    spec_conventions --> vip1["VIP 0x1234 -> custom convention"]
    spec_conventions --> vip2["VIP 0x5678 -> custom convention"]
```

**Convention Types**

| Field | Purpose |
|-------|---------|
| `routine_convention` | Convention for routine entry point |
| `subroutine_convention` | Default convention for VXCALL instructions |
| `spec_subroutine_conventions` | VIP-specific VXCALL conventions |

Methods `get_cconv(vip_t)` and `set_cconv(vip_t, call_convention)` manage specialized calling conventions for specific call sites.

Sources: [VTIL-Architecture/routine/routine.hpp:92-103](), [VTIL-Architecture/routine/routine.cpp:192-206]()

## Instruction Enumeration

The routine provides sophisticated enumeration capabilities for traversing instructions across basic block boundaries with path constraints.

### Forward and Backward Enumeration

```mermaid
graph LR
    enumerate_fwd["routine::enumerate()"] --> path_check["Check allowed paths"]
    path_check --> visit_set["Maintain visit set"]
    visit_set --> recurse_next["Recurse through next blocks"]
    
    enumerate_bwd["routine::enumerate_bwd()"] --> path_check_bwd["Check reverse paths"]
    path_check_bwd --> visit_set_bwd["Maintain visit set"]
    visit_set_bwd --> recurse_prev["Recurse through prev blocks"]
```

The enumeration system supports:

- **Forward enumeration**: `[src, dst)` or `[src, any exit]`
- **Backward enumeration**: `[src, dst)` or `[src, entry point]`
- **Path constraints**: Restrict enumeration to specific paths
- **Visit tracking**: Prevent infinite loops in cyclic graphs

**Template Parameters**

| Parameter | Purpose |
|-----------|---------|
| `callback` | Function invoked for each instruction |
| `iterator_type` | Instruction iterator type |

The callback receives `enumerator::tagged_order` allowing control over enumeration continuation and breaking.

Sources: [VTIL-Architecture/routine/routine_helpers.hpp:124-221]()

## Analysis Support

### Depth-Ordered Analysis

The routine provides dependency-aware block ordering for parallel analysis passes.

```mermaid
graph TD
    get_depth_ordered_list["get_depth_ordered_list(bool fwd)"] --> cache_check["Check depth_ordered_list_cache"]
    cache_check --> cached["Cache valid?"]
    cached -->|Yes| return_cache["Return cached list"]
    cached -->|No| compute["Compute ordering"]
    
    compute --> start_points["Identify start points"]
    start_points --> fwd_check["Forward analysis?"]
    fwd_check -->|Yes| entry["Start from entry_point"]
    fwd_check -->|No| exits["Start from exit blocks"]
    
    entry --> level_process["Process by dependency levels"]
    exits --> level_process
    level_process --> conflict_detect["Detect circular dependencies"]
    conflict_detect --> merge_streams["Merge compatible streams"]
    merge_streams --> cache_result["Cache and return"]
```

The algorithm produces `depth_placement` structures containing:

- `level_dependency`: Dependency level for parallel analysis
- `level_depth`: Depth from start points  
- `block`: Pointer to the basic block

Sources: [VTIL-Architecture/routine/routine.cpp:287-409]()

### Statistics and Metrics

```mermaid
graph LR
    routine_stats["Routine Statistics"] --> num_blocks["num_blocks()"]
    routine_stats --> num_instructions["num_instructions()"]
    routine_stats --> num_branches["num_branches()"]
    
    num_blocks --> explored_count["explored_blocks.size()"]
    num_instructions --> sum_block_sizes["Sum block->size()"]
    num_branches --> sum_next_sizes["Sum block->next.size()"]
```

These methods provide complexity metrics for analysis and optimization decisions.

Sources: [VTIL-Architecture/routine/routine.cpp:413-448]()

## Serialization Format

VTIL routines support binary serialization for persistent storage and cross-session analysis.

### File Format Structure

```mermaid
graph TD
    file_header["file_header"] --> magic1["magic_1: 'LITV'"]
    file_header --> arch["architecture_identifier"]
    file_header --> zero["zero_pad: 0"]
    file_header --> magic2["magic_2: 0xDEAD"]
    
    file_header --> entry_vip["entry_point VIP"]
    entry_vip --> conventions["calling conventions"]
    conventions --> block_count["number of blocks"]
    block_count --> block_data["serialized blocks"]
```

**Serialization Process**

1. **Header**: Magic numbers and architecture identifier
2. **Entry point**: VIP of entry basic block
3. **Conventions**: All calling convention structures
4. **Block count**: Number of basic blocks to follow
5. **Block data**: Each block with instruction sequences and links

**Cross-Reference Resolution**

The serialization system handles pointer references by:
- Converting block pointers to VIPs during serialization
- Rebuilding block links during deserialization
- Reconstructing path cache after complete deserialization

Methods `save_routine()` and `load_routine()` provide convenient file I/O interfaces.

Sources: [VTIL-Architecture/routine/serialization.cpp:36-241](), [VTIL-Architecture/routine/serialization.hpp:224-235]()

## Thread Safety

The routine system implements comprehensive thread safety through recursive mutexes and atomic operations.

```mermaid
graph LR
    thread_safety["Thread Safety"] --> mutex_protection["recursive_mutex mutex"]
    thread_safety --> atomic_ops["relaxed_atomic fields"]
    thread_safety --> epoch_tracking["epoch-based modification tracking"]
    
    mutex_protection --> block_ops["Block creation/deletion"]
    mutex_protection --> path_ops["Path cache operations"]
    atomic_ops --> internal_id["last_internal_id"]
    atomic_ops --> opt_count["local_opt_count"]
    epoch_tracking --> cfg_epoch["CFG modification detection"]
    epoch_tracking --> general_epoch["General modification detection"]
```

**Synchronization Strategy**

- All structural modifications acquire `routine::mutex`
- Atomic fields avoid locking for frequently accessed counters
- Epoch counters enable efficient change detection
- Cache invalidation occurs on structural changes

The `signal_modification()` and `signal_cfg_modification()` methods update epochs to notify external observers of changes.

Sources: [VTIL-Architecture/routine/routine.hpp:67-133]()

---

# Page: Registers and Architecture

# Registers and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



This page covers VTIL's register system and architecture support framework. It explains register descriptors (`register_desc`), register flags and types, multi-architecture support, and how registers integrate with the VTIL intermediate representation. For information about how registers are used within instructions and operands, see [Instructions and Basic Blocks](#3.1). For details on symbolic execution with registers, see [Symbolic Execution System](#4).

## Register Descriptor Structure

The core of VTIL's register system is the `register_desc` structure, which provides a unified way to represent registers across different architectures. Each register descriptor contains complete information about the register's properties, size, location, and behavior.

### Register Descriptor Components

```mermaid
graph TB
    subgraph "register_desc Structure"
        FLAGS["flags: register_flag<br/>• Physical/Virtual<br/>• Local/Global<br/>• Special properties"]
        
        ID["combined_id: uint64_t<br/>• local_id: 56 bits<br/>• architecture: 8 bits"]
        
        SIZE["bit_count: bitcnt_t<br/>• Size in bits"]
        
        OFFSET["bit_offset: bitcnt_t<br/>• Offset within register"]
        
        WEAK["weak_id<br/>• flags + combined_id<br/>• Architecture-agnostic identifier"]
    end
    
    subgraph "Helper Methods"
        VALIDATION["is_valid()<br/>• Validates constraints<br/>• Checks flag combinations"]
        
        PROPERTIES["Property Queries<br/>• is_physical()<br/>• is_local()<br/>• is_special()"]
        
        MANIPULATION["Register Manipulation<br/>• select()<br/>• resize()<br/>• rebase()"]
        
        MASK["get_mask()<br/>• Returns bit mask<br/>• For 64-bit operations"]
    end
    
    FLAGS --> WEAK
    ID --> WEAK
    SIZE --> MASK
    OFFSET --> MASK
    
    style FLAGS fill:#f9f9f9
    style ID fill:#f9f9f9
    style SIZE fill:#f9f9f9
    style OFFSET fill:#f9f9f9
```

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:92-340]()

The `register_desc` structure uses a compact representation where the `combined_id` field packs both the register's local identifier and architecture information. The `weak_id` substructure provides an architecture-agnostic way to identify registers by combining flags with the combined identifier.

## Register Types and Flags

VTIL categorizes registers using a comprehensive flag system that describes their properties and intended usage within the virtual machine.

### Register Flag Hierarchy

```mermaid
graph TD
    subgraph "Base Categories"
        VIRTUAL["register_virtual (0)<br/>Default pure virtual register"]
        PHYSICAL["register_physical<br/>Maps to hardware register"]
        LOCAL["register_local<br/>Temporary within basic block"]
    end
    
    subgraph "Special Purpose Registers"
        FLAGS["register_flags<br/>CPU flags register"]
        SP["register_stack_pointer<br/>Stack pointer register"]
        IMGBASE["register_image_base<br/>Image base alias"]
        UNDEF["register_undefined<br/>Undefined/unknown value"]
    end
    
    subgraph "Behavioral Flags"
        VOLATILE["register_volatile<br/>Can change spontaneously"]
        READONLY["register_readonly<br/>Read-only register"]
        INTERNAL["register_internal<br/>Internal use register"]
    end
    
    subgraph "Predefined Special Registers"
        REG_SP["REG_SP<br/>Stack pointer"]
        REG_FLAGS["REG_FLAGS<br/>CPU flags"]
        REG_IMGBASE["REG_IMGBASE<br/>Image base"]
        UNDEFINED_REG["UNDEFINED<br/>Undefined register"]
    end
    
    PHYSICAL --> FLAGS
    PHYSICAL --> SP
    VIRTUAL --> IMGBASE
    VIRTUAL --> UNDEF
    
    FLAGS --> REG_FLAGS
    SP --> REG_SP
    IMGBASE --> REG_IMGBASE
    UNDEF --> UNDEFINED_REG
    
    style VIRTUAL fill:#e3f2fd
    style PHYSICAL fill:#f3e5f5
    style FLAGS fill:#fff3e0
    style SP fill:#fff3e0
```

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:41-88](), [VTIL-Architecture/arch/register_desc.hpp:400-407]()

| Register Type | Purpose | Constraints |
|---------------|---------|-------------|
| `register_virtual` | Pure virtual registers for intermediate values | No hardware mapping required |
| `register_physical` | Hardware-mapped registers | Must correspond to actual CPU registers |
| `register_local` | Temporary registers within a basic block | Scoped to single basic block |
| `register_flags` | CPU flags register | Physical, non-volatile, writable |
| `register_stack_pointer` | Stack pointer | Physical, non-volatile, writable |
| `register_image_base` | Image base reference | Virtual, non-volatile, read-only |
| `register_undefined` | Represents undefined/unknown values | Virtual, volatile, writable |

## Architecture Support System

VTIL supports multiple processor architectures through a unified register casting and identification system. Each architecture provides its own register mappings and naming conventions.

### Multi-Architecture Framework

```mermaid
graph TB
    subgraph "Architecture Identifiers"
        AMD64["architecture_amd64<br/>x86-64 architecture"]
        X86["architecture_x86<br/>32-bit x86 architecture"]
        ARM64["architecture_arm64<br/>AArch64 architecture"]
        DEFAULT["architecture_default<br/>Platform-dependent default"]
    end
    
    subgraph "Register Casting System"
        CAST_TEMPLATE["register_cast&lt;T&gt;<br/>Template for register conversion"]
        
        X86_CAST["register_cast&lt;x86_reg&gt;<br/>Capstone x86 register conversion"]
        ARM64_CAST["register_cast&lt;arm64_reg&gt;<br/>Capstone ARM64 register conversion"]
        VTIL_CAST["register_cast&lt;register_desc&gt;<br/>Identity conversion"]
    end
    
    subgraph "Architecture-Specific Details"
        X86_REGS["x86/amd64 registers<br/>• RSP/ESP → stack pointer<br/>• EFLAGS → flags register<br/>• General purpose registers"]
        
        ARM64_REGS["ARM64 registers<br/>• SP → stack pointer<br/>• NZCV → flags register<br/>• General purpose registers"]
    end
    
    AMD64 --> X86_CAST
    X86 --> X86_CAST
    ARM64 --> ARM64_CAST
    
    X86_CAST --> X86_REGS
    ARM64_CAST --> ARM64_REGS
    
    CAST_TEMPLATE --> X86_CAST
    CAST_TEMPLATE --> ARM64_CAST
    CAST_TEMPLATE --> VTIL_CAST
    
    style AMD64 fill:#f9f9f9
    style X86 fill:#f9f9f9
    style ARM64 fill:#f9f9f9
```

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:346-396](), [VTIL-Common/arch/arch_size.hpp:41-48]()

The register casting system allows seamless conversion from architecture-specific register types (such as Capstone's `x86_reg` or `arm64_reg`) to VTIL's unified `register_desc` format. This enables VTIL to work with multiple disassemblers and architectures while maintaining a consistent internal representation.

## Integration with VTIL IR

Registers are deeply integrated into VTIL's intermediate representation through operands, instructions, and basic blocks. The register system provides the foundation for symbolic execution and optimization passes.

### Register Usage in VTIL IR

```mermaid
graph LR
    subgraph "Basic Block Operations"
        BB["basic_block"]
        TMP_METHOD["tmp(bitcnt_t size)<br/>Allocates temporary registers"]
        LAST_TEMP["last_temporary_index<br/>Tracks temporary allocation"]
    end
    
    subgraph "Operand System"
        OPERAND["operand"]
        REG_VARIANT["register_t variant<br/>Holds register_desc"]
        IMM_VARIANT["immediate_t variant<br/>Holds immediate values"]
    end
    
    subgraph "Instruction System"
        INSTRUCTION["instruction"]
        OPERANDS_VEC["operands: vector&lt;operand&gt;"]
        MEMORY_LOC["memory_location()<br/>Returns register + offset"]
    end
    
    subgraph "Register Operations"
        VALIDATION_INS["Instruction validation<br/>• Architecture matching<br/>• Physical register checks"]
        
        STACK_OPS["Stack Operations<br/>• push(operand)<br/>• pop(operand)<br/>• Stack pointer tracking"]
    end
    
    BB --> TMP_METHOD
    TMP_METHOD --> REG_VARIANT
    
    OPERAND --> REG_VARIANT
    OPERAND --> IMM_VARIANT
    
    INSTRUCTION --> OPERANDS_VEC
    OPERANDS_VEC --> OPERAND
    INSTRUCTION --> MEMORY_LOC
    
    REG_VARIANT --> VALIDATION_INS
    BB --> STACK_OPS
    
    style BB fill:#e3f2fd
    style OPERAND fill:#f3e5f5
    style INSTRUCTION fill:#fff3e0
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:339-347](), [VTIL-Architecture/arch/operands.hpp:40-148](), [VTIL-Architecture/routine/instruction.hpp:49-137]()

### Temporary Register Allocation

The `basic_block` class provides a `tmp()` method for allocating unique temporary registers within a basic block:

```cpp
register_desc tmp(bitcnt_t size) {
    return { register_local, last_temporary_index++, size };
}
```

This method creates local registers with incrementing indices, ensuring uniqueness within the block scope. Temporary registers use the `register_local` flag and are automatically managed by the basic block.

## Register Validation and Constraints

VTIL enforces strict validation rules for register descriptors to ensure consistency and detect invalid configurations. The validation system checks flag combinations, bit alignment, and architecture-specific constraints.

### Validation Rules

| Register Type | Required Properties | Forbidden Properties |
|---------------|-------------------|---------------------|
| Stack Pointer | `physical`, `!volatile`, `!readonly` | `local_id != 0` |
| Flags Register | `physical`, `!volatile`, `!readonly` | `local_id != 0` |
| Image Base | `virtual`, `!volatile`, `readonly` | `local_id != 0` |
| Undefined | `virtual`, `volatile`, `!readonly` | `local_id != 0` |
| Physical | `physical` | `local` |

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:178-247]()

The validation system also enforces bit alignment requirements, ensuring that register bit counts and offsets are properly aligned except for single-bit boolean registers.

## Special Register Operations

VTIL provides several utility functions and methods for working with special registers and performing common register operations.

### Register Manipulation Methods

```mermaid
graph LR
    subgraph "Size and Position Operations"
        SELECT["select(bit_count, bit_offset)<br/>Create register with new size/offset"]
        RESIZE["resize(bit_count)<br/>Change register size"]
        REBASE["rebase(bit_offset)<br/>Change register offset"]
    end
    
    subgraph "Comparison Operations"
        OVERLAPS["overlaps(other)<br/>Check bit overlap between registers"]
        GET_MASK["get_mask()<br/>Get bit mask for register"]
    end
    
    subgraph "Special Register Helpers"
        MAKE_UNDEF["make_undefined(size)<br/>Create undefined register of size"]
        WEAK_ID["weaken()<br/>Get architecture-agnostic identifier"]
    end
    
    subgraph "Architecture Integration"
        REGISTER_CAST["register_cast&lt;T&gt;(value)<br/>Convert external register types"]
        ARCH_VALIDATION["Architecture validation<br/>in instruction insertion"]
    end
    
    SELECT --> GET_MASK
    RESIZE --> SELECT
    REBASE --> SELECT
    
    OVERLAPS --> GET_MASK
    MAKE_UNDEF --> SELECT
    
    REGISTER_CAST --> ARCH_VALIDATION
    
    style SELECT fill:#e3f2fd
    style OVERLAPS fill:#f3e5f5
    style MAKE_UNDEF fill:#fff3e0
```

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:278-291](), [VTIL-Architecture/arch/register_desc.hpp:407](), [VTIL-Architecture/routine/basic_block.cpp:296-302]()

The register system provides rich manipulation capabilities, allowing users to create register views with different sizes and offsets while maintaining the underlying register identity. The `overlaps()` method is particularly useful for alias analysis and register conflict detection in optimization passes.

---

# Page: Symbolic Execution System

# Symbolic Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/symex/pointer.cpp](VTIL-Architecture/symex/pointer.cpp)
- [VTIL-Architecture/symex/pointer.hpp](VTIL-Architecture/symex/pointer.hpp)
- [VTIL-Architecture/symex/variable.cpp](VTIL-Architecture/symex/variable.cpp)
- [VTIL-Architecture/symex/variable.hpp](VTIL-Architecture/symex/variable.hpp)
- [VTIL-Architecture/trace/cached_tracer.cpp](VTIL-Architecture/trace/cached_tracer.cpp)
- [VTIL-Architecture/trace/cached_tracer.hpp](VTIL-Architecture/trace/cached_tracer.hpp)
- [VTIL-Architecture/trace/tracer.cpp](VTIL-Architecture/trace/tracer.cpp)
- [VTIL-Architecture/trace/tracer.hpp](VTIL-Architecture/trace/tracer.hpp)
- [VTIL-Compiler/optimizer/mov_propagation_pass.cpp](VTIL-Compiler/optimizer/mov_propagation_pass.cpp)
- [VTIL-SymEx/expressions/expression.cpp](VTIL-SymEx/expressions/expression.cpp)
- [VTIL-SymEx/expressions/expression.hpp](VTIL-SymEx/expressions/expression.hpp)

</details>



The Symbolic Execution System is VTIL-Core's foundation for program analysis and optimization. It provides symbolic representations of program state, including registers, memory locations, and arithmetic expressions, along with mechanisms to trace their values across instruction sequences and basic blocks.

This system enables sophisticated analysis capabilities such as constant propagation, dead code elimination, and variable dependency tracking. For information about how symbolic expressions are simplified and optimized, see [Expression Simplification](#5). For details about how symbolic execution integrates with compiler optimization passes, see [Compiler Framework](#6).

## Core Architecture

The symbolic execution system consists of four primary components that work together to model program behavior symbolically:

```mermaid
graph TB
    subgraph "Symbolic Execution Core"
        EXP["expression<br/>• Constants & Variables<br/>• Mathematical Operations<br/>• Expression Trees"]
        VAR["variable<br/>• Register Variables<br/>• Memory Variables<br/>• Program Point Binding"]
        PTR["pointer<br/>• Memory Addresses<br/>• Overlap Detection<br/>• Restricted Bases"]
        TRACE["tracer/cached_tracer<br/>• Forward/Backward Tracing<br/>• Cross-block Analysis<br/>• Variable Dependencies"]
    end
    
    subgraph "Integration Layer"
        ARCH["VTIL Architecture<br/>• instruction<br/>• basic_block<br/>• register_desc"]
        SIMPL["Expression Simplifier<br/>• Directive System<br/>• Pattern Matching"]
        OPT["Optimization Passes<br/>• mov_propagation_pass<br/>• dead_code_elimination"]
    end
    
    VAR --> EXP
    PTR --> VAR
    VAR --> TRACE
    EXP --> TRACE
    
    ARCH --> VAR
    ARCH --> TRACE
    EXP --> SIMPL
    TRACE --> OPT
    SIMPL --> OPT

    style EXP fill:#e1f5fe
    style TRACE fill:#f3e5f5
```

Sources: [VTIL-SymEx/expressions/expression.hpp:47-517](), [VTIL-Architecture/symex/variable.hpp:42-242](), [VTIL-Architecture/symex/pointer.hpp:37-105](), [VTIL-Architecture/trace/tracer.hpp:39-78]()

## Expression System

The `expression` class represents symbolic mathematical expressions as trees, supporting constants, variables, and operations. Expressions maintain partial knowledge about their values through bit vectors and provide evaluation capabilities.

### Expression Structure

```mermaid
graph TD
    subgraph "Expression Types"
        CONST["Constant Expression<br/>value: bit_vector<br/>size: bitcnt_t"]
        VAR_EXP["Variable Expression<br/>uid: unique_identifier<br/>size: bitcnt_t"]
        OP_EXP["Operation Expression<br/>op: operator_id<br/>lhs: expression_reference<br/>rhs: expression_reference"]
    end
    
    subgraph "Expression Properties"
        HASH["hash_value<br/>• Cached hash for performance<br/>• Used by simplifier cache"]
        SIG["expression_signature<br/>• Pattern matching<br/>• Optimization hints"]
        COMPLEX["complexity<br/>• Inverse reward function<br/>• Guides simplification"]
        DEPTH["depth<br/>• Tree depth counter<br/>• Performance optimization"]
    end
    
    subgraph "Expression Operations"
        UPDATE["update()<br/>• Recalculate properties<br/>• Propagate changes"]
        SIMPLIFY["simplify()<br/>• Invoke simplifier<br/>• Pattern matching"]
        RESIZE["resize()<br/>• Bit width conversion<br/>• Sign extension"]
        EQUALS["equals()/is_identical()<br/>• Equivalence checking<br/>• Identity comparison"]
    end
    
    VAR_EXP --> HASH
    CONST --> HASH
    OP_EXP --> HASH
    OP_EXP --> SIG
    OP_EXP --> COMPLEX
    OP_EXP --> DEPTH
    
    HASH --> UPDATE
    SIG --> SIMPLIFY
    COMPLEX --> SIMPLIFY
```

Sources: [VTIL-SymEx/expressions/expression.hpp:180-517](), [VTIL-SymEx/expressions/expression.cpp:34-1043]()

### Expression Reference System

The `expression_reference` class provides efficient reference-counted access to expressions with copy-on-write semantics, enabling transformation operations without unnecessary copying.

| Method | Purpose |
|--------|---------|
| `simplify()` | Apply simplification rules |
| `resize()` | Change bit width with sign handling |
| `transform()` | Apply transformations to expression tree |
| `make_lazy()` | Defer simplification for performance |

Sources: [VTIL-SymEx/expressions/expression.hpp:78-176](), [VTIL-SymEx/expressions/expression.cpp:974-1008]()

## Variable System

The `variable` class represents program variables at specific execution points, supporting both register and memory variables with precise access tracking capabilities.

### Variable Types and Binding

```mermaid
graph LR
    subgraph "Variable Binding"
        ITER["il_const_iterator<br/>• Program point<br/>• Basic block position<br/>• Instruction index"]
        VAR["variable<br/>• Descriptor<br/>• Access tracking<br/>• SSA properties"]
    end
    
    subgraph "Variable Types"
        REG["Register Variable<br/>register_desc<br/>• Physical/Virtual<br/>• Bit offset/count<br/>• Flags"]
        MEM["Memory Variable<br/>memory_t<br/>• pointer base<br/>• bit_count<br/>• Address expression"]
    end
    
    subgraph "Access Analysis"
        READ["read_by()<br/>• Instruction reads<br/>• Access details<br/>• Cross-block analysis"]
        WRITE["written_by()<br/>• Instruction writes<br/>• Partial writes<br/>• Access patterns"]
        ACCESS["accessed_by()<br/>• Combined access<br/>• Unknown detection<br/>• Call analysis"]
    end
    
    ITER --> VAR
    VAR --> REG
    VAR --> MEM
    
    VAR --> READ
    VAR --> WRITE
    VAR --> ACCESS
    
    style VAR fill:#e1f5fe
    style ACCESS fill:#f3e5f5
```

Sources: [VTIL-Architecture/symex/variable.hpp:118-242](), [VTIL-Architecture/symex/variable.cpp:32-698]()

### Access Details Structure

The `access_details` structure provides precise information about how instructions interact with variables:

| Field | Description |
|-------|-------------|
| `bit_offset` | Relative offset within variable (bits) |
| `bit_count` | Number of bits accessed |
| `read` | Whether instruction reads the variable |
| `write` | Whether instruction writes the variable |
| `unknown` | Whether access pattern is unknown |

Sources: [VTIL-Architecture/symex/variable.hpp:54-114]()

## Pointer System

The `pointer` class represents symbolic memory addresses with overlap detection and restricted base tracking for security-sensitive pointer analysis.

### Pointer Analysis Features

```mermaid
graph TB
    subgraph "Pointer Construction"
        BASE_EXP["Base Expression<br/>• Symbolic address<br/>• Mathematical operations<br/>• Variable references"]
        PTR["pointer<br/>• base: expression_reference<br/>• flags: register flags<br/>• xvalues: estimation"]
    end
    
    subgraph "Pointer Operations"
        OFFSET["Pointer Arithmetic<br/>operator+(intptr_t)<br/>operator-(intptr_t)<br/>Distance calculation"]
        OVERLAP["Overlap Analysis<br/>can_overlap()<br/>can_overlap_s()<br/>Security checks"]
        RESTRICT["Restricted Bases<br/>REG_SP, REG_IMGBASE<br/>User-expandable<br/>Security domains"]
    end
    
    BASE_EXP --> PTR
    PTR --> OFFSET
    PTR --> OVERLAP
    PTR --> RESTRICT
    
    style PTR fill:#e1f5fe
    style OVERLAP fill:#f3e5f5
```

Sources: [VTIL-Architecture/symex/pointer.hpp:37-105](), [VTIL-Architecture/symex/pointer.cpp:34-155]()

## Tracing System

The tracing system provides forward and backward symbolic execution capabilities, enabling analysis of variable values across instruction sequences and basic block boundaries.

### Tracer Architecture

```mermaid
graph TD
    subgraph "Base Tracer"
        TRACER["tracer<br/>• Basic implementation<br/>• Virtual interface<br/>• Lambda VM integration"]
        TRACE_VAR["trace(variable)<br/>• Single block tracing<br/>• Instruction simulation<br/>• Value propagation"]
        RTRACE_VAR["rtrace(variable)<br/>• Cross-block tracing<br/>• Path enumeration<br/>• Loop detection"]
    end
    
    subgraph "Cached Tracer"
        CACHE["cached_tracer<br/>• LRU caching<br/>• Thread-safe access<br/>• Performance optimization"]
        CACHE_MAP["cache: unordered_map<br/>• variable -> expression<br/>• Shared mutex<br/>• Cache invalidation"]
    end
    
    subgraph "Tracing Operations"
        EXP_TRACE["trace_exp()/rtrace_exp()<br/>• Expression tracing<br/>• Variable transformation<br/>• Batch processing"]
        PACK_TRACE["trace_p()/rtrace_p()<br/>• Packed tracing<br/>• Register optimization<br/>• Size reduction"]
    end
    
    TRACER --> TRACE_VAR
    TRACER --> RTRACE_VAR
    TRACER --> CACHE
    CACHE --> CACHE_MAP
    
    TRACE_VAR --> EXP_TRACE
    RTRACE_VAR --> EXP_TRACE
    EXP_TRACE --> PACK_TRACE
    
    style TRACER fill:#e1f5fe
    style CACHE fill:#f3e5f5
```

Sources: [VTIL-Architecture/trace/tracer.hpp:39-78](), [VTIL-Architecture/trace/tracer.cpp:33-563](), [VTIL-Architecture/trace/cached_tracer.hpp:37-88]()

### Tracing Process Flow

The tracing system follows a systematic approach to resolve variable values:

1. **Single Block Tracing** (`trace`): Analyzes variable definitions within a basic block by simulating instruction execution using a lambda virtual machine
2. **Cross-Block Tracing** (`rtrace`): Extends analysis across multiple blocks using path enumeration with loop detection and convergence analysis
3. **Partial Resolution**: Handles partial writes by combining multiple variable accesses to reconstruct complete values
4. **Expression Tracing**: Transforms entire expression trees by recursively tracing embedded variables

Sources: [VTIL-Architecture/trace/tracer.cpp:441-563]()

## Integration with Analysis

The symbolic execution system integrates deeply with VTIL's optimization framework, providing the foundation for various analysis passes.

### Usage in Optimization Passes

```mermaid
graph LR
    subgraph "Move Propagation Example"
        MOV_TRACER["mov_tracer<br/>• Extends cached_tracer<br/>• Restricts symbolic ops<br/>• Bypass mechanism"]
        MOV_PASS["mov_propagation_pass<br/>• Constant propagation<br/>• Register forwarding<br/>• Dead move elimination"]
    end
    
    subgraph "Analysis Operations"
        ALIVE["aux::is_alive()<br/>• Variable liveness<br/>• Usage analysis<br/>• Dead code detection"]
        ACCESS_CHECK["variable access methods<br/>• read_by/written_by<br/>• Instruction analysis<br/>• Memory disambiguation"]
    end
    
    MOV_TRACER --> MOV_PASS
    MOV_PASS --> ALIVE
    MOV_PASS --> ACCESS_CHECK
    
    style MOV_TRACER fill:#e1f5fe
    style ALIVE fill:#f3e5f5
```

Sources: [VTIL-Compiler/optimizer/mov_propagation_pass.cpp:34-195]()

### Memory and Register Analysis

The symbolic execution system provides comprehensive support for analyzing both register and memory operations:

| Analysis Type | Capabilities |
|---------------|-------------|
| **Register Analysis** | Bit-level precision, partial register tracking, calling convention support |
| **Memory Analysis** | Pointer aliasing, overlap detection, stack analysis, heap disambiguation |
| **Cross-Block Analysis** | Path-sensitive analysis, loop handling, convergence detection |
| **Access Patterns** | Read/write tracking, unknown access detection, external call modeling |

Sources: [VTIL-Architecture/symex/variable.cpp:181-413]()

---

# Page: Symbolic Expressions and Variables

# Symbolic Expressions and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/symex/pointer.cpp](VTIL-Architecture/symex/pointer.cpp)
- [VTIL-Architecture/symex/pointer.hpp](VTIL-Architecture/symex/pointer.hpp)
- [VTIL-Architecture/symex/variable.cpp](VTIL-Architecture/symex/variable.cpp)
- [VTIL-Architecture/symex/variable.hpp](VTIL-Architecture/symex/variable.hpp)
- [VTIL-SymEx/expressions/expression.cpp](VTIL-SymEx/expressions/expression.cpp)
- [VTIL-SymEx/expressions/expression.hpp](VTIL-SymEx/expressions/expression.hpp)

</details>



## Purpose and Scope

This document covers VTIL's symbolic execution foundation: symbolic expressions, variables, and pointers. These components form the core representation used throughout VTIL's analysis and optimization passes to model program state and behavior symbolically rather than concretely.

This page focuses on the data structures and their immediate operations. For information about tracing and analysis algorithms that use these structures, see [Tracing and Analysis](#4.2). For expression simplification and optimization, see [Expression Simplification](#5).

## Overview

VTIL's symbolic execution system represents program state using three primary abstractions:

- **Symbolic Expressions**: Tree-structured mathematical expressions that can represent both concrete values and symbolic computations
- **Variables**: SSA-like bindings of registers or memory locations to specific program points
- **Pointers**: Memory address abstractions with overlap analysis capabilities

These work together to enable program analysis without concrete execution, allowing VTIL to reason about code behavior across multiple execution paths.

```mermaid
graph TD
    subgraph "Symbolic Execution Foundation"
        EXP["expression<br/>• Tree structure<br/>• Constants & variables<br/>• Mathematical operators<br/>• Lazy evaluation"]
        VAR["variable<br/>• Register/memory binding<br/>• Iterator tracking<br/>• Access analysis<br/>• SSA constraints"]
        PTR["pointer<br/>• Memory addresses<br/>• Overlap detection<br/>• Restricted bases<br/>• X-value disambiguation"]
    end
    
    subgraph "Usage Context"
        TRACER["Symbolic Tracing"]
        SIMPLIFIER["Expression Simplification"]
        COMPILER["Optimization Passes"]
    end
    
    VAR --> EXP
    PTR --> EXP
    EXP --> TRACER
    VAR --> TRACER
    PTR --> TRACER
    
    EXP --> SIMPLIFIER
    TRACER --> COMPILER
    SIMPLIFIER --> COMPILER
```

Sources: [VTIL-SymEx/expressions/expression.hpp:180-487](), [VTIL-Architecture/symex/variable.hpp:119-242](), [VTIL-Architecture/symex/pointer.hpp:41-105]()

## Expression Structure and Types

### Core Expression Class

The `expression` class represents symbolic mathematical expressions as trees. Each expression can be a constant, symbolic variable, or mathematical operation combining sub-expressions.

```mermaid
graph TD
    subgraph "Expression Types"
        CONST["Constant Expression<br/>value: bit_vector<br/>size: bitcnt_t"]
        VAR_EXP["Variable Expression<br/>uid: unique_identifier<br/>size: bitcnt_t"]
        OP_EXP["Operation Expression<br/>op: operator_id<br/>lhs: expression*<br/>rhs: expression*"]
    end
    
    subgraph "Expression Properties"
        COMPLEXITY["complexity: double<br/>depth: size_t<br/>hash_value: hash_t"]
        SIGNATURE["signature: expression_signature<br/>simplify_hint: bool<br/>is_lazy: bool"]
    end
    
    subgraph "Reference Management"
        REF["expression_reference<br/>• Shared ownership<br/>• Copy-on-write<br/>• Lazy simplification"]
        DELEGATE["expression_delegate<br/>• Write detection<br/>• Dirty tracking<br/>• Update management"]
    end
    
    CONST --> COMPLEXITY
    VAR_EXP --> COMPLEXITY  
    OP_EXP --> COMPLEXITY
    COMPLEXITY --> SIGNATURE
    
    REF --> CONST
    REF --> VAR_EXP
    REF --> OP_EXP
    DELEGATE --> REF
```

Sources: [VTIL-SymEx/expressions/expression.hpp:180-487](), [VTIL-SymEx/expressions/expression.cpp:32-1044]()

### Expression Operations

Expressions support a comprehensive set of mathematical and bitwise operations through the `math::operator_id` enumeration. The system handles type propagation, size management, and optimization hints automatically.

| Category | Operations | Notes |
|----------|------------|-------|
| Arithmetic | `add`, `subtract`, `multiply`, `divide` | Signed operations with overflow handling |
| Bitwise | `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not` | Full bit manipulation support |
| Comparison | `equal`, `less`, `greater`, `uless`, `ugreater` | Both signed and unsigned variants |
| Shifts | `shift_left`, `shift_right`, `rotate_left`, `rotate_right` | Bit shifting and rotation |
| Casting | `cast`, `ucast` | Size changing with sign extension control |

The expression system automatically handles size mismatches and promotes operands to appropriate sizes during operation construction.

Sources: [VTIL-SymEx/expressions/expression.cpp:120-393](), [VTIL-SymEx/expressions/expression.cpp:534-617]()

### Expression References and Performance

VTIL uses `expression_reference` for efficient memory management and copy-on-write semantics. This avoids expensive copying of large expression trees during transformations.

```mermaid
graph LR
    subgraph "Expression Storage"
        SHARED["shared_reference<expression><br/>• Reference counting<br/>• Atomic operations<br/>• Memory pooling"]
        
        EXP_REF["expression_reference<br/>• Copy-on-write<br/>• Lazy operations<br/>• Automatic simplification"]
        
        EXP_DEL["expression_delegate<br/>• Write detection<br/>• Dirty tracking<br/>• Update deferral"]
    end
    
    subgraph "Performance Features"
        LAZY["Lazy Evaluation<br/>• is_lazy flag<br/>• Deferred simplification<br/>• Batch operations"]
        
        CACHE["Simplification Cache<br/>• Hash-based lookup<br/>• Expression reuse<br/>• Memory efficiency"]
        
        XVAL["X-Values<br/>• Quick disambiguation<br/>• Pattern recognition<br/>• Fast equivalence"]
    end
    
    SHARED --> EXP_REF
    EXP_REF --> EXP_DEL
    EXP_REF --> LAZY
    EXP_REF --> CACHE
    EXP_REF --> XVAL
```

Sources: [VTIL-SymEx/expressions/expression.hpp:78-176](), [VTIL-SymEx/expressions/expression.cpp:975-1043]()

## Variables and SSA Constraints

### Variable Types

Variables in VTIL represent the state of storage locations (registers or memory) at specific program points. They enforce SSA-like constraints while handling the complexities of real assembly code.

```mermaid
graph TD
    subgraph "Variable Descriptor Types"
        REG_VAR["register_t<br/>typedef register_desc<br/>• Physical/virtual registers<br/>• Bit offset & count<br/>• Architecture flags"]
        
        MEM_VAR["memory_t<br/>• pointer base<br/>• bitcnt_t bit_count<br/>• Byte addressability"]
    end
    
    subgraph "Variable Binding"
        ITERATOR["il_const_iterator at<br/>• Block reference<br/>• Instruction position<br/>• Path restrictions"]
        
        FREE_FORM["free_form_iterator<br/>• Unbound variables<br/>• Global state<br/>• Read-only registers"]
    end
    
    subgraph "Variable State"
        BRANCH_DEP["is_branch_dependant<br/>• Loop detection<br/>• SSA violations<br/>• Control flow impact"]
        
        ACCESS["Access Analysis<br/>• read_by()<br/>• written_by()<br/>• accessed_by()"]
    end
    
    REG_VAR --> ITERATOR
    MEM_VAR --> ITERATOR
    ITERATOR --> FREE_FORM
    ITERATOR --> BRANCH_DEP
    BRANCH_DEP --> ACCESS
```

Sources: [VTIL-Architecture/symex/variable.hpp:119-242](), [VTIL-Architecture/symex/variable.cpp:415-478]()

### Variable Access Analysis

Variables can analyze how instructions access them, providing detailed information about read/write patterns and overlap detection.

```mermaid
graph TD
    subgraph "Access Detail Components"
        OFFSET["bit_offset<br/>• Relative position<br/>• Bit-level precision<br/>• Overlap calculation"]
        
        COUNT["bit_count<br/>• Size of access<br/>• Partial overlap support<br/>• Unknown size handling"]
        
        TYPE["Access Type<br/>• read: bool<br/>• write: bool<br/>• unknown: bool"]
    end
    
    subgraph "Analysis Functions"
        READ_BY["read_by(iterator, tracer)<br/>• Instruction analysis<br/>• Cross-block tracing<br/>• Calling conventions"]
        
        WRITTEN_BY["written_by(iterator, tracer)<br/>• Write detection<br/>• Stack purging<br/>• External calls"]
        
        ACCESSED_BY["accessed_by(iterator, tracer)<br/>• Combined analysis<br/>• Memory fencing<br/>• Unknown access"]
    end
    
    subgraph "Special Cases"
        CALL_CONV["Calling Conventions<br/>• Parameter registers<br/>• Return values<br/>• Volatile registers"]
        
        STACK_MGMT["Stack Management<br/>• Shadow space<br/>• Stack pointer access<br/>• Memory purging"]
    end
    
    OFFSET --> READ_BY
    COUNT --> READ_BY
    TYPE --> READ_BY
    
    READ_BY --> WRITTEN_BY
    WRITTEN_BY --> ACCESSED_BY
    
    ACCESSED_BY --> CALL_CONV
    ACCESSED_BY --> STACK_MGMT
```

Sources: [VTIL-Architecture/symex/variable.cpp:181-413](), [VTIL-Architecture/symex/variable.cpp:686-697]()

## Pointer Analysis and Memory Modeling

### Pointer Structure

The `pointer` class abstracts memory addresses for overlap analysis and disambiguation. It tracks both the symbolic expression representing the address and metadata for efficient comparison.

```mermaid
graph TD
    subgraph "Pointer Components"
        BASE["base: expression::reference<br/>• Symbolic address<br/>• Automatic simplification<br/>• Reference management"]
        
        FLAGS["flags: uint64_t<br/>• Register properties<br/>• Memory region hints<br/>• Access restrictions"]
        
        XVALS["xvalues: array<uint64_t><br/>• Disambiguation keys<br/>• Fast comparison<br/>• Hash-based lookup"]
    end
    
    subgraph "Restricted Bases"
        STACK_PTR["REG_SP<br/>Stack Pointer<br/>• Local variables<br/>• Function frames"]
        
        IMG_BASE["REG_IMGBASE<br/>Image Base<br/>• Global variables<br/>• Code sections"]
        
        CUSTOM["User-defined<br/>• Module bases<br/>• Heap regions<br/>• Special memory"]
    end
    
    subgraph "Overlap Analysis"
        CAN_OVERLAP["can_overlap()<br/>• Flag intersection<br/>• Memory region check<br/>• Conservative analysis"]
        
        CAN_OVERLAP_S["can_overlap_s()<br/>• Strict flag match<br/>• Precise regions<br/>• Optimistic analysis"]
        
        DISTANCE["operator-()<br/>• Constant displacement<br/>• X-value validation<br/>• Expression difference"]
    end
    
    BASE --> FLAGS
    FLAGS --> XVALS
    
    STACK_PTR --> CAN_OVERLAP
    IMG_BASE --> CAN_OVERLAP
    CUSTOM --> CAN_OVERLAP
    
    CAN_OVERLAP --> CAN_OVERLAP_S
    CAN_OVERLAP_S --> DISTANCE
```

Sources: [VTIL-Architecture/symex/pointer.hpp:41-105](), [VTIL-Architecture/symex/pointer.cpp:36-154]()

### Memory Access Patterns

Pointers enable sophisticated analysis of memory access patterns, supporting both conservative and optimistic overlap detection for different optimization scenarios.

| Analysis Type | Method | Use Case |
|---------------|---------|----------|
| Conservative | `can_overlap()` | Safety-critical optimizations |
| Optimistic | `can_overlap_s()` | Aggressive optimizations |
| Displacement | `operator-()` | Array indexing analysis |
| Offsetting | `operator+()` | Pointer arithmetic |

The system handles both simple constant offsets and complex symbolic expressions, maintaining accuracy while enabling efficient analysis.

Sources: [VTIL-Architecture/symex/pointer.cpp:114-154](), [VTIL-Architecture/symex/variable.cpp:58-177]()

## Integration and Usage Patterns

### Expression-Variable-Pointer Relationships

These three components work together to provide a complete symbolic execution foundation:

```mermaid
graph TD
    subgraph "Creation Flow"
        INST["VTIL Instruction<br/>• Operands<br/>• Memory access<br/>• Register references"]
        
        VAR_CREATE["Variable Creation<br/>variable(iterator, descriptor)<br/>• Register or memory<br/>• Iterator binding"]
        
        PTR_CREATE["Pointer Creation<br/>pointer(expression)<br/>• Address calculation<br/>• Flag inheritance"]
        
        EXP_CREATE["Expression Creation<br/>expression(uid, bitcount)<br/>• Symbolic representation<br/>• Tree construction"]
    end
    
    subgraph "Analysis Flow"
        ACCESS["Access Analysis<br/>• Overlap detection<br/>• Read/write patterns<br/>• Cross-instruction"]
        
        SIMPLIFY["Simplification<br/>• Expression reduction<br/>• Pattern matching<br/>• Optimization"]
        
        TRACE["Symbolic Tracing<br/>• State propagation<br/>• Path analysis<br/>• Value flow"]
    end
    
    INST --> VAR_CREATE
    VAR_CREATE --> EXP_CREATE
    VAR_CREATE --> PTR_CREATE
    PTR_CREATE --> EXP_CREATE
    
    EXP_CREATE --> ACCESS
    VAR_CREATE --> ACCESS
    PTR_CREATE --> ACCESS
    
    ACCESS --> SIMPLIFY
    SIMPLIFY --> TRACE
```

Sources: [VTIL-Architecture/symex/variable.cpp:415-433](), [VTIL-Architecture/symex/pointer.cpp:85-110](), [VTIL-SymEx/expressions/expression.hpp:235-250]()

### Convenience Wrappers

VTIL provides convenient wrappers for common variable and memory access patterns:

| Wrapper | Purpose | Example Usage |
|---------|---------|---------------|
| `CTX[register]` | Register variable creation | `CTX[REG_EAX]` |
| `MEMORY.qword[ptr]` | 64-bit memory access | `MEMORY.qword[stack_ptr + 8]` |
| `MEMORY.dword[ptr]` | 32-bit memory access | `MEMORY.dword[heap_base + offset]` |
| `MEMORY(ptr, bits)` | Arbitrary size access | `MEMORY(base_ptr, 128)` |

These wrappers automatically handle iterator binding and size specification, making symbolic variable creation more ergonomic in analysis code.

Sources: [VTIL-Architecture/symex/variable.hpp:284-337]()

---

# Page: Tracing and Analysis

# Tracing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/trace/cached_tracer.cpp](VTIL-Architecture/trace/cached_tracer.cpp)
- [VTIL-Architecture/trace/cached_tracer.hpp](VTIL-Architecture/trace/cached_tracer.hpp)
- [VTIL-Architecture/trace/tracer.cpp](VTIL-Architecture/trace/tracer.cpp)
- [VTIL-Architecture/trace/tracer.hpp](VTIL-Architecture/trace/tracer.hpp)
- [VTIL-Compiler/optimizer/mov_propagation_pass.cpp](VTIL-Compiler/optimizer/mov_propagation_pass.cpp)

</details>



This document covers the VTIL symbolic tracing system, which performs backward analysis to determine the symbolic values of variables at specific program points. The tracing system is fundamental to VTIL's optimization capabilities and enables cross-block analysis of variable dependencies.

For information about symbolic expressions and variables that are traced, see [Symbolic Expressions and Variables](#4.1). For details on how traced expressions are translated back to instructions, see [Expression Translation](#4.3).

## Overview

The VTIL tracing system provides backward symbolic analysis by tracking how variables are defined and modified throughout program execution. This enables the system to determine the symbolic value of any variable at any program point by analyzing the sequence of operations that contributed to its current state.

## Tracer Class Hierarchy

The tracing system is built around a base `tracer` class with specialized implementations for different use cases:

```mermaid
classDiagram
    class tracer {
        +trace(variable) expression
        +rtrace(variable) expression
        +trace_exp(expression) expression
        +rtrace_exp(expression) expression
        +trace_p(variable) expression
        +rtrace_p(variable) expression
        +purify() tracer*
        +operator()(variable) expression
    }
    
    class cached_tracer {
        -cache unordered_map
        -mtx shared_mutex
        +trace(variable) expression
        +flush()
        +flush(basic_block*)
    }
    
    class mov_tracer {
        -bypass il_const_iterator
        +trace(variable) expression
    }
    
    tracer <|-- cached_tracer
    cached_tracer <|-- mov_tracer
    
    note for tracer "Base implementation provides\nlocal and cross-block tracing"
    note for cached_tracer "Adds LRU caching for\n~100x performance improvement"
    note for mov_tracer "Specialized tracer for\nmove propagation optimization"
```

Sources: [VTIL-Architecture/trace/tracer.hpp:43-79](), [VTIL-Architecture/trace/cached_tracer.hpp:42-87](), [VTIL-Compiler/optimizer/mov_propagation_pass.cpp:35-89]()

## Basic Tracing Operations

The `tracer` class provides several key methods for analyzing variable values:

| Method | Purpose | Scope |
|--------|---------|-------|
| `trace()` | Trace variable within its basic block | Local |
| `rtrace()` | Trace variable across entire routine | Cross-block |
| `trace_exp()` | Trace all variables in expression | Local |
| `rtrace_exp()` | Trace all variables in expression | Cross-block |
| `trace_p()` | Trace with register packing | Local |
| `rtrace_p()` | Trace with register packing | Cross-block |

### Local Tracing Process

The local tracing algorithm (`trace`) works backward through a single basic block:

```mermaid
flowchart TD
    A["trace(variable)"] --> B{"at.is_begin() or\nvolatile/readonly?"}
    B -->|Yes| C["Return variable as expression"]
    B -->|No| D["Search backward for\nwriting instruction"]
    D --> E{"Found writer?"}
    E -->|No| F["Return variable at\nblock beginning"]
    E -->|Yes| G{"Partial write?"}
    G -->|Yes| H["resolve_partial()"]
    G -->|No| I["Execute instruction\nwith lambda_vm"]
    H --> J["Combine parts and return"]
    I --> K{"Execution successful?"}
    K -->|Yes| L["Return traced value"]
    K -->|No| M["Return variable at\nnext instruction"]
```

Sources: [VTIL-Architecture/trace/tracer.cpp:445-534]()

### Cross-Block Tracing Process

The cross-block tracing algorithm (`rtrace`) extends analysis across the entire routine:

```mermaid
flowchart TD
    A["rtrace(variable)"] --> B["trace() within block"]
    B --> C{"Result has variables?"}
    C -->|No| D["Return result"]
    C -->|Yes| E["Enumerate predecessor paths"]
    E --> F["For each path"]
    F --> G["propagate() variables\nto predecessor block"]
    G --> H{"Propagation successful?"}
    H -->|No| I["Skip path"]
    H -->|Yes| J["Recursive rtrace()"]
    J --> K{"All paths same result?"}
    K -->|Yes| L["Return common result"]
    K -->|No| M["Mark as branch-dependent"]
    I --> F
    M --> N["Return branch-dependent result"]
```

Sources: [VTIL-Architecture/trace/tracer.cpp:283-439](), [VTIL-Architecture/trace/tracer.cpp:540-547]()

## Cached Tracer Optimization

The `cached_tracer` provides significant performance improvements through memoization:

### Cache Structure

- **Cache Type**: `std::unordered_map<symbolic::variable, symbolic::expression::reference>`
- **Thread Safety**: Uses `std::shared_mutex` for concurrent access
- **Performance**: Reduces tracing cost by approximately 100x
- **Cache Key**: Complete variable descriptor including position and register/memory details

### Cache Lookup Strategy

The cached tracer implements a sophisticated lookup strategy:

1. **Exact Match**: Direct lookup by variable key
2. **Superset Match**: Find cached entry with larger or equal size that overlaps
3. **Resize Result**: Shrink cached result to match requested size
4. **Cache Miss**: Fall back to base tracer implementation

Sources: [VTIL-Architecture/trace/cached_tracer.hpp:38-87](), [VTIL-Architecture/trace/cached_tracer.cpp:35-162]()

## Partial Write Resolution

When a variable is partially overwritten, the tracer must reconstruct the complete value by combining multiple parts:

```mermaid
flowchart LR
    A["Original Variable"] --> B["resolve_partial()"]
    B --> C["Trace Low Bits\n(if needed)"]
    B --> D["Trace Written Bits"]
    B --> E["Trace High Bits\n(if needed)"]
    C --> F["Combine with\nbitwise operations"]
    D --> F
    E --> F
    F --> G["Complete Variable Value"]
```

The `resolve_partial` function handles three scenarios:
- **Low part**: Bits below the written region
- **Written part**: The actual modified bits  
- **High part**: Bits above the written region

Sources: [VTIL-Architecture/trace/tracer.cpp:46-121]()

## Variable Transformation and Propagation

The tracing system uses several utility functions to handle complex scenarios:

### Variable Transformation

The `transform_variables` function applies transformations to all variables in an expression:

- Handles single variables as fast path
- Uses caching to avoid duplicate work
- Transforms variables through provided function
- Maintains expression structure while updating variables

### Cross-Block Propagation 

The `propagate` function moves variables between basic blocks:

- Validates variable position and type
- Handles register vs memory variables differently
- Propagates memory pointers recursively
- Adjusts stack pointer offsets between blocks
- Detects and handles infinite loops

Sources: [VTIL-Architecture/trace/tracer.cpp:125-163](), [VTIL-Architecture/trace/tracer.cpp:170-279]()

## Integration with Lambda VM

The tracer leverages the `lambda_vm` for instruction execution simulation:

### VM Hook Configuration

```mermaid
graph LR
    A["lambda_vm"] --> B["read_register hook"]
    A --> C["read_memory hook"] 
    A --> D["write_register hook"]
    A --> E["write_memory hook"]
    
    B --> F["trace(register_variable)"]
    C --> G["trace(memory_variable)"]
    D --> H["Capture result if\nmatches target register"]
    E --> I["Capture result if\nmatches target memory"]
```

This approach allows the tracer to symbolically execute individual instructions and capture their effects on the target variable.

Sources: [VTIL-Architecture/trace/tracer.cpp:499-534]()

## Usage in Optimization Passes

The tracing system is extensively used throughout VTIL's optimization passes. The `mov_propagation_pass` demonstrates typical usage patterns:

### Custom Tracer Implementation

Optimization passes often implement specialized tracers that override the base behavior for specific instruction types. The `mov_tracer` restricts tracing to only follow move instructions, preventing complex symbolic expressions during move propagation.

### Cross-Block Analysis Control

Passes control whether to use local or cross-block analysis based on variable scope:
- Local variables: Use `trace()` for intra-block analysis
- Global variables: Use `rtrace()` for inter-block analysis

Sources: [VTIL-Compiler/optimizer/mov_propagation_pass.cpp:33-194]()

---

# Page: Expression Translation

# Expression Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/symex/batch_translator.hpp](VTIL-Architecture/symex/batch_translator.hpp)
- [VTIL-Architecture/symex/translation.hpp](VTIL-Architecture/symex/translation.hpp)
- [VTIL-Common/util/finally.hpp](VTIL-Common/util/finally.hpp)

</details>



This document covers the expression translation system in VTIL-Core, which converts symbolic expressions back into VTIL instruction sequences. This system serves as the bridge between symbolic analysis and executable code generation, translating the results of symbolic execution and simplification back into concrete VTIL instructions.

For information about symbolic expressions and variables themselves, see [Symbolic Expressions and Variables](#4.1). For details on the tracing and analysis that produces these expressions, see [Tracing and Analysis](#4.2). For expression simplification that occurs before translation, see [Expression Simplification](#5).

## Translation Architecture

The expression translation system consists of two main components: a core translation engine and a batch translator with caching capabilities. The system operates by recursively decomposing symbolic expressions into their constituent operations and generating equivalent VTIL instruction sequences.

```mermaid
graph TD
    subgraph "Expression Translation System"
        SE["symbolic::expression"] --> TF["translate_expression()"]
        TF --> OM["map_operator()"]
        TF --> OH["Expression Handlers"]
        
        subgraph "Core Translation"
            OM --> LT["Lookup Table"]
            LT --> ID["instruction_desc*"]
            OH --> CV["Constants & Variables"]
            OH --> MO["Memory Operations"] 
            OH --> AO["Arithmetic Operations"]
            OH --> CO["Comparison Operations"]
        end
        
        subgraph "Batch Translation"
            BT["batch_translator"] --> TC["translation_cache"]
            BT --> TF
            TC --> OP["operand"]
        end
        
        TF --> OP
        ID --> INST["VTIL Instructions"]
        OP --> INST
    end
    
    SE --> BT
    INST --> BB["basic_block"]
```

**Translation System Architecture**

The translation process transforms symbolic expressions into operands and instructions that can be inserted into basic blocks. The system handles the complexity of mapping abstract mathematical operations to concrete VTIL instruction sequences.

Sources: [VTIL-Architecture/symex/translation.hpp:34-367](), [VTIL-Architecture/symex/batch_translator.hpp:31-75]()

## Operator Mapping System

The core of the translation system is the operator mapping mechanism, which maintains a lookup table that maps mathematical operator identifiers to their corresponding VTIL instruction descriptors.

```mermaid
graph LR
    subgraph "Operator Mapping Process"
        MOI["math::operator_id"] --> LT["Lookup Table"]
        LT --> ID["instruction_desc*"]
        
        subgraph "Lookup Table Construction"
            IL["get_instruction_list()"] --> IT["Iterate Instructions"]
            IT --> SO["Check symbolic_operator"]
            SO --> TBL["Fill Array Table"]
        end
        
        TBL --> LT
    end
    
    subgraph "Supported Operations"
        ARITH["Arithmetic<br/>add, sub, mul"]
        BIT["Bitwise<br/>and, or, xor"]
        SHIFT["Shifts<br/>shl, shr, rol, ror"]
        CMP["Comparisons<br/>gt, lt, eq"]
        CAST["Type Casts<br/>cast, ucast"]
    end
    
    ID --> ARITH
    ID --> BIT
    ID --> SHIFT
    ID --> CMP
    ID --> CAST
```

**Operator to Instruction Mapping**

The `map_operator` function creates a static lookup table during initialization by iterating through all available VTIL instructions and indexing them by their `symbolic_operator` field. This provides O(1) lookup time for translating mathematical operations to instruction descriptors.

| Operation Category | Example Operators | VTIL Instructions |
|-------------------|-------------------|-------------------|
| Arithmetic | `add`, `subtract`, `multiply` | `add`, `sub`, `mul` |
| Bitwise | `bitwise_and`, `bitwise_or`, `bitwise_xor` | `and`, `or`, `xor` |
| Shifts | `shift_left`, `shift_right`, `rotate_left` | `shl`, `shr`, `rol` |
| Comparisons | `greater`, `equal`, `less` | `tg`, `te`, `tl` |
| Casting | `cast`, `ucast` | `movsx`, `mov` |

Sources: [VTIL-Architecture/symex/translation.hpp:38-54]()

## Expression Handling Strategies

The translation system employs different strategies for handling various types of symbolic expressions, from simple constants to complex nested operations.

```mermaid
graph TD
    subgraph "Expression Types and Handlers"
        EXP["Expression Input"] --> CHK["Check Expression Type"]
        
        CHK --> CONST["Constants<br/>(operator_id::invalid + is_constant)"]
        CHK --> VAR["Variables<br/>(operator_id::invalid + is_variable)"]
        CHK --> OP["Operations<br/>(Valid operator_id)"]
        
        CONST --> IMM["Create Immediate<br/>operand"]
        
        VAR --> MEM["Memory Variable"]
        VAR --> REG["Register Variable"]
        MEM --> LDD["Generate LDD<br/>Instruction"]
        REG --> MOV["Generate MOV<br/>Instruction"]
        
        OP --> UNARY["Unary Operations<br/>(neg, not, popcnt)"]
        OP --> BINARY["Binary Operations<br/>(add, sub, and, or)"]
        OP --> SPECIAL["Special Operations<br/>(value_if, bit_test)"]
        
        UNARY --> SREG["Single Register<br/>Modification"]
        BINARY --> TREG["Two Register<br/>Operation"]
        SPECIAL --> CUSTOM["Custom Logic<br/>Implementation"]
    end
```

**Expression Handling Strategy Tree**

### Constants and Variables

For constant expressions, the system creates immediate operands directly from the constant value. Variable expressions require different handling based on whether they represent memory locations or register contents:

- **Memory variables**: Generate `ldd` (load double) instructions to read from memory
- **Register variables**: Generate `mov` instructions, with special handling for stack pointer adjustments

### Memory Access Translation

Memory access translation handles both simple stack-relative accesses and complex memory addressing modes:

```mermaid
graph TD
    subgraph "Memory Access Translation"
        MEMVAR["Memory Variable"] --> STACK["Stack Access Check"]
        STACK --> SIMPLE["Simple SP + displacement"]
        STACK --> COMPLEX["Complex Address Expression"]
        
        SIMPLE --> LDDSP["ldd tmp, REG_SP, displacement"]
        
        COMPLEX --> EXTRACT["Extract Offset"]
        EXTRACT --> PATTERN["Pattern Match A±U"]
        PATTERN --> BASE["Translate Base Address"]
        BASE --> LDDBASE["ldd tmp, base, offset"]
    end
```

**Memory Access Translation Process**

The system first attempts to recognize simple stack-relative accesses of the form `REG_SP + displacement`. For more complex memory expressions, it uses pattern matching to extract constant offsets and translate the base address separately.

Sources: [VTIL-Architecture/symex/translation.hpp:99-147]()

## Batch Translation and Caching

The `batch_translator` provides an optimized interface for translating multiple expressions with automatic caching to avoid redundant computations.

```mermaid
graph LR
    subgraph "Batch Translation System"
        BT["batch_translator"] --> CACHE["translation_cache"]
        BT --> BLOCK["basic_block*"]
        BT --> ITSP["il_const_iterator it_sp"]
        
        subgraph "Translation Process"
            INPUT["Expression Input"] --> LOOKUP["Cache Lookup"]
            LOOKUP --> HIT["Cache Hit"]
            LOOKUP --> MISS["Cache Miss"]
            
            HIT --> RETURN["Return Cached operand"]
            MISS --> TRANSLATE["Call translate_expression"]
            TRANSLATE --> STORE["Store in Cache"]
            STORE --> RETURN
        end
        
        CACHE --> LOOKUP
    end
    
    subgraph "Cache Implementation"
        UNMAP["unordered_map"] --> KEYTYPE["expression::reference"]
        UNMAP --> VALTYPE["operand"]
        UNMAP --> HASHER["reference::hasher"]
        UNMAP --> COMP["reference::if_identical"]
    end
```

**Batch Translation Architecture**

The caching system uses `std::unordered_map` with specialized hashing and comparison functions for symbolic expression references. This ensures that identical expressions are translated only once, significantly improving performance for complex symbolic computations.

### Cache Key Properties

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `symbolic::expression::reference` | Cache key type | Smart pointer to expression |
| `reference::hasher` | Hash computation | Custom hash for expression trees |
| `reference::if_identical` | Equality comparison | Structural equality check |
| `operand` | Cache value type | Translated operand result |

Sources: [VTIL-Architecture/symex/batch_translator.hpp:35-74]()

## Integration with Instruction Generation

The translation system integrates closely with VTIL's instruction generation system, automatically handling operand constraints and register allocation.

```mermaid
graph TD
    subgraph "Instruction Generation Integration"
        TE["translate_expression"] --> FCR["force_clobber_register"]
        TE --> CVT["Convert to Operand"]
        
        FCR --> TMP["Allocate tmp Register"]
        TMP --> MOVTMP["Generate MOV to tmp"]
        
        CVT --> PROXY["Proxy Function"]
        PROXY --> RECURSE["Recursive Translation"]
        
        subgraph "Operand Constraints"
            COMM["Commutative Check"] --> SWAP["Swap Operands"]
            REGCHK["Register Check"] --> FORCE["Force Register Form"]
        end
        
        RECURSE --> COMM
        FORCE --> FCR
    end
    
    subgraph "Output Generation"
        INST["Generated Instructions"] --> BB["basic_block"]
        OP["Final Operands"] --> INST
    end
```

**Instruction Generation Integration**

The system automatically handles operand form requirements, such as ensuring that certain operations have register operands. It uses the `force_clobber_register` helper to convert immediate operands to temporary registers when necessary.

### Operand Form Management

The translation system implements several strategies for managing operand forms:

- **Commutative optimization**: For commutative operations, operands are reordered to place registers on the left side
- **Register forcing**: Operations that require register operands automatically generate temporary registers
- **Size validation**: All operands are validated for bit count consistency with their expressions

Sources: [VTIL-Architecture/symex/translation.hpp:60-82](), [VTIL-Architecture/symex/translation.hpp:260-270]()

## Usage Patterns and Integration Points

The expression translation system is used throughout VTIL-Core's optimization and compilation pipeline, particularly in contexts where symbolic analysis results need to be converted back to executable form.

```mermaid
graph TB
    subgraph "Integration Points"
        SYMEX["Symbolic Execution<br/>Results"] --> TRANS["Expression Translation"]
        SIMP["Expression<br/>Simplification"] --> TRANS
        
        TRANS --> OPT["Optimization Passes"]
        TRANS --> VM["Virtual Machine<br/>Execution"]
        TRANS --> COMPILER["Compiler Backend"]
        
        subgraph "Common Usage Patterns"
            BATCH["Batch Translation<br/>Multiple expressions"]
            SINGLE["Single Expression<br/>One-off translation"]
            CACHED["Cached Translation<br/>Repeated expressions"]
        end
        
        OPT --> BATCH
        VM --> SINGLE
        COMPILER --> CACHED
    end
```

**Integration Points and Usage Patterns**

The translation system serves as a critical bridge between VTIL's symbolic analysis capabilities and its concrete instruction generation, enabling the framework to seamlessly move between abstract mathematical representations and executable code sequences.

Sources: [VTIL-Architecture/symex/translation.hpp:1-367](), [VTIL-Architecture/symex/batch_translator.hpp:1-75]()

---

# Page: Expression Simplification

# Expression Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-SymEx/directives/directive.cpp](VTIL-SymEx/directives/directive.cpp)
- [VTIL-SymEx/directives/directive.hpp](VTIL-SymEx/directives/directive.hpp)
- [VTIL-SymEx/directives/fast_matcher.hpp](VTIL-SymEx/directives/fast_matcher.hpp)
- [VTIL-SymEx/directives/transformer.cpp](VTIL-SymEx/directives/transformer.cpp)
- [VTIL-SymEx/directives/transformer.hpp](VTIL-SymEx/directives/transformer.hpp)
- [VTIL-SymEx/simplifier/directives.hpp](VTIL-SymEx/simplifier/directives.hpp)
- [VTIL-SymEx/simplifier/simplifier.cpp](VTIL-SymEx/simplifier/simplifier.cpp)
- [VTIL-SymEx/simplifier/simplifier.hpp](VTIL-SymEx/simplifier/simplifier.hpp)

</details>



The VTIL expression simplification system is a rule-based optimization engine that transforms symbolic expressions into simpler, equivalent forms. This system is fundamental to VTIL's symbolic execution capabilities, reducing the complexity of mathematical expressions through pattern matching and algebraic simplification rules.

For information about symbolic expressions themselves, see [Symbolic Expressions and Variables](#4.1). For details on how simplified expressions are translated back to VTIL instructions, see [Expression Translation](#4.3).

## Core Architecture

The expression simplification system operates through a directive-based approach where transformation rules are defined as pattern-matching pairs. The system applies these rules recursively until no further simplifications are possible, using sophisticated caching and complexity analysis to ensure termination.

### System Overview

```mermaid
graph TD
    subgraph "Expression Input"
        EXP_INPUT["expression::reference"]
    end
    
    subgraph "Simplification Engine"
        CACHE["simplifier_state<br/>• LRU Cache<br/>• Signature Matching<br/>• Speculative Execution"]
        MAIN["simplify_expression_i()"]
        BOOL["simplify_boolean_expression()"]
        PRETTY["prettify_expression()"]
    end
    
    subgraph "Directive System"
        UNIVERSAL["universal_simplifiers<br/>• Identity rules<br/>• Constant folding<br/>• Operator conversion"]
        BOOLEAN["boolean_simplifiers<br/>• Vector boolean<br/>• Logic optimization"]
        PACK["pack_descriptors<br/>• Complex to simple<br/>• Instruction packing"]
        UNPACK["unpack_descriptors<br/>• Simple to complex<br/>• Instruction unpacking"]
        JOIN["join_descriptors<br/>• Complexity-based<br/>• Recursive merging"]
    end
    
    subgraph "Pattern Matching"
        MATCHER["fast_match()"]
        TRANSFORMER["transform()"]
        TRANSLATOR["translate()"]
    end
    
    EXP_INPUT --> CACHE
    CACHE --> MAIN
    MAIN --> BOOL
    MAIN --> PRETTY
    MAIN --> UNIVERSAL
    MAIN --> BOOLEAN
    MAIN --> PACK
    MAIN --> UNPACK
    MAIN --> JOIN
    
    UNIVERSAL --> MATCHER
    BOOLEAN --> MATCHER
    PACK --> MATCHER
    UNPACK --> MATCHER
    JOIN --> MATCHER
    
    MATCHER --> TRANSFORMER
    TRANSFORMER --> TRANSLATOR
    TRANSLATOR --> EXP_INPUT
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:595-984](), [VTIL-SymEx/simplifier/simplifier.hpp:57-68]()

### Core Components

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `simplify_expression()` | [VTIL-SymEx/simplifier/simplifier.cpp:981-984]() | Main entry point for expression simplification |
| `simplifier_state` | [VTIL-SymEx/simplifier/simplifier.cpp:87-429]() | Thread-local cache and state management |
| `directive::instance` | [VTIL-SymEx/directives/directive.hpp:149-273]() | Rule definitions and pattern matching |
| `transform()` | [VTIL-SymEx/directives/transformer.hpp:46-132]() | Applies transformation rules to expressions |
| `fast_match()` | [VTIL-SymEx/directives/fast_matcher.hpp:93-202]() | High-performance pattern matching |

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:28-35](), [VTIL-SymEx/directives/directive.hpp:28-31]()

## Directive System

The directive system defines transformation rules as pairs of symbolic patterns. Each directive specifies a source pattern to match and a target pattern to generate. The system supports multiple categories of directives for different optimization strategies.

### Directive Categories

```mermaid
graph LR
    subgraph "Rule Categories"
        UNIVERSAL["universal_simplifiers[]<br/>• Always safe<br/>• Reduces complexity<br/>• 70+ rules"]
        BOOLEAN["boolean_simplifiers[]<br/>• 1-bit expressions<br/>• Logic optimization<br/>• Built dynamically"]
        PACK["pack_descriptors[]<br/>• Simple → Complex<br/>• Instruction synthesis<br/>• 17 rules"]
        UNPACK["unpack_descriptors[]<br/>• Complex → Simple<br/>• Instruction breakdown<br/>• 6 rules"]
        JOIN["join_descriptors[]<br/>• Complexity filtered<br/>• Recursive patterns<br/>• 50+ rules"]
        BOOL_JOIN["boolean_joiners[]<br/>• Boolean joining<br/>• Same as JOIN<br/>• For 1-bit expressions"]
    end
    
    subgraph "Application Order"
        ORDER1["1. Boolean Expression Check"]
        ORDER2["2. Universal Simplifiers"]
        ORDER3["3. Boolean Simplifiers (1-bit)"]
        ORDER4["4. Join Descriptors"]
        ORDER5["5. Boolean Joiners (1-bit)"]
        ORDER6["6. Pack/Unpack (if requested)"]
    end
    
    UNIVERSAL --> ORDER2
    BOOLEAN --> ORDER3
    JOIN --> ORDER4
    BOOL_JOIN --> ORDER5
    PACK --> ORDER6
    UNPACK --> ORDER6
```

**Sources:** [VTIL-SymEx/simplifier/directives.hpp:37-424](), [VTIL-SymEx/simplifier/simplifier.cpp:78-83]()

### Rule Definition Syntax

Directives use symbolic variables and mathematical operators to define patterns:

| Symbol | Variable Name | Constraint |
|--------|---------------|------------|
| `A`, `B`, `C`, `D`, `E`, `F`, `G` | General variables | `match_any` |
| `V` | Variable-only | `match_variable` |
| `U` | Constant-only | `match_constant` |
| `Q` | Expression-only | `match_expression` |
| `W` | Non-constant | `match_non_constant` |
| `X` | Non-expression | `match_non_expression` |

Example transformation rules from [VTIL-SymEx/simplifier/directives.hpp:42-77]():

```cpp
// Identity constants
{ A+0,           A },    // Addition identity
{ A^0,           A },    // XOR identity  
{ A&-1,          A },    // AND identity

// Constant results
{ A-A,           0 },    // Self subtraction
{ A^A,           0 },    // Self XOR
{ A&(~A),        0 },    // AND with complement

// Double inverse
{ ~(~A),         A },    // Double NOT
{ -(~A),         A+1 },  // Negate complement
```

**Sources:** [VTIL-SymEx/directives/directive.hpp:296-311](), [VTIL-SymEx/simplifier/directives.hpp:42-88]()

## Simplification Engine

The core simplification algorithm operates through multiple phases, applying different types of rules in a specific order to maximize effectiveness while preventing infinite loops.

### Simplification Algorithm Flow

```mermaid
flowchart TD
    START["simplify_expression(exp)"]
    CACHE_LOOKUP["Cache Lookup<br/>• Check LRU cache<br/>• Signature matching<br/>• Return if found"]
    
    OPERAND_SIMP["Operand Simplification<br/>• Simplify LHS/RHS<br/>• Recursive descent<br/>• Update expression"]
    
    BOOL_CHECK["Boolean Expression Check<br/>• match_boolean_expression()<br/>• Vector boolean analysis<br/>• Pattern recognition"]
    
    UNIVERSAL["Universal Simplifiers<br/>• Apply universal rules<br/>• Always safe<br/>• Reduce complexity"]
    
    BOOLEAN_1BIT["Boolean Simplifiers<br/>• 1-bit expressions only<br/>• Logic optimization<br/>• Boolean algebra"]
    
    JOIN_COMPLEX["Join Descriptors<br/>• Complexity filtering<br/>• Speculative execution<br/>• Pattern merging"]
    
    PRETTIFY["Prettify (if requested)<br/>• Pack descriptors<br/>• Cosmetic improvements<br/>• Final cleanup"]
    
    CACHE_STORE["Cache Result<br/>• Store in LRU<br/>• Mark as simplified<br/>• Update metadata"]
    
    START --> CACHE_LOOKUP
    CACHE_LOOKUP -->|"Cache Hit"| CACHE_STORE
    CACHE_LOOKUP -->|"Cache Miss"| OPERAND_SIMP
    
    OPERAND_SIMP -->|"Operands Changed"| CACHE_STORE
    OPERAND_SIMP -->|"No Change"| BOOL_CHECK
    
    BOOL_CHECK -->|"Boolean Match"| CACHE_STORE
    BOOL_CHECK -->|"Not Boolean"| UNIVERSAL
    
    UNIVERSAL -->|"Rule Applied"| CACHE_STORE
    UNIVERSAL -->|"No Match"| BOOLEAN_1BIT
    
    BOOLEAN_1BIT -->|"Rule Applied"| CACHE_STORE
    BOOLEAN_1BIT -->|"No Match (or not 1-bit)"| JOIN_COMPLEX
    
    JOIN_COMPLEX -->|"Rule Applied"| CACHE_STORE
    JOIN_COMPLEX -->|"No Match"| PRETTIFY
    
    PRETTIFY --> CACHE_STORE
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:595-977]()

### Complexity-Based Filtering

The join descriptors use complexity analysis to prevent infinite recursion and ensure meaningful simplifications:

```mermaid
graph TD
    subgraph "Complexity Filter Logic"
        FILTER_START["filter(exp_new)"]
        SPEC_CHECK{"is_speculative?"}
        
        SIMPLE_CHECK{"exp_new.complexity < exp.complexity?"}
        SIMPLE_PASS["Accept Immediately"]
        
        SPEC_SIMPLE["Try Simplification<br/>• Limited depth<br/>• Complexity check"]
        SPEC_RESULT{"Complexity Reduced?"}
        
        DEPTH_SET["Set Max Depth<br/>• exp_new.depth * 2<br/>• Begin speculative"]
        DEPTH_SIMP["Speculative Simplification"]
        DEPTH_CHECK{"Max Depth Reached?"}
        DEPTH_REVERT["Trash Speculative<br/>• Revert changes<br/>• Fail filter"]
        DEPTH_ACCEPT["Join Speculative<br/>• Accept changes<br/>• Check complexity"]
    end
    
    FILTER_START --> SPEC_CHECK
    SPEC_CHECK -->|"No"| SIMPLE_CHECK
    SPEC_CHECK -->|"Yes"| SIMPLE_CHECK
    
    SIMPLE_CHECK -->|"Yes"| SIMPLE_PASS
    SIMPLE_CHECK -->|"No (Non-Spec)"| DEPTH_SET
    SIMPLE_CHECK -->|"No (Spec)"| SPEC_SIMPLE
    
    SPEC_SIMPLE --> SPEC_RESULT
    SPEC_RESULT -->|"Yes"| SIMPLE_PASS
    SPEC_RESULT -->|"No"| DEPTH_REVERT
    
    DEPTH_SET --> DEPTH_SIMP
    DEPTH_SIMP --> DEPTH_CHECK
    DEPTH_CHECK -->|"Yes"| DEPTH_REVERT
    DEPTH_CHECK -->|"No"| DEPTH_ACCEPT
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:834-882]()

## Caching and Performance

The simplification system uses an LRU cache with signature-based matching to avoid redundant computations and improve performance on complex expressions.

### Cache Architecture

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `VTIL_SYMEX_LRU_CACHE_SIZE` | 0x10000 entries | Maximum cache entries |
| `VTIL_SYMEX_LRU_PRUNE_COEFF` | 0.35 (35%) | Cache pruning threshold |
| `VTIL_SYMEX_SELFGEN_SIGMATCH_DEPTH_LIM` | 3 levels | Signature matching depth limit |

The cache supports three key features:

1. **LRU Eviction**: Least recently used entries are removed when cache is full
2. **Signature Matching**: Similar expressions with different variable names can be matched
3. **Speculative Execution**: Tentative simplifications can be rolled back if they fail

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:40-48](), [VTIL-SymEx/simplifier/simplifier.cpp:87-334]()

### Signature-Based Matching

```mermaid
graph LR
    subgraph "Signature Matching Process"
        EXP_A["Expression A<br/>x + y * 2"]
        EXP_B["Expression B<br/>a + b * 2"]
        
        SIG_A["Signature A<br/>VAR + VAR * CONST"]
        SIG_B["Signature B<br/>VAR + VAR * CONST"]
        
        MATCH["Signature Match<br/>• Same pattern<br/>• Variable mapping<br/>• Reuse result"]
        
        RESULT_A["Cached Result A<br/>Simplified form"]
        RESULT_B["Transformed Result B<br/>Apply variable mapping"]
    end
    
    EXP_A --> SIG_A
    EXP_B --> SIG_B
    SIG_A --> MATCH
    SIG_B --> MATCH
    MATCH --> RESULT_A
    RESULT_A --> RESULT_B
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:129-195](), [VTIL-SymEx/simplifier/simplifier.cpp:344-428]()

## Pattern Matching

The pattern matching system uses the `fast_match()` algorithm to efficiently identify expressions that match directive patterns, supporting both commutative and non-commutative operators.

### Fast Matching Algorithm

```mermaid
flowchart TD
    subgraph "fast_match() Algorithm"
        START["fast_match(directive, expression)"]
        
        TYPE_CHECK{"directive.op == invalid?"}
        VAR_CHECK{"directive.id != null?"}
        CONST_CHECK["Compare Constants"]
        VAR_ADD["Add to Symbol Table"]
        
        OP_MATCH{"directive.op == expression.op?"}
        UNARY_CHECK{"Unary Operator?"}
        COMM_CHECK{"Commutative?"}
        
        MATCH_RHS["Match RHS Operands"]
        MATCH_LHS["Match LHS Operands"]
        
        COMM_BOTH["Try Both Combinations<br/>• LHS-RHS, RHS-LHS<br/>• LHS-LHS, RHS-RHS"]
        
        SUCCESS["Add to Results"]
        FAIL["Remove from Results"]
    end
    
    START --> TYPE_CHECK
    TYPE_CHECK -->|"Yes (Variable/Constant)"| VAR_CHECK
    TYPE_CHECK -->|"No (Expression)"| OP_MATCH
    
    VAR_CHECK -->|"Yes (Variable)"| VAR_ADD
    VAR_CHECK -->|"No (Constant)"| CONST_CHECK
    
    VAR_ADD --> SUCCESS
    CONST_CHECK --> SUCCESS
    
    OP_MATCH -->|"Yes"| UNARY_CHECK
    OP_MATCH -->|"No"| FAIL
    
    UNARY_CHECK -->|"Yes"| MATCH_RHS
    UNARY_CHECK -->|"No"| COMM_CHECK
    
    COMM_CHECK -->|"Yes"| COMM_BOTH
    COMM_CHECK -->|"No"| MATCH_RHS
    
    MATCH_RHS --> MATCH_LHS
    COMM_BOTH --> SUCCESS
    MATCH_LHS --> SUCCESS
```

**Sources:** [VTIL-SymEx/directives/fast_matcher.hpp:93-202]()

### Symbol Table Management

The symbol table maps directive variables to concrete expression components during pattern matching:

| Function | Purpose | Location |
|----------|---------|----------|
| `symbol_table_t::add()` | Map variable to expression | [VTIL-SymEx/directives/fast_matcher.hpp:43-73]() |
| `symbol_table_t::translate()` | Convert variable to expression | [VTIL-SymEx/directives/fast_matcher.hpp:77-88]() |
| `translate()` | Process directive with mappings | [VTIL-SymEx/directives/transformer.cpp:39-252]() |

**Sources:** [VTIL-SymEx/directives/fast_matcher.hpp:37-88](), [VTIL-SymEx/directives/transformer.cpp:28-32]()

## Advanced Features

### Speculative Execution

The simplification engine supports speculative execution for complex transformations, allowing tentative simplifications that can be rolled back if they don't improve the expression:

```cpp
// Speculative execution phases
lstate.begin_speculative();          // Start speculation
simplify_expression(exp_new, false); // Try simplification
if (lstate.max_depth == 0) {
    lstate.trash_speculative();      // Rollback on failure
} else {
    lstate.join_speculative();       // Commit on success
}
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:235-272](), [VTIL-SymEx/simplifier/simplifier.cpp:846-867]()

### Boolean Expression Optimization

The system includes specialized handling for vector-boolean expressions, converting complex logical operations into simpler bitwise forms:

```cpp
// Boolean expression matching and simplification
auto [is_match, uid_base] = match_boolean_expression(exp);
if (is_match) {
    // Evaluate for both true/false states
    auto r0 = exp->evaluate([&](auto& uid) { return 0ull; });
    auto r1 = exp->evaluate([&](auto& uid) { return ~0ull; });
    
    // Generate optimized normal form
    uint64_t and_mask = ~(r0.known_zero() & r1.known_zero());
    uint64_t or_mask = r0.known_one() & r1.known_one();
    uint64_t xor_mask = r0.known_one() & r1.known_zero();
}
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:510-590]()

### Configuration Options

The system provides several compile-time configuration options:

| Macro | Default | Purpose |
|-------|---------|---------|
| `VTIL_SYMEX_SIMPLIFY_VERBOSE` | 0 | Enable detailed logging |
| `VTIL_SYMEX_LRU_CACHE_SIZE` | 0x10000 | Cache size limit |
| `VTIL_SYMEX_SELFGEN_SIGMATCH_DEPTH_LIM` | 3 | Signature matching depth |

**Sources:** [VTIL-SymEx/simplifier/simplifier.hpp:35-39](), [VTIL-SymEx/simplifier/simplifier.cpp:40-48]()

---

# Page: Simplification Engine

# Simplification Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-SymEx/directives/transformer.cpp](VTIL-SymEx/directives/transformer.cpp)
- [VTIL-SymEx/directives/transformer.hpp](VTIL-SymEx/directives/transformer.hpp)
- [VTIL-SymEx/simplifier/directives.hpp](VTIL-SymEx/simplifier/directives.hpp)
- [VTIL-SymEx/simplifier/simplifier.cpp](VTIL-SymEx/simplifier/simplifier.cpp)
- [VTIL-SymEx/simplifier/simplifier.hpp](VTIL-SymEx/simplifier/simplifier.hpp)

</details>



The Simplification Engine is the core component of VTIL's expression optimization system, responsible for transforming symbolic expressions into mathematically equivalent but simpler forms. The engine operates through a directive-based pattern matching system that applies algebraic simplifications, reduces expression complexity, and optimizes symbolic representations for better analysis and optimization.

For information about the directive system that drives these transformations, see [Directive System](#5.2). For broader expression handling including variables and pointers, see [Symbolic Expressions and Variables](#4.1).

## Architecture Overview

The Simplification Engine operates as a multi-phase transformation system with intelligent caching and speculative execution capabilities. The engine processes expressions through several distinct phases, each targeting different types of simplifications.

**Simplification Engine Architecture**

```mermaid
graph TD
    INPUT["expression::reference"] --> CACHE["Cache Lookup<br/>LRU + Signature Matching"]
    CACHE -->|"Hit"| RETURN["Return Cached Result"]
    CACHE -->|"Miss"| PHASES["Simplification Phases"]
    
    PHASES --> RESIZE["Resize Handling<br/>ucast/cast operations"]
    RESIZE --> BOOLEAN["Boolean Expression<br/>Simplification"]
    BOOLEAN --> OPERANDS["Operand Simplification<br/>Recursive processing"]
    OPERANDS --> UNIVERSAL["Universal Simplifiers<br/>Identity & constant rules"]
    UNIVERSAL --> BOOLSIMPL["Boolean Simplifiers<br/>1-bit expressions"]
    BOOLSIMPL --> JOIN["Join Descriptors<br/>Complex transformations"]
    JOIN --> UNPACK["Unpack Descriptors<br/>Expand complex ops"]
    UNPACK --> PRETTIFY["Prettification<br/>Pack simple patterns"]
    
    PRETTIFY --> STORE["Store in Cache"]
    STORE --> OUTPUT["Simplified Expression"]
    
    subgraph "Caching System"
        LRUQUEUE["LRU Queue<br/>Age tracking"]
        SPECQUEUE["Speculative Queue<br/>Rollback support"]
        SIGMATCH["Signature Matching<br/>Pattern-based lookup"]
    end
    
    CACHE -.-> LRUQUEUE
    CACHE -.-> SPECQUEUE
    CACHE -.-> SIGMATCH
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:595-984]()

## Core Simplification Algorithm

The main simplification entry point is the `simplify_expression` function, which orchestrates the entire simplification process through multiple phases of transformation.

**Core Algorithm Flow**

```mermaid
graph TD
    START["simplify_expression()"] --> DEPTH["Check Depth Limit<br/>Prevent infinite recursion"]
    DEPTH -->|"Exceeded"| FAIL["Return false"]
    DEPTH -->|"OK"| LAZY["Clear Lazy Flag<br/>Force evaluation"]
    
    LAZY --> ISEXPR["Is Expression?<br/>Skip constants/variables"]
    ISEXPR -->|"No"| FAIL
    ISEXPR -->|"Yes"| HINT["Check Simplify Hint<br/>Already processed?"]
    
    HINT -->|"Set"| PRETTIFY["Optional Prettify"]
    HINT -->|"Not Set"| KNOWN["Check Known Value<br/>Constant evaluation"]
    
    KNOWN -->|"Known"| CONSTANT["Replace with Constant"]
    KNOWN -->|"Unknown"| LOOKUP["Cache Lookup<br/>signature_hasher"]
    
    LOOKUP -->|"Found"| CACHED["Return Cached"]
    LOOKUP -->|"Not Found"| RESIZE["Handle Resize Ops<br/>ucast/cast"]
    
    RESIZE --> BOOLEXPR["Boolean Expression<br/>match_boolean_expression()"]
    BOOLEXPR -->|"Match"| BOOLSIMP["simplify_boolean_expression()"]
    BOOLEXPR -->|"No Match"| OPERANDS["Simplify Operands<br/>lhs/rhs recursion"]
    
    BOOLSIMP --> SUCCESS["Mark Success"]
    OPERANDS --> DIRECTIVES["Apply Directives<br/>transform() calls"]
    DIRECTIVES --> CACHE_STORE["Store Result"]
    CACHE_STORE --> RETURN["Return Result"]
    
    SUCCESS --> RETURN
    CONSTANT --> RETURN
    CACHED --> RETURN
    PRETTIFY --> RETURN
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:595-977]()

## Caching System

The simplification engine employs a sophisticated caching system to avoid redundant computations and enable speculative execution with rollback capabilities.

### Cache Architecture

| Component | Type | Purpose |
|-----------|------|---------|
| `cache_map` | `std::unordered_map` | Primary expression cache with signature hashing |
| `lru_queue` | `detached_queue` | LRU eviction tracking |
| `spec_queue` | `detached_queue` | Speculative execution tracking |
| `signature_hasher` | Custom hasher | Fast signature-based lookup |
| `cache_scanner` | Custom comparator | Signature matching with UID relation tables |

**Cache Entry Structure**

```mermaid
graph LR
    ENTRY["cache_value"] --> RESULT["result<br/>expression::reference"]
    ENTRY --> SIMPLIFIED["is_simplified<br/>bool flag"]
    ENTRY --> LOCKS["lock_count<br/>Reference tracking"]
    ENTRY --> LRU["lru_key<br/>Queue position"]
    ENTRY --> SPEC["spec_key<br/>Speculative tracking"]
    ENTRY --> ITER["_iterator<br/>Map position"]
    
    subgraph "Queue Management"
        LRUQ["LRU Queue<br/>Age-based eviction"]
        SPECQ["Speculative Queue<br/>Rollback support"]
    end
    
    LRU -.-> LRUQ
    SPEC -.-> SPECQ
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:87-429]()

### Signature Matching

The cache system uses signature-based matching to find similar expressions that can be transformed through UID relation tables:

```mermaid
graph TD
    LOOKUP["Cache Lookup"] --> SIGSCAN["Signature Scan<br/>sigscan_result"]
    SIGSCAN --> DEPTH_CHECK["Check Depth Limit<br/>VTIL_SYMEX_SELFGEN_SIGMATCH_DEPTH_LIM"]
    DEPTH_CHECK -->|"Within Limit"| EXACT["Exact Match<br/>is_identical()"]
    DEPTH_CHECK -->|"Exceeded"| PATTERN["Pattern Match<br/>match_to()"]
    
    EXACT -->|"Match"| HIT["Cache Hit"]
    EXACT -->|"No Match"| MISS["Cache Miss"]
    
    PATTERN -->|"Match Found"| TRANSFORM["Apply UID Transform<br/>Build relation table"]
    PATTERN -->|"No Match"| MISS
    
    TRANSFORM --> SUBSTITUTE["Substitute Variables<br/>Using UID mapping"]
    SUBSTITUTE --> HIT
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:129-195](), [VTIL-SymEx/simplifier/simplifier.cpp:342-428]()

## Directive-Based Transformations

The simplification engine applies transformations through a directive system that matches expression patterns and replaces them with simpler equivalents.

### Transformation Phases

**Universal Simplifiers**: Applied to all expression types, focusing on identity operations and constant folding.

```mermaid
graph LR
    UNIVERSAL["Universal Simplifiers"] --> IDENTITY["Identity Rules<br/>A+0, A*1, A&A"]
    UNIVERSAL --> CONSTANTS["Constant Results<br/>A-A, A^A, A&0"]
    UNIVERSAL --> CONVERSIONS["Operation Conversion<br/>SUB, NEG, MUL"]
    UNIVERSAL --> LOGICAL["Logical Simplification<br/>AND/OR/XOR patterns"]
```

**Boolean Simplifiers**: Specialized rules for 1-bit expressions representing boolean logic.

**Join Descriptors**: Complex transformations that may increase expression depth but reduce overall complexity.

**Pack/Unpack Descriptors**: Convert between simple and complex representations (e.g., `(A>>B)&1` ↔ `__bt(A,B)`).

Sources: [VTIL-SymEx/simplifier/directives.hpp:37-425]()

### Transformation Process

```mermaid
graph TD
    EXPR["Input Expression"] --> MATCH["Pattern Matching<br/>fast_match()"]
    MATCH -->|"No Match"| FAIL["Transformation Failed"]
    MATCH -->|"Match Found"| SYMBOLS["Build Symbol Table<br/>Variable bindings"]
    
    SYMBOLS --> TRANSLATE["translate()<br/>Apply directive"]
    TRANSLATE -->|"Success"| FILTER["Apply Filters<br/>Complexity check"]
    TRANSLATE -->|"Failure"| FAIL
    
    FILTER -->|"Pass"| RESIZE_CHECK["Size Validation<br/>Ensure balanced"]
    FILTER -->|"Fail"| FAIL
    
    RESIZE_CHECK -->|"Valid"| SUCCESS["Return Transformed"]
    RESIZE_CHECK -->|"Invalid"| AUTOFIX["Auto-fix Constants<br/>Adjust bit width"]
    
    AUTOFIX --> SUCCESS
```

Sources: [VTIL-SymEx/directives/transformer.hpp:46-132](), [VTIL-SymEx/directives/transformer.cpp:39-252]()

## Expression Transformation Pipeline

The engine processes expressions through a carefully ordered sequence of transformation phases, each with specific responsibilities and complexity constraints.

### Phase Ordering and Complexity Management

```mermaid
graph TD
    INPUT["Input Expression<br/>complexity = C"] --> EVAL["Constant Evaluation<br/>Known value check"]
    EVAL -->|"Known"| CONST["Constant Replacement<br/>O(1) complexity"]
    EVAL -->|"Unknown"| UNIVERSAL["Universal Simplifiers<br/>Must not increase complexity"]
    
    UNIVERSAL -->|"Applied"| RECURSE1["Recursive Simplification<br/>Set simplify_hint"]
    UNIVERSAL -->|"No Match"| BOOLEAN["Boolean Simplifiers<br/>1-bit expressions only"]
    
    BOOLEAN -->|"Applied"| RECURSE2["Recursive Simplification<br/>Set simplify_hint"] 
    BOOLEAN -->|"No Match"| JOIN["Join Descriptors<br/>Complex transformations"]
    
    JOIN --> FILTER["Complexity Filter<br/>exp_new->complexity < exp->complexity"]
    FILTER -->|"Pass"| SPECULATIVE["Speculative Execution<br/>Test with limited depth"]
    FILTER -->|"Fail"| UNPACK["Unpack Descriptors<br/>Last resort expansion"]
    
    SPECULATIVE -->|"Success"| COMMIT["Commit Changes<br/>join_speculative()"]
    SPECULATIVE -->|"Failure"| ROLLBACK["Rollback Changes<br/>trash_speculative()"]
    
    COMMIT --> RECURSE3["Recursive Simplification<br/>Set simplify_hint"]
    ROLLBACK --> UNPACK
    UNPACK -->|"Applied"| PRETTIFY["Prettification<br/>Pack simple patterns"]
    UNPACK -->|"No Match"| PRETTIFY
    
    PRETTIFY --> OUTPUT["Simplified Expression<br/>complexity ≤ C"]
    CONST --> OUTPUT
    RECURSE1 --> OUTPUT
    RECURSE2 --> OUTPUT
    RECURSE3 --> OUTPUT
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:781-976]()

### Speculative Execution

The engine supports speculative execution for complex transformations that might not always improve the expression:

| Phase | Speculative Support | Rollback Mechanism |
|-------|-------------------|-------------------|
| Universal Simplifiers | No | N/A - Must improve complexity |
| Boolean Simplifiers | No | N/A - Must improve complexity |
| Join Descriptors | Yes | `trash_speculative()` on failure |
| Unpack Descriptors | Limited | Depth-limited simplification |

**Speculative Execution Flow**

```mermaid
graph TD
    BEGIN["begin_speculative()"] --> MAXDEPTH["Set max_depth<br/>exp->depth * 2"]
    MAXDEPTH --> TRANSFORM["Apply Transformation<br/>Join descriptor"]
    TRANSFORM --> SIMPLIFY["Recursive Simplify<br/>Limited depth"]
    
    SIMPLIFY -->|"Depth Exceeded"| TRASH["trash_speculative()<br/>Discard changes"]
    SIMPLIFY -->|"Success"| COMPLEXITY["Check Complexity<br/>Improvement required"]
    
    COMPLEXITY -->|"Improved"| JOIN["join_speculative()<br/>Commit changes"]
    COMPLEXITY -->|"No Improvement"| TRASH
    
    TRASH --> RESTORE["Restore State<br/>max_depth = ~0"]
    JOIN --> RESTORE
    RESTORE --> RESULT["Return Result"]
```

Sources: [VTIL-SymEx/simplifier/simplifier.cpp:834-882]()

---

# Page: Directive System

# Directive System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-SymEx/directives/directive.cpp](VTIL-SymEx/directives/directive.cpp)
- [VTIL-SymEx/directives/directive.hpp](VTIL-SymEx/directives/directive.hpp)
- [VTIL-SymEx/directives/fast_matcher.hpp](VTIL-SymEx/directives/fast_matcher.hpp)

</details>



The Directive System is VTIL's pattern matching and rule-based framework for symbolic expression simplification. It enables the definition of algebraic transformation rules that can be automatically applied to simplify complex symbolic expressions during analysis and optimization. For information about the broader expression simplification engine that uses these directives, see [Simplification Engine](#5.1).

## Core Architecture

The directive system consists of pattern matching rules that define transformations from one symbolic expression form to another. Each directive represents a simplification rule with a pattern to match and a replacement expression.

```mermaid
graph TD
    subgraph "Directive System Components"
        INSTANCE["directive::instance"]
        MATCHER["fast_matcher"]
        SYMBOLS["symbol_table_t"]
        OPERATORS["directive_op_desc"]
    end
    
    subgraph "Expression Matching Process"
        INPUT["Input Expression"]
        PATTERN["Pattern Matching"]
        VARIABLES["Variable Binding"]
        TRANSFORM["Rule Application"]
        OUTPUT["Simplified Expression"]
    end
    
    INPUT --> PATTERN
    PATTERN --> VARIABLES
    VARIABLES --> TRANSFORM
    TRANSFORM --> OUTPUT
    
    INSTANCE --> PATTERN
    MATCHER --> PATTERN
    SYMBOLS --> VARIABLES
    OPERATORS --> TRANSFORM
```

**Diagram: Directive System Architecture**

Sources: [VTIL-SymEx/directives/directive.hpp:35-332](), [VTIL-SymEx/directives/fast_matcher.hpp:33-202]()

## Directive Instance Structure

The `directive::instance` class represents individual simplification rules. Each instance contains a pattern to match against expressions and the logic for how to transform matched expressions.

```mermaid
graph LR
    subgraph "directive::instance Structure"
        ID["id: const char*<br/>Variable identifier"]
        MTYPE["mtype: matching_type<br/>Matching constraints"]
        LOOKUP["lookup_index: int<br/>Symbol table index"]
        OP["op: math::operator_id<br/>Operation type"]
        LHS["lhs: reference<br/>Left operand"]
        RHS["rhs: reference<br/>Right operand"]
        PRIORITY["priority: size_t<br/>Rule priority"]
        NODES["num_nodes: size_t<br/>Complexity metric"]
        SIGS["signatures: expression_signature[]<br/>Pattern signatures"]
    end
    
    ID --> LOOKUP
    MTYPE --> ID
    OP --> LHS
    OP --> RHS
    LHS --> NODES
    RHS --> NODES
    NODES --> PRIORITY
```

**Diagram: Directive Instance Internal Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `const char*` | Unique identifier for symbolic variables |
| `mtype` | `matching_type` | Constraints on what expressions can match |
| `lookup_index` | `int` | Index into symbol table for variable resolution |
| `op` | `math::operator_id` | Mathematical or directive operation |
| `lhs`/`rhs` | `reference` | Left and right operands (recursive structure) |
| `priority` | `size_t` | Priority hint for rule application ordering |
| `signatures` | `expression_signature[]` | Pre-computed pattern signatures for fast matching |

Sources: [VTIL-SymEx/directives/directive.hpp:149-273]()

## Variable Types and Matching Constraints

The directive system supports different types of pattern variables with specific matching constraints defined by the `matching_type` enumeration.

```mermaid
graph TD
    subgraph "Matching Types"
        ANY["match_any<br/>Matches any expression"]
        VAR["match_variable<br/>Must be a variable"]
        CONST["match_constant<br/>Must be a constant"]
        EXPR["match_expression<br/>Must be full expression"]
        NON_EXPR["match_non_expression<br/>Not a full expression"]
        NON_CONST["match_non_constant<br/>Not a constant"]
    end
    
    subgraph "Predefined Variables"
        GENERAL["A, B, C, D, E, F, G<br/>General purpose variables"]
        TYPED["V: Variable only<br/>U: Constant only<br/>Q: Expression only<br/>W: Non-constant<br/>X: Non-expression"]
    end
    
    ANY --> GENERAL
    VAR --> TYPED
    CONST --> TYPED
    EXPR --> TYPED
    NON_EXPR --> TYPED
    NON_CONST --> TYPED
```

**Diagram: Variable Types and Constraints**

The system provides predefined symbolic variables using Greek letters to distinguish them from regular program variables:

| Variable | Greek Letter | Constraint | Purpose |
|----------|--------------|------------|---------|
| `A-G` | α, β, δ, ε, ζ, η, λ | `match_any` | General pattern variables |
| `V` | Π | `match_variable` | Must be a symbolic variable |
| `U` | Σ | `match_constant` | Must be a constant value |
| `Q` | Ω | `match_expression` | Must be a complex expression |
| `W` | Ψ | `match_non_constant` | Cannot be a constant |
| `X` | Θ | `match_non_expression` | Cannot be a complex expression |

Sources: [VTIL-SymEx/directives/directive.hpp:39-58](), [VTIL-SymEx/directives/directive.hpp:294-316]()

## Directive Operators

The directive system extends the standard mathematical operators with special directive-specific operators for controlling simplification behavior.

```mermaid
graph LR
    subgraph "Mathematical Operators"
        MATH["Standard math operators<br/>+, -, *, /, &, |, ^, etc."]
    end
    
    subgraph "Directive Operators"
        SIMPLIFY["simplify (!x)<br/>Force simplification"]
        TRY["try_simplify (s(x))<br/>Optional simplification"]
        IFF["iff (__iff(a,b))<br/>Conditional application"]
        OR["or_also (__or(a,b))<br/>Alternative matching"]
        MASKS["mask_unknown, mask_one, mask_zero<br/>Bit mask queries"]
        DEBUG["unreachable, warning<br/>Debugging aids"]
    end
    
    MATH --> SIMPLIFY
    MATH --> TRY
```

**Diagram: Directive Operator Categories**

| Operator | Syntax | Purpose |
|----------|--------|---------|
| `simplify` | `!x` | Indicates `x` must be simplified for directive validity |
| `try_simplify` | `s(x)` | Suggests `x` should be passed through simplifier |
| `iff` | `__iff(a,b)` | Returns `b` if `a` holds, otherwise invalid |
| `or_also` | `__or(a,b)` | Picks `a` if valid, otherwise `b` |
| `mask_unknown` | `__mask_unk(x)` | Generates mask for unknown bits |
| `mask_one` | `__mask_knw1(x)` | Generates mask for known one bits |
| `mask_zero` | `__mask_knw0(x)` | Generates mask for known zero bits |

Sources: [VTIL-SymEx/directives/directive.hpp:66-143](), [VTIL-SymEx/directives/directive.hpp:318-331]()

## Pattern Matching Engine

The `fast_matcher` provides efficient pattern matching by using a recursive algorithm that handles both commutative and non-commutative operators, building symbol tables that map pattern variables to concrete expressions.

```mermaid
graph TD
    subgraph "Fast Matching Process"
        START["fast_match()"]
        CHECK["Check operator match"]
        COMMUTE["Handle commutativity"]
        BIND["Bind variables"]
        RECURSE["Recursive matching"]
        VALIDATE["Validate constraints"]
        RESULT["Generate symbol_table_t"]
    end
    
    START --> CHECK
    CHECK --> COMMUTE
    COMMUTE --> BIND
    BIND --> RECURSE
    RECURSE --> VALIDATE
    VALIDATE --> RESULT
    
    subgraph "Symbol Table"
        LOOKUP["lookup_table[12]<br/>Variable -> Expression mapping"]
        ADD["add() method<br/>Bind variable to expression"]
        TRANSLATE["translate() method<br/>Resolve variable binding"]
    end
    
    RESULT --> LOOKUP
```

**Diagram: Pattern Matching Process Flow**

The `symbol_table_t` structure maintains the mapping between pattern variables and matched expressions:

```mermaid
graph LR
    subgraph "Symbol Table Operations"
        TABLE["symbol_table_t"]
        ARRAY["lookup_table[12]<br/>Fixed-size array"]
        
        subgraph "Operations"
            ADD_OP["add(instance*, expression)<br/>Bind variable to expression"]
            TRANS_OP["translate(instance*)<br/>Get bound expression"]
            VALID["Constraint validation<br/>Check matching_type"]
        end
    end
    
    TABLE --> ARRAY
    ARRAY --> ADD_OP
    ARRAY --> TRANS_OP
    ADD_OP --> VALID
```

**Diagram: Symbol Table Structure and Operations**

Sources: [VTIL-SymEx/directives/fast_matcher.hpp:35-201]()

## Integration with Simplification Engine

Directives are consumed by the expression simplification engine to automatically apply algebraic transformations. The directive system provides the pattern matching infrastructure while the simplification engine orchestrates rule application.

```mermaid
graph TD
    subgraph "Simplification Pipeline"
        EXPR["Input Expression"]
        MATCH["Pattern Matching<br/>fast_match()"]
        APPLY["Rule Application<br/>Variable substitution"]
        SIMPLIFY["Recursive Simplification<br/>!operator and s() operator"]
        OUTPUT["Simplified Expression"]
    end
    
    subgraph "Directive Components"
        RULES["Directive Rules<br/>Pattern -> Replacement"]
        VARS["Variable Bindings<br/>symbol_table_t"]
        PRIORITIES["Rule Priorities<br/>instance.priority"]
    end
    
    EXPR --> MATCH
    MATCH --> APPLY
    APPLY --> SIMPLIFY
    SIMPLIFY --> OUTPUT
    
    RULES --> MATCH
    VARS --> APPLY
    PRIORITIES --> MATCH
```

**Diagram: Integration with Simplification Engine**

Sources: [VTIL-SymEx/directives/directive.hpp:240-260](), [VTIL-SymEx/directives/directive.cpp:32-109]()

---

# Page: Compiler Framework

# Compiler Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/vm/interface.cpp](VTIL-Architecture/vm/interface.cpp)
- [VTIL-Architecture/vm/interface.hpp](VTIL-Architecture/vm/interface.hpp)
- [VTIL-Architecture/vm/lambda.hpp](VTIL-Architecture/vm/lambda.hpp)
- [VTIL-Architecture/vm/symbolic.hpp](VTIL-Architecture/vm/symbolic.hpp)
- [VTIL-Compiler/common/apply_all.hpp](VTIL-Compiler/common/apply_all.hpp)
- [VTIL-Compiler/common/auxiliaries.cpp](VTIL-Compiler/common/auxiliaries.cpp)
- [VTIL-Compiler/common/auxiliaries.hpp](VTIL-Compiler/common/auxiliaries.hpp)
- [VTIL-Compiler/common/interface.hpp](VTIL-Compiler/common/interface.hpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp)
- [VTIL-Compiler/optimizer/branch_correction_pass.cpp](VTIL-Compiler/optimizer/branch_correction_pass.cpp)
- [VTIL-Compiler/optimizer/stack_propagation_pass.cpp](VTIL-Compiler/optimizer/stack_propagation_pass.cpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp)
- [VTIL-Compiler/validation/pass_validation.cpp](VTIL-Compiler/validation/pass_validation.cpp)
- [VTIL-Tests/dummy.cpp](VTIL-Tests/dummy.cpp)

</details>



The VTIL Compiler Framework provides a comprehensive optimization and analysis system for VTIL intermediate representation. It implements a pass-based architecture where individual optimization transformations can be composed, orchestrated, and applied to VTIL routines. The framework includes a virtual machine interface for symbolic execution, enabling sophisticated program analysis and automatic instruction sequence simplification.

For detailed information about individual optimization algorithms, see [Optimization Passes](#6.1). For guidance on creating custom passes, see [Pass Interface and Framework](#6.2). For the symbolic execution system used by many passes, see [Virtual Machine Interface](#6.3).

## Architecture Overview

The compiler framework is built around three core abstractions: the pass interface system for organizing transformations, the virtual machine interface for symbolic execution and analysis, and a collection of optimization passes that implement specific transformations.

### Pass-Based Architecture

The framework implements a pass-based compilation model where each optimization is encapsulated in a `pass_interface` that can be applied to basic blocks or entire routines. Passes can be combined using various combinators to create complex optimization pipelines.

```mermaid
graph TD
    subgraph "Pass Interface System"
        PI["pass_interface&lt;execution_order&gt;"]
        CP["combine_pass&lt;T1, T2, ...&gt;"]
        EP["exhaust_pass&lt;T1, T2, ...&gt;"]
        CONDP["conditional_pass&lt;T1, T2, ...&gt;"]
        SP["specialize_pass&lt;local, cross&gt;"]
    end
    
    subgraph "Individual Passes"
        SRP["symbolic_rewrite_pass"]
        BCP["branch_correction_pass"]
        SPP["stack_propagation_pass"]
        DCEP["dead_code_elimination_pass"]
        MPP["mov_propagation_pass"]
    end
    
    subgraph "Collective Passes"
        CLP["collective_local_pass"]
        CCP["collective_cross_pass"]
        CCPP["collective_propagation_pass"]
    end
    
    PI --> CP
    PI --> EP
    PI --> CONDP
    PI --> SP
    
    SRP --> PI
    BCP --> PI
    SPP --> PI
    DCEP --> PI
    MPP --> PI
    
    CP --> CLP
    EP --> CCP
    CONDP --> CCPP
    
    style PI fill:#e1f5fe
    style CLP fill:#f3e5f5
    style SRP fill:#fff3e0
```

*Sources: [VTIL-Compiler/common/interface.hpp:203-226](), [VTIL-Compiler/common/apply_all.hpp:48-141]()*

### Virtual Machine Integration

The compiler framework leverages symbolic virtual machines to perform analysis and optimization. The `vm_interface` provides a foundation for executing VTIL instructions symbolically, while specialized implementations like `symbolic_vm` and `lambda_vm` enable different analysis scenarios.

```mermaid
graph LR
    subgraph "VM Interface Hierarchy"
        VMI["vm_interface"]
        SVM["symbolic_vm"]
        LVM["lambda_vm&lt;vm_base&gt;"]
    end
    
    subgraph "VM Operations"
        RR["read_register()"]
        WR["write_register()"]
        RM["read_memory()"]
        WM["write_memory()"]
        EX["execute()"]
        RUN["run()"]
    end
    
    subgraph "Pass Integration"
        SRW["symbolic_rewrite_pass"]
        TRACER["cached_tracer"]
        AUX["auxiliaries"]
    end
    
    VMI --> SVM
    VMI --> LVM
    SVM --> LVM
    
    VMI --> RR
    VMI --> WR
    VMI --> RM
    VMI --> WM
    VMI --> EX
    VMI --> RUN
    
    SVM --> SRW
    LVM --> SRW
    SVM --> TRACER
    TRACER --> AUX
    
    style VMI fill:#e1f5fe
    style SRW fill:#f3e5f5
```

*Sources: [VTIL-Architecture/vm/interface.hpp:47-74](), [VTIL-Architecture/vm/symbolic.hpp:38-94](), [VTIL-Architecture/vm/lambda.hpp:50-96]()*

## Pass Interface System

The `pass_interface` template class provides the foundation for all optimization passes. It defines a standard interface with `pass()` for single basic block optimization and `xpass()` for whole-routine optimization. The template parameter specifies the execution order strategy.

### Execution Orders

The framework supports multiple execution strategies for applying passes:

| Execution Order | Description | Use Case |
|-----------------|-------------|----------|
| `execution_order::serial` | Sequential block processing | Simple transformations |
| `execution_order::parallel` | Concurrent block processing | Independent optimizations |
| `execution_order::serial_df` | Depth-first traversal | Data flow analysis |
| `execution_order::serial_bf` | Breadth-first traversal | Control flow analysis |

### Pass Combinators

The framework provides several combinators for composing passes:

- `combine_pass<T1, T2, ...>` - Applies passes sequentially
- `exhaust_pass<T1, T2, ...>` - Repeats passes until no changes occur  
- `conditional_pass<T1, T2, ...>` - Applies subsequent passes only if first pass modifies code
- `specialize_pass<local, cross>` - Uses different passes for local vs cross-block analysis

*Sources: [VTIL-Compiler/common/interface.hpp:52-66](), [VTIL-Compiler/common/interface.hpp:230-314]()*

## Virtual Machine Interface

The virtual machine interface enables symbolic execution of VTIL instructions for analysis and optimization. The base `vm_interface` class defines the contract for reading and writing registers and memory symbolically.

### Symbolic VM

The `symbolic_vm` implementation maintains symbolic state using `symbolic::context` for registers and `symbolic::memory` for memory locations. It can execute VTIL instructions symbolically, tracking the effects on program state.

### Lambda VM

The `lambda_vm` template provides a flexible way to intercept and customize VM operations through lambda hooks. This enables passes to inject custom behavior during symbolic execution.

```mermaid
graph TD
    subgraph "VM Interface Contract"
        RR["read_register(register_desc)"]
        WR["write_register(register_desc, expression)"]
        RM["read_memory(pointer, size)"]
        WM["write_memory(pointer, value, size)"]
        EX["execute(instruction)"]
    end
    
    subgraph "Symbolic VM Implementation"
        CTX["symbolic::context register_state"]
        MEM["symbolic::memory memory_state"]
        REF["il_const_iterator reference_iterator"]
    end
    
    subgraph "Lambda VM Hooks"
        HRR["hooks.read_register"]
        HWR["hooks.write_register"]
        HRM["hooks.read_memory"]
        HWM["hooks.write_memory"]
        HEX["hooks.execute"]
    end
    
    RR --> CTX
    WR --> CTX
    RM --> MEM
    WM --> MEM
    
    HRR --> RR
    HWR --> WR
    HRM --> RM
    HWM --> WM
    HEX --> EX
    
    style CTX fill:#e1f5fe
    style HEX fill:#f3e5f5
```

*Sources: [VTIL-Architecture/vm/interface.hpp:47-74](), [VTIL-Architecture/vm/symbolic.hpp:38-94](), [VTIL-Architecture/vm/lambda.hpp:50-96]()*

## Core Optimization Passes

The framework includes numerous optimization passes that implement common compiler transformations:

### Symbolic Rewrite Pass

The `symbolic_rewrite_pass` uses a `lambda_vm<symbolic_vm>` to execute instruction sequences symbolically and replace them with simpler equivalents. It processes basic blocks by running instructions in the symbolic VM until hitting a barrier (branching, volatile operations), then translating the resulting symbolic state back to VTIL instructions.

### Branch Correction Pass  

The `branch_correction_pass` analyzes branch instructions using symbolic tracing to determine actual targets and conditions. It can convert indirect jumps to direct jumps when targets are constant, and convert `jmp` instructions to `js` (conditional jumps) when the symbolic analysis reveals hidden conditions.

### Stack Propagation Pass

The `stack_propagation_pass` replaces stack memory loads with direct register or immediate operands when the stack values can be determined statically. It uses a specialized `lazy_tracer` that bypasses register tracing except for stack pointer and memory base registers.

*Sources: [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp:35-302](), [VTIL-Compiler/optimizer/branch_correction_pass.cpp:38-274](), [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:74-246]()*

## Auxiliary Analysis Functions

The framework provides auxiliary functions in the `vtil::optimizer::aux` namespace for common analysis tasks:

- `is_used()` - Determines if a symbolic variable's value is read by subsequent instructions
- `is_alive()` - Checks if a variable's value is preserved until a target instruction  
- `analyze_branch()` - Extracts symbolic information about branch targets and conditions
- `revive_register()` - Creates temporary registers to preserve values that would otherwise be overwritten

These functions support the optimization passes by providing reusable analysis capabilities.

*Sources: [VTIL-Compiler/common/auxiliaries.hpp:59-87](), [VTIL-Compiler/common/auxiliaries.cpp:36-562]()*

## Collective Pass Orchestration

The framework defines several pre-composed pass combinations for common optimization scenarios:

```mermaid
graph TD
    subgraph "Collective Passes"
        CLP["collective_local_pass"]
        CCP["collective_cross_pass"]
        CPP["collective_propagation_pass"]
        FULL["collective_pass"]
    end
    
    subgraph "Local Pass Components"
        SPP1["stack_pinning_pass"]
        IRSP1["istack_ref_substitution_pass"]
        SPP2["stack_propagation_pass"]
        SRP1["symbolic_rewrite_pass&lt;true&gt;"]
    end
    
    subgraph "Cross Pass Components"
        SPP3["stack_pinning_pass"]
        IRSP2["istack_ref_substitution_pass"]
        BEP["bblock_extension_pass"]
        DCEP["dead_code_elimination_pass"]
        BCP["branch_correction_pass"]
    end
    
    CLP --> SPP1
    CLP --> IRSP1
    CLP --> SPP2
    CLP --> SRP1
    
    CCP --> SPP3
    CCP --> IRSP2
    CCP --> BEP
    CCP --> DCEP
    CCP --> BCP
    
    FULL --> CLP
    FULL --> CCP
    FULL --> CPP
    
    style CLP fill:#e1f5fe
    style CCP fill:#f3e5f5
    style FULL fill:#fff3e0
```

The `apply_all` constant provides a convenient entry point for applying the complete optimization pipeline to a routine.

*Sources: [VTIL-Compiler/common/apply_all.hpp:117-141]()*

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Compiler/common/auxiliaries.cpp](VTIL-Compiler/common/auxiliaries.cpp)
- [VTIL-Compiler/common/auxiliaries.hpp](VTIL-Compiler/common/auxiliaries.hpp)
- [VTIL-Compiler/optimizer/branch_correction_pass.cpp](VTIL-Compiler/optimizer/branch_correction_pass.cpp)
- [VTIL-Compiler/optimizer/stack_propagation_pass.cpp](VTIL-Compiler/optimizer/stack_propagation_pass.cpp)

</details>



## Purpose and Scope

Optimization passes in VTIL-Core transform VTIL routines to produce more efficient and simplified intermediate representation. These passes leverage symbolic execution, expression simplification, and dataflow analysis to eliminate dead code, propagate constants, simplify control flow, and reduce instruction complexity. This document covers the individual optimization passes and their implementation details. For information about the pass execution framework and creating custom passes, see [Pass Interface and Framework](#6.2). For details on the virtual machine interface used by symbolic rewriting passes, see [Virtual Machine Interface](#6.3).

## Pass Architecture Overview

The VTIL optimization system implements several specialized passes that work together to progressively simplify and optimize code:

```mermaid
graph TD
    subgraph "Pass Types"
        BRANCH["branch_correction_pass"]
        STACK["stack_propagation_pass"] 
        MOVE["move_propagation_pass"]
        DEAD["dead_code_elimination_pass"]
        SYMREWRITE["symbolic_rewrite_pass"]
    end
    
    subgraph "Analysis Infrastructure"
        AUX["aux namespace"]
        TRACER["cached_tracer"]
        SYMEX["Symbolic Execution Engine"]
    end
    
    subgraph "Core Transformations"
        BRANCH_OPS["Branch Analysis & Correction"]
        PROP_OPS["Value Propagation"] 
        ELIM_OPS["Instruction Elimination"]
        SIMPLIFY_OPS["Expression Simplification"]
    end
    
    BRANCH --> BRANCH_OPS
    STACK --> PROP_OPS
    MOVE --> PROP_OPS
    DEAD --> ELIM_OPS
    SYMREWRITE --> SIMPLIFY_OPS
    
    AUX --> BRANCH
    AUX --> STACK
    AUX --> MOVE
    AUX --> DEAD
    
    TRACER --> AUX
    SYMEX --> TRACER
    
    BRANCH_OPS --> PROP_OPS
    PROP_OPS --> ELIM_OPS
    ELIM_OPS --> SIMPLIFY_OPS
```

**Sources:** [VTIL-Compiler/optimizer/branch_correction_pass.cpp](), [VTIL-Compiler/optimizer/stack_propagation_pass.cpp](), [VTIL-Compiler/common/auxiliaries.hpp]()

## Analysis Auxiliaries

The optimization passes rely on a common set of analysis functions in the `vtil::optimizer::aux` namespace that provide fundamental dataflow and liveness analysis:

| Function | Purpose | Key Use Cases |
|----------|---------|---------------|
| `is_local()` | Checks if expression references only block-local variables | Determining optimization scope |
| `is_used()` | Determines if variable value is read by subsequent code | Dead code identification |
| `is_alive()` | Checks if variable value is preserved to a given point | Register allocation decisions |
| `revive_register()` | Creates temporary to preserve variable value | Value resurrection |
| `analyze_branch()` | Extracts branch destinations and conditions | Control flow analysis |
| `is_semantic_nop()` | Identifies instructions with no semantic effect | NOP elimination |
| `remove_nops()` | Removes NOP and semantic NOP instructions | Code cleanup |

**Sources:** [VTIL-Compiler/common/auxiliaries.hpp:59-87](), [VTIL-Compiler/common/auxiliaries.cpp:36-561]()

## Branch Correction Pass

The `branch_correction_pass` analyzes and optimizes control flow by resolving branch destinations and eliminating unreachable code:

```mermaid
graph TD
    subgraph "Branch Analysis Process"
        INPUT["Basic Block with Branch"]
        LOCAL["Local Branch Analysis"]
        GLOBAL["Global Branch Analysis"] 
        RESOLVE["Destination Resolution"]
        TRANSFORM["Branch Transformation"]
        CLEANUP["Unreachable Block Removal"]
    end
    
    subgraph "Analysis Components"
        LTRACER["local_tracer"]
        CTRACER["cached_tracer"] 
        BRANCH_INFO["branch_info"]
    end
    
    subgraph "Transformations"
        JMP_TO_JCC["jmp → js conversion"]
        REG_TO_IMM["register → immediate"]
        BLOCK_REMOVAL["Block elimination"]
    end
    
    INPUT --> LOCAL
    LOCAL --> GLOBAL
    GLOBAL --> RESOLVE
    RESOLVE --> TRANSFORM
    TRANSFORM --> CLEANUP
    
    LTRACER --> LOCAL
    CTRACER --> GLOBAL
    BRANCH_INFO --> RESOLVE
    
    JMP_TO_JCC --> TRANSFORM
    REG_TO_IMM --> TRANSFORM
    BLOCK_REMOVAL --> CLEANUP
```

**Sources:** [VTIL-Compiler/optimizer/branch_correction_pass.cpp:38-274]()

### Branch Analysis Process

The pass performs branch analysis in two phases using different symbolic tracers:

1. **Local Analysis** [VTIL-Compiler/optimizer/branch_correction_pass.cpp:49-50](): Uses a `cached_tracer` with local scope to analyze branch conditions and destinations within the current basic block
2. **Global Analysis** [VTIL-Compiler/optimizer/branch_correction_pass.cpp:55](): Uses cross-block tracing with packing and opaque resolution to determine actual branch targets

The `analyze_branch()` function returns a `branch_info` structure containing:
- `is_vm_exit`: Whether branch exits the virtual machine
- `is_jcc`: Whether branch is conditional  
- `cc`: Condition expression for conditional branches
- `destinations`: Vector of possible destination expressions

**Sources:** [VTIL-Compiler/common/auxiliaries.hpp:43-57](), [VTIL-Compiler/optimizer/branch_correction_pass.cpp:49-55]()

### Control Flow Transformations

#### Jump to Conditional Jump Conversion

When a `jmp` instruction can be converted to a conditional jump `js`, the pass performs expression revival to preserve operands [VTIL-Compiler/optimizer/branch_correction_pass.cpp:103-206]():

1. **Condition Revival**: Uses `revive_via_cache()` to convert the condition expression to a register operand
2. **Destination Revival**: Converts destination expressions to operands, preferring simpler local expressions over global ones
3. **Instruction Replacement**: Replaces `jmp` with `js` instruction containing condition and both destinations

#### Register to Immediate Resolution

For branches with register operands that resolve to constant destinations, the pass replaces register operands with immediate values [VTIL-Compiler/optimizer/branch_correction_pass.cpp:209-217]().

#### Unreachable Block Elimination

The `xpass()` method removes basic blocks that become unreachable after branch correction [VTIL-Compiler/optimizer/branch_correction_pass.cpp:227-262]():

1. Identifies blocks with no incoming edges (except entry point)
2. Removes forward and backward links
3. Repeats until no more unreachable blocks remain
4. Flushes cached paths and purges simplifier state

**Sources:** [VTIL-Compiler/optimizer/branch_correction_pass.cpp:103-274]()

## Stack Propagation Pass

The `stack_propagation_pass` optimizes stack memory accesses by replacing `ldd` (load) instructions with direct register moves or immediate values:

```mermaid
graph TD
    subgraph "Stack Propagation Process"
        SCAN["Scan for Stack Loads"]
        TRACE["Lazy Symbolic Tracing"]
        ANALYZE["Value Analysis"]
        REPLACE["Instruction Replacement"]
    end
    
    subgraph "Tracing Strategy" 
        LAZY["lazy_tracer"]
        BYPASS["Selective Bypass"]
        CACHE["cached_tracer Integration"]
    end
    
    subgraph "Replacement Types"
        IMM["ldd → mov reg,imm"]
        REG["ldd → mov reg,reg"]
        CAST["ldd → movsx reg,reg"]
        REVIVE["Register Revival"]
    end
    
    SCAN --> TRACE
    TRACE --> ANALYZE  
    ANALYZE --> REPLACE
    
    LAZY --> TRACE
    BYPASS --> LAZY
    CACHE --> LAZY
    
    IMM --> REPLACE
    REG --> REPLACE
    CAST --> REPLACE
    REVIVE --> REPLACE
```

**Sources:** [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:74-246]()

### Lazy Tracing Strategy

The pass implements a `lazy_tracer` that inherits from `cached_tracer` but applies selective filtering to reduce analysis overhead [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:35-70]():

- **Stack Pointer Passthrough**: Always traces stack pointer values normally
- **Memory Access Bypass**: For memory-accessing instructions, traces register operands that overlap the memory location
- **Conditional Bypass**: Uses a `bypass` iterator to selectively disable tracing at specific points

This strategy balances analysis precision with performance by avoiding expensive cross-block tracing for non-essential queries.

**Sources:** [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:35-70]()

### Value Replacement Logic

For each `ldd` instruction accessing stack memory [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:100-218]():

1. **Expression Tracing**: Traces the loaded value using the lazy tracer with optional cross-block analysis
2. **Size Adjustment**: Resizes expression to match destination operand bit count using `resize_and_pack()`
3. **Cast Detection**: Identifies `__ucast()` and `__cast()` expressions to determine appropriate move instruction
4. **Value Classification**: Categorizes traced values as constants, live registers, or dead registers requiring revival

#### Replacement Categories

| Traced Value Type | Replacement | Implementation |
|-------------------|-------------|----------------|
| Constant | `mov reg, imm` | Direct immediate operand |
| Live register | `mov reg, reg` | Direct register operand |
| Dead register | `mov reg, reg` | Uses `revive_register()` or cached revival |
| Cast expression | `movsx reg, reg` | Sign-extending move for `__cast()` |

**Sources:** [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:100-218]()

### Register Revival and Caching

When a traced register value is no longer alive at the load point, the pass uses two strategies:

1. **Direct Revival**: Calls `aux::revive_register()` to create a temporary and preserve the value
2. **Cached Revival**: In cross-block mode, reuses previously revived registers from `revive_list` to avoid redundant temporaries

The pass batches all replacements and applies them atomically after acquiring appropriate locks to ensure thread safety in cross-block optimization scenarios.

**Sources:** [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:232-244]()

## NOP Elimination

The auxiliary functions provide comprehensive NOP removal capabilities that are used by multiple optimization passes:

### Semantic NOP Detection

The `is_semantic_nop()` function identifies instructions that have no semantic effect [VTIL-Compiler/common/auxiliaries.cpp:490-540]():

- **Self-moves**: `mov` and `movsx` instructions where source equals destination
- **Identity operations**: Mathematical operations with identity constants (add 0, multiply 1, etc.)
- **Comprehensive coverage**: Handles arithmetic, bitwise, and shift operations with identity values

### NOP Removal Process

The `remove_nops()` functions provide flexible NOP elimination [VTIL-Compiler/common/auxiliaries.cpp:544-561]():

- **Basic NOPs**: Removes explicit `nop` instructions
- **Semantic NOPs**: Optionally removes semantically equivalent NOPs
- **Volatile handling**: Respects or ignores volatile instruction flags based on configuration
- **Batch processing**: Supports both single basic block and entire routine processing

**Sources:** [VTIL-Compiler/common/auxiliaries.cpp:490-561]()

## Pass Execution Model

Optimization passes follow a standardized execution model with support for both local and cross-block analysis:

```mermaid
graph LR
    subgraph "Pass Execution Flow"
        SINGLE["Single Block Pass"]
        CROSS["Cross-Block Pass"] 
        VALIDATE["Validation"]
        REPEAT["Repeat if Changed"]
    end
    
    subgraph "Analysis Modes"
        LOCAL["xblock = false"]
        GLOBAL["xblock = true"]
    end
    
    subgraph "Synchronization"
        SHARED["Shared Locks"]
        EXCLUSIVE["Exclusive Locks"]
        ATOMIC["Atomic Updates"]
    end
    
    SINGLE --> CROSS
    CROSS --> VALIDATE
    VALIDATE --> REPEAT
    
    LOCAL --> SINGLE
    GLOBAL --> CROSS
    
    SHARED --> SINGLE
    EXCLUSIVE --> CROSS
    ATOMIC --> VALIDATE
```

**Sources:** [VTIL-Compiler/optimizer/stack_propagation_pass.cpp:76-78](), [VTIL-Compiler/optimizer/branch_correction_pass.cpp:38-42]()

Each pass implements the standard interface with `pass()` and optional `xpass()` methods, using cached tracers for symbolic analysis and appropriate locking mechanisms for thread-safe cross-block optimization.

---

# Page: Pass Interface and Framework

# Pass Interface and Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Compiler/common/apply_all.hpp](VTIL-Compiler/common/apply_all.hpp)
- [VTIL-Compiler/common/interface.hpp](VTIL-Compiler/common/interface.hpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp)
- [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp](VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp)
- [VTIL-Tests/dummy.cpp](VTIL-Tests/dummy.cpp)

</details>



This document covers the VTIL optimization pass framework, which provides a unified interface for implementing and executing optimization transformations on VTIL routines. The framework handles pass scheduling, execution ordering, caching, and composition through a rich set of combinators and utilities.

For information about specific optimization algorithms, see [Optimization Passes](#6.1). For details about the virtual machine execution used in symbolic rewriting passes, see [Virtual Machine Interface](#6.3).

## Core Pass Interface

The pass framework is built around the `pass_interface` template class, which defines the contract that all optimization passes must implement. Passes operate on either individual basic blocks or entire routines.

```mermaid
classDiagram
    class pass_interface {
        +execution_order exec_order
        +pass(basic_block* blk, bool xblock) size_t
        +xpass(routine* rtn) size_t
        +name() string
        +operator()(basic_block* blk, bool xblock) size_t
        +operator()(routine* rtn) size_t
    }
    
    class bblock_thunk_removal_pass {
        +path_set visited
        +path_set obsolete_blocks
        +basic_block* first_block
        +pass(basic_block* blk, bool xblock) size_t
        +xpass(routine* rtn) size_t
    }
    
    class stack_pinning_pass {
        +pass(basic_block* blk, bool xblock) size_t
    }
    
    class dead_code_elimination_pass {
        +pass(basic_block* blk, bool xblock) size_t
    }
    
    pass_interface <|-- bblock_thunk_removal_pass
    pass_interface <|-- stack_pinning_pass  
    pass_interface <|-- dead_code_elimination_pass
```

**Sources:** [VTIL-Compiler/common/interface.hpp:203-226](), [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp:37-47]()

### Pass Execution Methods

Every pass implements two core methods:

| Method | Description | Parameters |
|--------|-------------|------------|
| `pass()` | Processes a single basic block | `blk`: target block, `xblock`: cross-block exploration allowed |
| `xpass()` | Processes an entire routine | `rtn`: target routine |

The `pass()` method returns the number of transformations applied, enabling the framework to detect convergence and track optimization progress.

**Sources:** [VTIL-Compiler/common/interface.hpp:208-216]()

## Execution Orders

The framework supports different execution orders to control how passes traverse the control flow graph:

```mermaid
graph TD
    subgraph "Serial Execution"
        SERIAL["serial<br/>Sequential block processing"]
        SERIAL_BF["serial_bf<br/>Breadth-first from exits"]
        SERIAL_DF["serial_df<br/>Depth-first from entry"]
    end
    
    subgraph "Parallel Execution"
        PARALLEL["parallel<br/>All blocks concurrently"]
        PARALLEL_BF["parallel_bf<br/>Level-ordered breadth-first"]
        PARALLEL_DF["parallel_df<br/>Level-ordered depth-first"]
    end
    
    subgraph "Custom Execution"
        CUSTOM["custom<br/>Pass-defined logic"]
    end
```

**Sources:** [VTIL-Compiler/common/interface.hpp:57-66]()

### Execution Order Implementation

The `apply_pass()` function handles execution order dispatch:

- **Serial orders**: Use `routine::for_each()` or recursive traversal with visit tracking
- **Parallel orders**: Use `transform_parallel()` with dependency-ordered segments  
- **Custom order**: Passes implement their own `xpass()` logic

**Sources:** [VTIL-Compiler/common/interface.hpp:96-198]()

## Pass Combinators

The framework provides powerful combinators for composing complex optimization strategies from simple passes:

```mermaid
graph LR
    subgraph "Composition Combinators"
        COMBINE["combine_pass&lt;T1, T2, ...&gt;<br/>Sequential execution"]
        CONDITIONAL["conditional_pass&lt;T1, T2, ...&gt;<br/>Execute T2+ only if T1 modifies"]
        EXHAUST["exhaust_pass&lt;T1, T2, ...&gt;<br/>Repeat until fixed point"]
        SPECIALIZE["specialize_pass&lt;Local, Cross&gt;<br/>Different logic per context"]
    end
    
    subgraph "Modifier Combinators"
        LOCAL["local_pass&lt;T&gt;<br/>Force xblock=false"]
        ZERO["zero_pass&lt;T&gt;<br/>Always return 0"]
        PROFILE["profile_pass&lt;T&gt;<br/>Add timing instrumentation"]
        SPAWN["spawn_state&lt;T&gt;<br/>Create new instance per call"]
    end
```

**Sources:** [VTIL-Compiler/common/interface.hpp:230-398]()

### Combinator Usage Examples

The `apply_all.hpp` file demonstrates sophisticated pass composition:

```cpp
// Exhaustive propagation with conditional branching
using collective_propagation_pass = exhaust_pass<
    stack_propagation_pass,
    local_pass<mov_propagation_pass>,
    local_pass<dead_code_elimination_pass>,
    conditional_pass<
        branch_correction_pass,
        conditional_pass<
            bblock_extension_pass,
            symbolic_rewrite_pass<true>
        >
    >
>;
```

**Sources:** [VTIL-Compiler/common/apply_all.hpp:59-73]()

## Pass Execution Framework

The framework manages pass execution through several key mechanisms:

### Simplifier Cache Management

Each basic block maintains a simplifier state cache that is automatically managed during pass execution:

```mermaid
sequenceDiagram
    participant "apply_pass()" as Apply
    participant "scope_simplifier_cache" as Cache
    participant "Simplifier State" as State
    
    Apply->>Cache: Create scope guard
    Cache->>State: Swap in cached state
    Apply->>Apply: Execute pass
    Cache->>State: Save current state
    Cache->>Apply: Destroy scope guard
```

**Sources:** [VTIL-Compiler/common/interface.hpp:70-90]()

### Worker Function Template

The `apply_pass()` function creates a worker that:

1. Establishes simplifier cache scope
2. Calls the pass with cross-block exploration enabled
3. Accumulates transformation counts atomically

**Sources:** [VTIL-Compiler/common/interface.hpp:98-105]()

## Creating Custom Passes

To implement a custom optimization pass:

### Basic Pass Structure

```cpp
struct my_custom_pass : pass_interface<execution_order::parallel>
{
    size_t pass(basic_block* blk, bool xblock = false) override
    {
        size_t changes = 0;
        // Implement optimization logic
        // Return number of transformations applied
        return changes;
    }
};
```

### Advanced Pass with State

For passes requiring state management across blocks:

```cpp
struct stateful_pass : pass_interface<execution_order::custom>
{
    path_set visited;
    
    size_t pass(basic_block* blk, bool xblock = false) override;
    size_t xpass(routine* rtn) override 
    {
        visited.clear();
        visited.reserve(rtn->num_blocks());
        return pass(rtn->entry_point, true);
    }
};
```

**Sources:** [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.hpp:37-47](), [VTIL-Compiler/optimizer/bblock_thunk_removal_pass.cpp:150-156]()

## Predefined Pass Collections

The framework provides several predefined pass combinations optimized for different use cases:

### Standard Pass Collections

| Collection | Purpose | Composition |
|------------|---------|-------------|
| `collective_local_pass` | Local block optimization | Stack pinning + propagation + symbolic rewrite |
| `collective_cross_pass` | Cross-block optimization | Full pipeline with branch correction |
| `collective_pass` | Unified interface | Specializes between local and cross-block |

### Application Interface

```cpp
// Apply all optimizations
vtil::optimizer::apply_all(routine);

// Apply with profiling
vtil::optimizer::apply_all_profiled(routine);

// Apply specific pass collection
vtil::optimizer::collective_propagation_pass{}(routine);
```

**Sources:** [VTIL-Compiler/common/apply_all.hpp:132-141](), [VTIL-Tests/dummy.cpp:495-498]()

## Pass Framework Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP_ALL["apply_all<br/>vtil::optimizer::apply_all"]
        APP_PROF["apply_all_profiled<br/>vtil::optimizer::apply_all_profiled"]
    end
    
    subgraph "Pass Collections"
        COLL_PASS["collective_pass<br/>specialize_pass&lt;local, cross&gt;"]
        COLL_LOCAL["collective_local_pass<br/>combine_pass&lt;...&gt;"]
        COLL_CROSS["collective_cross_pass<br/>combine_pass&lt;...&gt;"]
    end
    
    subgraph "Individual Passes"
        STACK_PIN["stack_pinning_pass"]
        DEAD_CODE["dead_code_elimination_pass"] 
        MOV_PROP["mov_propagation_pass"]
        SYM_REWRITE["symbolic_rewrite_pass&lt;T&gt;"]
        BRANCH_CORR["branch_correction_pass"]
    end
    
    subgraph "Framework Core"
        PASS_IF["pass_interface&lt;order&gt;"]
        APPLY_PASS["apply_pass()"]
        COMBINATORS["Pass Combinators"]
    end
    
    APP_ALL --> COLL_PASS
    APP_PROF --> COLL_PASS
    COLL_PASS --> COLL_LOCAL
    COLL_PASS --> COLL_CROSS
    COLL_LOCAL --> STACK_PIN
    COLL_LOCAL --> MOV_PROP
    COLL_CROSS --> DEAD_CODE
    COLL_CROSS --> SYM_REWRITE
    COLL_CROSS --> BRANCH_CORR
    
    STACK_PIN --> PASS_IF
    DEAD_CODE --> PASS_IF
    MOV_PROP --> PASS_IF
    SYM_REWRITE --> PASS_IF
    BRANCH_CORR --> PASS_IF
    
    PASS_IF --> APPLY_PASS
    COMBINATORS --> APPLY_PASS
```

**Sources:** [VTIL-Compiler/common/interface.hpp:95-198](), [VTIL-Compiler/common/apply_all.hpp:117-141]()

---

# Page: Virtual Machine Interface

# Virtual Machine Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/vm/interface.cpp](VTIL-Architecture/vm/interface.cpp)
- [VTIL-Architecture/vm/interface.hpp](VTIL-Architecture/vm/interface.hpp)
- [VTIL-Architecture/vm/lambda.hpp](VTIL-Architecture/vm/lambda.hpp)
- [VTIL-Architecture/vm/symbolic.hpp](VTIL-Architecture/vm/symbolic.hpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp)
- [VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp](VTIL-Compiler/optimizer/symbolic_rewrite_pass.hpp)
- [VTIL-Compiler/validation/pass_validation.cpp](VTIL-Compiler/validation/pass_validation.cpp)

</details>



The Virtual Machine Interface provides VTIL-Core's foundation for symbolic execution and instruction simulation. This system enables optimization passes to execute VTIL instructions symbolically, analyze program behavior, and perform sophisticated transformations through virtual machine-based analysis.

For information about symbolic expressions and variables used by the virtual machine, see [Symbolic Expressions and Variables](#4.1). For details about optimization passes that utilize this interface, see [Optimization Passes](#6.1).

## Overview

The VM interface consists of three main components that work together to provide flexible symbolic execution capabilities:

```mermaid
graph TB
    subgraph "VM Interface Hierarchy"
        BASE["vm_interface<br/>• Abstract base class<br/>• Core instruction execution<br/>• Memory/register operations"]
        
        SYMBOLIC["symbolic_vm<br/>• Symbolic state tracking<br/>• Expression-based execution<br/>• Memory aliasing support"]
        
        LAMBDA["lambda_vm&lt;T&gt;<br/>• Hookable wrapper<br/>• Custom execution logic<br/>• Instrumentation support"]
    end
    
    subgraph "Usage Context"
        REWRITE["symbolic_rewrite_pass<br/>• Instruction simplification<br/>• Expression optimization<br/>• Code transformation"]
        
        VALIDATION["pass_validation<br/>• Routine verification<br/>• Behavioral testing<br/>• External call simulation"]
    end
    
    BASE --> SYMBOLIC
    SYMBOLIC --> LAMBDA
    LAMBDA --> REWRITE
    LAMBDA --> VALIDATION
```

**Sources:** [VTIL-Architecture/vm/interface.hpp:47-74](), [VTIL-Architecture/vm/symbolic.hpp:38-94](), [VTIL-Architecture/vm/lambda.hpp:50-96]()

## Base VM Interface

The `vm_interface` class defines the fundamental contract for virtual machine implementations. It provides abstract methods for register and memory operations, along with concrete instruction execution logic.

### Core Operations

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `read_register()` | Read symbolic value from register | `symbolic::expression::reference` |
| `write_register()` | Write symbolic value to register | `void` |
| `read_memory()` | Read bytes from memory location | `symbolic::expression::reference` |
| `write_memory()` | Write expression to memory | `bool` |
| `execute()` | Execute single VTIL instruction | `vm_exit_reason` |
| `run()` | Execute instruction sequence | `std::pair<iterator, exit_reason>` |

### Exit Conditions

The VM can exit execution for several reasons defined in `vm_exit_reason`:

```mermaid
graph LR
    subgraph "VM Exit Reasons"
        NONE["none/stream_end<br/>• Normal completion<br/>• End of instruction stream"]
        
        ALIAS["alias_failure<br/>• Memory aliasing failed<br/>• Cannot resolve pointer"]
        
        ARITH["high_arithmetic<br/>• Operation > 64 bits<br/>• Complex arithmetic"]
        
        UNKNOWN["unknown_instruction<br/>• Unhandled instruction<br/>• Custom halt condition"]
    end
```

**Sources:** [VTIL-Architecture/vm/interface.hpp:36-43](), [VTIL-Architecture/vm/interface.cpp:35-204]()

### Instruction Execution

The base `execute()` method handles core VTIL instruction types:

- **MOV/MOVSX**: Register-to-register moves with optional sign extension
- **LDD**: Memory loads with pointer arithmetic
- **STR**: Memory stores with automatic alignment  
- **Symbolic operators**: Mathematical operations using `math::operator_id`
- **NOP**: No-operation instructions

```mermaid
flowchart TD
    START["execute(instruction)"] --> CHECK_MOV{"MOV/MOVSX?"}
    CHECK_MOV -->|Yes| HANDLE_MOV["• Convert source operand<br/>• Resize to destination<br/>• Write to register"]
    
    CHECK_MOV -->|No| CHECK_LDD{"LDD?"}
    CHECK_LDD -->|Yes| HANDLE_LDD["• Calculate memory address<br/>• Read from memory<br/>• Write to register"]
    
    CHECK_LDD -->|No| CHECK_STR{"STR?"}
    CHECK_STR -->|Yes| HANDLE_STR["• Convert source operand<br/>• Calculate memory address<br/>• Write to memory"]
    
    CHECK_STR -->|No| CHECK_SYMOP{"Symbolic operator?"}
    CHECK_SYMOP -->|Yes| HANDLE_SYMOP["• Build symbolic expression<br/>• Apply operator<br/>• Write result"]
    
    CHECK_SYMOP -->|No| CHECK_NOP{"NOP?"}
    CHECK_NOP -->|Yes| RETURN_NONE["Return vm_exit_reason::none"]
    CHECK_NOP -->|No| RETURN_UNKNOWN["Return vm_exit_reason::unknown_instruction"]
    
    HANDLE_MOV --> RETURN_NONE
    HANDLE_LDD --> CHECK_ALIAS{"Memory read successful?"}
    HANDLE_STR --> CHECK_ALIAS2{"Memory write successful?"}
    HANDLE_SYMOP --> RETURN_NONE
    
    CHECK_ALIAS -->|Yes| RETURN_NONE
    CHECK_ALIAS -->|No| RETURN_ALIAS["Return vm_exit_reason::alias_failure"]
    CHECK_ALIAS2 -->|Yes| RETURN_NONE
    CHECK_ALIAS2 -->|No| RETURN_ALIAS
```

**Sources:** [VTIL-Architecture/vm/interface.cpp:69-204]()

## Symbolic Virtual Machine

The `symbolic_vm` class extends `vm_interface` to provide symbolic execution capabilities using VTIL's expression system. It maintains symbolic state for both registers and memory.

### State Management

```mermaid
graph TB
    subgraph "Symbolic VM State"
        REG_STATE["register_state<br/>symbolic::context<br/>• Per-register expressions<br/>• Bit-level tracking"]
        
        MEM_STATE["memory_state<br/>symbolic::memory<br/>• Pointer-based storage<br/>• Aliasing analysis"]
        
        CONFIG["Configuration<br/>• is_lazy: delayed evaluation<br/>• reference_iterator: context"]
    end
    
    subgraph "Operations"
        READ_REG["read_register()<br/>• Query symbolic context<br/>• Return expression reference"]
        
        WRITE_REG["write_register()<br/>• Update context state<br/>• Optional lazy evaluation"]
        
        READ_MEM["read_memory()<br/>• Resolve pointer expression<br/>• Handle aliasing"]
        
        WRITE_MEM["write_memory()<br/>• Store at pointer<br/>• Alias conflict detection"]
    end
    
    REG_STATE --> READ_REG
    REG_STATE --> WRITE_REG
    MEM_STATE --> READ_MEM
    MEM_STATE --> WRITE_MEM
```

### Memory Aliasing

The symbolic VM handles memory operations through pointer analysis and aliasing detection. When `relaxed_aliasing` is enabled, the VM becomes more permissive in resolving memory conflicts.

**Sources:** [VTIL-Architecture/vm/symbolic.hpp:38-94]()

## Lambda Virtual Machine

The `lambda_vm` template provides a hookable wrapper around any VM implementation. It allows custom logic to be injected at any point in the execution pipeline through lambda functions.

### Hook Interface

```mermaid
graph LR
    subgraph "Lambda VM Hooks"
        HOOKS["hooks struct"]
        
        READ_REG_HOOK["read_register<br/>std::function"]
        READ_MEM_HOOK["read_memory<br/>std::function"]
        WRITE_REG_HOOK["write_register<br/>std::function"]
        WRITE_MEM_HOOK["write_memory<br/>std::function"]
        EXECUTE_HOOK["execute<br/>std::function"]
    end
    
    HOOKS --> READ_REG_HOOK
    HOOKS --> READ_MEM_HOOK
    HOOKS --> WRITE_REG_HOOK
    HOOKS --> WRITE_MEM_HOOK
    HOOKS --> EXECUTE_HOOK
    
    subgraph "Method Override Pattern"
        CALL["VM Method Called"] --> CHECK{"Hook exists?"}
        CHECK -->|Yes| HOOK_CALL["Call hook function"]
        CHECK -->|No| BASE_CALL["Call base implementation"]
    end
```

### Template Flexibility

The `lambda_vm` uses CRTP (Curiously Recurring Template Pattern) to wrap any VM base class:

- `lambda_vm<vm_interface>`: Basic hookable VM
- `lambda_vm<symbolic_vm>`: Hookable symbolic execution
- `lambda_vm<custom_vm>`: Hookable custom implementation

**Sources:** [VTIL-Architecture/vm/lambda.hpp:50-96]()

## Symbolic Rewrite Pass Integration

The symbolic rewrite pass demonstrates advanced VM usage by executing instruction sequences symbolically and generating optimized replacements.

### Execution Strategy

```mermaid
flowchart TD
    START["Start rewrite pass"] --> CREATE_VM["Create lambda_vm&lt;symbolic_vm&gt;"]
    CREATE_VM --> HOOK_EXECUTE["Hook execute() method"]
    
    HOOK_EXECUTE --> ITERATE["For each instruction in block"]
    ITERATE --> EXEC_SEQ["Execute instruction sequence"]
    
    EXEC_SEQ --> CHECK_EXIT{"VM exit reason?"}
    CHECK_EXIT -->|"unknown_instruction"| PROCESS_STATE["Process VM state"]
    CHECK_EXIT -->|"stream_end"| COMPLETE["Complete execution"]
    
    PROCESS_STATE --> COLLECT_REGS["Collect register changes"]
    COLLECT_REGS --> COLLECT_MEM["Collect memory changes"]
    COLLECT_MEM --> TRANSLATE["Translate to instructions"]
    TRANSLATE --> BUFFER["Buffer optimized instructions"]
    
    BUFFER --> RESET_VM["Reset VM state"]
    RESET_VM --> ITERATE
    
    COMPLETE --> REPLACE["Replace original instructions"]
```

### Halt Conditions

The rewrite pass configures specific halt conditions to ensure safe symbolic execution:

- Branching instructions (`ins.base->is_branching()`)
- Volatile instructions (`ins.is_volatile()`)
- Stack pointer resets (`ins.sp_reset`)
- Volatile register access (excluding undefined registers)

**Sources:** [VTIL-Compiler/optimizer/symbolic_rewrite_pass.cpp:35-302]()

## Pass Validation Usage

The validation system uses the VM interface to verify optimization pass correctness by simulating routine execution with known inputs and expected outputs.

### Validation Architecture

```mermaid
graph TB
    subgraph "Validation Setup"
        PARAMS["Input Parameters<br/>• Function arguments<br/>• Register state<br/>• Memory state"]
        
        ACTIONS["Expected Actions<br/>• external_call<br/>• memory_read/write<br/>• vm_exit"]
    end
    
    subgraph "VM Configuration"
        VM_SETUP["lambda_vm&lt;symbolic_vm&gt;<br/>• Relaxed aliasing<br/>• Default register state<br/>• Parameter injection"]
        
        HOOKS_SETUP["Instrumentation Hooks<br/>• execute(): validate calls<br/>• read_memory(): inject values<br/>• write_memory(): verify writes"]
    end
    
    subgraph "Execution Flow"
        RUN_VM["Run VM execution"]
        VALIDATE["Compare against expected"]
        RESULT["Return success/failure"]
    end
    
    PARAMS --> VM_SETUP
    ACTIONS --> HOOKS_SETUP
    VM_SETUP --> RUN_VM
    HOOKS_SETUP --> RUN_VM
    RUN_VM --> VALIDATE
    VALIDATE --> RESULT
```

### External Call Simulation

The validation hooks simulate external function calls by:

1. Validating call target addresses
2. Checking parameter values in registers/stack
3. Injecting simulated return values
4. Continuing execution from return point

**Sources:** [VTIL-Compiler/validation/pass_validation.cpp:34-349]()

## Integration with Expression System

The VM interface integrates tightly with VTIL's symbolic expression system. Register and memory operations work directly with `symbolic::expression::reference` objects, enabling seamless symbolic execution and analysis.

The VM serves as the execution engine for the broader symbolic analysis framework, providing the foundation for optimization passes, validation systems, and program transformation tools throughout VTIL-Core.

---

# Page: Foundation Libraries

# Foundation Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/io/fileio.hpp](VTIL-Common/io/fileio.hpp)
- [VTIL-Common/io/formatting.hpp](VTIL-Common/io/formatting.hpp)
- [VTIL-Common/math/bitwise.hpp](VTIL-Common/math/bitwise.hpp)
- [VTIL-Common/math/operable.hpp](VTIL-Common/math/operable.hpp)
- [VTIL-Common/math/operators.hpp](VTIL-Common/math/operators.hpp)
- [VTIL-Common/util/copy_on_write.hpp](VTIL-Common/util/copy_on_write.hpp)
- [VTIL-Common/util/detached_queue.hpp](VTIL-Common/util/detached_queue.hpp)
- [VTIL-Common/util/object_pool.hpp](VTIL-Common/util/object_pool.hpp)
- [VTIL-Common/util/type_helpers.hpp](VTIL-Common/util/type_helpers.hpp)

</details>



The Foundation Libraries provide the core utilities, mathematical operations, memory management primitives, and I/O facilities that underpin all components of VTIL-Core. These libraries form the base layer upon which the architecture, symbolic execution, and compiler systems are built.

This document covers the essential utility classes, mathematical operators, memory management systems, and I/O helpers. For information about the core VTIL intermediate representation structures, see [Core Architecture](#3). For details about symbolic math in the context of expressions and simplification, see [Symbolic Execution System](#4) and [Expression Simplification](#5).

## Foundation Libraries Overview

The foundation libraries are organized into several key areas that provide comprehensive support for VTIL-Core's operations:

```mermaid
graph TB
    subgraph "Foundation Libraries (VTIL-Common)"
        subgraph "Math & Bitwise"
            BITWISE["bit_vector<br/>• Bit manipulation<br/>• Unknown bit tracking<br/>• Partial evaluation"]
            OPERATORS["operator_id & operators<br/>• Mathematical operations<br/>• Evaluation system<br/>• Operation descriptors"]
            OPERABLE["operable<br/>• Operator overloading<br/>• Expression building<br/>• Type-safe math"]
        end
        
        subgraph "Memory Management"
            COW["shared_reference<br/>• Copy-on-write semantics<br/>• Reference counting<br/>• Temporary objects"]
            POOL["object_pool<br/>• Fast allocation<br/>• Thread-safe buckets<br/>• Local buffering"]
            QUEUE["detached_queue<br/>• Lock-free operations<br/>• In-place linking<br/>• Atomic variants"]
        end
        
        subgraph "I/O & Formatting"
            FORMAT["formatting<br/>• String conversion<br/>• Type name resolution<br/>• Debug output"]
            FILEIO["fileio<br/>• Binary I/O<br/>• Text operations<br/>• Path handling"]
        end
        
        subgraph "Utility Classes"
            HELPERS["type_helpers<br/>• Type traits<br/>• Concepts<br/>• Template utilities"]
            OTHERS["Additional Utilities<br/>• Time handling<br/>• Intrinsics<br/>• Cross-platform support"]
        end
    end
    
    subgraph "VTIL Core Systems"
        ARCH["VTIL-Architecture"]
        SYMEX["VTIL-SymEx"]
        COMPILER["VTIL-Compiler"]
    end
    
    BITWISE --> ARCH
    OPERATORS --> SYMEX
    OPERABLE --> SYMEX
    COW --> ARCH
    POOL --> ARCH
    FORMAT --> ARCH
    HELPERS --> ARCH
    
    BITWISE --> SYMEX
    COW --> SYMEX
    POOL --> SYMEX
    
    BITWISE --> COMPILER
    OPERATORS --> COMPILER
    COW --> COMPILER
```

**Sources:** [VTIL-Common/math/bitwise.hpp](), [VTIL-Common/math/operators.hpp](), [VTIL-Common/math/operable.hpp](), [VTIL-Common/util/copy_on_write.hpp](), [VTIL-Common/util/object_pool.hpp](), [VTIL-Common/io/formatting.hpp](), [VTIL-Common/util/type_helpers.hpp]()

## Math and Bitwise Operations

The mathematical foundation of VTIL-Core centers around three key components that enable precise bit-level operations and symbolic mathematics.

### Bit Vector System

The `bit_vector` class provides the core data structure for representing values with partial knowledge, supporting both known and unknown bits:

```mermaid
graph LR
    subgraph "bit_vector Components"
        BV["bit_vector"]
        KNOWN["known_bits<br/>uint64_t"]
        UNKNOWN["unknown_bits<br/>uint64_t"] 
        SIZE["bit_count<br/>bitcnt_t"]
    end
    
    subgraph "Operations"
        CONSTRUCT["Constructors<br/>• Known values<br/>• Partial knowledge<br/>• All unknown"]
        METHODS["Methods<br/>• at(n) → bit_state<br/>• resize(size, signed)<br/>• get<T>() → optional<T>"]
        STATES["bit_state enum<br/>• zero = -1<br/>• unknown = 0<br/>• one = +1"]
    end
    
    BV --> KNOWN
    BV --> UNKNOWN  
    BV --> SIZE
    BV --> CONSTRUCT
    BV --> METHODS
    METHODS --> STATES
```

Key features include:
- **Partial Knowledge Tracking**: Unknown bits are tracked separately from known bits
- **Type-Safe Access**: `get<T>()` returns `std::optional<T>` for safe value extraction
- **Bit-Level Operations**: Direct access to individual bits via `at(n)` and `operator[]`
- **Flexible Construction**: Support for fully known, partially known, and completely unknown values

**Sources:** [VTIL-Common/math/bitwise.hpp:413-529]()

### Mathematical Operators

The operator system provides a comprehensive enumeration and evaluation framework for mathematical operations:

| Category | Operators | Description |
|----------|-----------|-------------|
| **Bitwise** | `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not` | Basic bit manipulation |
| **Shifts** | `shift_left`, `shift_right`, `rotate_left`, `rotate_right` | Bit shifting operations |
| **Arithmetic** | `add`, `subtract`, `multiply`, `divide`, `remainder` | Signed arithmetic |
| **Unsigned** | `umultiply`, `udivide`, `uremainder`, `umultiply_high` | Unsigned variants |
| **Comparison** | `greater`, `less`, `equal`, `ugreater`, `uless` | Signed/unsigned comparison |
| **Special** | `popcnt`, `bitscan_fwd`, `bit_test`, `mask` | Specialized operations |

Each operator is described by an `operator_desc` structure containing metadata about complexity, commutativity, and operand requirements.

**Sources:** [VTIL-Common/math/operators.hpp:39-116](), [VTIL-Common/math/operators.hpp:176-227]()

### Operable System

The `operable` template provides operator overloading for mathematical expression building:

```mermaid
graph TD
    subgraph "Operable Framework"
        BASE["operable<base_type>"]
        VALUE["value: bit_vector"]
        CONCEPTS["Concepts<br/>• CustomOperable<br/>• Operable<br/>• is_xoperable()"]
    end
    
    subgraph "Operator Overloads"
        BINARY["Binary Operators<br/>• operator+, operator-<br/>• operator*, operator/<br/>• operator&, operator|"]
        UNARY["Unary Operators<br/>• operator~<br/>• operator-<br/>• __popcnt, __bsf"]
        SPECIAL["Special Functions<br/>• mulhi, umulhi<br/>• __cast, __ucast<br/>• __max, __min"]
    end
    
    subgraph "Type System"
        TRAITS["Type Resolution<br/>• strip_operable_t<br/>• xop_result<br/>• operator_hint_sign"]
        BUILDER["Expression Builder<br/>• make_operable<R><br/>• Lazy evaluation<br/>• Cross-type operations"]
    end
    
    BASE --> VALUE
    BASE --> BINARY
    BASE --> UNARY
    BASE --> SPECIAL
    CONCEPTS --> TRAITS
    TRAITS --> BUILDER
```

The operable system enables natural mathematical syntax while maintaining type safety and supporting both integral types and custom mathematical objects.

**Sources:** [VTIL-Common/math/operable.hpp:54-90](), [VTIL-Common/math/operable.hpp:191-258]()

## Memory Management

VTIL-Core employs sophisticated memory management to optimize performance while maintaining safety, particularly for tree-like data structures and frequent allocations.

### Copy-on-Write References

The `shared_reference<T>` system provides efficient sharing with copy-on-write semantics:

```mermaid
graph LR
    subgraph "shared_reference Structure"
        SR["shared_reference<T>"]
        PTR["pointer: 63-bit"]
        TEMP["temporary: 1-bit"]
        ENTRY["object_entry<br/>• T object<br/>• atomic<long> refcount"]
    end
    
    subgraph "Operations"
        COPY["Copy Semantics<br/>• Reference increment<br/>• Temporary handling<br/>• Shared ownership"]
        OWN["Ownership<br/>• own() → T*<br/>• Copy-on-write<br/>• Unique access"]
        TEMP_OPS["Temporary References<br/>• make_local_reference<br/>• Stack-based objects<br/>• Zero-cost sharing"]
    end
    
    SR --> PTR
    SR --> TEMP
    PTR --> ENTRY
    SR --> COPY
    SR --> OWN
    SR --> TEMP_OPS
```

Key features:
- **Reference Counting**: Atomic reference counting for thread safety
- **Temporary Objects**: Special handling for stack-based temporary references
- **Lazy Copying**: Copy-on-write semantics minimize unnecessary allocations
- **Type Safety**: Const-correctness and automatic lifetime management

**Sources:** [VTIL-Common/util/copy_on_write.hpp:89-332]()

### Object Pooling

The `object_pool<T>` provides fast, thread-safe allocation for frequently created objects:

```mermaid
graph TB
    subgraph "Object Pool Architecture"
        POOL["object_pool<T>"]
        BUCKETS["Bucket System<br/>• Thread-local buckets<br/>• Load balancing<br/>• Contention reduction"]
        LOCAL["Local Proxy<br/>• Buffer management<br/>• Batch operations<br/>• Automatic flushing"]
    end
    
    subgraph "Pool Management"
        INSTANCE["pool_instance<br/>• object_entry arrays<br/>• Size tracking<br/>• Growth strategy"]
        GROWTH["Growth Policy<br/>• Initial: 8MB<br/>• Factor: 2x<br/>• Cap: 64MB"]
        QUEUE["Free Queue<br/>• detached_queue<br/>• Lock-free operations<br/>• LIFO ordering"]
    end
    
    subgraph "Thread Safety"
        ATOMIC["Atomic Operations<br/>• Reference counting<br/>• Queue management<br/>• Memory ordering"]
        TLS["Thread-Local Storage<br/>• task_local proxy<br/>• Automatic cleanup<br/>• Balanced distribution"]
    end
    
    POOL --> BUCKETS
    POOL --> LOCAL
    BUCKETS --> INSTANCE
    INSTANCE --> GROWTH
    INSTANCE --> QUEUE
    LOCAL --> ATOMIC
    LOCAL --> TLS
```

The pool system optimizes for:
- **High Throughput**: Minimal lock contention through bucketing
- **Memory Efficiency**: Automatic growth with configurable limits  
- **Thread Safety**: Lock-free operations where possible
- **Automatic Management**: RAII cleanup and deferred destruction

**Sources:** [VTIL-Common/util/object_pool.hpp:64-357]()

### Detached Queues

The `detached_queue<T>` provides lock-free linked list operations using in-place keys:

```mermaid
graph LR
    subgraph "Detached Queue Components"
        DQ["detached_queue<T>"]
        KEY["detached_queue_key<T><br/>• prev pointer<br/>• next pointer<br/>• get(member_ref)"]
        ATOMIC["atomic_detached_queue<T><br/>• Spinlock protection<br/>• Memory ordering<br/>• Thread safety"]
    end
    
    subgraph "Operations"
        INSERT["Insertion<br/>• emplace_front<br/>• emplace_back<br/>• Bulk operations"]
        REMOVE["Removal<br/>• pop_front<br/>• pop_back<br/>• erase(key)"]
        ACCESS["Access<br/>• front/back<br/>• size/empty<br/>• No allocation"]
    end
    
    DQ --> KEY
    DQ --> ATOMIC
    KEY --> INSERT
    KEY --> REMOVE
    KEY --> ACCESS
```

Detached queues enable zero-allocation container operations by embedding queue metadata directly in the contained objects.

**Sources:** [VTIL-Common/util/detached_queue.hpp:54-238]()

## I/O and Formatting

### String Formatting System

The formatting system provides comprehensive string conversion capabilities for debugging and output:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Type Names** | `static_type_name<T>()`, `dynamic_type_name()` | RTTI-based type identification |
| **Custom Conversion** | `CustomStringConvertible` concept | User-defined `to_string()` methods |
| **Automatic Conversion** | `as_string()` function | Handles containers, tuples, optionals |
| **Format Strings** | `format::str()` function | Printf-style formatting with safety |

The system automatically handles complex types including containers, tuples, and optional values:

```cpp
// Automatic container formatting
std::vector<int> vec = {1, 2, 3};
auto str = format::as_string(vec); // Results in "{1, 2, 3}"

// Tuple formatting  
auto tuple = std::make_tuple(42, "hello", true);
auto str2 = format::as_string(tuple); // Results in "{42, hello, true}"
```

**Sources:** [VTIL-Common/io/formatting.hpp:149-393]()

### File I/O Utilities

The `file` namespace provides simple interfaces for common file operations:

```mermaid
graph LR
    subgraph "File I/O Operations"
        BINARY["Binary I/O<br/>• read_raw<T><br/>• write_raw<br/>• Trivial types only"]
        TEXT["Text I/O<br/>• read_lines<br/>• read_string<br/>• write_lines"]
        SAFETY["Safety Features<br/>• Exception handling<br/>• Size validation<br/>• Type constraints"]
    end
    
    subgraph "Supported Types"
        CONTAINERS["Containers<br/>• std::vector<br/>• Iterable types<br/>• Linear containers"]
        STRINGS["String Types<br/>• std::string<br/>• std::wstring<br/>• Basic templates"]
        PATHS["Path Handling<br/>• std::filesystem::path<br/>• Cross-platform<br/>• Unicode support"]
    end
    
    BINARY --> CONTAINERS
    TEXT --> STRINGS
    SAFETY --> PATHS
```

**Sources:** [VTIL-Common/io/fileio.hpp:38-162]()

## Utility Classes

### Type Helper System

The type helper system provides extensive compile-time type manipulation and concepts:

```mermaid
graph TB
    subgraph "Core Type Utilities"
        CONCEPTS["Concepts<br/>• Integral, Trivial<br/>• Iterable, String<br/>• Atomic, Duration"]
        TRAITS["Type Traits<br/>• is_specialization_v<br/>• is_linear_iterable_v<br/>• Const manipulation"]
        HELPERS["Helper Functions<br/>• make_const/mutable<br/>• carry_const<br/>• ptr_at, ref_at"]
    end
    
    subgraph "Advanced Features"
        SERIES["Series Generation<br/>• make_expanded_series<br/>• make_visitor_series<br/>• Compile-time loops"]
        BITCAST["Bit Casting<br/>• bit_cast<T><br/>• as_bytes<br/>• Trivial types"]
        STATIC["Static Construction<br/>• make_static<T><br/>• make_default<T><br/>• static_default"]
    end
    
    CONCEPTS --> TRAITS
    TRAITS --> HELPERS
    HELPERS --> SERIES
    SERIES --> BITCAST
    BITCAST --> STATIC
```

Key utilities include:
- **Concept Definitions**: Modern C++20 concepts for type constraints
- **Const Manipulation**: Safe const-casting with documentation requirements
- **Template Metaprogramming**: Compile-time series generation and type manipulation
- **Memory Operations**: Safe bit-casting and byte-level access

**Sources:** [VTIL-Common/util/type_helpers.hpp:42-403]()

### Additional Utilities

The foundation libraries include several other utility systems:

| Component | File | Purpose |
|-----------|------|---------|
| **Intrinsics** | `util/intrinsics.hpp` | Platform-specific optimizations |
| **Time Handling** | `util/time.hpp` | Duration formatting and manipulation |
| **Assertions** | `io/asserts.hpp` | Debug assertions and error handling |
| **Logging** | `io/logger.hpp` | Structured logging with formatting |
| **Relaxed Atomics** | `util/relaxed_atomics.hpp` | Memory-ordering helpers |

These components provide cross-platform compatibility, debugging support, and performance optimizations throughout VTIL-Core.

**Sources:** [VTIL-Common/util/type_helpers.hpp:40-42](), [VTIL-Common/io/formatting.hpp:40-44]()

---

# Page: Math and Bitwise Operations

# Math and Bitwise Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/math/bitwise.hpp](VTIL-Common/math/bitwise.hpp)
- [VTIL-Common/math/operable.hpp](VTIL-Common/math/operable.hpp)
- [VTIL-Common/math/operators.hpp](VTIL-Common/math/operators.hpp)

</details>



This document covers the foundational mathematical and bitwise operation systems in VTIL-Core. These components provide low-level arithmetic, bitwise manipulation, and symbolic computation capabilities that underpin the symbolic execution and expression simplification systems. The math library handles both concrete values and partial knowledge scenarios where some bits may be unknown.

For symbolic expression creation and manipulation, see [Symbolic Expressions and Variables](#4.1). For expression simplification that uses these math operations, see [Simplification Engine](#5.1).

## Core Bitwise Operations

VTIL-Core provides platform-independent bitwise operations with optimized implementations for common architectures. The system uses `bitcnt_t` (aliased to `int`) for representing bit counts and provides essential bit manipulation utilities.

### Fundamental Bitwise Functions

The core bitwise operations include population count, bit scanning, and bit manipulation functions:

```mermaid
graph TD
    subgraph "Core Bitwise Functions"
        POPCNT["popcnt(uint64_t)"]
        MSB["msb(uint64_t)"]
        LSB["lsb(uint64_t)"]
        BIT_TEST["bit_test(uint64_t, bitcnt_t)"]
        BIT_SET["bit_set(uint64_t&, bitcnt_t)"]
        BIT_RESET["bit_reset(uint64_t&, bitcnt_t)"]
    end
    
    subgraph "High-Level Operations"
        BIT_ENUM["bit_enum(uint64_t, fn)"]
        BIT_FIND["bit_find(begin, end, value)"]
        FILL["fill(bit_count, bit_offset)"]
        FILL_SIGN["fill_sign(sign, bit_offset)"]
    end
    
    subgraph "Extension Operations"
        ZERO_EXT["zero_extend(value, bcnt_src)"]
        SIGN_EXT["sign_extend(value, bcnt_src)"]
        NARROW["narrow_cast<T>(value)"]
    end
    
    POPCNT --> BIT_ENUM
    MSB --> BIT_FIND
    LSB --> BIT_FIND
    BIT_TEST --> BIT_SET
    BIT_TEST --> BIT_RESET
    
    FILL --> ZERO_EXT
    FILL_SIGN --> SIGN_EXT
```

**Sources:** [VTIL-Common/math/bitwise.hpp:139-229](), [VTIL-Common/math/bitwise.hpp:267-285](), [VTIL-Common/math/bitwise.hpp:386-400]()

### Multiplication Helpers

The system provides cross-platform implementations for high multiplication operations:

| Function | Purpose | Platform Optimization |
|----------|---------|----------------------|
| `mulh64(int64_t, int64_t)` | Signed 64-bit high multiplication | Uses `__mulh` on Windows |
| `umulh64(uint64_t, uint64_t)` | Unsigned 64-bit high multiplication | Uses `__umulh` on Windows |

These functions return the high 64 bits of a 128-bit multiplication result, with fallback implementations for non-Windows platforms.

**Sources:** [VTIL-Common/math/bitwise.hpp:70-134]()

## Bit Vectors and Partial Knowledge

The `bit_vector` class represents values where individual bits can be in one of three states: known zero, known one, or unknown. This enables symbolic computation with partial knowledge.

### Bit Vector Architecture

```mermaid
graph LR
    subgraph "bit_vector Internal State"
        KNOWN_BITS["known_bits: uint64_t<br/>Value of known bits"]
        UNKNOWN_BITS["unknown_bits: uint64_t<br/>Mask of unknown bits"]
        BIT_COUNT["bit_count: bitcnt_t<br/>Number of valid bits"]
    end
    
    subgraph "Bit State Queries"
        VALUE_MASK["value_mask()<br/>All valid bit positions"]
        KNOWN_MASK["known_mask()<br/>Positions of known bits"]
        KNOWN_ONE["known_one()<br/>Known 1 bits"]
        KNOWN_ZERO["known_zero()<br/>Known 0 bits"]
    end
    
    subgraph "State Tests"
        IS_KNOWN["is_known()<br/>All bits known"]
        IS_UNKNOWN["is_unknown()<br/>Any bits unknown"]
        ALL_ZERO["all_zero()<br/>All known bits are 0"]
        ALL_ONE["all_one()<br/>All known bits are 1"]
    end
    
    KNOWN_BITS --> KNOWN_ONE
    UNKNOWN_BITS --> KNOWN_MASK
    BIT_COUNT --> VALUE_MASK
    
    KNOWN_MASK --> IS_KNOWN
    UNKNOWN_BITS --> IS_UNKNOWN
    KNOWN_BITS --> ALL_ZERO
    KNOWN_BITS --> ALL_ONE
```

**Sources:** [VTIL-Common/math/bitwise.hpp:413-529]()

### Bit State Enumeration

The `bit_state` enum represents the three possible states of individual bits:

```cpp
enum class bit_state : int8_t
{
    zero =    -1,
    unknown = 0,
    one =     +1,
};
```

The `bit_vector::at(bitcnt_t n)` method returns the state of individual bits, enabling bit-level analysis in symbolic computation.

**Sources:** [VTIL-Common/math/bitwise.hpp:404-511]()

## Mathematical Operators

The operator system provides a comprehensive set of mathematical and bitwise operations through the `operator_id` enumeration and associated evaluation functions.

### Operator Classification

```mermaid
graph TD
    subgraph "Bitwise Operators"
        NOT["bitwise_not"]
        AND["bitwise_and"]
        OR["bitwise_or"]
        XOR["bitwise_xor"]
        SHR["shift_right"]
        SHL["shift_left"]
        ROTR["rotate_right"]
        ROTL["rotate_left"]
    end
    
    subgraph "Arithmetic Operators"
        NEG["negate"]
        ADD["add"]
        SUB["subtract"]
        MUL["multiply"]
        DIV["divide"]
        REM["remainder"]
        MULH["multiply_high"]
    end
    
    subgraph "Unsigned Variants"
        UMUL["umultiply"]
        UDIV["udivide"]
        UREM["uremainder"]
        UMULH["umultiply_high"]
    end
    
    subgraph "Special Operations"
        POPCNT_OP["popcnt"]
        BSF["bitscan_fwd"]
        BSR["bitscan_rev"]
        BT["bit_test"]
        MASK["mask"]
        BCNT["bit_count"]
        IF["value_if"]
    end
    
    subgraph "Comparison Operations"
        GT["greater"]
        GTE["greater_eq"]
        EQ["equal"]
        NEQ["not_equal"]
        LTE["less_eq"]
        LT["less"]
    end
    
    subgraph "Unsigned Comparisons"
        UGT["ugreater"]
        UGTE["ugreater_eq"]
        UEQ["uequal"]
        UNEQ["unot_equal"]
        ULTE["uless_eq"]
        ULT["uless"]
    end
```

**Sources:** [VTIL-Common/math/operators.hpp:39-116]()

### Operator Properties

Each operator has associated metadata defined in the `operator_desc` structure:

| Property | Type | Purpose |
|----------|------|---------|
| `hint_bitwise` | `int` | Preference for bitwise vs arithmetic operands |
| `is_signed` | `bool` | Whether operands should be sign-extended |
| `operand_count` | `size_t` | Number of operands (1 or 2) |
| `is_commutative` | `bool` | Whether operands can be reordered |
| `symbol` | `const char*` | Mathematical symbol representation |
| `function_name` | `const char*` | Function name for symbolic display |
| `complexity_coeff` | `double` | Cost factor for optimization decisions |

**Sources:** [VTIL-Common/math/operators.hpp:120-175]()

### Evaluation Functions

The system provides two main evaluation paths:

1. **`evaluate(operator_id, bcnt_lhs, lhs, bcnt_rhs, rhs)`** - Concrete evaluation for known values
2. **`evaluate_partial(operator_id, bit_vector, bit_vector)`** - Symbolic evaluation with unknown bits

The `evaluate_partial` function implements specialized logic for each operator to handle unknown bits appropriately. For example, bitwise AND with a known zero produces a known zero regardless of unknown bits in the other operand.

**Sources:** [VTIL-Common/math/operators.hpp:290-393](), [VTIL-Common/math/operators.hpp:399-952]()

## Operable System

The operable template system enables any type to participate in mathematical operations by providing operator overloads and type conversion mechanisms.

### Operable Type Hierarchy

```mermaid
graph TD
    subgraph "Type Categories"
        OPERABLE_TAG["operable_tag<br/>Base marker type"]
        INTEGRAL["std::integral<br/>Built-in integer types"]
        CUSTOM_OPERABLE["CustomOperable<br/>Types derived from operable_tag"]
    end
    
    subgraph "Operable Base Template"
        OPERABLE_BASE["operable<base_type><br/>• math::bit_vector value<br/>• get() methods<br/>• size/mask helpers"]
    end
    
    subgraph "Type Traits"
        IS_OPERABLE["is_operable_v<T><br/>T is integral or custom operable"]
        IS_XOPERABLE["is_xoperable<T1,T2>()<br/>Types can operate together"]
        XOP_RESULT["xop_result<T1,T2>::type<br/>Result type of operation"]
    end
    
    subgraph "Operator Construction"
        MAKE_OPERABLE_UNARY["make_operable<R>(op, T1)"]
        MAKE_OPERABLE_BINARY["make_operable<R>(T1, op, T2)"]
    end
    
    OPERABLE_TAG --> CUSTOM_OPERABLE
    CUSTOM_OPERABLE --> OPERABLE_BASE
    INTEGRAL --> IS_OPERABLE
    CUSTOM_OPERABLE --> IS_OPERABLE
    
    IS_OPERABLE --> IS_XOPERABLE
    IS_XOPERABLE --> XOP_RESULT
    XOP_RESULT --> MAKE_OPERABLE_UNARY
    XOP_RESULT --> MAKE_OPERABLE_BINARY
```

**Sources:** [VTIL-Common/math/operable.hpp:50-90](), [VTIL-Common/math/operable.hpp:94-148]()

### Operator Overload Generation

The system uses macros to generate comprehensive operator overloads:

```mermaid
graph LR
    subgraph "Macro Definitions"
        DEFINE_EVAL["DEFINE_EVAL<br/>Template function generation"]
        DEFINE_ASGN["DEFINE_ASGN<br/>Assignment operator generation"]
    end
    
    subgraph "Generated Operators"
        BITWISE_OPS["Bitwise: ~, &, |, ^, >>, <<"]
        ARITH_OPS["Arithmetic: +, -, *, /, %"]
        COMPARE_OPS["Comparison: >, >=, ==, !=, <=, <"]
        SPECIAL_OPS["Special: __bt, __popcnt, __cast"]
        ASSIGN_OPS["Assignment: +=, -=, *=, /=, etc."]
    end
    
    subgraph "Type Hint System"
        HINT_SIGN["operator_hint_sign<T1,T2><br/>Automatic signed/unsigned selection"]
    end
    
    DEFINE_EVAL --> BITWISE_OPS
    DEFINE_EVAL --> ARITH_OPS
    DEFINE_EVAL --> COMPARE_OPS
    DEFINE_EVAL --> SPECIAL_OPS
    DEFINE_ASGN --> ASSIGN_OPS
    
    HINT_SIGN --> ARITH_OPS
    HINT_SIGN --> COMPARE_OPS
```

The type hint system automatically selects signed or unsigned operator variants based on the operand types, ensuring correct semantics for mixed-type operations.

**Sources:** [VTIL-Common/math/operable.hpp:180-184](), [VTIL-Common/math/operable.hpp:191-258]()

## Integration with VTIL Systems

The math and bitwise operations integrate with higher-level VTIL systems through several key interfaces:

### Symbolic Expression Integration

- **Expression Evaluation**: The `evaluate_partial` function provides the core computational engine for symbolic expressions with unknown values
- **Operator Mapping**: The `operator_id` enumeration directly corresponds to symbolic expression operator types
- **Bit Vector Compatibility**: Results from mathematical operations maintain bit-level precision information

### Compiler Optimization Support

- **Complexity Metrics**: Operator complexity coefficients guide optimization pass decisions about expression transformation costs
- **Type Hint System**: Automatic signed/unsigned selection ensures semantically correct optimizations
- **Constant Folding**: The `evaluate` function enables compile-time constant evaluation

### Architecture Abstraction

- **Platform Independence**: Bitwise operations provide consistent behavior across different target architectures
- **Size Adaptation**: Bit count tracking and extension functions handle varying operand sizes
- **Endianness Neutrality**: All operations work with logical bit positions rather than byte layouts

**Sources:** [VTIL-Common/math/operators.hpp:236-285](), [VTIL-Common/math/operable.hpp:150-176]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/util/copy_on_write.hpp](VTIL-Common/util/copy_on_write.hpp)
- [VTIL-Common/util/detached_queue.hpp](VTIL-Common/util/detached_queue.hpp)
- [VTIL-Common/util/object_pool.hpp](VTIL-Common/util/object_pool.hpp)

</details>



VTIL-Core implements a sophisticated memory management system designed to optimize performance for symbolic execution and code analysis workloads. The system provides copy-on-write semantics for shared data structures and high-performance object pools for frequent allocations.

For information about mathematical operations on bit vectors, see [Math and Bitwise Operations](#7.1). For utility classes and container helpers, see [Utility Classes](#7.4).

## Copy-on-Write System

The copy-on-write system enables efficient sharing of large data structures like expression trees and basic blocks without expensive deep copying operations. This is critical for VTIL's symbolic execution where the same expressions may be referenced across multiple execution paths.

### Shared References

The `shared_reference<T>` class provides reference-counted copy-on-write semantics with atomic thread safety. It uses bit packing to store both a pointer and a temporary flag in a single 64-bit value.

| Operation | Description | Thread Safety |
|-----------|-------------|---------------|
| Construction | Creates owned reference with refcount=1 | Thread-safe |
| Copy | Increments reference count or deep copies temporaries | Atomic operations |
| `own()` | Converts to unique ownership, copying if shared | Thread-safe |
| `get()` | Returns const pointer to object | Read-only safe |

The class distinguishes between owned references (managed by object pool) and temporary references (stack-allocated objects marked with a flag bit).

### Reference Types and Lifetime

```mermaid
graph TD
    subgraph "Reference Types"
        SHARED["shared_reference&lt;T&gt;"]
        WEAK["weak_reference&lt;T&gt;"]
        TEMP["temporary reference"]
        OWNED["owned reference"]
    end
    
    subgraph "Object Pool Integration"
        POOL["object_pool&lt;object_entry&gt;"]
        ENTRY["object_entry"]
        REFCOUNT["atomic&lt;long&gt; refcount"]
    end
    
    subgraph "Memory Layout"
        COMBINED["combined_value (64-bit)"]
        PTR["pointer (63-bit)"]
        FLAG["temporary flag (1-bit)"]
    end
    
    SHARED --> OWNED
    SHARED --> TEMP
    WEAK --> SHARED
    
    OWNED --> POOL
    POOL --> ENTRY
    ENTRY --> REFCOUNT
    
    SHARED --> COMBINED
    COMBINED --> PTR
    COMBINED --> FLAG
```

Sources: [VTIL-Common/util/copy_on_write.hpp:89-332]()

### Copy-on-Write Operations

The copy-on-write mechanism automatically triggers when a shared reference is modified. The `own()` method [VTIL-Common/util/copy_on_write.hpp:253-274]() checks the reference count and creates a copy only when the object is shared by multiple references.

```mermaid
flowchart TD
    START["Request ownership via own()"]
    CHECK_TEMP{"is_temporary()?"}
    CHECK_SHARED{"refcount > 1?"}
    COPY_TEMP["Copy from temporary to pool"]
    COPY_SHARED["Copy to new pool object"]
    RETURN_PTR["Return mutable pointer"]
    
    START --> CHECK_TEMP
    CHECK_TEMP -->|Yes| COPY_TEMP
    CHECK_TEMP -->|No| CHECK_SHARED
    CHECK_SHARED -->|Yes| COPY_SHARED
    CHECK_SHARED -->|No| RETURN_PTR
    COPY_TEMP --> RETURN_PTR
    COPY_SHARED --> RETURN_PTR
```

Sources: [VTIL-Common/util/copy_on_write.hpp:253-274]()

## Object Pool System

The object pool provides high-performance allocation for frequently created objects like expression nodes and instruction operands. It uses a multi-bucket design with thread-local proxies to minimize contention.

### Pool Architecture

```mermaid
graph TB
    subgraph "Global Pool Structure"
        BUCKETS["bucket_entry[N]"]
        COUNTER["atomic&lt;size_t&gt; counter"]
    end
    
    subgraph "Per-Bucket Resources"
        BUCKET["bucket_entry"]
        FREE_QUEUE["atomic_detached_queue&lt;object_entry&gt;"]
        POOL_LIST["detached_queue&lt;pool_instance&gt;"]
        MUTEX["pool_list_mutex"]
    end
    
    subgraph "Thread-Local Proxy"
        PROXY["local_proxy"]
        SECONDARY["secondary_free_queue"]
        BUCKET_A["bucket for alloc"]
        BUCKET_D["bucket for dealloc"]
    end
    
    subgraph "Memory Pools"
        POOL["pool_instance"]
        OBJECTS["object_entry[]"]
        RAW_DATA["raw_data[sizeof(T)]"]
    end
    
    BUCKETS --> BUCKET
    BUCKET --> FREE_QUEUE
    BUCKET --> POOL_LIST
    BUCKET --> MUTEX
    
    PROXY --> SECONDARY
    PROXY --> BUCKET_A
    PROXY --> BUCKET_D
    
    POOL_LIST --> POOL
    POOL --> OBJECTS
    OBJECTS --> RAW_DATA
    FREE_QUEUE --> OBJECTS
```

Sources: [VTIL-Common/util/object_pool.hpp:64-358]()

### Allocation Strategy

The allocation process [VTIL-Common/util/object_pool.hpp:153-235]() follows a hierarchical approach:

1. **Local Buffer Check**: Thread-local proxy checks its secondary free queue
2. **Bucket Free Queue**: If local buffer empty, check bucket's atomic free queue  
3. **Pool Expansion**: If no free objects, allocate new pool with exponential growth
4. **Object Initialization**: Link new objects into free queue, return first object

| Configuration Parameter | Default Value | Purpose |
|------------------------|---------------|---------|
| `VTIL_OBJECT_POOL_BUCKETS` | `hardware_concurrency()` | Number of allocation buckets |
| `VTIL_OBJECT_POOL_INITIAL_SIZE` | 8MB | Initial pool size |
| `VTIL_OBJECT_POOL_GROWTH_FACTOR` | 2 | Pool growth multiplier |
| `VTIL_OBJECT_POOL_LOCAL_BUFFER_LEN` | 256 | Local proxy buffer size |

### Deallocation and Buffering

The deallocation system uses thread-local buffering to reduce atomic operations. The `local_proxy` [VTIL-Common/util/object_pool.hpp:262-340]() buffers deallocated objects in a secondary queue until the buffer reaches capacity.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Proxy as "local_proxy"
    participant Buffer as "secondary_free_queue"
    participant Bucket as "bucket_entry"
    
    App->>Proxy: deallocate(ptr)
    Proxy->>Buffer: emplace_back(object_entry)
    
    alt Buffer full
        Proxy->>Bucket: merge secondary_free_queue
        Note over Buffer: Buffer cleared
    end
    
    Note over Proxy: Flush on thread exit
```

Sources: [VTIL-Common/util/object_pool.hpp:314-334]()

## Queue Infrastructure

The object pool system relies on specialized queue structures for managing free objects and pool instances. These queues use intrusive linked lists to avoid additional allocations.

### Detached Queue Design

The `detached_queue<T>` and `atomic_detached_queue<T>` classes [VTIL-Common/util/detached_queue.hpp:54-239]() implement intrusive doubly-linked lists where the link pointers are embedded in the objects themselves via `detached_queue_key<T>`.

```mermaid
graph LR
    subgraph "Queue Structure"
        HEAD["head*"]
        TAIL["tail*"]
        SIZE["list_size"]
    end
    
    subgraph "Linked Objects"
        OBJ1["object + detached_queue_key"]
        OBJ2["object + detached_queue_key"]  
        OBJ3["object + detached_queue_key"]
    end
    
    subgraph "Key Structure"
        KEY["detached_queue_key"]
        PREV["prev*"]
        NEXT["next*"]
        INVALID["invalid_value = 0xFFFF..."]
    end
    
    HEAD --> OBJ1
    TAIL --> OBJ3
    OBJ1 --> OBJ2
    OBJ2 --> OBJ3
    
    OBJ1 --> KEY
    KEY --> PREV
    KEY --> NEXT
```

Sources: [VTIL-Common/util/detached_queue.hpp:37-49]()

### Thread Safety and Atomic Operations

The atomic version uses relaxed spinlocks for thread safety while maintaining high performance. The lock implementation [VTIL-Common/util/detached_queue.hpp:84-96]() uses `std::memory_order_acquire` and `std::memory_order_release` for proper synchronization.

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> Acquiring: Thread requests lock
    Acquiring --> Locked: CAS succeeds
    Acquiring --> Waiting: CAS fails
    Waiting --> Acquiring: Retry after pause
    Locked --> Unlocked: Release lock
    
    note right of Waiting: _mm_pause() reduces contention
    note right of Locked: All queue operations safe
```

Sources: [VTIL-Common/util/detached_queue.hpp:84-96]()

## Performance Characteristics

The memory management system is optimized for VTIL's specific usage patterns:

- **Copy-on-Write**: Eliminates unnecessary deep copies of expression trees and control flow graphs
- **Object Pooling**: Reduces malloc/free overhead for frequent allocations during symbolic execution
- **Thread Distribution**: Multiple buckets reduce contention in multi-threaded analysis
- **Local Buffering**: Thread-local proxies minimize atomic operations for deallocation

The system automatically scales pool sizes using exponential growth [VTIL-Common/util/object_pool.hpp:186-189]() and provides bucket load balancing through the counter-based thread distribution mechanism [VTIL-Common/util/object_pool.hpp:248-258]().

Sources: [VTIL-Common/util/copy_on_write.hpp:38-40](), [VTIL-Common/util/object_pool.hpp:62-63](), [VTIL-Common/util/detached_queue.hpp:51-53]()

---

# Page: I/O and Formatting

# I/O and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/io/asserts.hpp](VTIL-Common/io/asserts.hpp)
- [VTIL-Common/io/fileio.hpp](VTIL-Common/io/fileio.hpp)
- [VTIL-Common/io/formatting.hpp](VTIL-Common/io/formatting.hpp)
- [VTIL-Common/io/logger.cpp](VTIL-Common/io/logger.cpp)
- [VTIL-Common/io/logger.hpp](VTIL-Common/io/logger.hpp)
- [VTIL-Common/util/thread_identifier.cpp](VTIL-Common/util/thread_identifier.cpp)
- [VTIL-Common/util/type_helpers.hpp](VTIL-Common/util/type_helpers.hpp)

</details>



The I/O and Formatting system provides comprehensive utilities for string formatting, logging, file operations, and debugging support throughout VTIL-Core. This system handles the conversion of complex C++ objects to human-readable strings, provides thread-safe logging with hierarchical output formatting, and offers convenient file I/O operations.

For information about mathematical operations and bitwise utilities, see [Math and Bitwise Operations](#7.1). For memory management utilities, see [Memory Management](#7.2).

## System Architecture

The I/O and formatting system consists of four main subsystems that work together to provide comprehensive text processing and output capabilities:

```mermaid
graph TB
    subgraph "VTIL I/O and Formatting System"
        subgraph "Core Formatting Engine"
            FORMAT["vtil::format namespace<br/>• as_string() conversion<br/>• Custom type support<br/>• Template specializations"]
            CONCEPTS["String Concepts<br/>• CustomStringConvertible<br/>• StdStringConvertible<br/>• StringConvertible"]
        end
        
        subgraph "Logging Infrastructure"
            LOGGER["logger namespace<br/>• Thread-safe output<br/>• Color support<br/>• Hierarchical padding"]
            SCOPE["Scope Utilities<br/>• scope_padding<br/>• scope_verbosity<br/>• RAII management"]
        end
        
        subgraph "File Operations"
            FILEIO["file namespace<br/>• Binary read/write<br/>• Text line operations<br/>• Template-based I/O"]
        end
        
        subgraph "Error Handling"
            ASSERTS["Assertion System<br/>• fassert macros<br/>• Debug assertions<br/>• Validation utilities"]
            ERRORS["Error Management<br/>• fthrow exceptions<br/>• Unhandled exception catching"]
        end
    end
    
    FORMAT --> LOGGER
    CONCEPTS --> FORMAT
    SCOPE --> LOGGER
    FORMAT --> ERRORS
    FORMAT --> ASSERTS
    LOGGER --> ERRORS
    
    style FORMAT fill:#e1f5fe
    style LOGGER fill:#f3e5f5
    style FILEIO fill:#fff3e0
    style ASSERTS fill:#e8f5e8
```

Sources: [VTIL-Common/io/formatting.hpp:65-393](), [VTIL-Common/io/logger.hpp:55-333](), [VTIL-Common/io/fileio.hpp:38-162](), [VTIL-Common/io/asserts.hpp:34-94]()

## String Formatting System

The formatting system provides automatic conversion of C++ objects to strings through a hierarchical type resolution system. The core function `as_string()` handles diverse types through template specialization and concept-based dispatch.

### Type Conversion Pipeline

```mermaid
flowchart TD
    INPUT["C++ Object"]
    
    subgraph "Type Classification"
        CUSTOM["CustomStringConvertible<br/>has to_string() method"]
        ENUM["Enum Types<br/>enum_name resolution"]
        DURATION["Duration Types<br/>time::to_string()"]
        INTEGRAL["Integer Types<br/>hex formatting"]
        STD["StdStringConvertible<br/>std::to_string()"]
        EXCEPTION["std::exception<br/>what() method"]
        STRING["String Types<br/>CppString/CString"]
        POINTER["Pointer Types<br/>%p formatting"]
        CONTAINER["Iterable Types<br/>recursive conversion"]
        OPTIONAL["std::optional<br/>value or nullopt"]
    end
    
    subgraph "Output Processing"
        BUFFER["String Buffer<br/>impl::buffer_string()"]
        RING["Ring Buffer<br/>32 slot circular buffer"]
        OUTPUT["std::string Result"]
    end
    
    INPUT --> CUSTOM
    INPUT --> ENUM
    INPUT --> DURATION
    INPUT --> INTEGRAL
    INPUT --> STD
    INPUT --> EXCEPTION
    INPUT --> STRING
    INPUT --> POINTER
    INPUT --> CONTAINER
    INPUT --> OPTIONAL
    
    CUSTOM --> BUFFER
    ENUM --> BUFFER
    DURATION --> BUFFER
    INTEGRAL --> BUFFER
    STD --> BUFFER
    EXCEPTION --> BUFFER
    STRING --> BUFFER
    POINTER --> BUFFER
    CONTAINER --> BUFFER
    OPTIONAL --> BUFFER
    
    BUFFER --> RING
    RING --> OUTPUT
    
    style INPUT fill:#e1f5fe
    style BUFFER fill:#f3e5f5
    style OUTPUT fill:#e8f5e8
```

Sources: [VTIL-Common/io/formatting.hpp:160-289](), [VTIL-Common/io/formatting.hpp:70-82]()

### Key Formatting Functions

| Function | Purpose | Usage Example |
|----------|---------|---------------|
| `as_string(obj)` | Convert any object to string | `as_string(instruction)` |
| `str(fmt, args...)` | Printf-style formatting | `str("Value: %d", 42)` |
| `hex(value)` | Hexadecimal formatting | `hex(0x1234)` → `"0x1234"` |
| `offset(value)` | Signed offset formatting | `offset(-16)` → `"- 0x10"` |
| `fix_parameter(x)` | Prepare for printf | Internal use in `str()` |

The system supports custom types through the `CustomStringConvertible` concept, which requires a `to_string()` method:

```cpp
template<typename T>
concept CustomStringConvertible = requires( T v ) { v.to_string(); };
```

Sources: [VTIL-Common/io/formatting.hpp:151-153](), [VTIL-Common/io/formatting.hpp:335-383]()

## Logging Infrastructure

The logging system provides thread-safe, hierarchical output with color support and structured formatting. It centers around the `logger_state_t` singleton that manages global logging state.

### Logger Components

```mermaid
graph TB
    subgraph "Logger State Management"
        STATE["logger_state_t<br/>• Global singleton<br/>• Thread synchronization<br/>• Configuration storage"]
        MUTEX["std::recursive_mutex<br/>• Thread safety<br/>• Reentrant locking"]
        CONFIG["Configuration<br/>• mute flag<br/>• padding level<br/>• color settings"]
    end
    
    subgraph "Output Functions"
        LOG["log() function<br/>• Color specification<br/>• Format string support<br/>• Parameter fixing"]
        WARNING["warning() function<br/>• Yellow color output<br/>• Non-blocking"]
        ERROR["error() function<br/>• Red color output<br/>• Process termination"]
    end
    
    subgraph "Scope Management"
        PADDING["scope_padding<br/>• RAII padding increment<br/>• Automatic cleanup"]
        VERBOSITY["scope_verbosity<br/>• RAII mute control<br/>• Nested scoping"]
    end
    
    subgraph "Color System"
        COLORS["console_color enum<br/>• Platform-independent<br/>• ANSI/Windows API"]
        SETCOLOR["set_color() function<br/>• Runtime color switching"]
    end
    
    STATE --> MUTEX
    STATE --> CONFIG
    LOG --> STATE
    WARNING --> STATE
    ERROR --> STATE
    PADDING --> STATE
    VERBOSITY --> STATE
    COLORS --> SETCOLOR
    LOG --> SETCOLOR
    WARNING --> SETCOLOR
    ERROR --> SETCOLOR
    
    style STATE fill:#e1f5fe
    style LOG fill:#f3e5f5
    style PADDING fill:#fff3e0
```

Sources: [VTIL-Common/io/logger.hpp:78-120](), [VTIL-Common/io/logger.hpp:179-242](), [VTIL-Common/io/logger.hpp:131-175]()

### Hierarchical Output Formatting

The logger supports hierarchical output through automatic padding that creates tree-like structure:

| Padding Level | Output Appearance |
|---------------|-------------------|
| 0 | `Normal output` |
| 1 | ` |  Level 1 output` |
| 2 | ` |   |  Level 2 output` |
| 3 | ` |   |   |  Level 3 output` |

The padding system uses these configuration constants:
- `log_padding_c = '|'` - Character for vertical lines
- `log_padding_step = 2` - Spaces per indentation level

Sources: [VTIL-Common/io/logger.hpp:59-61](), [VTIL-Common/io/logger.hpp:190-220]()

## File I/O Utilities

The file I/O system provides template-based reading and writing operations for both binary and text data through the `vtil::file` namespace.

### File Operations Overview

| Operation Category | Functions | Supported Types |
|-------------------|-----------|-----------------|
| Binary I/O | `read_raw<T>()`, `write_raw()` | Trivial types, containers |
| Text I/O | `read_lines()`, `write_lines()` | String containers |
| String I/O | `read_string()`, `write_string()` | Basic strings |

### Binary File Operations

```cpp
// Reading binary data
std::vector<uint8_t> data = file::read_raw("binary.dat");
std::vector<int32_t> ints = file::read_raw<int32_t>("integers.bin");

// Writing binary data  
file::write_raw("output.bin", data.data(), data.size());
file::write_raw("container.bin", some_vector);
```

### Text File Operations

```cpp
// Reading text files
auto lines = file::read_lines("config.txt");
std::string content = file::read_string("document.txt");

// Writing text files
file::write_lines("output.txt", {"line1", "line2", "line3"});
file::write_string("single.txt", "Single string content");
```

Sources: [VTIL-Common/io/fileio.hpp:42-96](), [VTIL-Common/io/fileio.hpp:99-162]()

## Assertion and Error Handling

The assertion system provides comprehensive error checking and debugging support through macros and utility functions.

### Assertion Macros

| Macro | Purpose | Build Behavior |
|-------|---------|----------------|
| `fassert(condition)` | Always active assertion | Debug + Release |
| `dassert(condition)` | Debug-only assertion | Debug only |
| `dassert_s(condition)` | Debug assertion, always evaluated | Always evaluates |
| `vvalidate(enforce, condition)` | Conditional validation | Context-dependent |

### Error Handling Functions

```mermaid
graph LR
    subgraph "Error Functions"
        ABORT["abort_if()<br/>• Conditional termination<br/>• constexpr support"]
        FTHROW["fthrow()<br/>• Formatted exceptions<br/>• std::runtime_error"]
        ERROR["logger::error()<br/>• Process termination<br/>• Hook support"]
    end
    
    subgraph "Exception Handling"
        TERMINATE["Terminate Handler<br/>• Unhandled exception capture<br/>• Automatic registration"]
        HOOK["Error Hook<br/>• Custom error handling<br/>• Python integration"]
    end
    
    ABORT --> ERROR
    FTHROW --> TERMINATE
    ERROR --> HOOK
    ERROR --> TERMINATE
    
    style ABORT fill:#e1f5fe
    style ERROR fill:#f3e5f5
```

### Usage Examples

```cpp
// Basic assertions
fassert(ptr != nullptr);
dassert(index < container.size());

// Formatted error throwing  
if (invalid_state)
    fthrow("Invalid state: expected %d, got %d", expected, actual);

// Conditional validation
vvalidate(enforce_strict, value_is_valid());
```

Sources: [VTIL-Common/io/asserts.hpp:38-49](), [VTIL-Common/io/asserts.hpp:53-62](), [VTIL-Common/io/asserts.hpp:65-94]()

## Integration with Type System

The formatting system integrates deeply with VTIL's type system through concepts and template specializations defined in the type helpers.

### String-Related Concepts

```mermaid
graph TB
    subgraph "String Type Hierarchy"
        STRING["String Concept<br/>• Unified string interface"]
        CPPSTRING["CppString<br/>• std::basic_string<>"]
        CSTRING["CString<br/>• char*, wchar_t*, etc."]
        STRINGVIEW["CppStringView<br/>• std::basic_string_view<>"]
    end
    
    subgraph "Supporting Utilities"
        UNIT["string_unit_t<br/>• Character type extraction"]
        VIEW["string_view_t<br/>• View type creation"]
        TRAITS["String Traits<br/>• Type classification"]
    end
    
    CPPSTRING --> STRING
    CSTRING --> STRING  
    STRINGVIEW --> STRING
    STRING --> UNIT
    STRING --> VIEW
    STRING --> TRAITS
    
    style STRING fill:#e1f5fe
    style UNIT fill:#f3e5f5
```

### Type Conversion Support

The system supports automatic conversion for:
- **Container types**: Arrays, vectors, lists through `Iterable` concept
- **Optional types**: `std::optional<T>` with null handling
- **Tuple types**: `std::tuple` and `std::pair` with recursive conversion
- **Pointer types**: Raw pointers with address formatting
- **Custom types**: Through `CustomStringConvertible` interface

Sources: [VTIL-Common/util/type_helpers.hpp:185-206](), [VTIL-Common/io/formatting.hpp:275-287]()

## Thread Safety and Performance

The I/O system implements several performance optimizations and thread safety mechanisms:

### Thread Safety Features

- **Recursive mutex**: Allows reentrant logging calls within the same thread
- **Timeout-based locking**: Prevents deadlocks with configurable timeouts
- **Thread-local storage**: Ring buffer for string temporaries is thread-local
- **Atomic operations**: State changes use appropriate synchronization

### Performance Optimizations

- **Ring buffer**: 32-slot circular buffer for temporary string storage
- **String view optimization**: Avoids unnecessary string copies
- **Template specialization**: Compile-time dispatch for optimal code generation
- **Lazy evaluation**: Type name resolution cached statically

Sources: [VTIL-Common/io/formatting.hpp:74-81](), [VTIL-Common/io/logger.hpp:110-119](), [VTIL-Common/io/logger.hpp:255-267]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/util/bitmap.hpp](VTIL-Common/util/bitmap.hpp)
- [VTIL-Common/util/deferred_value.hpp](VTIL-Common/util/deferred_value.hpp)
- [VTIL-Common/util/fnv64.hpp](VTIL-Common/util/fnv64.hpp)
- [VTIL-Common/util/hashable.hpp](VTIL-Common/util/hashable.hpp)
- [VTIL-Common/util/numeric_iterator.hpp](VTIL-Common/util/numeric_iterator.hpp)
- [VTIL-Common/util/range.hpp](VTIL-Common/util/range.hpp)
- [VTIL-Common/util/reducable.hpp](VTIL-Common/util/reducable.hpp)
- [VTIL-Common/util/reverse_iterator.hpp](VTIL-Common/util/reverse_iterator.hpp)
- [VTIL-Common/util/static_warning.hpp](VTIL-Common/util/static_warning.hpp)
- [VTIL-Common/util/zip.hpp](VTIL-Common/util/zip.hpp)

</details>



This document covers the collection of utility classes and helper templates that provide essential infrastructure for VTIL-Core operations. These utilities include hashing systems, iteration helpers, deferred computation mechanisms, and specialized data structures that support the core architecture, symbolic execution, and compiler framework.

For information about mathematical operations and bit manipulation, see [Math and Bitwise Operations](#7.1). For memory management utilities like copy-on-write and object pools, see [Memory Management](#7.2). For logging and formatting utilities, see [I/O and Formatting](#7.3).

## Hashing and Comparison Infrastructure

VTIL-Core uses a comprehensive hashing system built around the `hasher` template and `hash_t` type alias for `fnv64_hash_t`. This system provides consistent, high-performance hashing across all VTIL data structures.

### Hash Types and Core Functions

The primary hash type is defined in [VTIL-Common/util/fnv64.hpp:39-102]() as `fnv64_hash_t`, which implements a 64-bit FNV-1 hash algorithm. The system uses this as the foundation for the `hash_t` type alias defined in [VTIL-Common/util/hashable.hpp:42-43]().

```mermaid
classDiagram
    class fnv64_hash_t {
        +value_t value[1]
        +default_seed: 0xCBF29CE484222325
        +prime: 0x00000100000001B3
        +add_bytes(data)
        +as64() uint64_t
        +to_string() string
    }
    
    class hasher~T~ {
        +operator()(value) hash_t
    }
    
    class hasher_proxy_t {
        +operator()(obj) size_t
    }
    
    fnv64_hash_t --|> hash_t : "type alias"
    hasher~T~ --> fnv64_hash_t : "produces"
    hasher_proxy_t --|> hasher : "specialization"
    
    note for hasher~T~ "Supports CustomHashable,\nStdHashable, Iterable,\nand trivial types"
```

### Universal Hashing System

The `hasher` template in [VTIL-Common/util/hashable.hpp:107-168]() provides a universal hashing interface that automatically detects the appropriate hashing strategy:

| Type Category | Detection Method | Hash Strategy |
|---------------|------------------|---------------|
| CustomHashable | `requires(T v) { v.hash(); }` | Call `value.hash()` directly |
| Iterable containers | `Iterable<const T&>` concept | Hash each element + container size |
| Trivial types | `std::is_trivial_v<T>` | Hash raw bytes |
| Standard hashable | `StdHashable<T>` concept | Redirect to `std::hash<T>` |
| Pointers | `std::is_pointer_v<T>` | Special pointer hash with 48-bit masking |

The system provides `make_hash()` and `make_unordered_hash()` functions for combining multiple values into a single hash, using the `combine_hash()` and `combine_unordered_hash()` functions defined in [VTIL-Common/util/hashable.hpp:88-103]().

**Sources:** [VTIL-Common/util/hashable.hpp:1-263](), [VTIL-Common/util/fnv64.hpp:1-113]()

### Reducable Types for Auto-Generated Operations

The `reducable` system in [VTIL-Common/util/reducable.hpp:116-151]() provides automatic generation of comparison operators and hash functions through member reflection. Types inherit from `reducable<T, flags>` and use the `REDUCE_TO(...)` macro to specify which members contribute to comparisons and hashing.

```mermaid
classDiagram
    class reducable~T,flags~ {
        +operator==(other) bool
        +operator!=(other) bool  
        +operator<(other) bool
        +operator>(other) bool
        +hash() hash_t
        -reduce_proxy(p) auto
    }
    
    class reducable_tag_t {
        <<interface>>
    }
    
    class ExampleType {
        +member1
        +member2
        +REDUCE_TO(member1, member2)
    }
    
    reducable~T,flags~ --|> reducable_tag_t
    ExampleType --|> reducable~ExampleType,flags~
    
    note for reducable~T,flags~ "Auto-generates operators\nbased on reduce() output"
    note for ExampleType "Uses REDUCE_TO macro\nfor member specification"
```

The `reducable_auto_decl_id` enumeration in [VTIL-Common/util/reducable.hpp:92-102]() allows selective generation of specific operators through template flags.

**Sources:** [VTIL-Common/util/reducable.hpp:1-158]()

## Iterator and Range Utilities

VTIL-Core provides a comprehensive set of iterator utilities that enable functional-style programming and efficient container manipulation.

### Range Proxying System

The `range_proxy` template in [VTIL-Common/util/range.hpp:46-97]() creates lightweight views over existing iterators with optional transformation functions:

```mermaid
classDiagram
    class range_proxy~base_iterator,F~ {
        +F transform
        +base_iterator ibegin
        +base_iterator iend
        +begin() iterator
        +end() iterator
        +size() size_t
        +operator[](n) auto
    }
    
    class iterator {
        +F& transform
        +base_iterator at
        +operator++() iterator&
        +operator--() iterator&
        +operator*() reference
    }
    
    range_proxy~base_iterator,F~ *-- iterator : "contains"
    
    note for range_proxy~base_iterator,F~ "Supports transformation\nfunctions over ranges"
    note for iterator "Applies transform\non dereference"
```

Factory functions include:
- `make_range(begin, end, transform_fn)` - Create range with transformation
- `make_range(begin, end)` - Create range without transformation  
- `make_view(container, transform_fn)` - Create view over entire container

### Specialized Iterator Types

#### Numeric Ranges
The `numeric_range` template in [VTIL-Common/util/numeric_iterator.hpp:36-85]() provides efficient iteration over numeric sequences:

```cpp
numeric_range<size_t> range{0, 100};  // 0 to 99
for (auto i : range) { /* process i */ }
```

#### Reverse Iteration
The `reversed_iterator` system in [VTIL-Common/util/reverse_iterator.hpp:38-101]() supports reverse iteration over containers that don't provide native reverse iterators, using a special `reversed_iterator_end_tag` for end detection.

#### Container Zipping
The `joint_container` template in [VTIL-Common/util/zip.hpp:37-97]() enables simultaneous iteration over multiple containers:

```mermaid
classDiagram
    class joint_container~Tx...~ {
        +tuple~Tx...~ sources
        +size_t length
        +iterator begin_p
        +iterator end_p
        +zip(args...) joint_container
    }
    
    class base_iterator {
        +iterator_array iterators
        +operator++() base_iterator&
        +operator*() reference_array
    }
    
    joint_container~Tx...~ *-- base_iterator : "contains"
    
    note for joint_container~Tx...~ "Synchronizes iteration\nover multiple containers"
    note for base_iterator "Returns tuple of\nreferenced elements"
```

**Sources:** [VTIL-Common/util/range.hpp:1-127](), [VTIL-Common/util/numeric_iterator.hpp:1-95](), [VTIL-Common/util/reverse_iterator.hpp:1-143](), [VTIL-Common/util/zip.hpp:1-101]()

## Deferred Computation System

The deferred computation system enables lazy evaluation and type-erased value access patterns commonly used in VTIL's symbolic execution and expression systems.

### Deferred Result Implementation

The `deferred_result` template in [VTIL-Common/util/deferred_value.hpp:40-123]() stores either a computed value or a pending computation:

```mermaid
stateDiagram-v2
    [*] --> Null : "default construct"
    [*] --> Future : "deferred_result(fn, args...)"
    [*] --> Known : "deferred_result(value)"
    
    Future --> Known : "get() called"
    Known --> Known : "assignment"
    
    Future : Contains functor + arguments
    Known : Contains computed value
    Null : Empty state
    
    note right of Future : "Lazy evaluation:\nstd::apply(functor, arguments)"
```

The system uses `wrap_t` helper in [VTIL-Common/util/deferred_value.hpp:45-50]() to properly handle reference and const types in the argument tuple.

### Type-Erased Value Views

The `deferred_value` template in [VTIL-Common/util/deferred_value.hpp:132-172]() provides type-erased access to deferred computations:

| Constructor | Purpose | Usage Pattern |
|-------------|---------|---------------|
| `deferred_value(T& value)` | Direct value reference | Immediate access to existing values |
| `deferred_value(deferred_result<T, ...>&)` | Deferred computation | Lazy evaluation through type erasure |
| `deferred_value(ctx, getter_fn)` | Custom getter | Type-erased function pointer access |

**Sources:** [VTIL-Common/util/deferred_value.hpp:1-178]()

## Specialized Data Structures

### Bitmap Implementation

The `bitmap` template in [VTIL-Common/util/bitmap.hpp:39-96]() provides a fixed-size bitmap with fast bit operations:

```mermaid
classDiagram
    class bitmap~N~ {
        +uint64_t blocks[block_count]
        +npos: size_t
        +block_count: size_t
        +find(value) size_t
        +get(n) bool
        +set(n, v) bool
    }
    
    note for bitmap~N~ "Template parameter N\ndefines bitmap size\nblock_count = (N+63)/64"
```

The implementation uses `math::bit_find()`, `math::bit_test()`, `math::bit_set()`, and `math::bit_reset()` functions for efficient bit manipulation operations, automatically handling overflow when `N` is not a multiple of 64.

**Sources:** [VTIL-Common/util/bitmap.hpp:1-97]()

## Compile-Time Utilities

### Static Warning System

The `static_warning` macro in [VTIL-Common/util/static_warning.hpp:34-56]() provides conditional compile-time warnings using deprecation attributes:

```cpp
static_warning(condition, "Warning message");
```

The implementation differs between MSVC and GCC/Clang, using `__pragma` vs `_Pragma` directives respectively to control warning generation.

**Sources:** [VTIL-Common/util/static_warning.hpp:1-57]()

## Utility Integration in VTIL-Core

These utility classes form the foundation for higher-level VTIL-Core systems:

```mermaid
graph TD
    subgraph "Utility Layer"
        hasher["hasher&lt;T&gt;<br/>Hash computation"]
        reducable["reducable&lt;T&gt;<br/>Auto-generated ops"]
        range_proxy["range_proxy<br/>Iterator transformation"]
        deferred_result["deferred_result<br/>Lazy evaluation"]
        bitmap["bitmap&lt;N&gt;<br/>Bit manipulation"]
    end
    
    subgraph "Core VTIL Systems"
        instruction["instruction<br/>IR instructions"]
        expression["symbolic::expression<br/>Symbolic math"]
        basic_block["basic_block<br/>Control flow"]
        tracer["tracer<br/>Symbolic execution"]
        simplifier["Expression simplifier<br/>Optimization"]
    end
    
    hasher --> instruction : "Instruction hashing"
    hasher --> expression : "Expression hashing"
    reducable --> instruction : "Auto-comparison"
    reducable --> expression : "Auto-comparison"
    range_proxy --> basic_block : "Instruction iteration"
    range_proxy --> tracer : "Analysis ranges"
    deferred_result --> simplifier : "Lazy simplification"
    deferred_result --> expression : "Deferred evaluation"
    bitmap --> tracer : "State tracking"
```

The utility classes enable:
- **Consistent hashing** across all VTIL data structures for caching and deduplication
- **Automatic operator generation** reducing boilerplate code in core types
- **Functional-style iteration** over instruction sequences and analysis results  
- **Lazy evaluation** for expensive symbolic computations
- **Efficient bit manipulation** for state tracking and optimization

**Sources:** [VTIL-Common/util/hashable.hpp:1-263](), [VTIL-Common/util/reducable.hpp:1-158](), [VTIL-Common/util/range.hpp:1-127](), [VTIL-Common/util/deferred_value.hpp:1-178](), [VTIL-Common/util/bitmap.hpp:1-97]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/formats/image_descriptor.hpp](VTIL-Common/formats/image_descriptor.hpp)
- [VTIL-Common/formats/winpe.cpp](VTIL-Common/formats/winpe.cpp)
- [VTIL-Common/formats/winpe.hpp](VTIL-Common/formats/winpe.hpp)
- [VTIL-Common/includes/vtil/formats](VTIL-Common/includes/vtil/formats)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



This page covers advanced features and specialized components in VTIL-Core that are primarily used by power users, contributors, and developers extending the framework. These components provide low-level infrastructure for binary format handling and cross-architecture support.

For core VTIL intermediate representation concepts, see [Core Architecture](#3). For basic utilities and foundation libraries, see [Foundation Libraries](#7).

## Image Format Support

VTIL-Core provides a comprehensive binary format abstraction system that enables analysis and manipulation of executable files. The system centers around a generic image interface with concrete implementations for specific formats like PE (Portable Executable).

### Image Descriptor Interface

The image format system is built around the `image_descriptor` abstract interface which provides a uniform API for working with different binary formats. This interface defines operations for section enumeration, relocation handling, and binary modification.

```mermaid
classDiagram
    class image_descriptor {
        <<interface>>
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc)
        +next_free_rva() uintptr_t
        +add_section(in_out, data, size)
        +enum_relocations(fn)
        +get_image_base() uint64_t
        +get_image_size() size_t
        +get_entry_point() optional~uint64_t~
        +has_relocations() bool
        +is_valid() bool
        +rva_to_ptr(rva) T*
        +rva_to_section(rva) section_descriptor
    }
    
    class section_descriptor {
        +string_view name
        +bool valid
        +bool read
        +bool write  
        +bool execute
        +uint64_t virtual_address
        +size_t virtual_size
        +uint64_t physical_address
        +size_t physical_size
        +contains(rva, n) bool
        +translate(rva) optional~uint64_t~
    }
    
    class relocation_descriptor {
        +uint64_t rva
        +size_t length
        +relocator function_ptr
    }
    
    class section_iterator {
        +image_descriptor* image
        +size_t at
        +operator++()
        +operator--()
        +operator*() section_descriptor
    }
    
    image_descriptor --> section_descriptor : "provides"
    image_descriptor --> relocation_descriptor : "enumerates"
    image_descriptor --> section_iterator : "creates"
```

Sources: [VTIL-Common/formats/image_descriptor.hpp:40-265]()

### PE Image Implementation

The `pe_image` class provides a complete implementation of the image descriptor interface for Microsoft Portable Executable files, supporting both PE32 and PE32+ (64-bit) formats.

```mermaid
classDiagram
    class pe_image {
        +vector~uint8_t~ raw_bytes
        +pe_image(raw_bytes)
        +is_pe64() bool
        +get_alignment_mask() uintptr_t
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc)
        +add_section(in_out, data, size)
        +enum_relocations(fn)
        +get_image_base() uint64_t
        +get_image_size() size_t
        +has_relocations() bool
        +get_entry_point() optional~uint64_t~
        +is_valid() bool
    }
    
    class dos_header_t {
        +uint16_t e_magic
        +uint32_t e_lfanew
        +get_nt_headers() nt_headers_t*
    }
    
    class nt_headers_t {
        +uint32_t signature
        +file_header_t file_header
        +optional_header_t optional_header
        +get_sections() section_header_t*
        +get_section(n) section_header_t*
    }
    
    class section_header_t {
        +char name[8]
        +uint32_t virtual_size
        +uint32_t virtual_address
        +uint32_t size_raw_data
        +uint32_t ptr_raw_data
        +section_characteristics_t characteristics
    }
    
    class reloc_block_t {
        +uint32_t base_rva
        +uint32_t size_block
        +reloc_entry_t entries[]
        +get_next() reloc_block_t*
        +num_entries() size_t
    }
    
    pe_image --|> image_descriptor
    pe_image --> dos_header_t : "contains"
    dos_header_t --> nt_headers_t : "points to"
    nt_headers_t --> section_header_t : "contains array"
    pe_image --> reloc_block_t : "enumerates"
```

The PE implementation handles:

| Feature | Description | Key Functions |
|---------|-------------|---------------|
| **Format Detection** | Automatic PE32/PE32+ detection | `is_pe64()`, `is_valid()` |
| **Section Management** | Read, modify, and add sections | `get_section()`, `modify_section()`, `add_section()` |
| **Relocation Processing** | Parse and enumerate relocations | `enum_relocations()`, `has_relocations()` |
| **Memory Layout** | Virtual/physical address translation | `rva_to_ptr()`, `next_free_rva()` |

Sources: [VTIL-Common/formats/winpe.hpp:34-72](), [VTIL-Common/formats/winpe.cpp:33-794]()

### Binary Format Operations

The image format system supports comprehensive binary manipulation operations:

```mermaid
flowchart TD
    A["Binary File Input"] --> B["pe_image::pe_image(raw_bytes)"]
    B --> C["Format Validation"]
    C --> D{"is_valid()"}
    D -->|Valid| E["Section Enumeration"]
    D -->|Invalid| F["Error Handling"]
    
    E --> G["get_section_count()"]
    G --> H["section_iterator"]
    H --> I["section_descriptor"]
    
    E --> J["Relocation Analysis"]
    J --> K["enum_relocations()"]
    K --> L["relocation_descriptor"]
    
    E --> M["Binary Modification"]
    M --> N["modify_section()"]
    M --> O["add_section()"]
    
    I --> P["Memory Translation"]
    L --> P
    P --> Q["rva_to_ptr()"]
    Q --> R["Virtual Memory Access"]
```

Sources: [VTIL-Common/formats/winpe.cpp:657-695](), [VTIL-Common/formats/winpe.cpp:697-732]()

## Architecture Support

VTIL-Core provides multi-architecture support through a comprehensive system of assemblers, disassemblers, and register mapping. This enables the framework to work with binaries from different CPU architectures while maintaining a unified intermediate representation.

### Supported Architectures

The framework currently supports three major architectures, each with dedicated assembler and disassembler implementations:

| Architecture | Assembler | Disassembler | Register Details |
|--------------|-----------|--------------|------------------|
| **x86 (32-bit)** | `x86_assembler` | `x86_disassembler` | `x86_register_details` |
| **AMD64 (x86-64)** | `amd64_assembler` | `amd64_disassembler` | `amd64_register_details` |
| **ARM64 (AArch64)** | `arm64_assembler` | `arm64_disassembler` | `arm64_register_details` |

```mermaid
classDiagram
    class x86_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class x86_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class x86_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class amd64_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class amd64_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class amd64_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class arm64_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class arm64_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class arm64_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class register_mapping {
        +map_to_vtil(arch, reg) register_desc
        +map_from_vtil(arch, reg) arch_reg
    }
    
    register_mapping --> x86_register_details
    register_mapping --> amd64_register_details  
    register_mapping --> arm64_register_details
```

Sources: [VTIL-Common/VTIL-Common.vcxproj:228-240](), [VTIL-Common/VTIL-Common.vcxproj.filters:208-220]()

### Assembly and Disassembly Pipeline

The architecture support system provides bidirectional translation between native machine code and VTIL's intermediate representation:

```mermaid
flowchart LR
    subgraph "Native Code"
        A["Machine Code Bytes"]
    end
    
    subgraph "Disassembly"
        B["x86_disassembler"]
        C["amd64_disassembler"] 
        D["arm64_disassembler"]
    end
    
    subgraph "VTIL IR"
        E["instruction"]
        F["register_desc"]
        G["basic_block"]
    end
    
    subgraph "Assembly"
        H["x86_assembler"]
        I["amd64_assembler"]
        J["arm64_assembler"]
    end
    
    subgraph "Register Mapping"
        K["register_mapping"]
        L["arch_size"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> K
    K --> L
    
    E --> H
    E --> I
    E --> J
    
    H --> A
    I --> A
    J --> A
    
    E --> G
```

Sources: [VTIL-Common/arch/x86/x86_assembler.cpp](), [VTIL-Common/arch/amd64/amd64_assembler.cpp](), [VTIL-Common/arch/arm64/arm64_assembler.cpp]()

### External Dependencies

The architecture support system integrates with industry-standard disassembly and assembly engines:

| Dependency | Purpose | Integration |
|------------|---------|-------------|
| **Capstone Engine** | Disassembly | Multi-architecture disassembler backend |
| **Keystone Engine** | Assembly | Multi-architecture assembler backend |

```mermaid
graph TD
    subgraph "External Libraries"
        A["Capstone Engine"]
        B["Keystone Engine"]
    end
    
    subgraph "VTIL Architecture Layer"
        C["x86_disassembler"]
        D["amd64_disassembler"]
        E["arm64_disassembler"]
        F["x86_assembler"]
        G["amd64_assembler"]
        H["arm64_assembler"]
    end
    
    subgraph "VTIL Core"
        I["instruction"]
        J["register_desc"]
        K["basic_block"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    B --> H
    
    C --> I
    D --> I
    E --> I
    
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
```

The build system automatically links these dependencies through the project configuration.

Sources: [VTIL-Common/VTIL-Common.vcxproj:79-80](), [VTIL-Common/VTIL-Common.vcxproj:128-129]()

---

# Page: Image Format Support

# Image Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/formats/image_descriptor.hpp](VTIL-Common/formats/image_descriptor.hpp)
- [VTIL-Common/formats/winpe.cpp](VTIL-Common/formats/winpe.cpp)
- [VTIL-Common/formats/winpe.hpp](VTIL-Common/formats/winpe.hpp)
- [VTIL-Common/includes/vtil/formats](VTIL-Common/includes/vtil/formats)

</details>



The Image Format Support system provides a unified interface for parsing, analyzing, and manipulating binary executable formats within VTIL-Core. This component abstracts the complexities of different executable file formats behind a common interface, enabling VTIL to work with binary images regardless of their underlying format. Currently, the system includes comprehensive support for Windows PE (Portable Executable) files, with the architecture designed to accommodate additional formats in the future.

This system is primarily used during the analysis and transformation phases of VTIL processing, where understanding the structure of the original binary is crucial for accurate deobfuscation and optimization. For information about VTIL's core architecture components, see [Core Architecture](#3).

## Generic Image Interface

The foundation of the image format support is the abstract `image_descriptor` class, which defines a standardized interface for interacting with executable images. This interface provides methods for section enumeration, relocation handling, and memory mapping operations.

```mermaid
classDiagram
    class image_descriptor {
        <<abstract>>
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc)
        +next_free_rva() uintptr_t
        +add_section(in_out, data, size)
        +enum_relocations(fn) void
        +get_image_base() uint64_t
        +get_image_size() size_t
        +get_entry_point() optional~uint64_t~
        +has_relocations() bool
        +rva_to_ptr(rva) T*
        +rva_to_section(rva) section_descriptor
        +is_relocated(rva, n) bool
        +enum_executable(fn) void
        +is_valid() bool
    }
    
    class section_iterator {
        +image* image
        +size_t at
        +operator++() section_iterator&
        +operator--() section_iterator&
        +operator*() section_descriptor
    }
    
    image_descriptor ||--o{ section_iterator : "provides"
```

The `image_descriptor` interface supports several key operations:

- **Section Management**: Enumeration, modification, and addition of executable sections
- **Address Translation**: Converting between relative virtual addresses (RVAs) and physical file offsets
- **Relocation Analysis**: Identifying and processing address relocations within the binary
- **Memory Layout**: Understanding the runtime memory layout and entry points

Sources: [VTIL-Common/formats/image_descriptor.hpp:109-264]()

## Section and Relocation Descriptors

The system uses two primary descriptor structures to represent binary image metadata:

### Section Descriptor

The `section_descriptor` structure encapsulates information about individual sections within an executable:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string_view` | Section name identifier |
| `valid` | `bool` | Validity flag for the section |
| `read` | `bool` | Read permission flag |
| `write` | `bool` | Write permission flag |
| `execute` | `bool` | Execute permission flag |
| `virtual_address` | `uint64_t` | Runtime virtual address |
| `virtual_size` | `size_t` | Runtime memory size |
| `physical_address` | `uint64_t` | File offset location |
| `physical_size` | `size_t` | On-disk data size |

The descriptor includes methods for address containment checking and RVA-to-physical address translation via the `contains()` and `translate()` methods.

### Relocation Descriptor

The `relocation_descriptor` structure represents address relocations within the binary:

```mermaid
graph LR
    subgraph "Relocation Processing"
        RD["relocation_descriptor"] --> RVA["rva: uint64_t"]
        RD --> LEN["length: size_t"] 
        RD --> REL["relocator: function pointer"]
        
        REL --> APPLY["Apply delta to address"]
        APPLY --> UPDATE["Update in-memory value"]
    end
```

Each relocation entry specifies the location (`rva`), size (`length`), and a function pointer (`relocator`) that applies address adjustments during image loading.

Sources: [VTIL-Common/formats/image_descriptor.hpp:41-105]()

## PE Image Implementation

The `pe_image` class provides a concrete implementation of the `image_descriptor` interface specifically for Windows PE files. This implementation handles both 32-bit and 64-bit PE formats through template-based structures.

```mermaid
classDiagram
    class pe_image {
        +raw_bytes: vector~uint8_t~
        +is_pe64() bool
        +get_alignment_mask() uintptr_t
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc) void
        +add_section(in_out, data, size) void
        +enum_relocations(fn) void
        +get_image_base() uint64_t
        +has_relocations() bool
        +is_valid() bool
    }
    
    class dos_header_t {
        +e_magic: uint16_t
        +e_lfanew: uint32_t
        +get_nt_headers() nt_headers_t*
    }
    
    class nt_headers_t {
        +signature: uint32_t
        +file_header: file_header_t
        +optional_header: optional_header_t
        +get_sections() section_header_t*
    }
    
    class section_header_t {
        +name: char[8]
        +virtual_address: uint32_t
        +virtual_size: uint32_t
        +ptr_raw_data: uint32_t
        +size_raw_data: uint32_t
        +characteristics: section_characteristics_t
    }
    
    pe_image --|> image_descriptor
    pe_image ||--o dos_header_t
    dos_header_t ||--o nt_headers_t  
    nt_headers_t ||--o{ section_header_t
```

### PE Format Structures

The implementation includes comprehensive PE format definitions:

- **DOS Header**: Legacy MS-DOS compatibility header containing the offset to NT headers
- **NT Headers**: Core PE header with file characteristics and optional header
- **Section Headers**: Array of section descriptors with characteristics and location information
- **Data Directories**: Special directories for imports, exports, relocations, and other metadata

The system uses template-based conditional compilation to handle differences between 32-bit and 64-bit PE formats through the `nt_headers_t<bool x64>` template structure.

### Relocation Processing

PE relocation processing handles multiple relocation types defined in the PE specification:

| Relocation Type | Size | Operation |
|----------------|------|-----------|
| `rel_based_dir64` | 8 bytes | 64-bit absolute address |
| `rel_based_high_low` | 4 bytes | 32-bit absolute address |
| `rel_based_low` | 2 bytes | Low 16 bits of address |
| `rel_based_high` | 2 bytes | High 16 bits of address |
| `rel_based_absolute` | 0 bytes | No operation (padding) |

Sources: [VTIL-Common/formats/winpe.hpp:34-71](), [VTIL-Common/formats/winpe.cpp:523-793]()

## Integration with VTIL Architecture

The image format support integrates with other VTIL systems through several key interfaces:

```mermaid
graph TB
    subgraph "Image Format Integration"
        IMG["pe_image"] --> SECT["Section Analysis"]
        IMG --> RELOC["Relocation Processing"]
        IMG --> RVA["Address Translation"]
        
        SECT --> TRACE["Symbolic Tracing"]
        RELOC --> OPT["Optimization Passes"]
        RVA --> VM["Virtual Machine"]
        
        TRACE --> SYMEX["Symbol Execution"]
        OPT --> COMPILER["VTIL Compiler"]
        VM --> EXEC["Instruction Execution"]
    end
```

The image descriptor provides essential services to the VTIL analysis pipeline:

1. **Section Enumeration**: Identifying executable code sections for analysis
2. **Address Resolution**: Converting between file offsets and runtime addresses
3. **Relocation Awareness**: Understanding which addresses will be modified at load time
4. **Binary Modification**: Adding new sections for instrumentation or analysis data

The `enum_executable()` method specifically supports the symbolic execution system by identifying code sections that require analysis, while the relocation enumeration helps optimization passes understand which memory references are position-dependent.

Sources: [VTIL-Common/formats/image_descriptor.hpp:251-259](), [VTIL-Common/includes/vtil/formats:1-3]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



VTIL-Core provides comprehensive multi-architecture support for binary analysis and manipulation through a modular architecture system. This system enables VTIL to work with different CPU architectures by providing specialized assemblers, disassemblers, and register mapping components for each supported platform.

The architecture support layer abstracts the differences between CPU architectures, allowing VTIL's intermediate representation to work uniformly across x86, AMD64, and ARM64 platforms. For information about VTIL's core intermediate representation structures, see [Core Architecture](#3). For details about the build system and external dependencies, see [Build System](#2.1).

## Supported Architectures

VTIL-Core currently supports three major CPU architectures through dedicated implementation modules:

| Architecture | Bit Width | Module Directory | Status |
|-------------|-----------|------------------|---------|
| x86 | 32-bit | `arch/x86/` | Full Support |
| AMD64 | 64-bit | `arch/amd64/` | Full Support |
| ARM64 | 64-bit | `arch/arm64/` | Full Support |

Each architecture module provides a complete implementation including assembly, disassembly, and register management capabilities specific to that platform.

Sources: [VTIL-Common/VTIL-Common.vcxproj:228-240](), [VTIL-Common/VTIL-Common.vcxproj.filters:23-31]()

## Architecture Component Structure

```mermaid
graph TB
    subgraph "Architecture Support System"
        ARCH_SIZE["arch_size.hpp<br/>Architecture Size Definitions"]
        REG_MAP["register_mapping.hpp<br/>Cross-Architecture Register Mapping"]
        
        subgraph "x86 Architecture"
            X86_ASM["x86_assembler.hpp/.cpp"]
            X86_DIS["x86_disassembler.hpp/.cpp"]
            X86_REG["x86_register_details.hpp"]
        end
        
        subgraph "AMD64 Architecture"
            AMD64_ASM["amd64_assembler.hpp/.cpp"]
            AMD64_DIS["amd64_disassembler.hpp/.cpp"]
            AMD64_REG["amd64_register_details.hpp"]
        end
        
        subgraph "ARM64 Architecture"
            ARM64_ASM["arm64_assembler.hpp/.cpp"]
            ARM64_DIS["arm64_disassembler.hpp/.cpp"]
            ARM64_REG["arm64_register_details.hpp"]
        end
    end
    
    subgraph "External Dependencies"
        CAPSTONE["Capstone Engine<br/>Disassembly Framework"]
        KEYSTONE["Keystone Engine<br/>Assembly Framework"]
    end
    
    ARCH_SIZE --> X86_ASM
    ARCH_SIZE --> AMD64_ASM
    ARCH_SIZE --> ARM64_ASM
    
    REG_MAP --> X86_REG
    REG_MAP --> AMD64_REG
    REG_MAP --> ARM64_REG
    
    CAPSTONE --> X86_DIS
    CAPSTONE --> AMD64_DIS
    CAPSTONE --> ARM64_DIS
    
    KEYSTONE --> X86_ASM
    KEYSTONE --> AMD64_ASM
    KEYSTONE --> ARM64_ASM
```

Each architecture module follows a consistent structure with three core components:

- **Assembler**: Converts VTIL instructions to native machine code using the Keystone engine
- **Disassembler**: Converts native machine code to VTIL instructions using the Capstone engine  
- **Register Details**: Provides architecture-specific register definitions and mappings

Sources: [VTIL-Common/VTIL-Common.vcxproj:228-240](), [VTIL-Common/VTIL-Common.vcxproj:292-298]()

## External Dependencies Integration

VTIL's architecture support is built on top of two industry-standard engines for code manipulation:

### Capstone Engine Integration

Capstone provides the disassembly capabilities for converting native machine code into a format that VTIL can understand and manipulate. The integration is configured through the build system with platform-specific library paths.

### Keystone Engine Integration  

Keystone provides the assembly capabilities for converting VTIL's optimized intermediate representation back into executable machine code for the target architecture.

```mermaid
graph LR
    subgraph "Build Configuration"
        DEBUG_X64["Debug x64<br/>Capstone: msvc/x64/Debug<br/>Keystone: build/llvm/lib/x64/Debug"]
        RELEASE_X64["Release x64<br/>Capstone: msvc/x64/Release<br/>Keystone: build/llvm/lib/x64/Release"]
        DEBUG_X86["Debug Win32<br/>Capstone: msvc/Debug<br/>Keystone: build/llvm/lib/Debug"]
        RELEASE_X86["Release Win32<br/>Capstone: msvc/Release<br/>Keystone: build/llvm/lib/Release"]
    end
    
    subgraph "Library Dependencies"
        CAP_LIB["capstone.lib"]
        KEY_LIB["keystone.lib"]
    end
    
    DEBUG_X64 --> CAP_LIB
    DEBUG_X64 --> KEY_LIB
    RELEASE_X64 --> CAP_LIB
    RELEASE_X64 --> KEY_LIB
    DEBUG_X86 --> CAP_LIB
    DEBUG_X86 --> KEY_LIB
    RELEASE_X86 --> CAP_LIB
    RELEASE_X86 --> KEY_LIB
```

Sources: [VTIL-Common/VTIL-Common.vcxproj:79-101](), [VTIL-Common/VTIL-Common.vcxproj:128-225]()

## Architecture Abstraction Layer

The architecture support system provides a unified interface that abstracts the differences between CPU architectures. This allows the rest of VTIL-Core to work with a consistent API regardless of the underlying architecture.

### Register Mapping System

The `register_mapping.hpp` component provides cross-architecture register abstractions, enabling VTIL to work with registers in a platform-independent manner while maintaining the ability to target specific architectures when needed.

### Architecture Size Definitions

The `arch_size.hpp` component defines architecture-specific size constants and type definitions that ensure proper memory layout and instruction sizing across different platforms.

```mermaid
graph TD
    subgraph "VTIL Core Systems"
        ROUTINE["routine<br/>Architecture-Independent IR"]
        BASIC_BLOCK["basic_block<br/>Platform-Agnostic Instructions"]
        REGISTER_DESC["register_desc<br/>Unified Register Interface"]
    end
    
    subgraph "Architecture Abstraction"
        ARCH_SIZE["arch_size.hpp<br/>Size Definitions"]
        REG_MAPPING["register_mapping.hpp<br/>Register Abstractions"]
        
        subgraph "Architecture Implementations"
            X86_IMPL["x86 Implementation<br/>32-bit Specifics"]
            AMD64_IMPL["amd64 Implementation<br/>64-bit Specifics"]
            ARM64_IMPL["arm64 Implementation<br/>64-bit ARM Specifics"]
        end
    end
    
    ROUTINE --> ARCH_SIZE
    BASIC_BLOCK --> REG_MAPPING
    REGISTER_DESC --> REG_MAPPING
    
    ARCH_SIZE --> X86_IMPL
    ARCH_SIZE --> AMD64_IMPL
    ARCH_SIZE --> ARM64_IMPL
    
    REG_MAPPING --> X86_IMPL
    REG_MAPPING --> AMD64_IMPL
    REG_MAPPING --> ARM64_IMPL
```

Sources: [VTIL-Common/VTIL-Common.vcxproj:228](), [VTIL-Common/VTIL-Common.vcxproj:240]()

## Include System Organization

The architecture support system is exposed through a structured include system that provides convenient access to architecture-specific functionality:

### Architecture-Specific Includes

- `includes/vtil/amd64` - AMD64-specific definitions and utilities
- `includes/vtil/arm64` - ARM64-specific definitions and utilities

### Unified Access

The include system allows users to access architecture-specific functionality while maintaining the overall VTIL abstraction. This enables both generic VTIL programming and architecture-specific optimizations when needed.

Sources: [VTIL-Common/VTIL-Common.vcxproj:245](), [VTIL-Common/VTIL-Common.vcxproj:304](), [VTIL-Common/VTIL-Common.vcxproj.filters:255]()