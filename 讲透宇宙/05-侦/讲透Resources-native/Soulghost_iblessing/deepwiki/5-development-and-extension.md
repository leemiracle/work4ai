<!-- source: DeepWiki mcp.deepwiki.com · repo Soulghost/iblessing · page 5 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [compile-cmake.command](compile-cmake.command)
- [compile-cmake.sh](compile-cmake.sh)
- [copy-headers.sh](copy-headers.sh)
- [doc/heap.md](doc/heap.md)
- [iblessing/CMakeLists.txt](iblessing/CMakeLists.txt)

</details>



This document provides a comprehensive guide for developers who want to build, modify, or extend the iblessing iOS security analysis toolkit. It covers the build system architecture, development workflow, extension mechanisms, and CI/CD pipeline.

For information about creating custom scanners and generators, see [Plugin Development](#5.2). For details about the build system configuration, see [Build System](#5.1). For testing and sample implementations, see [Sample Code and Testing](#5.3).

## Build System Architecture

The iblessing project uses a CMake-based build system with support for multiple platforms and build configurations. The system is designed to handle complex dependencies and provides both shared and static library builds.

### Build Target Architecture

```mermaid
graph TD
    subgraph "External Dependencies"
        CAPSTONE["libcapstone.a<br/>ARM64 Disassembly"]
        UNICORN["libunicorn.a<br/>CPU Emulation"] 
        KEYSTONE["libkeystone.a<br/>ARM64 Assembly"]
    end
    
    subgraph "Core Libraries"
        CORE_SHARED["iblessing-core.dylib/.so<br/>Shared Library"]
        CORE_STATIC["iblessing-core-static.a<br/>Static Library"]
    end
    
    subgraph "Executables"
        IBLESSING["iblessing<br/>Main Executable"]
        IBLESSING_ALL["iblessing-all<br/>Static Linked"]
    end
    
    subgraph "Source Components"
        CORE_SOURCES["iblessing-core.SOURCE_LIST<br/>Core Implementation"]
        CLI_SOURCES["iblessing.SOURCE_LIST<br/>CLI and Plugins"]
        MAIN_CPP["main.cpp<br/>Entry Point"]
    end
    
    CAPSTONE --> CORE_SHARED
    CAPSTONE --> CORE_STATIC
    UNICORN --> CORE_SHARED
    UNICORN --> CORE_STATIC
    KEYSTONE --> CORE_SHARED
    KEYSTONE --> CORE_STATIC
    
    CORE_SOURCES --> CORE_SHARED
    CORE_SOURCES --> CORE_STATIC
    
    CLI_SOURCES --> IBLESSING
    CLI_SOURCES --> IBLESSING_ALL
    MAIN_CPP --> IBLESSING
    MAIN_CPP --> IBLESSING_ALL
    
    CORE_SHARED --> IBLESSING
    CORE_STATIC --> IBLESSING_ALL
```

Sources: [CMakeLists.txt:34-54]()

### Platform Configuration Matrix

| Platform | Compiler | Features | Build Targets |
|----------|----------|----------|---------------|
| macOS | clang/gcc | CSR_ENABLED, COCOA_FOUNDATION_ENABLED | iblessing-darwin, iblessing-darwin-all |
| Linux | gcc | Basic functionality | iblessing-linux, iblessing-linux-all |

The build system uses conditional compilation with platform-specific macro definitions:

```mermaid
graph LR
    subgraph "Platform Detection"
        CMAKE_PLATFORM["iblessing.PLATFORM<br/>macos/linux"]
    end
    
    subgraph "macOS Features"
        CSR["IB_CSR_ENABLED<br/>System Integrity Protection"]
        COCOA["IB_COCOA_FOUNDATION_ENABLED<br/>Foundation Framework"]
        DARWIN["IB_PLATFORM_DARWIN<br/>Darwin APIs"]
    end
    
    subgraph "Linux Features"
        STDC_FS["stdc++fs<br/>Filesystem Library"]
        DL["dl<br/>Dynamic Loading"]
    end
    
    CMAKE_PLATFORM -->|"macos"| CSR
    CMAKE_PLATFORM -->|"macos"| COCOA
    CMAKE_PLATFORM -->|"macos"| DARWIN
    CMAKE_PLATFORM -->|"linux"| STDC_FS
    CMAKE_PLATFORM -->|"linux"| DL
```

Sources: [CMakeLists.txt:13-32](), [CMakeLists.txt:64-81](), [CMakeLists.txt:56-61]()

## Development Workflow

### Build Process

The development build process follows a structured sequence that ensures all dependencies are properly compiled and linked:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant SCRIPT as "compile-cmake.command"
    participant DEPS as "External Dependencies"
    participant CMAKE as "CMake Build System"
    participant OUTPUT as "Build Artifacts"
    
    DEV->>SCRIPT: Execute build script
    SCRIPT->>DEPS: Build capstone (make)
    SCRIPT->>DEPS: Build unicorn (UNICORN_ARCHS="arm aarch64 x86")
    SCRIPT->>DEPS: Build keystone (make-lib.sh)
    SCRIPT->>SCRIPT: Copy libraries to vendor/libs/
    SCRIPT->>CMAKE: Configure platform (-Diblessing.PLATFORM)
    CMAKE->>CMAKE: Generate build files
    CMAKE->>OUTPUT: Build executables and libraries
    SCRIPT->>OUTPUT: Rename platform-specific binaries
    SCRIPT->>OUTPUT: Package framework headers
    OUTPUT->>DEV: iblessing-{platform}, framework.tar.gz
```

Sources: [compile-cmake.command:7-34](), [compile-cmake.command:36-42]()

### Source Code Organization

The project maintains a clear separation between core functionality and platform-specific implementations:

```mermaid
graph TD
    subgraph "Include Directories"
        VENDOR_INCLUDES["iblessing.VENDOR_INCLUDES<br/>capstone, unicorn, keystone"]
        SOURCE_INCLUDES["iblessing.SOURCE_INCLUDES<br/>Core and CLI modules"]
        CORE_INCLUDES["iblessing-core.SOURCE_INCLUDES<br/>Core library only"]
    end
    
    subgraph "Source Lists"
        CLI_LIST["iblessing.SOURCE_LIST<br/>Scanners, Generators, Tests"]
        CORE_LIST["iblessing-core.SOURCE_LIST<br/>Memory, Runtime, Analysis"]
    end
    
    subgraph "Conditional Sources"
        CSR_SOURCES["csrutil.cpp<br/>macOS SIP Management"]
        COCOA_SOURCES["AppInfoScanner.mm<br/>Foundation Framework"]
    end
    
    SOURCE_INCLUDES --> CLI_LIST
    CORE_INCLUDES --> CORE_LIST
    
    CLI_LIST --> CSR_SOURCES
    CLI_LIST --> COCOA_SOURCES
    
    VENDOR_INCLUDES --> CLI_LIST
    VENDOR_INCLUDES --> CORE_LIST
```

Sources: [CMakeLists.txt:83-130](), [CMakeLists.txt:172-209](), [CMakeLists.txt:265-279]()

## Extension Architecture

### Plugin Registry System

The iblessing framework provides a plugin registry system that allows developers to extend functionality through modular components:

```mermaid
graph TD
    subgraph "Plugin Framework"
        REGISTRY["PluginRegistry.cpp<br/>Plugin Management"]
        DISPATCHER["ScannerDispatcher<br/>Plugin Orchestration"]
        CONTEXT["ScannerContext<br/>Execution Environment"]
    end
    
    subgraph "Built-in Plugins"
        OBJC_SCANNER["ObjcMethodXrefScanner<br/>Method Analysis"]
        CLASS_SCANNER["ObjcClassXrefScanner<br/>Class Analysis"] 
        SYMBOL_SCANNER["SymbolWrapperScanner<br/>Symbol Analysis"]
        APP_SCANNER["AppInfoScanner<br/>App Metadata"]
    end
    
    subgraph "Generator Plugins"
        IDA_GEN["IDAObjcMsgXREFGenerator<br/>IDA Script Output"]
        SERVER_GEN["ObjcMsgXREFServerGenerator<br/>Web Interface"]
        STATS_GEN["ObjcMsgXREFStatisticsGenerator<br/>Analytics"]
    end
    
    REGISTRY --> DISPATCHER
    DISPATCHER --> CONTEXT
    
    CONTEXT --> OBJC_SCANNER
    CONTEXT --> CLASS_SCANNER
    CONTEXT --> SYMBOL_SCANNER
    CONTEXT --> APP_SCANNER
    
    DISPATCHER --> IDA_GEN
    DISPATCHER --> SERVER_GEN
    DISPATCHER --> STATS_GEN
```

Sources: [CMakeLists.txt:183-184](), [CMakeLists.txt:173-178](), [CMakeLists.txt:187-194]()

### Serialization Framework

The framework includes a comprehensive serialization system for analysis results:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ObjcMethodChainSerializationManager` | Method call chain persistence | [CMakeLists.txt:197]() |
| `SymbolWrapperSerializationManager` | Symbol wrapper data export | [CMakeLists.txt:198]() |
| `ObjcMethodCallSnapshotSerializationManager` | Runtime snapshot storage | [CMakeLists.txt:199]() |

Sources: [CMakeLists.txt:196-199]()

## CI/CD Pipeline

### Automated Build and Deployment

The project uses Travis CI for continuous integration with multi-platform support:

```mermaid
graph TD
    subgraph "CI Configuration"
        TRAVIS_YML[".travis.yml<br/>Pipeline Definition"]
        GIT_SUBMODULES["git submodules: true<br/>Dependency Management"]
    end
    
    subgraph "Build Matrix"
        LINUX_BUILD["Linux + GCC<br/>cmake-build/iblessing-linux"]
        MACOS_BUILD["macOS + Xcode 11.6<br/>cmake-build/iblessing-darwin"]
    end
    
    subgraph "Build Artifacts"
        EXECUTABLES["iblessing-{platform}<br/>iblessing-{platform}-all"]
        FRAMEWORKS["iblessing-framework-{platform}.tar.gz<br/>Headers + Libraries"]
        PLUGINS["iblessing-simple-simprocedure.json<br/>Plugin Configurations"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASES["GitHub Releases<br/>Tagged Deployments"]
    end
    
    TRAVIS_YML --> GIT_SUBMODULES
    GIT_SUBMODULES --> LINUX_BUILD
    GIT_SUBMODULES --> MACOS_BUILD
    
    LINUX_BUILD --> EXECUTABLES
    MACOS_BUILD --> EXECUTABLES
    LINUX_BUILD --> FRAMEWORKS
    MACOS_BUILD --> FRAMEWORKS
    
    EXECUTABLES --> GITHUB_RELEASES
    FRAMEWORKS --> GITHUB_RELEASES
    PLUGINS --> GITHUB_RELEASES
```

Sources: [.travis.yml:1-18](), [.travis.yml:26-40]()

### Framework Packaging

The build system includes automated header and library packaging for framework distribution:

```mermaid
graph LR
    subgraph "Header Collection"
        COPY_SCRIPT["copy-headers.sh<br/>Header Extraction"]
        RSYNC_V2["v2/*.h, *.hpp<br/>New Architecture"]
        RSYNC_CORE["core/*.h, *.hpp<br/>Legacy Architecture"]
        RSYNC_INFRA["infra/*.h, *.hpp<br/>Infrastructure"]
        RSYNC_SCANNER["scanner/*.h, *.hpp<br/>Analysis Framework"]
    end
    
    subgraph "Package Creation"
        INCLUDE_DIR["cmake-build/include/<br/>Organized Headers"]
        FRAMEWORK_TAR["iblessing-framework-{platform}.tar.gz<br/>Distribution Package"]
    end
    
    COPY_SCRIPT --> RSYNC_V2
    COPY_SCRIPT --> RSYNC_CORE
    COPY_SCRIPT --> RSYNC_INFRA
    COPY_SCRIPT --> RSYNC_SCANNER
    
    RSYNC_V2 --> INCLUDE_DIR
    RSYNC_CORE --> INCLUDE_DIR
    RSYNC_INFRA --> INCLUDE_DIR
    RSYNC_SCANNER --> INCLUDE_DIR
    
    INCLUDE_DIR --> FRAMEWORK_TAR
```

Sources: [copy-headers.sh:3-14](), [compile-cmake.command:45-52]()

## Development Environment Setup

### Prerequisites and Dependencies

| Dependency | Purpose | Build Configuration |
|------------|---------|-------------------|
| CMake 3.5+ | Build system | [CMakeLists.txt:1]() |
| C++17 Compiler | Main language standard | [CMakeLists.txt:5]() |
| C11 Compiler | Legacy component support | [CMakeLists.txt:8]() |
| Git Submodules | External engine management | [.travis.yml:6]() |

### Build Commands

The development workflow supports both manual and automated builds:

```bash
# Automated build (recommended)
./compile-cmake.command

# Manual build process
cd submodules/capstone && make
cd submodules/unicorn && UNICORN_ARCHS="arm aarch64 x86" ./make.sh  
cd submodules/keystone/build && ../make-lib.sh
cmake -Diblessing.PLATFORM=macos ../iblessing
cmake --build .
```

Sources: [compile-cmake.command:7-34]()

---

