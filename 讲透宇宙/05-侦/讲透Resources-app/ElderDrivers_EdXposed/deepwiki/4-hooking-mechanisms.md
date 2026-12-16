<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 4 Hooking Mechanisms · fetched 2026-11-16 -->

# Hooking Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-core/src/main/cpp/external/yahfa/include/HookMain.h](edxp-core/src/main/cpp/external/yahfa/include/HookMain.h)
- [edxp-core/src/main/cpp/external/yahfa/include/trampoline.h](edxp-core/src/main/cpp/external/yahfa/include/trampoline.h)
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c](edxp-core/src/main/cpp/external/yahfa/src/HookMain.c)
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c](edxp-core/src/main/cpp/external/yahfa/src/trampoline.c)
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java](edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java)

</details>



This page documents the various method hooking mechanisms used by EdXposed to intercept and modify the behavior of Android applications. Hooking mechanisms are the core technology that enables the Xposed framework to function by allowing modules to inject custom code into target methods.

For information about module development using these hooks, see [Module Development](#5). For details on how the runtime loads these hooks, see [Core Architecture](#3).

## Hooking Architecture Overview

EdXposed employs a layered hooking architecture that provides both flexibility and reliability across different Android versions. The framework supports two main hooking implementations - YAHFA and SandHook - allowing users to choose the one that works best for their specific device and Android version.

```mermaid
graph TD
    subgraph "API Layer"
        XposedBridge["XposedBridge"] 
        XC_MethodHook["XC_MethodHook"]
    end
    
    subgraph "Hook Provider Abstraction"
        BaseHookProvider["BaseHookProvider"]
        YahfaProvider["YahfaHookProvider"]
        SandHookProvider["SandHookProvider"]
    end
    
    subgraph "Core Hooking Implementations"
        YAHFA["YAHFA (HookMain)"]
        SandHook["SandHook Framework"]
        DynamicBridge["DynamicBridge"]
        HookerDexMaker["HookerDexMaker"]
    end
    
    subgraph "ART Runtime Interactions"
        ArtMethod["ArtMethod Structure"]
        EntryPoints["Method Entry Points"]
        Trampolines["Native Trampolines"]
    end
    
    XposedBridge --> BaseHookProvider
    XC_MethodHook --> XposedBridge
    
    BaseHookProvider --> YahfaProvider
    BaseHookProvider --> SandHookProvider
    
    YahfaProvider --> YAHFA
    SandHookProvider --> SandHook
    YahfaProvider --> DynamicBridge
    
    YAHFA --> Trampolines
    YAHFA --> ArtMethod
    SandHook --> ArtMethod
    DynamicBridge --> HookerDexMaker
    
    Trampolines --> EntryPoints
    ArtMethod --> EntryPoints
```

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c]()
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c]()
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java]()

## Hooking Method Flow

The following diagram illustrates the general flow of a method hook from module request to execution:

```mermaid
sequenceDiagram
    participant Module as "Xposed Module"
    participant XBridge as "XposedBridge"
    participant Provider as "Hook Provider"
    participant Implementation as "YAHFA/SandHook"
    participant ART as "ART Runtime"
    participant Target as "Target Method"
    
    Module->>XBridge: hookMethod(Method, XC_MethodHook)
    XBridge->>Provider: hookMethod(Member, AdditionalHookInfo)
    Provider->>Implementation: Perform hooking operation
    Implementation->>ART: Modify ArtMethod structure
    Implementation->>Implementation: Create trampoline code
    Implementation->>ART: Modify method entry point
    ART-->>Target: Original execution path modified
    
    Note over Target: Later, when method is called
    
    Target->>Implementation: Call redirected to trampoline
    Implementation->>Module: beforeHookedMethod called
    Module-->>Implementation: Return control
    alt Skip original method
        Implementation->>Module: afterHookedMethod called
    else Call original method
        Implementation->>Target: Call original implementation
        Target-->>Implementation: Return result
        Implementation->>Module: afterHookedMethod called
    end
    Module-->>Target: Return final result
```

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:128-189]()
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:47-87]()

## YAHFA Hooking Implementation

YAHFA (Yet Another Hook Framework for Android) is one of the primary hooking implementations used by EdXposed. It works by directly modifying the ArtMethod structure in the Android Runtime.

### Key Components of YAHFA

| Component | Purpose |
|-----------|---------|
| HookMain | Core hooking functionality that handles backup and modification of methods |
| Trampoline | Generates architecture-specific assembly code to redirect method calls |
| doBackupAndHook | Main function that performs the hooking operation |
| genTrampoline | Creates a trampoline for redirecting method calls |

