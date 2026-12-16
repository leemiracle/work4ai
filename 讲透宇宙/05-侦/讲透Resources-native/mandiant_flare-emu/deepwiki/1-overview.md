<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flare_emu.py](flare_emu.py)

</details>



This document provides an overview of the flare-emu framework, its purpose as a binary emulation library for malware analysis and reverse engineering, and its high-level architecture and capabilities. For detailed information about specific components, see the Core Framework ([#2](#2)), Analysis Framework Integration ([#3](#3)), Hook System ([#4](#4)), and Testing Framework ([#5](#5)) sections.

## Purpose and Scope

flare-emu is a binary emulation framework that combines the Unicorn CPU emulator engine with binary analysis tools such as IDA Pro, Radare2, and Rizin. It provides a high-level Python interface for emulating code from binaries across multiple architectures, with built-in support for common runtime functions and flexible hooking capabilities.

The framework is designed to handle the complexity of setting up robust emulation environments, allowing analysts to focus on solving code analysis problems rather than emulation infrastructure. It supports x86, x86_64, ARM, and ARM64 architectures across PE, ELF, and Mach-O file formats.

## System Architecture

The following diagram shows the high-level architecture of flare-emu and how its major components interact:

**Core System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        EH["EmuHelper"]
        APIs["Emulation APIs<br/>emulateRange<br/>iterate<br/>iterateAllPaths<br/>emulateBytes<br/>emulateFrom"]
    end
    
    subgraph "Analysis Framework Layer"
        AH["AnalysisHelper<br/>(Abstract Base)"]
        IDA["IdaProAnalysisHelper"]
        R2["Radare2AnalysisHelper"] 
        RZ["RizinAnalysisHelper"]
    end
    
    subgraph "Emulation Engine Layer"
        UC["Unicorn Engine"]
        HOOKS["Hook System<br/>flare_emu_hooks"]
        MEM["Memory Management"]
    end
    
    subgraph "External Tools"
        IDAP["IDA Pro"]
        RAD["Radare2/r2pipe"]
        RIZ["Rizin/rzpipe"]
    end
    
    EH --> APIs
    EH --> AH
    AH <|-- IDA
    AH <|-- R2
    AH <|-- RZ
    
    IDA --> IDAP
    R2 --> RAD
    RZ --> RIZ
    
    EH --> UC
    EH --> HOOKS
    EH --> MEM
    
    APIs --> UC
```

Sources: [flare_emu.py:1-50](), [flare_emu.py:234-300](), [README.md:1-30]()

## Core Components

The framework consists of several key components that work together to provide emulation capabilities:

**Component Relationship Diagram**

```mermaid
graph TD
    subgraph "flare_emu.py"
        EmuHelper["EmuHelper<br/>Main interface class<br/>Lines 234-2970"]
        AnalysisHelper["AnalysisHelper<br/>Abstract base class<br/>Lines 49-232"]
    end
    
    subgraph "Analysis Framework Implementations"
        IdaProAnalysisHelper["IdaProAnalysisHelper<br/>flare_emu_ida.py"]
        Radare2AnalysisHelper["Radare2AnalysisHelper<br/>flare_emu_radare.py"]
        RizinAnalysisHelper["RizinAnalysisHelper<br/>flare_emu_rizin.py"]
    end
    
    subgraph "Hook Infrastructure"
        flare_emu_hooks["flare_emu_hooks.py<br/>Built-in API hooks"]
        apiHooks["apiHooks dictionary<br/>Lines 1352-1454"]
    end
    
    subgraph "Unicorn Integration"
        uc["Unicorn Engine Instance<br/>self.uc"]
        regs["Register Mappings<br/>self.regs"]
        allocMap["Memory Allocation Map<br/>self.allocMap"]
    end
    
    EmuHelper --> AnalysisHelper
    AnalysisHelper <|-- IdaProAnalysisHelper
    AnalysisHelper <|-- Radare2AnalysisHelper
    AnalysisHelper <|-- RizinAnalysisHelper
    
    EmuHelper --> apiHooks
    apiHooks --> flare_emu_hooks
    
    EmuHelper --> uc
    EmuHelper --> regs
    EmuHelper --> allocMap
```

Sources: [flare_emu.py:234-300](), [flare_emu.py:49-232](), [flare_emu.py:1352-1454]()

## Supported Architectures and File Formats

flare-emu supports multiple processor architectures and file formats through its initialization system:

| Architecture | Bitness | File Formats | Register Mappings |
|--------------|---------|--------------|-------------------|
| x86 | 32-bit | PE, ELF, Mach-O | EAX, EBX, ECX, EDX, etc. |
| x86_64 | 64-bit | PE, ELF, Mach-O | RAX, RBX, RCX, RDX, R8-R15, etc. |
| ARM | 32-bit | PE, ELF, Mach-O | R0-R15, SP, PC, LR |
| ARM64 | 64-bit | PE, ELF, Mach-O | X0-X30, SP, PC, W0-W30 |

The architecture detection and initialization occurs in the `initEmuHelper` method which configures:
- Unicorn engine architecture and mode constants
- Register name mappings to Unicorn register constants
- Calling convention argument register assignments
- Pointer size and struct format strings

Sources: [flare_emu.py:1047-1464]()

## Emulation APIs

flare-emu provides five primary emulation interfaces, each designed for specific use cases:

**Emulation API Overview**

```mermaid
graph LR
    subgraph "EmuHelper APIs"
        emulateRange["emulateRange()<br/>Function/range emulation<br/>Lines 334-365"]
        iterate["iterate()<br/>Targeted path emulation<br/>Lines 404-508"]
        iterateAllPaths["iterateAllPaths()<br/>Complete path coverage<br/>Lines 533-607"]
        emulateBytes["emulateBytes()<br/>Raw shellcode emulation<br/>Lines 612-640"]
        emulateFrom["emulateFrom()<br/>Open-ended emulation<br/>Lines 674-702"]
    end
    
    subgraph "Use Cases"
        function_analysis["Function Analysis"]
        string_decryption["String Decryption"]
        path_exploration["Path Exploration"]
        shellcode_analysis["Shellcode Analysis"]
        dynamic_discovery["Dynamic Code Discovery"]
    end
    
    emulateRange --> function_analysis
    iterate --> string_decryption
    iterateAllPaths --> path_exploration
    emulateBytes --> shellcode_analysis
    emulateFrom --> dynamic_discovery
```

Sources: [flare_emu.py:334-365](), [flare_emu.py:404-508](), [flare_emu.py:533-607](), [flare_emu.py:612-640](), [flare_emu.py:674-702]()

### Key API Features

Each emulation API supports common parameters for customization:

- **Hook Functions**: `instructionHook`, `callHook`, `memAccessHook` for monitoring execution
- **Context Setup**: `registers` and `stack` dictionaries for initial state configuration  
- **API Emulation**: `hookApis` flag enables built-in runtime function emulation
- **Control Flow**: `skipCalls` and `strict` flags control call handling and branch validation
- **User Data**: `hookData` dictionary for persistent user-defined data across hooks

## Analysis Framework Integration

flare-emu integrates with multiple binary analysis frameworks through the `AnalysisHelper` abstract base class. This provides a unified interface regardless of the underlying analysis tool:

**Analysis Framework Abstraction**

```mermaid
graph TB
    subgraph "Abstract Interface"
        ah_methods["AnalysisHelper Methods<br/>getFuncStart()<br/>getFuncEnd()<br/>getBytes()<br/>getDisasmLine()<br/>getSegments()<br/>etc."]
    end
    
    subgraph "IDA Pro Implementation"
        ida_impl["IdaProAnalysisHelper<br/>Uses IDA APIs directly<br/>idaapi, idc modules"]
    end
    
    subgraph "Radare2 Implementation"  
        r2_impl["Radare2AnalysisHelper<br/>Uses r2pipe<br/>JSON command interface"]
    end
    
    subgraph "Rizin Implementation"
        rz_impl["RizinAnalysisHelper<br/>Uses rzpipe<br/>JSON command interface"]
    end
    
    ah_methods --> ida_impl
    ah_methods --> r2_impl  
    ah_methods --> rz_impl
```

Sources: [flare_emu.py:49-232](), [README.md:20-30]()

The framework automatically detects which analysis tool to use based on the constructor parameters:
- No `samplePath`: Uses IDA Pro integration
- `samplePath` provided: Uses Radare2 integration  
- `samplePath` + `isRizin=True`: Uses Rizin integration

This abstraction allows the same emulation scripts to work across different analysis environments with minimal modifications.

---

