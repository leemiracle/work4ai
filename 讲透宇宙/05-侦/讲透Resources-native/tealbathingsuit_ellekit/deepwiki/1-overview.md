<!-- source: DeepWiki mcp.deepwiki.com · repo tealbathingsuit/ellekit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ellekit.xcodeproj/project.pbxproj](ellekit.xcodeproj/project.pbxproj)
- [packaging/postinst](packaging/postinst)
- [packaging/postrm](packaging/postrm)

</details>



ElleKit is a comprehensive function hooking and tweak injection framework designed for iOS and macOS operating systems. It provides mechanisms to modify code at runtime by patching memory pages directly, enabling developers to add or modify functionality in existing software without altering the original source code.

This document provides a high-level overview of ElleKit's architecture, its core components, and its capabilities. For detailed information about the function hooking system, see [Function Hooking System](#2.1), and for the injection system, see [Injection System](#3).

## Purpose and Features

ElleKit serves as a foundation for implementing tweaks and modifications on iOS and macOS, particularly in jailbroken environments. Its primary features include:

- C function hooking with direct memory page patching
- Objective-C method swizzling and class pair hooking
- ARM64 instruction assembly and disassembly
- Compatibility with existing tweak frameworks via MobileSubstrate and libhooker APIs
- Process injection via launchd integration
- Support for both arm64 and arm64e architectures (with Pointer Authentication Code handling)

Sources: [README.md:4-9](), [README.md:41-58]()

## System Architecture

ElleKit's architecture consists of several interdependent subsystems that work together to provide function hooking and code injection capabilities.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "ElleKit Core"
        Hook["Hook System"]
        Assembler["ARM64 Assembler"]
        ExHandler["Exception Handler"]
        PAC["Pointer Authentication"]
        MachO["Mach-O Utilities"]
    end
    
    subgraph "Injection"
        Loader["Loader"]
        Injector["libinjector.dylib"]
        Pspawn["pspawn.dylib"]
        LaunchdHook["launchd Integration"]
    end
    
    subgraph "Compatibility"
        MSLib["MobileSubstrate API"]
        LHLib["libhooker API"]
        NativeAPI["Native ElleKit API"]
    end
    
    Hook --> Assembler
    Hook --> ExHandler
    Hook --> PAC
    Hook --> MachO
    
    Loader --> Pspawn
    Pspawn --> LaunchdHook
    LaunchdHook --> Injector
    Injector --> Hook
    
    MSLib --> Hook
    LHLib --> Hook
    NativeAPI --> Hook
```

Sources: [ellekit.xcodeproj/project.pbxproj:28-94](), [ellekit.xcodeproj/project.pbxproj:295-570]()

### Function Hooking Flow

The function hooking system uses different strategies based on the target function's characteristics:

```mermaid
flowchart TD
    A["Hook Request"] --> B{"Distance Check"}
    B -->|"Within 128MB"| C["Direct Branch Patching"]
    B -->|"Beyond 128MB"| D["Exception Handler Method"]
    
    C --> E["Patch Memory with Branch Instruction"]
    D --> F["Set up Exception Port"]
    D --> G["Patch with brk #1 Instruction"]
    
    E & G --> H["Create Original Function Trampoline"]
    H --> I["Return Hook Information"]
    
    subgraph "Exception Handler Flow"
        J["Exception Triggered"]
        K["Handler Catches Exception"]
        L["Redirect to Replacement Function"]
        M["Resume Execution"]
        
        J --> K --> L --> M
    end
