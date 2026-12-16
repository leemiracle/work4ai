<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 7 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [build_tooling/prep_cpp_build.sh](build_tooling/prep_cpp_build.sh)
- [cpp/CMake/PythonUtils.cmake](cpp/CMake/PythonUtils.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/CMakePresets.json](cpp/CMakePresets.json)
- [cpp/arcticdb/CMakeLists.txt](cpp/arcticdb/CMakeLists.txt)
- [cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp](cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp)
- [cpp/arcticdb/storage/s3/s3_client_interface.hpp](cpp/arcticdb/storage/s3/s3_client_interface.hpp)
- [cpp/third_party/CMakeLists.txt](cpp/third_party/CMakeLists.txt)
- [python/tests/unit/arcticdb/version_store/test_fork.py](python/tests/unit/arcticdb/version_store/test_fork.py)

</details>



This document covers ArcticDB's build configuration, dependency management, and compilation setup. The build system is responsible for compiling the C++ core library, creating Python bindings, managing dependencies, and supporting cross-platform development.

For information about CI/CD workflows and automated testing, see [CI/CD Pipeline](#7.2). For Python package configuration and distribution, see [Package Setup](#7.3).

## Build Architecture Overview

ArcticDB uses a multi-layered build system centered around CMake, with different dependency management strategies depending on the target environment. The build produces both static C++ libraries and Python extension modules.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        RootCMake["CMakeLists.txt<br/>Root Configuration"]
        ArcticCMake["arcticdb/CMakeLists.txt<br/>Core Library"]
        ThirdPartyCMake["third_party/CMakeLists.txt<br/>Vendored Dependencies"]
        ProtoCMake["proto/CMakeLists.txt<br/>Protocol Buffers"]
    end
    
    subgraph "Dependency Management"
        Vcpkg["vcpkg<br/>Package Manager"]
        Conda["conda-forge<br/>Environment"]
        GitSubmodules[".gitmodules<br/>Git Submodules"]
    end
    
    subgraph "Build Targets"
        CoreObject["arcticdb_core_object<br/>Object Library"]
        CoreStatic["arcticdb_core_static<br/>Static Library"]
        CoreShared["arcticdb_core<br/>Shared Library"]
        PythonLib["arcticdb_python<br/>Python Bindings"]
        ExtModule["arcticdb_ext<br/>Python Extension"]
        Tests["test_unit_arcticdb<br/>Unit Tests"]
    end
    
    subgraph "Platform Support"
        WindowsPreset["windows-cl-debug<br/>MSVC Build"]
        LinuxPreset["linux-debug<br/>GCC/Clang Build"]
        MacosPreset["macos-debug<br/>Apple Clang Build"]
        CondaPreset["*-conda-*<br/>Conda Builds"]
    end
    
    RootCMake --> ArcticCMake
    RootCMake --> ThirdPartyCMake
    RootCMake --> ProtoCMake
    
    Vcpkg --> CoreObject
    Conda --> CoreObject
    GitSubmodules --> ThirdPartyCMake
    
    CoreObject --> CoreStatic
    CoreObject --> CoreShared
    CoreStatic --> PythonLib
    PythonLib --> ExtModule
    CoreStatic --> Tests
    
    WindowsPreset --> ExtModule
    LinuxPreset --> ExtModule
    MacosPreset --> ExtModule
    CondaPreset --> ExtModule
```

**Sources:** [cpp/CMakeLists.txt:1-152](), [cpp/arcticdb/CMakeLists.txt:120-137](), [cpp/CMakePresets.json:1-184]()

### Build Target Dependencies

```mermaid
graph TB
    subgraph "Third Party Libraries"
        Pybind11["pybind11<br/>Python Bindings"]
        AWSSDK["AWSSDK<br/>S3 Support"]
        Boost["Boost<br/>Utilities"]
        Folly["Folly<br/>Facebook Libraries"]
        ProtoBuf["protobuf<br/>Serialization"]
        LZ4["LZ4<br/>Compression"]
        Zstd["zstd<br/>Compression"]
        MongoDB["mongocxx<br/>MongoDB Client"]
        Azure["azure-storage-blobs-cpp<br/>Azure Support"]
    end
    
    subgraph "Core Build Targets"
        ProtoTarget["arcticdb_proto<br/>Generated Protobuf"]
        CoreObjectTarget["arcticdb_core_object<br/>Compiled Objects"]
        CoreStaticTarget["arcticdb_core_static<br/>Static Library"]
        PythonTarget["arcticdb_python<br/>Python Integration"]
        ExtTarget["arcticdb_ext<br/>Python Module"]
    end
    
    subgraph "Test Targets"
        UnitTests["test_unit_arcticdb<br/>C++ Unit Tests"]
        Benchmarks["benchmark targets<br/>Performance Tests"]
    end
    
    Pybind11 --> CoreObjectTarget
    AWSSDK --> CoreObjectTarget
    Boost --> CoreObjectTarget
    Folly --> CoreObjectTarget
    ProtoBuf --> ProtoTarget
    ProtoTarget --> CoreObjectTarget
    LZ4 --> CoreObjectTarget
    Zstd --> CoreObjectTarget
    MongoDB --> CoreObjectTarget
    Azure --> CoreObjectTarget
    
    CoreObjectTarget --> CoreStaticTarget
    CoreStaticTarget --> PythonTarget
    PythonTarget --> ExtTarget
    CoreStaticTarget --> UnitTests
    CoreStaticTarget --> Benchmarks
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:6-47](), [cpp/arcticdb/CMakeLists.txt:693-773]()

