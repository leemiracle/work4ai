<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · page 5 Advanced Techniques · fetched 2026-11-16 -->

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/how_to_access_inner_class_static_field.md](scripts/how_to_access_inner_class_static_field.md)

</details>



## Purpose and Scope

This document covers complex Frida usage scenarios that go beyond basic instrumentation methods. These advanced techniques enable deeper system analysis, sophisticated memory manipulation, and specialized hooking strategies particularly valuable for security research, reverse engineering, and in-depth application analysis.

For basic method tracing and interception, see [Core Instrumentation Techniques](#2). For platform-specific implementations, refer to [Platform-Specific Guides](#4).

## Overview of Advanced Capabilities

```mermaid
graph TD
    subgraph "Advanced Frida Techniques"
        MemoryOps["Memory Operations"]
        AdvHooking["Advanced Hooking"]
        StalkerTracing["Instruction Tracing (Stalker)"]
        SymbolDemangling["Symbol Demangling"]
        InnerClassAccess["Inner Class Access"]
        EarlyHook["Early Hooking"]
    end
    
    MemoryOps --> MemScan["Memory.scanSync()"]
    MemoryOps --> MemDump["Process.enumerateRanges()"]
    MemoryOps --> Watchpoints["Process.setExceptionHandler()"]
    
    AdvHooking --> CppModule["Module Loading"]
    AdvHooking --> JniHook["JNI Address Hooking"]
    AdvHooking --> ModuleHook["Module-wide Interception"]
    
    StalkerTracing --> InstructionTrace["Stalker.follow()"]
    StalkerTracing --> RegMonitor["Register Monitoring"]
    
    InnerClassAccess --> JavaUsage["Java.use('Class$InnerClass')"]
    
    EarlyHook --> LinkerHook["Linker Functions Interception"]
    
    SymbolDemangling --> CppSymbol["C++ Name Demangling"]
```

Sources: [README.md:135-209](), [README.md:2411-2519]()

## Loading Custom C/C++ Modules

Frida allows extending your instrumentation capabilities by loading custom compiled modules directly into the target process. This is particularly useful for complex operations that would be inefficient to implement in JavaScript.

### Example: Creating and Using a C++ Module

1. Create a C++ source file with exported functions:

```mermaid
flowchart LR
    A["C++ Source File"] -->|"Compile with NDK/Clang"| B["Shared Library (.so/.dylib)"]
    B -->|"Push to Device"| C["File on Target Device"]
    C -->|"Module.load()"| D["Loaded in Target Process"]
    D -->|"Module.findExportByName()"| E["Function Address"]
    E -->|"NativeFunction()"| F["JavaScript Wrapper"]
    F -->|"Call from JavaScript"| G["Native Code Execution"]
```

Sources: [README.md:169-203]()

The C++ module can be loaded and used from Frida scripts through the `Module.load()` API and functions exported from the module can be called using the `NativeFunction` interface.

Alternatively, you can use the CModule API which allows inline C code compilation:

```mermaid
flowchart TD
    A["CModule JavaScript API"] -->|"Compile at Runtime"| B["Memory-resident Module"]
    B -->|"Export Functions"| C["JavaScript Accessible Functions"]
```

Sources: [README.md:205-209]()

## One-Time Memory Watchpoints

This technique allows you to monitor when specific memory addresses are accessed by setting up memory protection violations as triggers:

```mermaid
sequenceDiagram
    participant F as "Frida Script"
    participant T as "Target Process"
    participant M as "Memory Region"
    
    F->>M: "Memory.protect(address, size, '---')"
    Note over M: "Memory becomes inaccessible"
    F->>F: "Set up exception handler"
    T->>M: "Attempts memory access"
    M->>F: "Triggers access violation"
    F->>F: "Exception handler logs access details"
    F->>M: "Restore memory permissions"
    Note over M: "Memory becomes accessible again"
    T->>M: "Can now access memory"
```

Sources: [README.md:247-271]()

This is implemented using `Process.setExceptionHandler()` to intercept memory access violations, providing detailed information about which code is accessing specific memory regions.

## Memory Operations

### Memory Scanning

Scan process memory for specific patterns or strings:

```mermaid
flowchart TD
    A["Process.enumerateModulesSync()"] -->|"Filter modules"| B["Target Modules"]
    B -->|"Convert search string to hex pattern"| C["Create search pattern"]
    C -->|"Memory.scanSync()"| D["Search Results"]
    D -->|"Process matches"| E["Matching Addresses"]
```

Sources: [README.md:2367-2396]()

### Memory Segment Dumping

Save specific memory regions to disk for offline analysis:

```mermaid
flowchart LR
    A["Process.enumerateRanges()"] -->|"Filter by permissions"| B["Target Memory Regions"]
    B -->|"For each region"| C["Create output file"]
    C -->|"readByteArray()"| D["Extract Memory Contents"]
    D -->|"Write to file"| E["Memory Dump File"]
```

Sources: [README.md:2339-2354]()

## Accessing Inner Class Static Fields

Java inner classes contain static fields that can be challenging to access. Frida provides a special syntax for accessing these fields.

### Technique Overview

```mermaid
flowchart TD
    A["Java Class with Inner Class"] -->|"Contains"| B["Static Field in Inner Class"]
    C["Frida Script"] -->|"Java.use('OuterClass$InnerClass')"| D["Inner Class Reference"]
    D -->|"Access static field"| E["field.value"]
    E -->|"Static field instance"| F["Use the instance"]
```

Sources: [scripts/how_to_access_inner_class_static_field.md:1-72]()

For a concrete example, consider a Java class like `Jingdong` with an inner class `a` containing a static field. The key is using the `$` notation to access inner classes, then accessing the static field with its direct field name.

## Hooking JNI by Address

When dealing with obfuscated native methods or when you need to target a specific implementation without relying on exported symbols, hooking by memory address becomes necessary.

```mermaid
flowchart TD
    A["Find Module Base Address"] -->|"Module.findBaseAddress()"| B["Base Address"]
    B -->|"Add offset to target function"| C["Target Function Address"]
    C -->|"Interceptor.attach()"| D["Hook Function"]
    E["Monitor Library Loading"] -->|"Hook dlopen"| F["Detect Library Load"]
    F -->|"When target library loads"| A
```

Sources: [README.md:1496-1527]()

This approach is particularly useful for hooking into native libraries that use dynamic registration of JNI methods or have obfuscated exports.

## Module-Wide Interception

For comprehensive analysis of a module's behavior, you can hook all exported functions in one operation:

```mermaid
flowchart LR
    A["Module.enumerateExportsSync()"] -->|"Filter functions"| B["List of Functions"]
    B -->|"Exclude unwanted functions"| C["Filtered Function List"]
    C -->|"For each function"| D["Interceptor.attach()"]
    D -->|"Hook all functions"| E["Complete Module Coverage"]
```

Sources: [README.md:2307-2329]()

This technique helps identify which functions are called and with what parameters, especially useful when dealing with undocumented libraries.

## Early Hooking Techniques

To intercept a module's initialization code, hooks must be set up before the module is fully loaded. This requires hooking the dynamic linker itself.

```mermaid
flowchart TD
    A["Process.findModuleByName('linker64')"] -->|"Find linker symbols"| B["do_dlopen & call_constructor"]
    B -->|"Interceptor.attach(do_dlopen)"| C["Hook Library Loading"]
    C -->|"When target library loads"| D["Interceptor.attach(call_constructor)"]
    D -->|"Before constructor runs"| E["Set up hooks"]
    E -->|"Module initialization continues"| F["Initialization hooked"]
```

Sources: [README.md:2522-2557]()

This advanced technique allows intercepting code that runs during library initialization, before regular hooking would be possible.

## Instruction Tracing with Stalker

Stalker is Frida's powerful instruction-level tracing engine that allows following execution at the CPU instruction level:

```mermaid
flowchart TD
    A["Identify Target Function"] -->|"Interceptor.attach()"| B["Hook Entry Point"]
    B -->|"In onEnter"| C["Stalker.follow(threadId)"]
    C -->|"Configure transform callback"| D["Process Each Instruction"]
    D -->|"iterator.putCallout()"| E["Inspect Execution Context"]
    E -->|"Access registers & memory"| F["Detailed Execution Analysis"]
    B -->|"In onLeave"| G["Stalker.unfollow()"]
    G -->|"Stalker.garbageCollect()"| H["Clean Up Resources"]
```

Sources: [README.md:2418-2466]()

Stalker is especially valuable for reverse engineering, understanding complex code flows, and analyzing anti-debugging techniques.

## C++ Symbol Demangling

C++ compilers mangle function names to encode type information. Demangling helps understand the original function signatures.

```mermaid
flowchart LR
    A["Module.enumerateExportsSync()"] -->|"Filter _Z prefixed symbols"| B["Mangled C++ Symbols"]
    B -->|"External Demangler Library"| C["Readable Function Signatures"]
    C -->|"Interceptor.attach()"| D["Hook with Understanding"]
```

Sources: [README.md:2478-2511]()

This technique aids in understanding and correctly hooking complex C++ applications, especially when source code is unavailable.

## Advanced Cross-Platform Techniques

The table below summarizes which advanced techniques work across different platforms:

| Technique | Android | iOS | General Availability |
|-----------|---------|-----|----------------------|
| Memory Scanning | ✓ | ✓ | All platforms |
| Memory Dumping | ✓ | ✓ | All platforms |
| C++ Module Loading | ✓ | ✓ | All platforms |
| Inner Class Access | ✓ | N/A | Java platforms |
| JNI Address Hooking | ✓ | N/A | Java platforms |
| Early Hooking | ✓ | ✓ | Platform-specific implementation |
| Stalker Tracing | ✓ | ✓ | All platforms, architecture-dependent |
| Symbol Demangling | ✓ | ✓ | All platforms |

Sources: [README.md:5-83]()

For more details on accessing inner class static fields, see [Accessing Inner Class Static Fields](#5.1).

## Technical Considerations

When using these advanced techniques, keep in mind:

1. **Performance Impact**: Techniques like Stalker can significantly slow down execution
2. **Stability Concerns**: Early hooking and memory watchpoints may destabilize the target
3. **Platform Differences**: Implementation details vary between Android, iOS, and other platforms
4. **Architecture Specifics**: Some techniques (especially Stalker) have architecture-dependent behaviors
5. **Error Handling**: Advanced techniques require robust error handling to prevent crashes

Sources: [README.md:169-209](), [README.md:2418-2466]()

These advanced techniques form the foundation for sophisticated dynamic analysis and instrumentation workflows, enabling deep inspection and modification of application behavior at runtime.

---

