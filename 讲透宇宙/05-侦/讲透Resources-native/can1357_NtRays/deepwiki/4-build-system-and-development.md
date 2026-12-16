<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/NtRays · page 4 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [NtRays.vcxproj](NtRays.vcxproj)

</details>



This document covers the build system configuration, development environment setup, and project structure for NtRays. It explains how the cross-platform build system works, the SDK dependencies required, and the integration with external components. For detailed information about specific subsystems, see [Cross-Platform Build with CMake](#4.1), [Visual Studio Development Environment](#4.2), [Project Dependencies](#4.3), and [Development Workflow and Configuration](#4.4).

## Build System Architecture

NtRays uses a dual build system approach supporting both CMake for cross-platform development and Visual Studio for Windows-focused development. The build system manages SDK dependencies, external libraries, and produces platform-specific shared libraries that integrate with IDA Pro.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration Files"
        A["CMakeLists.txt"]
        B["NtRays.vcxproj"]
        C["NtRays.sln"]
        D["config.cmake"]
    end
    
    subgraph "SDK Dependencies"
        E["IDA_SDK_DIR"]
        F["HEXRAYS_SDK_DIR"]
        G["IDA_PATH"]
    end
    
    subgraph "External Dependencies"
        H["HexSuite"]
        I["linux-pe"]
    end
    
    subgraph "Source Files"
        J["plugin.cpp"]
        K["nt_syscalls.cpp"]
        L["nt_syscalls.hpp"]
        M["nt_syscalls.inc"]
    end
    
    subgraph "Build Outputs"
        N["NtRays64.dll"]
        O["NtRays64.so"]
        P["NtRays64.dylib"]
    end
    
    A --> E
    A --> F
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    A --> N
    A --> O
    A --> P
    B --> N
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

**Build System Integration Flow**

Sources: [CMakeLists.txt:1-127](), [NtRays.vcxproj:1-91]()

### Cross-Platform Build Configuration

The CMake configuration supports multiple platforms with platform-specific library linking and output formats. The build system automatically detects the target platform and configures appropriate compiler flags and library paths.

```mermaid
graph LR
    subgraph "Platform Detection"
        A["CMAKE_SYSTEM_PROCESSOR"]
        B["UNIX/WIN32/APPLE"]
    end
    
    subgraph "Windows Build"
        C["MSVC Compiler"]
        D["ida.lib"]
        E["pro.lib"]
        F["NtRays64.dll"]
    end
    
    subgraph "Linux Build"
        G["GCC Compiler"]
        H["libida64.so"]
        I["pro.a"]
        J["NtRays64.so"]
    end
    
    subgraph "macOS Build"
        K["Clang Compiler"]
        L["ida/idalib"]
        M["arm64/x86_64"]
        N["NtRays64.dylib"]
    end
    
    A --> M
    B --> C
    B --> G
    B --> K
    
    C --> D
    C --> E
    C --> F
    
    G --> H
    G --> I
    G --> J
    
    K --> L
    K --> N
    M --> L
```

**Platform-Specific Build Targets**

Sources: [CMakeLists.txt:37-48](), [CMakeLists.txt:51-119]()

## SDK Integration and Dependencies

The build system requires two primary SDK dependencies that must be configured through environment variables or CMake configuration. These SDKs provide the core APIs for IDA Pro plugin development and Hex-Rays decompiler integration.

| SDK Component | Environment Variable | Purpose | Validation |
|---------------|---------------------|---------|------------|
| IDA SDK | `IDA_SDK_DIR` | Core IDA Pro plugin APIs | Checks for `ida.hpp` |
| Hex-Rays SDK | `HEXRAYS_SDK_DIR` | Decompiler microcode APIs | Checks for `hexrays.hpp` |
| IDA Installation | `IDA_PATH` | Plugin deployment target | Used in post-build copy |

### SDK Validation and Library Linking

```mermaid
graph TD
    subgraph "SDK Validation"
        A["cmake_minimum_required"]
        B["IDA_SDK_DIR Check"]
        C["HEXRAYS_SDK_DIR Check"]
        D["ida.hpp Verification"]
        E["hexrays.hpp Verification"]
    end
    
    subgraph "Include Path Configuration"
        F["HexSuite Include"]
        G["IDA SDK Include"]
        H["Hex-Rays SDK Include"]
        I["linux-pe Include"]
    end
    
    subgraph "Library Linking Strategy"
        J["Platform Detection"]
        K["Library Path Resolution"]
        L["Static/Dynamic Linking"]
        M["RPATH Configuration"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    
    D --> G
    E --> H
    
    G --> J
    H --> J
    F --> J
    I --> J
    
    J --> K
    K --> L
    K --> M
```

**SDK Integration Architecture**

Sources: [CMakeLists.txt:7-22](), [CMakeLists.txt:50-119]()

## Compiler Configuration and Build Flags

The build system applies specific compiler configurations to ensure compatibility with IDA Pro's plugin architecture and suppress warnings from third-party headers.

### Compiler Settings Matrix

| Platform | Compiler | Standard | Runtime | Warnings | Optimization |
|----------|----------|----------|---------|----------|--------------|
| Windows | MSVC v143 | C++Latest | MultiThreaded | Disabled (/W0) | Whole Program |
| Linux | GCC | C++20 | Default | Disabled (-w) | Release |
| macOS | Clang | C++20 | Default | Disabled (-w) | Release |

### Visual Studio Specific Configuration

The Visual Studio project uses advanced optimization settings and specific calling conventions required for IDA Pro plugin compatibility:

```mermaid
graph LR
    subgraph "MSVC Configuration"
        A["LanguageStandard stdcpplatest"]
        B["RuntimeLibrary MultiThreaded"]
        C["CallingConvention StdCall"]
        D["BufferSecurityCheck false"]
        E["FloatingPointModel Fast"]
    end
    
    subgraph "Linker Settings"
        F["SubSystem Windows"]
        G["EnableCOMDATFolding true"]
        H["OptimizeReferences true"]
        I["EnableUAC false"]
    end
    
    subgraph "Post-Build Actions"
        J["Copy to IDA_PATH"]
        K["Plugin Auto-Install"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    
    I --> J
    J --> K
```

**Visual Studio Build Configuration**

Sources: [NtRays.vcxproj:42-71]()

## Project Structure and Source Organization

The project maintains a clean separation between core plugin logic, NT-specific functionality, and external dependencies through a well-defined source structure.

### Source File Organization

```mermaid
graph TB
    subgraph "Core Implementation"
        A["plugin.cpp"]
        B["nt_syscalls.cpp"]
        C["nt_syscalls.hpp"]
        D["nt_syscalls.inc"]
    end
    
    subgraph "External Dependencies"
        E["HexSuite/"]
        F["linux-pe/"]
    end
    
    subgraph "Build Configuration"
        G["CMakeLists.txt"]
        H["NtRays.vcxproj"]
        I["NtRays.sln"]
    end
    
    subgraph "Generated Artifacts"
        J["NtRays64.dll/so/dylib"]
        K["Release/ Directory"]
        L["Plugin Installation"]
    end
    
    A --> J
    B --> J
    C --> A
    C --> B
    D --> B
    
    E --> A
    F --> B
    
    G --> J
    H --> J
    
    J --> K
    K --> L
```

**Project File Dependencies**

Sources: [CMakeLists.txt:24-28](), [NtRays.vcxproj:73-87]()

## Build Outputs and Deployment

The build system produces platform-specific shared libraries with consistent naming conventions and handles automatic deployment to IDA Pro's plugin directory on Windows systems.

### Output File Naming Convention

- **Windows**: `NtRays64.dll`
- **Linux**: `NtRays64.so`  
- **macOS**: `NtRays64.dylib`

The CMake configuration handles platform-specific suffix assignment automatically, while the Visual Studio project includes post-build steps for automatic plugin installation.

Sources: [CMakeLists.txt:33-48](), [NtRays.vcxproj:69-71]()

---

