<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 9 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/auto_source_group.cmake](cmake/auto_source_group.cmake)
- [cmake/build_environment_check.cmake](cmake/build_environment_check.cmake)
- [cmake/platform/platform-darwin.cmake](cmake/platform/platform-darwin.cmake)
- [cmake/xcode_generator_helper.cmake](cmake/xcode_generator_helper.cmake)
- [source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c](source/Backend/KernelMode/ExecMemory/clear-cache-tool-all.c)
- [source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/KernelMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc](source/Backend/KernelMode/PlatformUtil/Darwin/ProcessRuntimeUtility.cc)
- [source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc](source/Backend/KernelMode/UnifiedInterface/platform-darwin.cc)

</details>



## Purpose and Scope

This document details the cross-platform capabilities of the Dobby framework, describing the supported operating systems, architectures, and platform-specific implementations. This page provides an overview of how Dobby achieves its multi-platform design goals and explains the underlying mechanisms that enable consistent function hooking across diverse environments. For specific implementation details of individual platforms, see [Darwin (macOS/iOS) Support](#9.1) and [Android/Linux Support](#9.2).

## Supported Platforms and Architectures

Dobby has been designed from the ground up to work across multiple platforms and processor architectures, providing a unified API for runtime code manipulation regardless of the underlying system.

### Operating Systems

Dobby currently supports the following operating systems:

| Operating System | Support Level | Notes |
|------------------|--------------|-------|
| Darwin (macOS/iOS) | Full | Includes support for both user mode and kernel mode |
| Android | Full | User mode only |
| Linux | Full | User mode only |
| Windows | Basic | Limited feature set compared to other platforms |

### CPU Architectures

| Architecture | 32-bit | 64-bit | Notes |
|--------------|--------|--------|-------|
| ARM | ✓ | ✓ (ARM64) | ARM64 has enhanced feature support |
| x86 | ✓ | ✓ (x86_64) | Full support on all platforms |
| PowerPC | - | Limited | Not fully supported, limited functionality |

### Compiler Support

Dobby is compatible with the following compilers:

- Clang/AppleClang
- GCC
- MSVC (for Windows builds)

Sources: [cmake/build_environment_check.cmake:10-21]()

## Platform Detection System

Dobby implements a robust platform detection system during the build process to automatically configure platform-specific components and optimizations.

### Platform Detection Flow

```mermaid
flowchart TD
    A["Build Process Start"] --> B["Compiler Detection"]
    B --> C{"Compiler Type?"}
    C -->|"Clang/AppleClang"| D["Set COMPILER.Clang=1"]
    C -->|"GCC"| E["Set COMPILER.Gcc=1"]
    C -->|"MSVC"| F["Set COMPILER.MSVC=1"]
    
    D --> G["Processor Architecture Detection"]
    E --> G
    F --> G
    
    G --> H{"Architecture Type?"}
    H -->|"x86_64/AMD64"| I["Set PROCESSOR.X86_64=1"]
    H -->|"i686/i386/x86"| J["Set PROCESSOR.X86=1"]
    H -->|"arm64/aarch64"| K["Set PROCESSOR.AARCH64=1"]
    H -->|"arm"| L["Set PROCESSOR.ARM=1"]
    
    I --> M["Operating System Detection"]
    J --> M
    K --> M
    L --> M
    
    M --> N{"System Type?"}
    N -->|"Android"| O["Set SYSTEM.Android=1"]
    N -->|"Windows"| P["Set SYSTEM.Windows=1"]
    N -->|"Linux"| Q["Set SYSTEM.Linux=1"]
    N -->|"iOS"| R["Set SYSTEM.iOS=1 & SYSTEM.Darwin=1"]
    N -->|"macOS"| S["Set SYSTEM.macOS=1 & SYSTEM.Darwin=1"]
    N -->|"Darwin"| T{"Processor?"}
    
    T -->|"ARM/ARM64"| U["Set SYSTEM.iOS=1 & SYSTEM.Silicon=1"]
    T -->|"x86/x86_64"| V["Set SYSTEM.macOS=1"]
    
    U --> W["Configure Platform-Specific Components"]
    V --> W
    O --> W
    P --> W
    Q --> W
    R --> W
    S --> W
```

Sources: [cmake/build_environment_check.cmake:11-83]()

## Platform-Specific Components

Dobby maintains separate implementations for platform-specific functionality while sharing common core components across all platforms.

### Component Organization by Platform

```mermaid
graph TD
    subgraph "Core Components"
        A["InterceptRouting"]
        B["InstructionRelocation"]
        C["TrampolineBridge"]
        D["MemoryAllocator"]
    end
    
    subgraph "Platform-Specific Components"
        E["Symbol Resolution"]
        F["Memory Protection"]
        G["Thread Management"]
        H["Executable Parsing"]
    end
    
    subgraph "Darwin Implementations"
        I["Mach-O Parser"]
        J["darwin-x64.cc"]
        K["darwin-arm64.cc"]
        L["KernelMode Support"]
    end
    
    subgraph "Linux/Android Implementations"
        M["ELF Parser"]
        N["linux-x64.cc"]
        O["linux-arm64.cc"]
    end
    
    subgraph "Windows Implementations"
        P["PE Parser"]
        Q["windows-x64.cc"]
    end
    
    A --> E
    B --> E
    E --> I
    E --> M
    E --> P
    
    F --> J
    F --> K
    F --> N
    F --> O
    F --> Q
    
    G --> J
    G --> K
    G --> N
    G --> O
    G --> Q
    
    H --> I
    H --> M
    H --> P
```

Sources: [cmake/platform/platform-darwin.cmake:1-30]()

## Darwin-Specific Support

Darwin platforms (macOS and iOS) receive extensive support in Dobby, including both user mode and kernel mode operation. The framework is packaged as a native macOS/iOS framework with proper versioning and identity settings.

### Darwin-Specific Features

- Framework-based packaging with versioning
- Support for both Intel and Apple Silicon architectures
- Kernel mode execution capabilities
- Special handling for the iOS/macOS dyld shared cache
- Several Darwin-specific plugins:
  - Dyld2HideLibrary
  - ObjcRuntimeHook
  - SupervisorCallMonitor (ARM64 only)

### Darwin Framework Configuration

```mermaid
graph LR
    A["DobbyX Framework"] --> B["Framework Version: A"]
    A --> C["Bundle ID: com.dobby.dobby"]
    A --> D["Version: 1.0.0"]
    A --> E["Compatibility Version: 1.0.0"]
    A --> F["Public Header: dobby.h"]
    A --> G["Code Sign Identity: Apple Development"]
    
    subgraph "Platform-Specific Plugins"
        H["Dyld2HideLibrary"]
        I["ObjcRuntimeHook"]
        J["SupervisorCallMonitor (ARM64)"]
    end
    
    A --> H
    A --> I
    A --> J
```

Sources: [cmake/platform/platform-darwin.cmake:4-29]()

## Android and Linux Support

Android and Linux platforms are supported through ELF binary format handlers and Linux-specific system calls.

### Key Android/Linux Components

- ELF symbol resolution
- Linux-specific memory protection
- Bionic and glibc compatibility
- ARM and x86 architecture support

## Windows Support

Windows support in Dobby includes PE executable format parsing and Windows-specific memory management calls.

## Cross-Platform Design Considerations

### Memory Management

Dobby's memory management system is designed to work across different platforms, handling variations in:

- Memory protection flags
- Page sizes
- Memory allocation mechanisms
- Virtual memory constraints

### Architecture-Specific Instruction Relocation

The instruction relocation system adapts to the specific requirements of each CPU architecture:

- ARM/ARM64: Handles PC-relative addressing, branch instructions
- x86/x64: Handles relative jumps, RIP-relative addressing
- Different instruction sizes and alignment requirements

### Platform Detection at Build Time

Dobby uses CMake to detect the host platform and configure the build appropriately:

1. Detects the compiler type (Clang, GCC, MSVC)
2. Identifies the target processor architecture
3. Determines the operating system
4. Sets appropriate compile-time definitions
5. Selects platform-specific source files for compilation

Sources: [cmake/build_environment_check.cmake:1-86](), [cmake/xcode_generator_helper.cmake:1-9]()

## Platform-Specific Limitations

While Dobby aims to provide consistent behavior across platforms, there are some platform-specific limitations:

| Platform | Limitation |
|----------|------------|
| Windows | Limited plugin support compared to Darwin |
| PowerPC | Limited/experimental support |
| Kernel Mode | Currently only supported on Darwin platforms |
| ARM32 | Some advanced hooking features may be limited |

## Building for Different Platforms

Dobby's build system automatically detects the target platform and configures the build accordingly. For cross-compilation, specific CMake variables can be set to override the automatic detection.

For more detailed information about building for specific platforms, see [Building and Integration](#10).

---

