<!-- source: DeepWiki mcp.deepwiki.com · repo mojtabafalleh/emudbg · page 4 Development and Build · fetched 2026-11-16 -->

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)

</details>



This document provides essential information for developers working on EmuDbg, covering the build system configuration, project structure, and development environment setup. It focuses on the technical aspects of building and maintaining the EmuDbg codebase.

For detailed information about the build system implementation, see [Build System](#4.1). For project configuration and development environment setup, see [Project Configuration](#4.2). For information about the overall architecture and how components integrate, see [Core Architecture](#2).

## Development Environment Overview

EmuDbg is designed as a Windows-native application that requires a multi-language build environment supporting C++, assembly language, and external library integration. The project uses CMake as its primary build system with MSVC as the target compiler.

### Multi-Language Architecture

The EmuDbg project integrates three different language components:

| Language | Purpose | Key Files |
|----------|---------|-----------|
| C++ | Main application logic and CPU emulation | `emudbg.cpp`, `CPU.hpp` |
| Assembly (ASM_MASM) | Low-level CPU instruction access | `asm_function.asm` |
| External Libraries | Disassembly engine | `zydis_wrapper.lib` |

**CMake Build System Architecture**

```mermaid
graph TD
    subgraph "Source_Components"
        EMUDBG_CPP["emudbg.cpp"]
        CPU_HPP["CPU.hpp"]
        ASM_FUNCTION["asm_function.asm"]
    end
    
    subgraph "CMake_Configuration"
        CMAKE_LISTS["CMakeLists.txt<br/>project(emudbg)"]
        CMAKE_PRESETS["CMakePresets.json<br/>windows-base preset"]
        ADD_EXECUTABLE["add_executable(emudbg)"]
        SET_SOURCE_PROPS["set_source_files_properties"]
    end
    
    subgraph "External_Libraries"
        ZYDIS_WRAPPER_LIB["libs/zydis_wrapper.lib"]
        ZYDIS_WRAPPER_D_LIB["libs/zydis_wrapper_d.lib"]
        TARGET_LINK_LIBS["target_link_libraries"]
    end
    
    subgraph "Compiler_Toolchain"
        CL_EXE["cl.exe compiler"]
        ASM_MASM_LANG["ASM_MASM language"]
        NINJA_GENERATOR["Ninja generator"]
    end
    
    subgraph "Build_Output"
        EMUDBG_EXE["emudbg.exe target"]
    end
    
    EMUDBG_CPP --> ADD_EXECUTABLE
    CPU_HPP --> ADD_EXECUTABLE
    ASM_FUNCTION --> SET_SOURCE_PROPS
    SET_SOURCE_PROPS --> ADD_EXECUTABLE
    
    CMAKE_LISTS --> ADD_EXECUTABLE
    CMAKE_PRESETS --> NINJA_GENERATOR
    CMAKE_LISTS --> TARGET_LINK_LIBS
    
    ZYDIS_WRAPPER_LIB --> TARGET_LINK_LIBS
    ZYDIS_WRAPPER_D_LIB --> TARGET_LINK_LIBS
    TARGET_LINK_LIBS --> EMUDBG_EXE
    
    ADD_EXECUTABLE --> CL_EXE
    SET_SOURCE_PROPS --> ASM_MASM_LANG
    NINJA_GENERATOR --> EMUDBG_EXE
    CL_EXE --> EMUDBG_EXE
    ASM_MASM_LANG --> EMUDBG_EXE
```

Sources: [CMakeLists.txt:1-29](), [CMakePresets.json:1-61]()

## Build Configuration System

The project uses CMake with predefined presets to support multiple target architectures and build configurations. The build system is configured to handle the complexity of linking assembly code with C++ and external static libraries.

### Core Build Settings

The main build configuration in [CMakeLists.txt:1-21]() establishes several key requirements:

- **CMake Version**: Minimum 3.8, with enhanced features available for 3.12+
- **Languages**: `C CXX ASM_MASM` for multi-language support
- **C++ Standard**: C++17 baseline, upgrades to C++20 when available
- **Compiler**: MSVC (`cl.exe`) for Windows native compilation

### Assembly Integration

The project requires special CMake configuration for assembly language files due to MSVC's `ASM_MASM` language requirements:

**Assembly File Processing Flow**

```mermaid
graph TB
    subgraph "CMake_Detection"
        MSVC_CONDITIONAL["if(MSVC)"]
        ASM_FILE_INPUT["asm_function.asm"]
    end
    
    subgraph "Property_Configuration"
        SET_SOURCE_FILES["set_source_files_properties()"]
        PROPERTIES_LANG["PROPERTIES LANGUAGE"]
        ASM_MASM_VALUE["ASM_MASM"]
    end
    
    subgraph "Target_Integration"
        ADD_EXECUTABLE_CMD["add_executable(emudbg)"]
        SOURCE_LIST["emudbg.cpp CPU.hpp asm_function.asm"]
    end
    
    subgraph "Compilation_Output"
        MSVC_ASSEMBLER["ml64.exe/ml.exe assembler"]
        OBJECT_FILE["asm_function.obj"]
        LINKED_EXECUTABLE["emudbg.exe"]
    end
    
    ASM_FILE_INPUT --> MSVC_CONDITIONAL
    MSVC_CONDITIONAL --> SET_SOURCE_FILES
    SET_SOURCE_FILES --> PROPERTIES_LANG
    PROPERTIES_LANG --> ASM_MASM_VALUE
    
    ASM_FILE_INPUT --> SOURCE_LIST
    SOURCE_LIST --> ADD_EXECUTABLE_CMD
    ASM_MASM_VALUE --> MSVC_ASSEMBLER
    MSVC_ASSEMBLER --> OBJECT_FILE
    OBJECT_FILE --> LINKED_EXECUTABLE
    ADD_EXECUTABLE_CMD --> LINKED_EXECUTABLE
```

The configuration at [CMakeLists.txt:7-8]() ensures that `asm_function.asm` is processed by the Microsoft Macro Assembler (`ml64.exe` for x64 or `ml.exe` for x86) rather than being treated as a generic source file.

Sources: [CMakeLists.txt:6-17]()

### Build Presets and Configurations

The [CMakePresets.json:1-61]() file defines four standard build configurations:

| Preset Name | Architecture | Build Type | Display Name |
|-------------|-------------|------------|--------------|
| `x64-debug` | x64 | Debug | "x64 Debug" |
| `x64-release` | x64 | Release | "x64 Release" |
| `x86-debug` | x86 | Debug | "x86 Debug" |
| `x86-release` | x86 | Release | "x86 Release" |

All presets inherit from the `windows-base` configuration which establishes:
- **Generator**: Ninja for fast builds
- **Compiler**: `cl.exe` for both C and C++
- **Platform**: Windows-only conditional compilation
- **Output Directories**: Organized under `out/build/` and `out/install/`

## Dependency Management

EmuDbg relies on external dependencies that must be properly integrated into the build process. The primary external dependency is the Zydis disassembly library.

### Static Library Linking

The project uses configuration-specific static library linking for the Zydis disassembler wrapper:

**Conditional Library Linking Architecture**

```mermaid
graph TB
    subgraph "Library_Selection"
        CMAKE_CONFIG["CMAKE_BUILD_TYPE"]
        DEBUG_CONFIG["Debug Configuration"]
        RELEASE_CONFIG["Release Configuration"]
    end
    
    subgraph "Static_Libraries"
        ZYDIS_WRAPPER_D["libs/zydis_wrapper_d.lib"]
        ZYDIS_WRAPPER["libs/zydis_wrapper.lib"]
        CMAKE_SOURCE_DIR_VAR["${CMAKE_SOURCE_DIR}"]
    end
    
    subgraph "CMake_Linking"
        TARGET_LINK_LIBRARIES_CMD["target_link_libraries(emudbg PRIVATE)"]
        CONFIG_DEBUG_EXPR["$<$<CONFIG:Debug>:...>"]
        CONFIG_RELEASE_EXPR["$<$<CONFIG:Release>:...>"]
    end
    
    subgraph "Final_Binary"
        EMUDBG_TARGET["emudbg executable"]
        EMBEDDED_SYMBOLS["Embedded Zydis symbols"]
    end
    
    CMAKE_CONFIG --> DEBUG_CONFIG
    CMAKE_CONFIG --> RELEASE_CONFIG
    
    DEBUG_CONFIG --> CONFIG_DEBUG_EXPR
    RELEASE_CONFIG --> CONFIG_RELEASE_EXPR
    
    CMAKE_SOURCE_DIR_VAR --> ZYDIS_WRAPPER_D
    CMAKE_SOURCE_DIR_VAR --> ZYDIS_WRAPPER
    
    ZYDIS_WRAPPER_D --> CONFIG_DEBUG_EXPR
    ZYDIS_WRAPPER --> CONFIG_RELEASE_EXPR
    
    CONFIG_DEBUG_EXPR --> TARGET_LINK_LIBRARIES_CMD
    CONFIG_RELEASE_EXPR --> TARGET_LINK_LIBRARIES_CMD
    
    TARGET_LINK_LIBRARIES_CMD --> EMUDBG_TARGET
    TARGET_LINK_LIBRARIES_CMD --> EMBEDDED_SYMBOLS
```

The generator expression syntax at [CMakeLists.txt:25-28]() provides configuration-specific library selection:
- **Debug builds**: Links `zydis_wrapper_d.lib` with debug symbols
- **Release builds**: Links optimized `zydis_wrapper.lib` 

The `PRIVATE` linkage ensures Zydis symbols are embedded in `emudbg.exe` without exposing the interface to downstream consumers.

Sources: [CMakeLists.txt:25-28]()

## Development Workflow

### Build Process Steps

1. **Environment Setup**: Ensure MSVC and CMake are available
2. **Configuration**: Choose appropriate preset from [CMakePresets.json:21-59]()
3. **Generation**: CMake generates Ninja build files
4. **Compilation**: Multi-language compilation process
5. **Linking**: Static library integration and executable creation

### Output Structure

The build system organizes outputs in a structured hierarchy:

```
out/
├── build/
│   ├── x64-debug/
│   ├── x64-release/
│   ├── x86-debug/
│   └── x86-release/
└── install/
    ├── x64-debug/
    ├── x64-release/
    ├── x86-debug/
    └── x86-release/
```

This structure is defined by the `binaryDir` and `installDir` settings in [CMakePresets.json:8-9]().

Sources: [CMakeLists.txt:1-21](), [CMakePresets.json:1-61]()

---

