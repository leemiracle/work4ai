<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 9 Supporting Utilities · fetched 2026-11-16 -->

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/Helpers.cpp](QuickAsm/Helpers.cpp)
- [x64Types/dllmain.cpp](x64Types/dllmain.cpp)
- [x64Types/x64Types.vcxproj](x64Types/x64Types.vcxproj)
- [x64Types/x64Types.vcxproj.filters](x64Types/x64Types.vcxproj.filters)

</details>



This document covers the utility functions, helper classes, and supporting type definitions that provide common functionality across the QuickAsm application. These utilities include file operations, CPU state formatting, and x86/x64 architecture type definitions.

For information about the main application framework, see [Core Application Framework](#4). For details about CPU emulation and register management, see [Emulation and Debugging](#6).

## Overview

The supporting utilities in QuickAsm consist of two main components:

1. **Helpers** - A collection of static utility functions for file operations, register formatting, and CPU state display
2. **x64Types** - A separate DLL providing x86/x64 architecture type definitions and constants

These utilities are designed to be shared across multiple components of the application, providing consistent functionality for common operations.

## Helpers Utility Functions

The `Helpers` class provides static utility functions used throughout the QuickAsm application. These functions handle file operations, register type conversions, and CPU state formatting.

### File Operations

The Helpers class provides fundamental file system operations:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `GetTempFilePath()` | Creates a temporary file path | `std::wstring` |
| `ReadFileContents()` | Reads entire file into memory | `std::vector<BYTE>` |

The `GetTempFilePath()` function [QuickAsm/Helpers.cpp:5-10]() uses Windows API calls to generate unique temporary file names, while `ReadFileContents()` [QuickAsm/Helpers.cpp:12-22]() provides a simple interface for loading binary file data.

### Register and CPU State Formatting

The Helpers class provides string conversion functions for displaying CPU state information:

| Function | Purpose | Input Type |
|----------|---------|------------|
| `RegisterTypeToString()` | Converts register type enum to display string | `RegisterType` |
| `CPUFlagsToString()` | Formats CPU flags register for display | `uint32_t` |
| `CR0ToString()` | Formats CR0 control register bits | `uint64_t` |

The `RegisterTypeToString()` function [QuickAsm/Helpers.cpp:24-43]() maps register type enumerations to human-readable strings like "General", "Segment", "SSE", etc. The `CPUFlagsToString()` function [QuickAsm/Helpers.cpp:45-72]() decodes individual flag bits (Carry, Parity, Zero, Sign, etc.) and the IOPL field into a readable format.

Sources: [QuickAsm/Helpers.cpp:1-98]()

## x64Types Architecture Definitions

The x64Types project is a separate DLL that provides architecture-specific type definitions and constants for x86/x64 processors. This DLL is configured as a data-only library with no entry point.

### Project Configuration

The x64Types DLL uses the following key configuration settings:

- **Configuration Type**: DynamicLibrary [x64Types/x64Types.vcxproj:30]()
- **No Entry Point**: true [x64Types/x64Types.vcxproj:87]()
- **Character Set**: Unicode [x64Types/x64Types.vcxproj:33]()

This configuration creates a DLL that primarily serves as a container for type definitions and constants rather than executable code.

### Architecture Integration

```mermaid
graph TB
    subgraph "Supporting Utilities"
        Helpers["Helpers Class<br/>Static Utility Functions"]
        x64TypesDLL["x64Types.dll<br/>Architecture Definitions"]
        x64TypesHeader["x64Types.h<br/>Type Definitions"]
    end
    
    subgraph "Core Components"
        MainFrame["MainFrame<br/>Central Orchestrator"]
        UnicornEngine["UnicornEngine<br/>CPU Emulator"]
        RegisterInfo["RegisterInfo<br/>Register Display"]
    end
    
    subgraph "Utility Functions"
        GetTempFilePath["GetTempFilePath()<br/>Temporary File Creation"]
        ReadFileContents["ReadFileContents()<br/>File Reading"]
        RegisterTypeToString["RegisterTypeToString()<br/>Type Formatting"]
        CPUFlagsToString["CPUFlagsToString()<br/>Flag Formatting"]
        CR0ToString["CR0ToString()<br/>Control Register Formatting"]
    end
    
    MainFrame --> Helpers
    UnicornEngine --> x64TypesDLL
    RegisterInfo --> x64TypesDLL
    
    Helpers --> GetTempFilePath
    Helpers --> ReadFileContents
    Helpers --> RegisterTypeToString
    Helpers --> CPUFlagsToString
    Helpers --> CR0ToString
    
    x64TypesHeader --> x64TypesDLL
```

Sources: [QuickAsm/Helpers.cpp:1-98](), [x64Types/x64Types.vcxproj:1-165]()

## Data Flow and Usage Patterns

The supporting utilities follow a consistent pattern of providing shared functionality to higher-level components:

```mermaid
flowchart TD
    subgraph "Application Components"
        MainFrame["MainFrame"]
        UnicornEngine["UnicornEngine"]
        RegisterInfo["RegisterInfo"]
        AssemblerBase["AssemblerBase"]
    end
    
    subgraph "Utility Operations"
        FileOps["File Operations<br/>GetTempFilePath()<br/>ReadFileContents()"]
        RegisterFormatting["Register Formatting<br/>RegisterTypeToString()<br/>CPUFlagsToString()<br/>CR0ToString()"]
        ArchTypes["Architecture Types<br/>RegisterType<br/>CPU Constants"]
    end
    
    MainFrame --> FileOps
    MainFrame --> RegisterFormatting
    
    UnicornEngine --> ArchTypes
    UnicornEngine --> RegisterFormatting
    
    RegisterInfo --> ArchTypes
    RegisterInfo --> RegisterFormatting
    
    AssemblerBase --> FileOps
    
    FileOps --> TempFiles["Temporary Files<br/>Assembly Output"]
    RegisterFormatting --> DisplayStrings["Human-Readable<br/>CPU State"]
    ArchTypes --> TypeSafety["Type-Safe<br/>Architecture Abstraction"]
```

Sources: [QuickAsm/Helpers.cpp:3](), [QuickAsm/Helpers.cpp:24-97]()

## Function Reference

### File Utility Functions

| Function Signature | Description |
|-------------------|-------------|
| `std::wstring GetTempFilePath(PCWSTR name)` | Generates unique temporary file path using Windows API |
| `std::vector<BYTE> ReadFileContents(PCWSTR path)` | Reads entire file contents into byte vector |

### Formatting Functions

| Function Signature | Description |
|-------------------|-------------|
| `PCWSTR RegisterTypeToString(RegisterType type)` | Maps register type enum to display string |
| `wxString CPUFlagsToString(uint32_t value)` | Decodes CPU flags register into readable format |
| `wxString CR0ToString(uint64_t value)` | Formats CR0 control register bits |

### Register Type Mappings

The `RegisterTypeToString()` function supports the following register categories:

- **General**: General-purpose registers (EAX, EBX, etc.)
- **Segment**: Segment registers (CS, DS, ES, etc.)
- **Special**: Special-purpose registers
- **Float**: Floating-point registers
- **SSE**: SSE/AVX registers
- **Control**: Control registers (CR0, CR3, etc.)
- **Descriptor**: Descriptor table registers

Sources: [QuickAsm/Helpers.cpp:24-43]()

## Build Integration

The supporting utilities are integrated into the build system as follows:

- **Helpers**: Compiled directly into the main QuickAsm application
- **x64Types**: Built as a separate DLL and linked at runtime

The x64Types project is configured with precompiled headers [x64Types/x64Types.vcxproj:79]() and uses the Visual Studio 2022 toolset [x64Types/x64Types.vcxproj:32]() for consistency with the main application.

Sources: [x64Types/x64Types.vcxproj:1-165](), [x64Types/x64Types.vcxproj.filters:1-33]()