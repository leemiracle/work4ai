<!-- source: DeepWiki mcp.deepwiki.com · repo tealbathingsuit/ellekit · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit.xcodeproj/project.pbxproj](ellekit.xcodeproj/project.pbxproj)
- [ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate](ellekit.xcodeproj/project.xcworkspace/xcuserdata/charlotte.xcuserdatad/UserInterfaceState.xcuserstate)
- [ellekit/Mach-O/Dyld.swift](ellekit/Mach-O/Dyld.swift)
- [test/main.swift](test/main.swift)

</details>



This document provides an overview of ElleKit's core architecture, explaining the main components that enable function hooking and code interception capabilities. For information about the injection system itself, see [Injection System](#3).

## Overview

ElleKit's core architecture is designed to provide efficient and flexible function hooking on iOS and macOS. The core system handles the low-level mechanisms needed to intercept function calls and redirect them to custom implementations.

The architecture follows a layered approach, with the hook manager at the center, supported by various specialized subsystems that handle different aspects of code manipulation.

```mermaid
graph TD
    subgraph "Core Architecture"
        Hook["Hook Manager"]
        Tramp["Trampoline System"]
        ExHdl["Exception Handler"]
        PAC["Pointer Authentication"]
        Rebind["Instruction Rebinding"]
    end
    
    subgraph "Supporting Systems"
        Symbols["Symbol Resolution"]
        Dyld["Dyld Integration"]
        Memory["Memory Management"]
        Assembler["ARM64 Assembler"]
    end
    
    Hook --> Tramp
    Hook --> ExHdl
    Hook --> PAC
    Hook --> Rebind
    
    Hook --> Symbols
    Hook --> Dyld
    Hook --> Memory
    Hook --> Assembler
    
    subgraph "External APIs"
        MSub["MobileSubstrate API"]
        LHook["libhooker API"]
        Native["Native ElleKit API"]
    end
    
    MSub --> Hook
    LHook --> Hook
    Native --> Hook
```

Sources: [test/main.swift:54-57](), [ellekit/Mach-O/Dyld.swift:113-208]()

## Hooking Strategies

ElleKit employs several hooking strategies depending on the function size, distance, and platform requirements:

```mermaid
flowchart TD
    subgraph "Hook Selection"
        Start["Function Hook Request"] --> Analyze["Analyze Function"]
        Analyze --> Decision{"Determine Hooking Strategy"}
        
        Decision -->|"Small function"| SmallBranch["Direct Branch Patching"]
        Decision -->|"Medium distance"| MediumBranch["ADRP Branch Patching"]
        Decision -->|"Large function"| Trampoline["Trampoline Creation"]
        Decision -->|"Very large offset"| Exception["Exception Handler"]
        
        SmallBranch & MediumBranch & Trampoline & Exception --> Final["Return Original Function Pointer"]
    end
```

Sources: [test/main.swift:73-85]()

### Direct Branch Patching

For small functions or when the original and replacement functions are in close proximity, ElleKit uses direct branch instructions to patch the function entry. This is the most efficient approach as it has minimal overhead.

### ADRP Branch Patching

For medium-distance offsets, ElleKit uses ADRP (Address of Page) instructions to handle larger jumps between the original and replacement functions.

### Trampoline System

When direct branches cannot be used due to distance limitations, ElleKit creates trampolines - small code fragments that handle redirection from the original function to the replacement implementation.

```mermaid
sequenceDiagram
    participant Original as "Original Function"
    participant Trampoline as "Trampoline"
    participant Replacement as "Replacement Function"
    
    Note over Original: Function Call
    Original ->> Trampoline: Jump to Trampoline
    Note over Trampoline: 1. Save registers<br>2. Set up context<br>3. Rebind PC-relative instructions
    Trampoline ->> Replacement: Jump to Replacement
    Note over Replacement: Execute custom code
    Replacement -->> Original: Jump back (for partial hooks)
```

Sources: [test/main.swift:126-143]()

### Exception Handler Approach

For extreme cases where other methods aren't viable, ElleKit can use the exception handling mechanism. It places a breakpoint instruction, and when it triggers, redirects execution to the replacement function.

## Memory and Instruction Management

### Memory Protection Handling

ElleKit manages memory protection to ensure that code can be modified at runtime:

1. Temporarily changes page permissions to allow writing to code segments
2. Makes modifications to function entry points
3. Restores original memory protection settings
4. Ensures proper cache invalidation for modified instructions

### Instruction Rebinding

When creating trampolines or patching code, ElleKit needs to handle PC-relative instructions:

```mermaid
flowchart TD
    subgraph "Instruction Rebinding"
        Start["Original Instructions"] --> Analyze["Analyze Instruction Type"]
        
        Analyze --> Branch{"PC-relative?"}
        Branch -->|"Yes"| Adjust["Adjust offset for new location"]
        Branch -->|"No"| Keep["Keep instruction as is"]
        
        Adjust & Keep --> Assemble["Add to trampoline"]
        Assemble --> Next["Next instruction"]
        Next --> Branch
    end
```

Sources: [test/main.swift:412-460]()

## Pointer Authentication Code (PAC)

On ARM64e devices, ElleKit handles Pointer Authentication Code, a security feature that signs pointers to prevent tampering:

1. Identifies PAC-protected functions
2. Properly authenticates and signs pointers when redirecting execution
3. Maintains security guarantees while enabling function hooking

Sources: [ellekit/Mach-O/Dyld.swift:146-149]()

## Symbol Resolution System

ElleKit includes a robust symbol resolution system for finding function addresses:

1. Public API symbols through standard dynamic linker
2. Private symbols from shared cache and symbol tables
3. Supports both regular and Objective-C method symbols

```mermaid
flowchart LR
    subgraph "Symbol Resolution"
        Input["Symbol Name"] --> Type{"Symbol Type"}
        
        Type -->|"Public C Function"| DyldLookup["Dyld Symbol Lookup"]
        Type -->|"Private Symbol"| CacheLookup["Shared Cache Lookup"]
        Type -->|"Objective-C Method"| ObjcLookup["Class/Method Lookup"]
        
        DyldLookup & CacheLookup & ObjcLookup --> Resolve["Return Function Pointer"]
    end
```

Sources: [ellekit/Mach-O/Dyld.swift:113-208](), [test/main.swift:397-405]()

## Hook Configuration and Management

ElleKit provides several APIs for configuring and managing hooks:

| API | Purpose | Compatibility |
|-----|---------|--------------|
| `hook()` | Core hook function | Native ElleKit API |
| `MSHookFunction()` | Legacy hook function | MobileSubstrate Compatibility |
| `LHHookFunctions()` | Array-based hook function | libhooker Compatibility |
| `precisionHook()` | Direct address hooking | Native ElleKit API |
| `hardwareHook()` | Low-level hardware-assisted hooking | Native ElleKit API |

Sources: [test/main.swift:36](), [test/main.swift:457]()

## Integration with External APIs

ElleKit provides compatibility with existing tweak development APIs:

1. **MobileSubstrate Compatibility** - Implements the MSHookFunction API for compatibility with existing tweaks
2. **libhooker Compatibility** - Supports libhooker's hook function API
3. **Native API** - Provides its own modern API for direct usage

This compatibility layer ensures that ElleKit can be used with existing tweaks while also offering advanced features through its native API.

Sources: [test/main.swift:280-292]()

## Memory Model

ElleKit implements a careful memory management approach to ensure stability:

```mermaid
graph TD
    subgraph "Memory Regions"
        Code["Original Code Region"]
        TPool["Trampoline Pool"]
        Runtime["Runtime Metadata"]
    end
    
    subgraph "Protection"
        W_X["W^X Protection"]
        Cache["Cache Synchronization"]
        Verify["Integrity Verification"]
    end
    
    Code --> W_X
    TPool --> W_X
    TPool --> Cache
    Runtime --> Verify
```

The system ensures all memory operations follow proper W^X (Write XOR Execute) protection patterns, never allowing memory to be both writable and executable at the same time, maintaining security while enabling dynamic code modification.

Sources: [test/main.swift:207-229]()

## Relation to Other Subsystems

ElleKit's core architecture interacts with several other subsystems:

| Subsystem | Interaction |
|-----------|------------|
| Injection System | Consumes the core hooking capabilities to inject code into processes |
| Trampoline System | Provides space for hook redirection code |
| Exception Handling | Offers an alternative hooking method for special cases |
| API Compatibility | Exposes the core functionality through compatible APIs |
| Logging System | Records diagnostic information about hook operations |

For more details on these specific subsystems, refer to their dedicated documentation sections.

---