## CMake Configuration Structure

The build system is organized into a hierarchical CMake structure with the root configuration managing global settings and subdirectories handling specific components.

### Root CMake Configuration

The root `CMakeLists.txt` establishes fundamental build parameters and project-wide settings:

```mermaid
graph TB
    subgraph "Root Configuration"
        ProjectSetup["project(arcticdb VERSION 0.0.1)<br/>C++20 Standard"]
        GlobalOptions["Global Build Options<br/>PIC, Extensions, Modules"]
        SanitizerConfig["Sanitizer Configuration<br/>Address/Thread/UB"]
        PlatformConfig["Platform-Specific Setup<br/>Windows/Linux/macOS"]
    end
    
    subgraph "Compiler Configuration"
        MSVCSettings["MSVC Settings<br/>/W4, /WX, /bigobj"]
        GCCSettings["GCC/Clang Settings<br/>-Wall, -Wextra, -Werror"]
        DebugSettings["Debug Configuration<br/>-ggdb, --coverage"]
        ReleaseSettings["Release Configuration<br/>-O3, -DNDEBUG"]
    end
    
    subgraph "Python Integration"
        PythonUtils["PythonUtils.cmake<br/>Python Detection"]
        Pybind11Setup["pybind11 Configuration<br/>Module vs Development"]
        StaticLinking["Static Library Handling<br/>Python_USE_STATIC_LIBS"]
    end
    
    ProjectSetup --> GlobalOptions
    GlobalOptions --> SanitizerConfig
    SanitizerConfig --> PlatformConfig
    
    PlatformConfig --> MSVCSettings
    PlatformConfig --> GCCSettings
    MSVCSettings --> DebugSettings
    GCCSettings --> DebugSettings
    DebugSettings --> ReleaseSettings
    
    PythonUtils --> Pybind11Setup
    Pybind11Setup --> StaticLinking
```

**Sources:** [cpp/CMakeLists.txt:1-24](), [cpp/CMakeLists.txt:77-111](), [cpp/CMakeLists.txt:124-152]()

### Core Library Configuration

The main library configuration defines the primary build targets and their interdependencies:

| Target | Type | Purpose | Key Dependencies |
|--------|------|---------|------------------|
| `arcticdb_core_object` | Object Library | Compiled source files | All third-party libraries |
| `arcticdb_core_static` | Static Library | Linkable static library | `arcticdb_core_object` |
| `arcticdb_core` | Shared Library | Dynamic library | `arcticdb_core_object` + AWS SDK |
| `arcticdb_python` | Static Library | Python integration layer | `arcticdb_core_static` |
| `arcticdb_ext` | Python Module | Final Python extension | `arcticdb_python` |

**Sources:** [cpp/arcticdb/CMakeLists.txt:555-923]()

## Dependency Management

ArcticDB supports two primary dependency management strategies: vcpkg for standalone builds and conda for integrated environments.

### vcpkg vs Conda Configuration