```

Sources: [README.md:59-64](), [README.md:66-84]()

## Core Components

ElleKit consists of several core components, each responsible for different aspects of the framework's functionality:

### Hook System

The hook system is the central component that manages function hooking. It determines the appropriate hooking strategy based on function size and distance, patches memory, and creates trampolines for original function execution.

Key files:
- `Hook.swift`: Implements the main hooking functionality
- `Orig.swift`: Manages original function preservation
- `Sizing.swift`: Determines function size for hooking strategy selection

Sources: [ellekit.xcodeproj/project.pbxproj:400-411]()

### ARM64 Assembler

A custom ARM64 assembler that generates machine code for various instructions needed in the hooking process. It supports instructions like branch instructions, data movement, arithmetic operations, and system calls.

Key files:
- `General.swift`: Basic assembler functionality
- `Branches.swift`: Branch instruction assembly
- `Math.swift`: Arithmetic instruction assembly
- `Register.swift`: Register manipulation
- `Execute.swift`: Code execution

Sources: [ellekit.xcodeproj/project.pbxproj:378-388]()

### Exception Handler

Used for hooking functions that are beyond the 128MB address range limitation of branch instructions. It sets up an exception port to catch breakpoint exceptions and redirects execution to replacement functions.

Key file:
- `Exception.swift`: Implements the exception handling mechanism

Sources: [ellekit.xcodeproj/project.pbxproj:433-437]()

### Trampoline System

Creates trampolines that preserve the original function behavior after hooking. It copies original instructions to a new memory location, fixes PC-relative addressing, and adds a jump back to the original function.

Key files:
- `Trampoline.swift`: Core trampoline functionality
- `Trampoline+Location.swift`: Manages trampoline memory locations

Sources: [ellekit.xcodeproj/project.pbxproj:297-302]()

## Injection System

The injection system is responsible for injecting ElleKit and tweaks into processes:

```mermaid
graph TD
    A["launchd"] -->|"Hooked by"| B["pspawn.dylib"]
    B -->|"Monitors"| C["Process Creation"]
    C -->|"Matches"| D{"Filter Check"}
    D -->|"Bundle ID/Path Match"| E["libinjector.dylib"]
    D -->|"No Match"| F["No Injection"]
    E -->|"Loads"| G["Tweaks"]
    G -->|"Hook"| H["Target Functions"]
```

Key components:
- `loader`: Injects pspawn.dylib into launchd
- `pspawn.dylib`: Hooks process creation in launchd
- `libinjector.dylib`: Loads and injects tweaks into target processes

Sources: [ellekit.xcodeproj/project.pbxproj:452-464](), [packaging/postinst:17-50]()

## API Compatibility

ElleKit provides compatibility with existing tweak frameworks by implementing their APIs:

| API | Description | Implementation File |
|-----|-------------|---------------------|
| MobileSubstrate API | Traditional tweak API used by many iOS tweaks | `MobileSubstrate.swift` |
| libhooker API | Modern alternative to Substrate | `Libhooker.swift` |
| Native ElleKit API | Direct access to ElleKit functionality | Various files |

Sources: [ellekit.xcodeproj/project.pbxproj:369-376](), [README.md:28-30]()

## Supported Platforms and Jailbreaks

ElleKit is designed to work with various jailbreaks and platforms:

| Platform | Architecture | Status |
|----------|--------------|--------|
| iOS 15-18 | arm64 | Supported |
| iOS 15-17 | arm64e | Supported |
| macOS Ventura | arm64/arm64e | Supported |

Jailbreak integration:
- Dopamine (iOS 15.0-16.6.1, A12-A15 + M1)
- palera1n (iOS 15.0+, A8-A11)
- meowbrek2 (iOS 15.0-15.8.1, A8-A11)

Sources: [README.md:15-26](), [packaging/postinst:28-51]()

## Function Hooking Mechanisms

ElleKit employs several hooking mechanisms based on the target function's characteristics:

### Direct Branch Patching

For functions within 128MB address range, ElleKit directly patches the function with a branch instruction to the replacement function. This is the most efficient hooking method.

### Exception Handler Method

For functions beyond the 128MB limit, ElleKit:
1. Sets up an exception port to catch breakpoint exceptions
2. Patches the target function with a `brk #1` instruction
3. When the exception is triggered, redirects execution to the replacement function

### Original Function Preservation

ElleKit preserves the original function by:
1. Creating a new executable memory page
2. Copying the original function's instructions (skipping the patched instruction)
3. Adding code to properly return to the original function flow

This allows hooks to call the original implementation when needed.

Sources: [README.md:59-84]()

## Building and Deployment

ElleKit can be built as a dynamic library or integrated as a Swift package:

- Using Xcode 14 to build the dynamic library
- Using `make deb` to build both the library and package
- Setting `MAC=1` for macOS library build
- Using Swift Package Manager for integration into Swift projects

During installation, ElleKit detects the jailbreak type and configures itself accordingly:
- For checkra1n-based jailbreaks (palera1n-c, odysseyra1n): runs the ElleKit loader
- For Dopamine/meowbrek2: relies on TweakLoader.dylib
- For Taurine/Odyssey: relies on TweakInject.dylib
- For unrecognized jailbreaks: runs the ElleKit loader

Sources: [README.md:36-38](), [packaging/postinst:28-51]()

---