### ArtMethod Hooking Process

YAHFA works by modifying the entry point of target methods to redirect execution to the hook method:

```mermaid
graph TD
    subgraph "YAHFA Method Hooking"
        A["Original ArtMethod"] 
        B["Hook ArtMethod"]
        C["Backup ArtMethod (Optional)"]
        D["Trampoline Code"]
        
        A -->|"1. Copy contents"| C
        A -->|"2. Modify entry_point"| E["Points to"]
        E --> D
        D -->|"3. Load hook method address"| F["R0/EAX/X0 = address of"]
        F --> B
        D -->|"4. Jump to entry point"| G["Execute hook method"]
    end
```

YAHFA supports multiple architectures (x86, x86_64, ARM, and ARM64) by generating appropriate assembly code for each platform. It also accounts for differences in the ArtMethod structure across Android versions by adjusting memory offsets based on the SDK version.

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:128-189]()
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c:23-102]()

### Platform Compatibility

YAHFA handles different Android versions (from Android 5.0 to Android 11) by adjusting its behavior based on the SDK version. This includes:

1. Different offsets for accessing ArtMethod fields
2. Different handling for non-compilable methods
3. Adjustments for native methods on Android Oreo and above

The code in `HookMain.c` contains detailed SDK version detection and appropriate adjustments for each version:

```mermaid
graph TD
    subgraph "YAHFA SDK Version Handling"
        Init["init(sdkVersion)"]
        -->|"Android R (11)"| R["Set offsets for R"]
        -->|"Android Q (10)"| Q["Set offsets for Q"]
        -->|"Android P (9)"| P["Set offsets for P"]
        -->|"Android O_MR1 (8.1)"| OMR1["Set offsets for O_MR1"]
        -->|"Android O (8.0)"| O["Set offsets for O"]
        -->|"Android N_MR1 (7.1)"| NMR1["Set offsets for N_MR1"]
        -->|"Android N (7.0)"| N["Set offsets for N"]
        -->|"Android M (6.0)"| M["Set offsets for M"]
        -->|"Android L_MR1 (5.1)"| LMR1["Set offsets for L_MR1"]
        -->|"Android L (5.0)"| L["Set offsets for L"]
        --> Setup["setupTrampoline()"]
    end
```

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:42-106]()

## SandHook Hooking Implementation

SandHook provides an alternative hooking mechanism that offers different performance characteristics and compatibility options compared to YAHFA.

### Key Components of SandHook

| Component | Purpose |
|-----------|---------|
| SandHookXposedBridge | Bridges Xposed API calls to SandHook implementation |
| HookMaker (HookerDexMaker) | Generates dynamic hooking code |
| HookMethodEntity | Represents a hooked method |
| HookStubManager | Manages hook stubs for method interception |

### Hooking Implementation Details

SandHook offers two main approaches to hooking:

1. **Internal Stub Approach**: Uses pre-generated stub methods for efficient hooking
2. **Dex Maker Approach**: Dynamically generates hooking code when internal stubs can't be used

SandHook decides which approach to use based on a blacklist system that identifies methods that can't be hooked by certain techniques:

```mermaid
graph TD
    subgraph "SandHook Hooking Decision"
        A["hookMethod()"]
        B{"useInternalStub?"}
        C{"Method in blacklist?"}
        D["Get hook stub from HookStubManager"]
        E{"Stub available?"}
        F["Use SandHook.hook with stub"]
        G["Choose appropriate HookMaker"]
        H{"blacklisted for bridge?"}
        I["Use HookerDexMaker"]
        J["Use default HookMaker"]
        K["Start hook generation process"]
        
        A --> B
        B -->|"Yes"| C
        B -->|"No"| G
        C -->|"No"| D
        C -->|"Yes"| G
        D --> E
        E -->|"Yes"| F
        E -->|"No"| G
        G --> H
        H -->|"Yes"| I
        H -->|"No"| J
        I --> K
        J --> K
    end
```

SandHook also provides special handling for newer Android versions, particularly Android 10 (API 29) and above, where it disables certain features due to compatibility issues.

Sources:
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:47-87]()
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:124-151]()

## Comparison of Hooking Mechanisms

Both YAHFA and SandHook provide method hooking capabilities, but they have different strengths and compatibility characteristics:

