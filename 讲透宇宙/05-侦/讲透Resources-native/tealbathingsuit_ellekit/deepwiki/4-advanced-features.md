<!-- source: DeepWiki mcp.deepwiki.com · repo tealbathingsuit/ellekit · page 4 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekit/API/Libhooker.swift](ellekit/API/Libhooker.swift)
- [ellekit/API/MobileSubstrate.swift](ellekit/API/MobileSubstrate.swift)
- [ellekit/Languages/C/Clobber.swift](ellekit/Languages/C/Clobber.swift)
- [ellekit/Languages/JITLess.swift](ellekit/Languages/JITLess.swift)
- [ellekit/PAC/PAC.swift](ellekit/PAC/PAC.swift)
- [ellekitc/JITLess.c](ellekitc/JITLess.c)
- [test/msgSendHook.mm](test/msgSendHook.mm)

</details>



This page documents the advanced functionality in ElleKit that extends beyond the core hooking mechanisms. These features provide additional capabilities for handling complex hooking scenarios, ensuring compatibility with existing tweak systems, and supporting advanced security features in modern Apple hardware.

For information about core hooking functionality, see [Core Architecture](#2), and for injection system details, see [Injection System](#3).

## API Compatibility Layer

ElleKit provides compatibility with existing tweak frameworks through its API compatibility layer. This allows tweaks written for other hooking systems to work without modification.

```mermaid
flowchart LR
    subgraph "Client Tweaks"
        MS_Tweaks["MobileSubstrate Tweaks"]
        LH_Tweaks["libhooker Tweaks"]
        Native_Tweaks["Native ElleKit Tweaks"]
    end
    
    subgraph "ElleKit API Compatibility Layer"
        MS_API["MobileSubstrate API"]
        LH_API["libhooker API"]
        Native_API["Native ElleKit API"]
    end
    
    subgraph "Core Functionality"
        Hook["hook()"]
        MessageHook["messageHook()"]
        RawHook["rawHook()"]
    end
    
    MS_Tweaks --> MS_API
    LH_Tweaks --> LH_API
    Native_Tweaks --> Native_API
    
    MS_API --> Hook
    MS_API --> MessageHook
    MS_API --> RawHook
    
    LH_API --> Hook
    LH_API --> MessageHook
    LH_API --> RawHook
    
    Native_API --> Hook
    Native_API --> MessageHook
    Native_API --> RawHook
```

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127]()

### MobileSubstrate Compatibility

ElleKit implements the MobileSubstrate API functions to ensure compatibility with tweaks developed for Substrate. Key functions include:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MSGetImageByName` | Retrieve a Mach-O image by name | [MobileSubstrate.swift:8-14]() |
| `MSFindSymbol` | Find a symbol in a specified image | [MobileSubstrate.swift:21-73]() |
| `MSHookFunction` | Hook a function | [MobileSubstrate.swift:75-81]() |
| `MSHookMessageEx` | Hook an Objective-C method | [MobileSubstrate.swift:88-91]() |
| `MSHookMemory` | Directly patch memory | [MobileSubstrate.swift:93-96]() |

### libhooker Compatibility

ElleKit also provides compatibility with libhooker, implementing its API according to the specification at https://libhooker.com:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `LHStrError` | Convert error code to string description | [Libhooker.swift:23-39]() |
| `LHPatchMemory` | Patch memory with provided data | [Libhooker.swift:41-52]() |
| `LHExecMemory` | Allocate executable memory | [Libhooker.swift:54-75]() |
| `LHHookFunctions` | Hook multiple functions at once | [Libhooker.swift:77-101]() |
| `LHFindSymbols` | Find multiple symbols in an image | [Libhooker.swift:113-126]() |

## Pointer Authentication Code (PAC) Support

ElleKit supports Apple's Pointer Authentication technology on ARM64e devices (A12 and newer). This security feature signs pointers to prevent their unauthorized modification, which adds complexity to function hooking.

```mermaid
flowchart TD
    A["Function Pointer"] -->|"sign_pointer()"| B["Signed Function Pointer"]
    B -->|"Call"| C["Execution"]
    B -->|"strip_pointer()"| A
    
    D["Function Hook"] -->|"PAC Aware Hooking"| E["Hook with PAC Support"]
    E -->|"Manage signatures"| F["Properly Signed Trampolines"]
```

Sources: [ellekit/PAC/PAC.swift:1-33]()

ElleKit provides utility methods to handle pointer authentication:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `makeCallable()` | Sign a pointer to make it executable | [PAC.swift:13-16]() |
| `makeReadable()` | Strip authentication from a pointer | [PAC.swift:18-21]() |

These methods ensure that when hooking functions on PAC-enabled systems, the appropriate authentication is maintained or applied to prevent crashes or security exceptions.

## JITLess Hooking

For scenarios where traditional hooking methods are not suitable, ElleKit provides JITLess hooking capabilities that use hardware breakpoints instead of code modifications.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Debug as "Debug Registers"
    participant Handler as "Exception Handler"
    participant Hook as "Hook Registry"
    
    App->>Debug: Execution reaches breakpoint
    Debug->>Handler: Generate exception
    Handler->>Hook: Look up replacement function
    Hook-->>Handler: Return replacement
    Handler-->>App: Redirect execution to replacement
```

