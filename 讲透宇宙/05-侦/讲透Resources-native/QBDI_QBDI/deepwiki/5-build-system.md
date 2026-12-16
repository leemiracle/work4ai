<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 5 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake_format.conf.py](.cmake_format.conf.py)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/QBDIDependencies.cmake](cmake/QBDIDependencies.cmake)
- [cmake/llvm/QBDI_llvm.cmake](cmake/llvm/QBDI_llvm.cmake)
- [cmake/llvm/QBDI_llvm_tblgen.cmake](cmake/llvm/QBDI_llvm_tblgen.cmake)
- [test/Benchmark/CMakeLists.txt](test/Benchmark/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document explains QBDI's CMake-based build system, covering the configuration modules, dependency management, build targets, and platform-specific settings. The build system supports multiple platforms (Linux, Windows, macOS, Android, iOS) and architectures (x86, x86_64, ARM, AArch64).

For information about the CI/CD workflows that automate the build process, see [CI/CD and Packaging](#6). For details about CMake-specific configuration options, see [CMake Configuration](#5.1).

## Build System Architecture

The QBDI build system is organized around a modular CMake structure with specialized modules for different concerns:

```mermaid
graph TB
    subgraph "Main Build Configuration"
        MainCMake["CMakeLists.txt<br/>Main build orchestration"]
        QBDIConfig["QBDIConfig.cmake<br/>Platform & Architecture Detection"]
        QBDIOptions["QBDIOptions.cmake<br/>Build Options & Flags"]
    end
    
    subgraph "Dependency Management"
        QBDIDeps["QBDIDependencies.cmake<br/>Third-party Dependencies"]
        QBDILlvm["QBDI_llvm.cmake<br/>LLVM Integration"]
        QBDITblgen["QBDI_llvm_tblgen.cmake<br/>Cross-compilation Support"]
    end
    
    subgraph "Build Targets"
        QBDIStatic["QBDI_static<br/>Static Library Target"]
        QBDIShared["QBDI<br/>Shared Library Target"]
        QBDITest["QBDITest<br/>Test Executable"]
        QBDIBench["QBDIBenchmark<br/>Benchmark Executable"]
        Tools["Tools Subdirectory<br/>Utilities & Preload"]
    end
    
    subgraph "Dependencies"
        LLVM["LLVM 19.1.5<br/>Core Dependency"]
        spdlog["spdlog 1.15.0<br/>Logging Framework"]
        Catch2["Catch2 3.3.1<br/>Testing Framework"]
        pybind11["pybind11 2.13.6<br/>Python Bindings"]
    end
    
    MainCMake --> QBDIConfig
    MainCMake --> QBDIOptions
    MainCMake --> QBDIDeps
    QBDIDeps --> QBDILlvm
    QBDILlvm --> QBDITblgen
    
    MainCMake --> QBDIStatic
    MainCMake --> QBDIShared
    MainCMake --> QBDITest
    MainCMake --> QBDIBench
    MainCMake --> Tools
    
    QBDIDeps --> LLVM
    QBDIDeps --> spdlog
    QBDIDeps --> Catch2
    QBDIDeps --> pybind11
    
    QBDIStatic --> LLVM
    QBDIStatic --> spdlog
    QBDIShared --> LLVM
    QBDITest --> Catch2
```

Sources: [CMakeLists.txt:1-581](), [cmake/QBDIDependencies.cmake:1-163](), [cmake/llvm/QBDI_llvm.cmake:1-324]()

## CMake Module Structure

The build system uses several specialized CMake modules to organize configuration:

```mermaid
graph LR
    subgraph "Configuration Modules"
        QBDIConfig["QBDIConfig.cmake<br/>QBDI_PLATFORM_*<br/>QBDI_ARCH_*"]
        QBDIOptions["QBDIOptions.cmake<br/>QBDI_STATIC_LIBRARY<br/>QBDI_SHARED_LIBRARY<br/>QBDI_TOOLS_*"]
        MergeArchives["merge_archives.cmake<br/>merge_static_libs()"]
    end
    
    subgraph "Dependency Modules"
        QBDIDeps["QBDIDependencies.cmake<br/>FetchContent Management<br/>PREPARE_PACKAGE()"]
        QBDILlvm["QBDI_llvm.cmake<br/>LLVM Configuration<br/>add_llvm_lib()"]
    end
    
    subgraph "Build Utilities"
        FindBinUtils["CMakeFindBinUtils<br/>Strip & AS_BINARY"]
        ASMConfig["Assembly Configuration<br/>ASM-ATT, ASM_MASM"]
    end
    
    QBDIConfig --> QBDIDeps
    QBDIOptions --> QBDIDeps
    MergeArchives --> QBDILlvm
    QBDIDeps --> QBDILlvm
```

| Module | Purpose | Key Variables/Functions |
|--------|---------|------------------------|
| `QBDIConfig.cmake` | Platform and architecture detection | `QBDI_PLATFORM_*`, `QBDI_ARCH_*` |
| `QBDIOptions.cmake` | Build configuration options | `QBDI_STATIC_LIBRARY`, `QBDI_TOOLS_*` |
| `QBDIDependencies.cmake` | Third-party dependency management | `PREPARE_PACKAGE()`, `DOWNLOAD_PACKAGE()` |
| `QBDI_llvm.cmake` | LLVM integration and configuration | `add_llvm_lib()`, `QBDI_LLVM_TARGET_LIBRARY` |
| `merge_archives.cmake` | Static library merging utility | `merge_static_libs()` |

Sources: [CMakeLists.txt:6-20](), [cmake/QBDIDependencies.cmake:17-48](), [cmake/llvm/QBDI_llvm.cmake:222-245]()

## Dependency Management

QBDI uses CMake's `FetchContent` with custom wrappers to manage dependencies while supporting download caching:

```mermaid
graph TB
    subgraph "FetchContent Workflow"
        PreparePackage["PREPARE_PACKAGE()<br/>URL + URL_HASH"]
        DownloadPackage["DOWNLOAD_PACKAGE()<br/>QBDI_THIRD_PARTY_DIRECTORY"]
        FetchDeclare["FetchContent_Declare<br/>SOURCE_DIR configuration"]
        MakeAvailable["FetchContent_MakeAvailable<br/>qbdi_deps list"]
    end
    
    subgraph "Core Dependencies"
        SpdlogDep["spdlog v1.15.0<br/>SPDLOG_NO_EXCEPTIONS<br/>SPDLOG_NO_TLS"]
        Catch2Dep["Catch2 v3.3.1<br/>Testing framework<br/>if QBDI_TEST"]
        Pybind11Dep["pybind11 v2.13.6<br/>Python bindings<br/>if QBDI_TOOLS_PYQBDI"]
    end
    
    subgraph "LLVM Integration"
        LLVMFetch["LLVM 19.1.5<br/>FetchContent_Populate"]
        LLVMConfig["LLVM Configuration<br/>LLVM_TARGETS_TO_BUILD<br/>LLVM_DEFAULT_TARGET_TRIPLE"]
        LLVMBuild["add_subdirectory()<br/>EXCLUDE_FROM_ALL"]
    end
    
    PreparePackage --> DownloadPackage
    DownloadPackage --> FetchDeclare
    FetchDeclare --> MakeAvailable
    
    MakeAvailable --> SpdlogDep
    MakeAvailable --> Catch2Dep
    MakeAvailable --> Pybind11Dep
    
    LLVMFetch --> LLVMConfig
    LLVMConfig --> LLVMBuild
```

### Dependency Versions and Configuration

| Dependency | Version | Key Configuration | Conditional |
|------------|---------|------------------|-------------|
| **LLVM** | 19.1.5 | `LLVM_TARGETS_TO_BUILD=${QBDI_LLVM_ARCH}` | Always |
| **spdlog** | 1.15.0 | `SPDLOG_NO_EXCEPTIONS=ON`, `SPDLOG_NO_TLS=ON` | Always |
| **Catch2** | 3.3.1 | `EXCLUDE_FROM_ALL` | `QBDI_TEST` or `QBDI_BENCHMARK` |
| **pybind11** | 2.13.6 | `PYBIND11_FINDPYTHON=ON` | `QBDI_TOOLS_PYQBDI` |

Sources: [cmake/QBDIDependencies.cmake:50-163](), [cmake/llvm/QBDI_llvm.cmake:8-43]()

## Build Targets and Libraries

The build system creates several targets with different purposes and configurations:

```mermaid
graph TB
    subgraph "Interface Targets"
        QBDISrc["QBDI_src<br/>INTERFACE library<br/>Common compile options"]
        QBDISharedSrc["QBDI_shared_src<br/>INTERFACE library<br/>Shared-specific includes"]
    end
    
    subgraph "Core Libraries"
        QBDIObj["QBDI_obj<br/>STATIC object library<br/>if QBDI_STATIC_LIBRARY"]
        QBDIStatic["QBDI_static<br/>Merged static library<br/>merge_static_libs()"]
        QBDIShared["QBDI<br/>Shared library<br/>if QBDI_SHARED_LIBRARY"]
    end
    
    subgraph "Test & Benchmark"
        QBDITest["QBDITest<br/>Test executable<br/>if QBDI_TEST"]
        QBDIBench["QBDIBenchmark<br/>Benchmark executable<br/>if QBDI_BENCHMARK"]
    end
    
    subgraph "Dependencies"
        QBDILlvmLib["qbdi-llvm<br/>Merged LLVM libraries<br/>merge_static_libs()"]
        SpdlogLib["spdlog<br/>Logging library"]
        Catch2Lib["Catch2::Catch2<br/>Testing framework"]
    end
    
    QBDISrc --> QBDIObj
    QBDISrc --> QBDIShared
    QBDISharedSrc --> QBDIShared
    
    QBDIObj --> QBDIStatic
    QBDILlvmLib --> QBDIStatic
    SpdlogLib --> QBDIStatic
    
    QBDILlvmLib --> QBDIShared
    
    QBDIStatic --> QBDITest
    QBDILlvmLib --> QBDITest
    Catch2Lib --> QBDITest
    
    QBDIStatic --> QBDIBench
    Catch2Lib --> QBDIBench
```

### Target Configuration Details

The build system configures targets with specific compile options and definitions:

| Target | Type | Key Properties | Dependencies |
|--------|------|----------------|--------------|
| `QBDI_src` | INTERFACE | `QBDI_COMMON_C_FLAGS`, `QBDI_COMMON_CXX_FLAGS` | `qbdi-llvm`, `spdlog` |
| `QBDI_static` | STATIC | `merge_static_libs(QBDI_static QBDI ${qbdi_static_libs})` | `QBDI_obj`, `qbdi-llvm`, `spdlog` |
| `QBDI` | SHARED | `OUTPUT_NAME QBDI`, strip in release builds | `QBDI_src`, `qbdi-llvm` |
| `QBDITest` | EXECUTABLE | `CXX_STANDARD 17` | `QBDI_static`, `Catch2::Catch2` |

Sources: [CMakeLists.txt:272-388](), [test/CMakeLists.txt:2-53]()

## Platform-Specific Configuration

The build system handles platform differences through conditional compilation flags and target-specific settings:

```mermaid
graph TB
    subgraph "Platform Detection"
        PlatformVars["QBDI_PLATFORM_WINDOWS<br/>QBDI_PLATFORM_OSX<br/>QBDI_PLATFORM_LINUX<br/>QBDI_PLATFORM_ANDROID<br/>QBDI_PLATFORM_IOS"]
        ArchVars["QBDI_ARCH_X86<br/>QBDI_ARCH_X86_64<br/>QBDI_ARCH_ARM<br/>QBDI_ARCH_AARCH64"]
    end
    
    subgraph "Windows Configuration"
        WindowsFlags["MSVC Flags<br/>/W3 /MP /permissive-<br/>-D_CRT_SECURE_NO_WARNINGS"]
        ASMMasm["ASM_MASM<br/>enable_language(ASM_MASM)"]
    end
    
    subgraph "Unix Configuration"
        UnixFlags["GCC/Clang Flags<br/>-Wall -fPIC<br/>-fvisibility=hidden"]
        ASMAtt["ASM-ATT<br/>enable_language(ASM-ATT)"]
        Stripping["Symbol Stripping<br/>CMAKE_STRIP"]
    end
    
    subgraph "Architecture Handling"
        X86Force32["32-bit Compilation<br/>-m32 (Linux)<br/>-arch i386 (macOS)"]
        ARMThumb["ARM Configuration<br/>-mthumb-interwork<br/>Disable thumb mode"]
        LLVMTriple["LLVM Target Triple<br/>LLVM_DEFAULT_TARGET_TRIPLE"]
    end
    
    PlatformVars --> WindowsFlags
    PlatformVars --> UnixFlags
    WindowsFlags --> ASMMasm
    UnixFlags --> ASMAtt
    UnixFlags --> Stripping
    
    ArchVars --> X86Force32
    ArchVars --> ARMThumb
    ArchVars --> LLVMTriple
```

### Platform-Specific Compiler Flags

| Platform | C Flags | CXX Flags | Special Handling |
|----------|---------|-----------|-----------------|
| **Windows** | `/W3 /MP -D_CRT_SECURE_NO_WARNINGS` | Same + `/permissive-` | ASM_MASM, no symbol stripping |
| **Unix** | `-Wall -fPIC -fvisibility=hidden` | Same + `-fno-rtti` | Symbol stripping, ASM-ATT |
| **macOS x86** | Unix flags + `-arch i386` | Same | Special RPATH configuration |
| **Android** | Unix flags | Same | No `_GNU_SOURCE`, special linking |

Sources: [CMakeLists.txt:113-245](), [cmake/llvm/QBDI_llvm.cmake:105-147]()

## LLVM Integration

LLVM integration is handled through a specialized module that manages version compatibility and architecture-specific configuration:

```mermaid
graph TB
    subgraph "LLVM Download & Build"
        LLVMFetch["FetchContent_Populate<br/>LLVM 19.1.5 source"]
        LLVMCMake["LLVM CMake Configuration<br/>Disable tools, tests, examples"]
        LLVMBuild["add_subdirectory<br/>EXCLUDE_FROM_ALL"]
    end
    
    subgraph "LLVM Configuration"
        LLVMTargets["LLVM_TARGETS_TO_BUILD<br/>${QBDI_LLVM_ARCH}"]
        LLVMTriple["LLVM_DEFAULT_TARGET_TRIPLE<br/>Platform-specific"]
        LLVMTableGen["LLVM_TABLEGEN<br/>Native or cross-compile"]
    end
    
    subgraph "LLVM Library Selection"
        CoreLibs["Core Libraries<br/>LLVMSupport, LLVMMC<br/>LLVMCore, LLVMObject"]
        ArchLibs["Architecture Libraries<br/>LLVMX86*, LLVMARM*<br/>LLVMAArch64*"]
        LibMerge["merge_static_libs<br/>qbdi-llvm target"]
    end
    
    subgraph "Platform Fixes"
        MacOSFix["macOS Symbol Fixes<br/>rename_object.py<br/>Memory.cpp.o, Error.cpp.o"]
        LinkLibs["Platform Link Libraries<br/>-lc++ (macOS)<br/>-lstdc++ (Linux)"]
    end
    
    LLVMFetch --> LLVMCMake
    LLVMCMake --> LLVMTargets
    LLVMCMake --> LLVMTriple
    LLVMCMake --> LLVMTableGen
    LLVMCMake --> LLVMBuild
    
    LLVMBuild --> CoreLibs
    LLVMBuild --> ArchLibs
    CoreLibs --> LibMerge
    ArchLibs --> LibMerge
    
    LibMerge --> MacOSFix
    LibMerge --> LinkLibs
```

### LLVM Library Dependencies by Architecture

| Architecture | Required LLVM Libraries |
|-------------|------------------------|
| **X86/X86_64** | `LLVMX86AsmParser`, `LLVMX86Disassembler`, `LLVMX86Desc`, `LLVMX86Info` |
| **ARM** | `LLVMARMAsmParser`, `LLVMARMDisassembler`, `LLVMARMDesc`, `LLVMARMInfo`, `LLVMARMUtils` |
| **AArch64** | `LLVMAArch64AsmParser`, `LLVMAArch64Desc`, `LLVMAArch64Disassembler`, `LLVMAArch64Info`, `LLVMAArch64Utils` |
| **All** | `LLVMBinaryFormat`, `LLVMMCDisassembler`, `LLVMMCParser`, `LLVMMC`, `LLVMSupport`, `LLVMObject`, `LLVMCore` |

Sources: [cmake/llvm/QBDI_llvm.cmake:247-324](), [cmake/llvm/QBDI_llvm_tblgen.cmake:1-34]()

## Development Build Options

The build system provides various options for development and debugging:

| Option | Default | Purpose | Effect |
|--------|---------|---------|--------|
| `QBDI_CCACHE` | OFF | Enable build caching | Uses `ccache` or `sccache` |
| `QBDI_ASAN` | OFF | Address Sanitizer | Adds `-fsanitize=address` |
| `QBDI_LOG_DEBUG` | OFF | Debug logging | Sets `SPDLOG_LEVEL_DEBUG` |
| `QBDI_DISABLE_AVX` | OFF | Disable AVX instructions | Defines `_QBDI_FORCE_DISABLE_AVX` |
| `QBDI_STATIC_LIBRARY` | ON | Build static library | Creates `QBDI_static` target |
| `QBDI_SHARED_LIBRARY` | ON | Build shared library | Creates `QBDI` target |
| `QBDI_TEST` | OFF | Build tests | Creates `QBDITest` executable |
| `QBDI_BENCHMARK` | OFF | Build benchmarks | Creates `QBDIBenchmark` executable |

Sources: [CMakeLists.txt:22-61](), [CMakeLists.txt:106-111](), [CMakeLists.txt:217-221](), [cmake/QBDIDependencies.cmake:73-77]()

---

