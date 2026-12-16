<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 2 Getting Started with Blast SDK · fetched 2026-11-12 -->

# Getting Started with Blast SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/README.md
- blast/build.bat
- blast/build.sh

</details>



This page provides essential information for developers to begin building and developing with the Blast SDK. It covers the prerequisites, build process, and development environment setup required to compile the SDK from source and start integration work.

For detailed build instructions, see [Building Blast SDK](#2.1). For configuring code formatters and editor settings, see [Development Environment Setup](#2.2). For understanding the Packman dependency system, see [Dependency Management](#2.3). For architectural concepts and SDK usage, see [Blast SDK Architecture](#3).

## Overview

The Blast SDK is a destruction simulation library organized into three architectural layers:
- **Blast Core**: Low-level API for destruction simulation
- **BlastTk**: High-level toolkit with object-oriented wrappers
- **BlastExt**: Extension libraries for authoring, serialization, and utilities

The SDK uses a script-based build system that automatically manages dependencies through Packman and produces platform-specific binaries for both debug and release configurations.

## Quick Start Workflow

```mermaid
graph LR
    subgraph "Initial Setup"
        Clone["Clone Repository"]
        LinuxSetup["Run setup.sh<br/>(Linux only)"]
    end
    
    subgraph "Build Process"
        RunBuild["Execute build.bat<br/>or build.sh"]
        RepoScript["repo.sh invoked"]
        DepManage["Packman resolves<br/>dependencies"]
        Compile["Compilation"]
    end
    
    subgraph "Output"
        DebugBuild["_build/{platform}/debug/blast-sdk"]
        ReleaseBuild["_build/{platform}/release/blast-sdk"]
    end
    
    subgraph "Development"
        CodeFormat["Configure code<br/>formatters"]
        IDESetup["Setup IDE/Editor"]
        StartDev["Begin Development"]
    end
    
    Clone --> LinuxSetup
    LinuxSetup --> RunBuild
    Clone --> RunBuild
    RunBuild --> RepoScript
    RepoScript --> DepManage
    DepManage --> Compile
    Compile --> DebugBuild
    Compile --> ReleaseBuild
    ReleaseBuild --> CodeFormat
    DebugBuild --> CodeFormat
    CodeFormat --> IDESetup
    IDESetup --> StartDev
```

**Sources**: [blast/README.md:5-14](), [blast/build.bat:1-3](), [blast/build.sh:1-5]()

## Build Entry Points

The Blast SDK provides platform-specific build scripts that serve as the primary entry points for compilation:

| Platform | Script | Location | Purpose |
|----------|--------|----------|---------|
| Windows | `build.bat` | [blast/build.bat]() | Invokes `repo` script with build command |
| Linux | `build.sh` | [blast/build.sh]() | Sources `repo.sh` with build command |

Both scripts delegate to the central `repo` or `repo.sh` script which orchestrates the complete build process including dependency resolution, configuration, and compilation.

```mermaid
graph TD
    subgraph "Windows Build Flow"
        BuildBat["build.bat"]
        RepoCmd["repo command"]
    end
    
    subgraph "Linux Build Flow"
        BuildSh["build.sh"]
        RepoSh["repo.sh script"]
    end
    
    subgraph "Central Build Orchestration"
        RepoScript["repo.sh build"]
        PackmanResolve["Dependency Resolution"]
        PremakeGen["Premake Generation"]
        CompileStep["Native Compilation"]
    end
    
    subgraph "Dependency Files"
        HostDeps["host-deps.packman.xml"]
        RepoDeps["repo-deps.packman.xml"]
        TargetDeps["target-deps.packman.xml"]
    end
    
    BuildBat --> RepoCmd
    RepoCmd --> RepoScript
    BuildSh --> RepoSh
    RepoSh --> RepoScript
    
    RepoScript --> PackmanResolve
    PackmanResolve --> HostDeps
    PackmanResolve --> RepoDeps
    PackmanResolve --> TargetDeps
    PackmanResolve --> PremakeGen
    PremakeGen --> CompileStep
```

**Sources**: [blast/build.bat:1-3](), [blast/build.sh:1-5](), [blast/README.md:5-14]()

## Build Output Structure

After successful compilation, the SDK binaries and headers are organized in a structured output directory:

```mermaid
graph TD
    subgraph "Build Root"
        BuildRoot["_build/"]
    end
    
    subgraph "Platform Directories"
        WindowsDir["windows-x86_64/"]
        LinuxDir["linux-x86_64/"]
    end
    
    subgraph "Configuration Directories"
        WinRelease["release/blast-sdk/"]
        WinDebug["debug/blast-sdk/"]
        LinuxRelease["release/blast-sdk/"]
        LinuxDebug["debug/blast-sdk/"]
    end
    
    subgraph "SDK Contents"
        Includes["include/<br/>Public headers"]
        Binaries["bin/<br/>Libraries and executables"]
        Docs["docs/<br/>Generated documentation"]
    end
    
    BuildRoot --> WindowsDir
    BuildRoot --> LinuxDir
    
    WindowsDir --> WinRelease
    WindowsDir --> WinDebug
    LinuxDir --> LinuxRelease
    LinuxDir --> LinuxDebug
    
    WinRelease --> Includes
    WinRelease --> Binaries
    WinRelease --> Docs
```

**Output Paths**:

| Platform | Configuration | Path |
|----------|---------------|------|
| Windows | Release | `_build/windows-x86_64/release/blast-sdk` |
| Windows | Debug | `_build/windows-x86_64/debug/blast-sdk` |
| Linux | Release | `_build/linux-x86_64/release/blast-sdk` |
| Linux | Debug | `_build/linux-x86_64/debug/blast-sdk` |

**Sources**: [blast/README.md:9-14]()

## Prerequisites Summary

The Blast SDK requires specific tools and dependencies for successful compilation:

### Host Dependencies
- **Compilers**: MSVC 2017 (Windows), GCC/Clang (Linux)
- **Build Tool**: Premake 5.0.9
- **SDK**: Windows SDK (Windows only)

### Target Dependencies
- **Python**: Versions 2.7, 3.6, or 3.7 (for tooling)
- **Testing**: Google Test framework
- **Documentation**: Doxygen (for API docs generation)
- **Math Libraries**: Boost Multiprecision

All dependencies are automatically managed by the Packman system during the build process. For detailed dependency information, see [Dependency Management](#2.3).

**Sources**: [blast/README.md:5-14]()

## Platform-Specific Build Commands

### Windows Build Process

```mermaid
graph LR
    subgraph "Windows Command"
        Cmd["Command Prompt"]
        RunBat["build.bat"]
    end
    
    subgraph "Execution"
        CallRepo["call repo build"]
        PackmanWin["Packman downloads<br/>MSVC, Windows SDK"]
        PremakeWin["Premake generates<br/>Visual Studio solution"]
        MSBuild["MSBuild compilation"]
    end
    
    subgraph "Output"
        WinOut["_build/windows-x86_64/<br/>{release|debug}/blast-sdk"]
    end
    
    Cmd --> RunBat
    RunBat --> CallRepo
    CallRepo --> PackmanWin
    PackmanWin --> PremakeWin
    PremakeWin --> MSBuild
    MSBuild --> WinOut
```

**Command**: `build.bat` [blast/build.bat:2]()

No additional parameters required. The script automatically detects the system architecture and builds both debug and release configurations.

**Sources**: [blast/README.md:7-9](), [blast/build.bat:1-3]()

### Linux Build Process

```mermaid
graph LR
    subgraph "Linux Shell"
        Shell["Terminal"]
        Setup["setup.sh<br/>(first time only)"]
        RunSh["build.sh"]
    end
    
    subgraph "Execution"
        SourceRepo["source repo.sh build"]
        PackmanLinux["Packman downloads<br/>GCC/Clang, tools"]
        PremakeLinux["Premake generates<br/>Makefiles"]
        Make["Make compilation"]
    end
    
    subgraph "Output"
        LinuxOut["_build/linux-x86_64/<br/>{release|debug}/blast-sdk"]
    end
    
    Shell --> Setup
    Setup --> RunSh
    RunSh --> SourceRepo
    SourceRepo --> PackmanLinux
    PackmanLinux --> PremakeLinux
    PremakeLinux --> Make
    Make --> LinuxOut
```

**Commands**:
1. Initial setup (first time only): `./setup.sh` [blast/README.md:12]()
2. Build: `./build.sh` [blast/README.md:13]()

The setup script initializes the repository environment. Subsequent builds only require executing `build.sh`.

**Sources**: [blast/README.md:11-14](), [blast/build.sh:1-5]()

## Development Workflow

After building the SDK, developers typically follow this workflow:

| Stage | Action | Details |
|-------|--------|---------|
| 1. Build | Execute build script | Generates SDK binaries and headers |
| 2. Configure | Setup code formatters | Install `clang-format` and `flake8` |
| 3. Integrate | Link against SDK | Use headers from `blast-sdk/include`, link against `blast-sdk/bin` |
| 4. Develop | Write application code | Use Blast Core, BlastTk, or BlastExt APIs |
| 5. Format | Run formatting scripts | Execute `format_code.bat` or `format_code.sh` |
| 6. Test | Build and validate | Ensure code follows contribution standards |

For code formatting standards and tool configuration, see [Development Environment Setup](#2.2).

## Next Steps

After successfully building the Blast SDK:

1. **Understand Architecture**: Review [Blast SDK Architecture](#3) to learn about the three-tier design and core concepts like `NvBlastAsset`, `NvBlastFamily`, and `NvBlastActor`.

2. **Create Assets**: Explore [Asset Authoring](#4) to learn how to create destructible assets using the authoring tools and fracture methods.

3. **Use Extensions**: Review [Blast Extensions API](#5) for detailed documentation on `NvBlastExtAuthoring`, `NvBlastExtSerialization`, and other extension libraries.

4. **Online Documentation**: Access the complete API reference at the [Blast SDK Documentation](https://nvidia-omniverse.github.io/PhysX/blast/index.html). [blast/README.md:3]()

**Sources**: [blast/README.md:1-15]()

---