Sources: [ellekit/Languages/JITLess.swift:1-23](), [ellekitc/JITLess.c:1-281]()

JITLess hooking works by:

1. Setting hardware breakpoints at the target function addresses
2. Registering an exception handler that captures when execution hits these breakpoints
3. Redirecting execution to replacement functions
4. Managing originals for callback preservation

This approach is particularly useful for:
- Functions that cannot be modified directly
- Scenarios where memory protection prevents traditional hooking
- Cases where instruction modification would trigger security measures

Implementation details:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `EKLaunchExceptionHandler` | Initialize the exception handler | [JITLess.swift:7-14]() |
| `EKAddHookToRegistry` | Register a hook for exception handling | [JITLess.swift:16-19]() |
| `EKJITLessHook` | Set up hardware breakpoint for hooking | [JITLess.c:153-280]() |

## Register Clobber Analysis

ElleKit includes sophisticated analysis capabilities to identify which registers are safe to use during hooking operations. This is critical for preserving the original program state during hook execution.

```mermaid
flowchart TD
    A["Target Function"] -->|"Analyze Instructions"| B["Register Usage Scanner"]
    B -->|"Check MOVZ/LDR/ADRP usage"| C["Identify Used Registers"]
    C -->|"findSafeRegister()"| D["Select Safe Register"]
    D -->|"Return Register Number"| E["Hook Implementation"]
```

Sources: [ellekit/Languages/C/Clobber.swift:1-97]()

The register clobber analysis:

1. Scans the first few instructions of a function
2. Identifies which registers (x10-x17) are already used
3. Selects an unused register for hooking operations
4. Falls back to x16 if no safe register is found

This analysis helps ElleKit avoid corrupting the target program state by ensuring it doesn't overwrite registers that contain important data.

## Advanced Message Hooking

ElleKit includes support for hooking Objective-C message sends, which can be used for debugging or modifying application behavior at a deep level.

```mermaid
flowchart LR
    subgraph "Original Flow"
        Object --> objc_msgSend
        objc_msgSend --> Method
    end
    
    subgraph "Hooked Flow"
        Object2["Object"] --> Replacement["replacementObjc_msgSend"]
        Replacement -->|"Before processing"| Hook["hookmanager()"]
        Hook -->|"Call original"| Original["orig_objc_msgSend"]
        Original --> Method2["Method"]
        Hook -->|"After processing"| Return["Return to caller"]
    end
```

Sources: [test/msgSendHook.mm:1-374]()

The message hooking implementation in ElleKit allows:

1. Interception of all Objective-C method calls
2. Inspection of method arguments and return values
3. Modification of method behavior
4. Advanced debugging capabilities

This is accomplished through a carefully crafted assembly implementation that preserves all registers and properly handles the complex calling conventions of `objc_msgSend`.

## Integration Diagram

The following diagram shows how the advanced features integrate with the core ElleKit system:

```mermaid
graph TD
    subgraph "Core Hooking System"
        Hook["hook()"]
        MessageHook["messageHook()"]
        RawHook["rawHook()"]
    end
    
    subgraph "Advanced Features"
        API["API Compatibility Layer"]
        PAC["Pointer Authentication"]
        JITLess["JITLess Hooking"]
        Clobber["Register Clobber Analysis"]
    end
    
    subgraph "Security & System Integration"
        ExHandler["Exception Handler"]
        Memory["Memory Protection"]
    end
    
    API -->|"Maps to"| Hook
    API -->|"Maps to"| MessageHook
    API -->|"Maps to"| RawHook
    
    PAC -->|"Secures"| Hook
    PAC -->|"Secures"| JITLess
    
    JITLess -->|"Uses"| ExHandler
    JITLess -->|"Alternative to"| Hook
    
    Clobber -->|"Supports"| Hook
    Clobber -->|"Supports"| RawHook
    
    Memory -->|"Managed by"| Hook
    Memory -->|"Bypassed by"| JITLess
```

Sources: [ellekit/API/MobileSubstrate.swift:1-106](), [ellekit/API/Libhooker.swift:1-127](), [ellekit/PAC/PAC.swift:1-33](), [ellekit/Languages/JITLess.swift:1-23](), [ellekitc/JITLess.c:1-281](), [ellekit/Languages/C/Clobber.swift:1-97]()

This integration ensures that ElleKit provides a comprehensive function hooking solution that can adapt to various scenarios and security constraints in modern iOS and macOS systems.

---