| Feature | YAHFA | SandHook |
|---------|-------|----------|
| Implementation Level | Native (C/C++) | Mixed (Java with native components) |
| Hooking Approach | Direct ArtMethod modification | Multiple approaches (stub, dex generation) |
| Android Version Compatibility | 5.0-11+ with version-specific code | 5.0-11+ with fallback mechanisms |
| Performance | Generally faster for simple hooks | May be more robust for complex cases |
| Memory Usage | Lower | Higher due to code generation |
| Hook Types Supported | Methods, constructors | Methods, constructors |
| Special Handling | Non-compilable methods | Blacklisted methods |

This dual-implementation approach allows EdXposed to provide better overall compatibility across different Android versions and device configurations.

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c]()
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java]()

## Native Hooks and ART Runtime Interactions

Both hooking mechanisms ultimately interact with the Android Runtime (ART) at a low level. These interactions involve:

1. Modifying the ArtMethod structure
2. Changing method entry points
3. Creating trampolines to redirect execution
4. Managing method access flags (e.g., to prevent compilation)

### ArtMethod Structure Modifications

The ArtMethod structure is the core representation of a Java method in ART. Both hooking mechanisms modify this structure to achieve method redirection:

```mermaid
graph TD
    subgraph "ArtMethod Structure Modifications"
        ArtMethod["ArtMethod Structure"]
        AccessFlags["access_flags"]
        EntryPoint["entry_point_from_quick_compiled_code"]
        InterpreterEntryPoint["entry_point_from_interpreter"]
        
        HookOperation["Hook Operation"]
        -->|"1. Backup original method (optional)"| BackupCopy["Create copy of entire ArtMethod"]
        -->|"2. Modify access flags"| SetNonCompilable["Set kAccCompileDontBother flag"]
        -->|"3. Create trampoline"| NewTrampoline["Generate architecture-specific code"]
        -->|"4. Redirect entry point"| ReplaceEntryPoint["Replace with address of trampoline"]
        
        ArtMethod --> AccessFlags
        ArtMethod --> EntryPoint
        ArtMethod --> InterpreterEntryPoint
        
        SetNonCompilable --> AccessFlags
        ReplaceEntryPoint --> EntryPoint
    end
```

The exact offsets of these fields in the ArtMethod structure vary by Android version, which is why both hooking mechanisms include extensive version-specific code.

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:108-127]() (setting non-compilable flag)
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:162-173]() (replacing entry point)

### Trampolines for Method Redirection

Trampolines are small snippets of assembly code that redirect method execution:

1. They receive control when the target method is called
2. They load the address of the hook method
3. They jump to the hook method's entry point

These trampolines are architecture-specific, with different implementations for x86, x86_64, ARM, and ARM64.

```mermaid
graph LR
    subgraph "Trampoline Operation"
        A["Application Code"]
        -->|"Call target method"| B["Target Method (modified entry point)"]
        -->|"Jump to"| C["Trampoline Code"]
        -->|"1. Load hook method address into register"| D["R0/EAX/X0 = hook method address"]
        -->|"2. Jump to hook entry point"| E["Hook Method execution"]
    end
```

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c:23-69]() (trampoline code definitions)
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c:76-102]() (trampoline generation)

## Pending Hooks System

Some hooks may need to be delayed until classes are initialized. EdXposed includes a pending hooks system that:

1. Queues hook requests that can't be immediately applied
2. Applies hooks when the necessary classes become available
3. Handles hook dependencies appropriately

This system ensures that modules can hook methods even if the target classes haven't been loaded yet, which is particularly important during system startup.

Sources:
- Neither of the provided files directly covers the pending hooks system, but this is an important part of the overall hooking mechanism architecture shown in the system diagrams.

## Technical Limitations and Considerations

When working with EdXposed's hooking mechanisms, there are several important considerations:

1. **Method Blacklisting**: Some methods cannot be hooked due to technical limitations or to prevent issues. Both YAHFA and SandHook maintain blacklists of methods that cannot be hooked.

2. **Android Version Compatibility**: Different Android versions have different ArtMethod structures, requiring version-specific handling.

3. **Compilation Flags**: Methods marked as non-compilable help ensure hook reliability by preventing the JIT compiler from optimizing away the hooks.

4. **Initialization Order**: Care must be taken with the order of initialization to ensure hooks are properly applied.

5. **Native Methods**: Special handling is required for native methods, particularly on Android 8.0 and above.

These considerations are important both for framework developers and for module developers who need to understand the capabilities and limitations of the hooking system.

Sources:
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c]()
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:143-148]() (blacklist examples)

---

