<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd.sln](pd.sln)
- [pd/pd.vcxproj](pd/pd.vcxproj)

</details>



This guide provides essential information for developers working on the Process Dump codebase. It covers the build system configuration, project structure, and development workflow. For information about using Process Dump as an end-user, see [Getting Started](#2).

## Build Environment Setup

Process Dump is a Windows application built using Visual Studio. The project supports both 32-bit and 64-bit builds to handle different target architectures.

### Required Tools

- Visual Studio 2019 or newer (with C++ development workload)
- Windows SDK 10.0 or newer
- Git for source control

### Solution Structure

The Process Dump solution consists of a single project that produces the `pd.exe` executable.

```mermaid
graph TD
    subgraph "Solution Structure"
        SOLUTION["pd.sln<br>Visual Studio Solution"]
        PROJECT["pd.vcxproj<br>Project File"]
        RESOURCE["pd.rc<br>Resource File"]
        CPP_FILES["C++ Source Files<br>(.cpp)"]
        HEADER_FILES["Header Files<br>(.h)"]
    end
    
    SOLUTION --> PROJECT
    PROJECT --> CPP_FILES
    PROJECT --> HEADER_FILES
    PROJECT --> RESOURCE
```

Sources: [pd.sln:1-37](), [pd/pd.vcxproj:1-298]()

## Build Configurations

Process Dump supports multiple build configurations to accommodate different development and deployment scenarios.

### Platform Configurations

The project includes configurations for both 32-bit (Win32) and 64-bit (x64) targets:

| Configuration | Platform | Description |
|---------------|----------|-------------|
| Debug | Win32 | 32-bit debug build with debugging symbols |
| Debug | x64 | 64-bit debug build with debugging symbols |
| Release | Win32 | 32-bit optimized build |
| Release | x64 | 64-bit optimized build |

Sources: [pd.sln:9-16](), [pd/pd.vcxproj:3-28]()

### Configuration Properties

Each configuration has specific properties that control the build process:

```mermaid
graph TD
    subgraph "Build Configuration Properties"
        CONFIG["Configuration"]
        CHAR_SET["Character Set<br>Unicode"]
        RUNTIME["Runtime Library"]
        OPTIMIZATION["Optimization Level"]
        DEBUG_INFO["Debug Information"]
        SUBSYSTEM["Subsystem<br>Console"]
    end
    
    CONFIG --> CHAR_SET
    CONFIG --> RUNTIME
    CONFIG --> OPTIMIZATION
    CONFIG --> DEBUG_INFO
    CONFIG --> SUBSYSTEM
    
    subgraph "Debug Configuration"
        DEBUG_RUNTIME["MultiThreadedDebugDLL"]
        DEBUG_OPT["Disabled"]
        DEBUG_INFO_FMT["Full"]
    end
    
    subgraph "Release Configuration"
        REL_RUNTIME["MultiThreaded"]
        REL_OPT["MaxSpeed"]
        REL_INFO_FMT["ProgramDatabase"]
    end
    
    RUNTIME --> DEBUG_RUNTIME
    RUNTIME --> REL_RUNTIME
    OPTIMIZATION --> DEBUG_OPT
    OPTIMIZATION --> REL_OPT
    DEBUG_INFO --> DEBUG_INFO_FMT
    DEBUG_INFO --> REL_INFO_FMT
```

Sources: [pd/pd.vcxproj:123-242]()

## Project Dependencies

Process Dump relies on several Windows system libraries:

| Library | Purpose |
|---------|---------|
| Shlwapi.lib | Shell lightweight utility functions |
| Kernel32.lib | Core Windows functionality |
| Psapi.lib | Process status API (64-bit builds only) |

Sources: [pd/pd.vcxproj:134-136](), [pd/pd.vcxproj:156-157](), [pd/pd.vcxproj:174-175](), [pd/pd.vcxproj:197-198](), [pd/pd.vcxproj:237-238]()

## Source Code Organization

The Process Dump codebase is organized into several logical components:

```mermaid
graph TD
    subgraph "Core Components"
        MAIN["pd.cpp<br>Main Entry Point"]
        DUMP["dump_process.cpp/.h<br>Process Memory Analysis"]
        PE_HEADER["pe_header.cpp/.h<br>PE File Analysis"]
        PE_HASH["pe_hash_database.cpp/.h<br>Clean File Detection"]
    end
    
    subgraph "Process Analysis"
        MODULE["module_list.cpp/.h<br>Module Enumeration"]
        EXPORT["export_list.cpp/.h<br>Function Exports"]
        PE_EXP["pe_exports.cpp/.h<br>PE Export Processing"]
        PE_IMP["pe_imports.cpp/.h<br>PE Import Processing"]
    end
    
    subgraph "Process Monitoring"
        CLOSE["close_watcher.cpp/.h<br>Process Termination Monitor"]
        TERM["terminate_monitor_hook.cpp/.h<br>Process Interception"]
    end
    
    subgraph "Utilities"
        HASH["hash.cpp/.h<br>Hashing Functions"]
        STREAM["stream_wrapper.h<br>Memory Access"]
        WORK["work_queue.h<br>Parallel Processing"]
        SIMPLE["simple.cpp/.h<br>Helper Functions"]
    end
    
    MAIN --> DUMP
    MAIN --> CLOSE
    
    DUMP --> PE_HEADER
    DUMP --> PE_HASH
    DUMP --> MODULE
    
    MODULE --> EXPORT
    PE_HEADER --> PE_EXP
    PE_HEADER --> PE_IMP
    
    CLOSE --> TERM
    
    PE_HASH --> HASH
    DUMP --> STREAM
    CLOSE --> WORK
```

Sources: [pd/pd.vcxproj:243-264](), [pd/pd.vcxproj:265-291]()

## Building Process Dump

### Building from Visual Studio

1. Open `pd.sln` in Visual Studio
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution (F7 or Build → Build Solution)

The output executable will be placed in:
- 32-bit builds: `$(SolutionDir)$(Platform)\$(Configuration)\pd.exe`
- 64-bit builds: `$(SolutionDir)$(Platform)\$(Configuration)\pd.exe`

### Building from Command Line

You can also build Process Dump using MSBuild from the command line:

```
msbuild pd.sln /p:Configuration=Release /p:Platform=x64
```

## Automated Builds

Process Dump uses GitHub Actions for continuous integration and deployment. For more information about the CI/CD system, see [CI/CD System](#3).

## Development Workflow

### Adding New Features

When adding new features to Process Dump:

1. Create a new branch from `main`
2. Implement the feature
3. Update any relevant documentation
4. Submit a pull request

### Code Style Guidelines

- Use consistent indentation (4 spaces)
- Follow existing naming conventions:
  - Classes and structures: `PascalCase`
  - Functions and methods: `snake_case`
  - Variables: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
- Use precompiled headers (`stdafx.h`) for common includes
- Add appropriate comments for complex logic

## Debugging Tips

### Debugging Process Dump

When debugging Process Dump, be aware that:

1. The application requires administrative privileges to access other processes
2. Debugging process monitoring features may require two instances of Visual Studio:
   - One running Process Dump
   - Another running a test application to be monitored

### Common Issues

- **Access Denied Errors**: Ensure Visual Studio is running as Administrator
- **Architecture Mismatch**: Use the 64-bit build (x64) to analyze 64-bit processes and 32-bit build (Win32) for 32-bit processes
- **Missing Dependencies**: Verify all required libraries are properly linked

## Contributing to Process Dump

Contributions to Process Dump are welcome. When contributing:

1. Follow the code style guidelines
2. Include appropriate tests for new functionality
3. Document any new features or changes
4. Ensure all existing tests pass

For more detailed information about specific components, see:
- [Core Application](#4) for main application logic
- [PE Analysis Engine](#5) for PE file analysis details
- [Advanced Process Monitoring](#6) for process monitoring capabilities

---