```mermaid
graph TB
    subgraph "vcpkg Strategy"
        VcpkgToolchain["vcpkg.cmake<br/>Toolchain File"]
        VcpkgPackages["Package Registry<br/>find_package() calls"]
        VcpkgTriplet["x64-windows-static-msvc<br/>x64-linux<br/>x64-osx"]
        VcpkgOverlays["custom-triplets<br/>Overlay Configuration"]
    end
    
    subgraph "Conda Strategy"
        CondaFlag["ARCTICDB_USING_CONDA<br/>Build Flag"]
        CondaPackages["conda-forge<br/>Pre-built Packages"]
        CondaHeaders["System Headers<br/>GLOG_USE_GLOG_EXPORT"]
        VendoredSources["Vendored Sources<br/>third_party/"]
    end
    
    subgraph "Conditional Logic"
        CondaCheck["if(ARCTICDB_USING_CONDA)"]
        LibrarySelection["Library Target Selection<br/>Static vs Shared"]
        CompileDefinitions["Compile Definitions<br/>Feature Flags"]
    end
    
    VcpkgToolchain --> VcpkgPackages
    VcpkgPackages --> VcpkgTriplet
    VcpkgTriplet --> VcpkgOverlays
    
    CondaFlag --> CondaPackages
    CondaPackages --> CondaHeaders
    CondaHeaders --> VendoredSources
    
    CondaCheck --> LibrarySelection
    LibrarySelection --> CompileDefinitions
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:56-88](), [cpp/CMakePresets.json:15-57]()

### Key Dependencies

The following table summarizes the major dependencies and their selection logic:

| Library | vcpkg Target | Conda Target | Usage |
|---------|--------------|--------------|-------|
| MongoDB | `mongo::mongocxx_static` | `mongo::mongocxx_shared` | Document storage backend |
| zstd | `zstd::libzstd_static` | `zstd::libzstd_shared` | Data compression |
| pybind11 | `pybind11::module` | System package | Python bindings |
| LMDB | Vendored in `third_party/` | System package | Local storage backend |
| AWS SDK | `AWSSDK::s3` | System package | S3 storage backend |
| Folly | `Folly::folly` | System package | Facebook utilities |

**Sources:** [cpp/arcticdb/CMakeLists.txt:56-88](), [cpp/third_party/CMakeLists.txt:1-10]()

## Platform-Specific Configuration

ArcticDB supports cross-platform compilation with platform-specific optimizations and configurations managed through CMake presets.

### CMake Presets Structure

```mermaid
graph TB
    subgraph "Base Presets"
        Common["common<br/>OS-agnostic base"]
        CommonVcpkg["common_vcpkg<br/>vcpkg toolchain"]
        CommonConda["common_conda<br/>conda environment"]
    end
    
    subgraph "Platform Presets"
        Windows["windows<br/>Ninja generator"]
        Linux["linux<br/>Unix Makefiles"]
        Darwin["darwin<br/>macOS base"]
        Macos["macos<br/>ARM64 specific"]
    end
    
    subgraph "Configuration Matrix"
        WindowsDebug["windows-cl-debug<br/>MSVC Debug"]
        WindowsRelease["windows-cl-release<br/>MSVC Release"]
        LinuxDebug["linux-debug<br/>GCC Debug"]
        LinuxRelease["linux-release<br/>GCC Release"]
        MacosDebug["macos-debug<br/>Clang Debug"]
        MacosRelease["macos-release<br/>Clang Release"]
    end
    
    Common --> CommonVcpkg
    Common --> CommonConda
    CommonVcpkg --> Windows
    CommonVcpkg --> Linux
    CommonVcpkg --> Darwin
    CommonConda --> Windows
    CommonConda --> Linux
    CommonConda --> Darwin
    Darwin --> Macos
    
    Windows --> WindowsDebug
    Windows --> WindowsRelease
    Linux --> LinuxDebug
    Linux --> LinuxRelease
    Macos --> MacosDebug
    Macos --> MacosRelease
```

**Sources:** [cpp/CMakePresets.json:3-166]()

### Platform-Specific Compiler Settings

| Platform | Compiler | Key Flags | Specific Settings |
|----------|----------|-----------|-------------------|
| Windows MSVC | `cl` | `/W4 /WX /bigobj /Z7` | Static runtime, PDB generation |
| Linux GCC | `gcc` | `-Wall -Wextra -Werror -ggdb` | Position independent code |
| macOS Clang | `clang` | ARM64 architecture | `CMAKE_OSX_DEPLOYMENT_TARGET: 15.0` |
| Sanitizers | `clang` | `-fsanitize=address,thread,undefined` | LLD linker required |

**Sources:** [cpp/CMakeLists.txt:77-111](), [cpp/CMakeLists.txt:25-75]()

## Python Integration

The build system includes sophisticated Python detection and binding compilation to ensure compatibility across different Python environments.

### Python Detection Strategy

```mermaid
graph TB
    subgraph "Python Detection Logic"
        DevModeCheck["ARCTICDB_FIND_PYTHON_DEV_MODE<br/>Environment Variable"]
        CMakeVersion["CMAKE_VERSION >= 3.15<br/>Version Check"]
        PlatformCheck["WIN32 Platform Check<br/>Static vs Dynamic"]
        StaticLibs["Python_USE_STATIC_LIBS<br/>Static Linking Flag"]
    end
    
    subgraph "FindPython Strategy"
        DevelopmentModule["Development.Module<br/>Granular Component"]
        Development["Development<br/>Full Component"]
        Pybind11Fallback["pybind11 Detection<br/>Legacy Fallback"]
    end
    
    subgraph "Python Targets"
        PythonModule["Python::Module<br/>CMake Target"]
        PythonPython["Python::Python<br/>Full Target"]
        Pybind11Module["pybind11::module<br/>Wrapper Target"]
    end
    
    DevModeCheck --> CMakeVersion
    CMakeVersion --> PlatformCheck
    PlatformCheck --> StaticLibs
    
    StaticLibs --> DevelopmentModule
    PlatformCheck --> Development
    CMakeVersion --> Pybind11Fallback
    
    DevelopmentModule --> PythonModule
    Development --> PythonPython
    Pybind11Fallback --> Pybind11Module
```

**Sources:** [cpp/CMake/PythonUtils.cmake:103-162]()

### Python Extension Compilation

The `arcticdb_ext` target represents the final Python extension module with specific compilation and linking requirements:

```mermaid
graph TB
    subgraph "Extension Module Setup"
        Pybind11Module["pybind11_add_module(arcticdb_ext)<br/>Python Module Configuration"]
        ModuleFiles["python/python_module.cpp<br/>python/arctic_version.cpp"]
        LinkageFlags["Symbol Visibility<br/>--exclude-libs,ALL"]
        DebugSymbols["Windows Debug Symbols<br/>/DEBUG /OPT:REF"]
    end
    
    subgraph "Installation Targets"
        InstallTarget["install(TARGETS arcticdb_ext)<br/>Python_Lib Component"]
        CustomInstall["install_arcticdb_ext<br/>Custom Target"]
        SymbolStripping["Strip Unneeded Symbols<br/>Release Optimization"]
    end
    
    subgraph "Platform Handling"
        WindowsHandling["Windows DLL Copying<br/>TARGET_RUNTIME_DLLS"]
        LinuxHandling["Linux Symbol Hiding<br/>-fvisibility=hidden"]
        MacosHandling["macOS Compatibility<br/>_LIBCPP_DISABLE_AVAILABILITY"]
    end
    
    Pybind11Module --> ModuleFiles
    ModuleFiles --> LinkageFlags
    LinkageFlags --> DebugSymbols
    
    DebugSymbols --> InstallTarget
    InstallTarget --> CustomInstall
    CustomInstall --> SymbolStripping
    
    LinkageFlags --> WindowsHandling
    LinkageFlags --> LinuxHandling
    LinkageFlags --> MacosHandling
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:870-923]()

## Build Process and Tooling

The build system includes helper scripts and automation tools to streamline the development workflow across different environments.

### Build Preparation Script

The `prep_cpp_build.sh` script handles platform-specific build preparation:

```mermaid
graph TB
    subgraph "Platform Detection"
        UnameCheck["uname -a detection<br/>Microsoft/MINGW/Other"]
        WindowsPath["Windows Path Handling<br/>MSYS symlinks"]
        UnixPath["Unix Path Handling<br/>Direct symlinks"]
    end
    
    subgraph "Windows Setup"
        VcpkgFetch["vcpkg fetch<br/>VCPKG_INSTALLATION_ROOT"]
        BuildDirSetup["Build Directory<br/>ARCTICDB_BUILD_DIR"]
        CompactExe["compact.exe<br/>Disk Compression"]
        PackagesDir["Packages Directory<br/>ARCTICDB_VCPKG_PACKAGES_DIR"]
    end
    
    subgraph "Unix Setup"
        DirectoryCheck["Build Directory Check<br/>-d test"]
        SymlinkCreation["Symlink Creation<br/>ln -s"]
        CibuildwheelPath["cibuildwheel Path<br/>/host prefix"]
    end
    
    UnameCheck --> WindowsPath
    UnameCheck --> UnixPath
    
    WindowsPath --> VcpkgFetch
    VcpkgFetch --> BuildDirSetup
    BuildDirSetup --> CompactExe
    CompactExe --> PackagesDir
    
    UnixPath --> DirectoryCheck
    DirectoryCheck --> SymlinkCreation
    SymlinkCreation --> CibuildwheelPath
```

**Sources:** [build_tooling/prep_cpp_build.sh:1-48]()

### Git Submodules Configuration

ArcticDB manages several key dependencies as Git submodules for version control and reproducible builds:

| Submodule | Repository | Purpose |
|-----------|------------|---------|
| `pybind11` | `https://github.com/pybind/pybind11.git` | Python binding framework |
| `lmdb` | `https://github.com/LMDB/lmdb.git` | Lightning Memory-Mapped Database |
| `lmdbxx` | `https://github.com/bendiken/lmdbxx.git` | C++ LMDB wrapper |
| `recycle` | `https://github.com/steinwurf/recycle.git` | Memory pool allocator |
| `rapidcheck` | `https://github.com/emil-e/rapidcheck.git` | Property-based testing |
| `vcpkg` | `https://github.com/microsoft/vcpkg.git` | Package manager |
| `entt` | `https://github.com/skypjack/entt.git` | Entity-Component-System |

**Sources:** [.gitmodules:1-22]()

---

