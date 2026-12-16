<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 4 Implementation Details · fetched 2026-11-16 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/cpp/epic.cpp](library/src/main/cpp/epic.cpp)
- [library/src/main/java/me/weishu/epic/art/Epic.java](library/src/main/java/me/weishu/epic/art/Epic.java)
- [library/src/main/java/me/weishu/epic/art/Trampoline.java](library/src/main/java/me/weishu/epic/art/Trampoline.java)

</details>



This page provides a deep technical exploration of Epic's internal mechanisms and core implementation components. For higher-level architecture, see [System Architecture](#2), and for API usage information, see [API Reference](#3).

## Core Implementation Components

Epic achieves method hooking through a sophisticated combination of JVM and native code integration. The implementation consists of three primary layers:

```mermaid
graph TD
    subgraph "Java Layer"
        Epic["Epic"]
        Trampoline["Trampoline"]
        ArtMethod["ArtMethod"]
        Entry["Entry/Entry64"]
    end
    
    subgraph "JNI Bridge"
        EpicNative["EpicNative"]
    end
    
    subgraph "Native Layer"
        NativeFunctions["Native Functions"]
        MemoryOps["Memory Operations"]
        JITCompiler["JIT Compiler Integration"]
        ThreadManagement["Thread Management"]
    end
    
    Epic -->|"Creates/Manages"| Trampoline
    Epic -->|"Manipulates"| ArtMethod
    Trampoline -->|"Calls"| EpicNative
    Entry -->|"Bridges hooked calls"| EpicNative
    EpicNative -->|"Performs"| MemoryOps
    EpicNative -->|"Interacts with"| JITCompiler
    EpicNative -->|"Controls"| ThreadManagement
    EpicNative -->|"Implements"| NativeFunctions
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java](), [library/src/main/java/me/weishu/epic/art/Trampoline.java](), [library/src/main/cpp/epic.cpp]()

## Method Hooking Mechanism

At its core, Epic relies on manipulating ART runtime method pointers and memory to redirect method calls through custom trampolines.

### Method Hook Installation Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Epic as "Epic Class"
    participant ArtMethod as "ArtMethod"
    participant Trampoline as "Trampoline"
    participant EpicNative as "EpicNative"
    
    Client->>Epic: hookMethod(Method)
    Epic->>ArtMethod: of(Method)
    Epic->>ArtMethod: ensureResolved()
    Epic->>ArtMethod: compile()
    Note over Epic,ArtMethod: Ensures method has compiled code
    Epic->>ArtMethod: backup()
    Note over Epic,ArtMethod: Creates backup copy of method
    Epic->>Epic: Store method info
    Epic->>Trampoline: new Trampoline(shellCode, entryPoint)
    Epic->>Trampoline: install(artOrigin)
    Trampoline->>Trampoline: create()
    Note over Trampoline: Creates trampoline code
    Trampoline->>EpicNative: put(trampolineCode, address)
    
    alt Method is small
        Trampoline->>ArtMethod: setEntryPointFromQuickCompiledCode(trampolineAddress)
    else Method is large enough
        Trampoline->>EpicNative: activateNative(jumpToAddress, pc, sizeOfDirectJump, sizeOfBridgeJump, directJumpCode)
        EpicNative->>EpicNative: suspendAll()
        EpicNative->>EpicNative: munprotect(jumpToAddress, size)
        EpicNative->>EpicNative: memput(directJumpCode, jumpToAddress)
        EpicNative->>EpicNative: cacheflush()
        EpicNative->>EpicNative: resumeAll()
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:73-141](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:51-72](), [library/src/main/cpp/epic.cpp:317-363]()

## Memory Layout of Method Hooking

```mermaid
graph TD
    subgraph "Original ArtMethod"
        OriginalEntry["Original Entry Point"]
        OriginalCode["Original Method Code"]
    end
    
    subgraph "Hook Mechanism"
        JumpInstruction["Jump Instruction"]
        Trampoline["Trampoline Code"]
        BridgeMethod["Entry Bridge Method"]
    end
    
    subgraph "Backup ArtMethod"
        BackupMethod["Backup Method Copy"]
    end
    
    OriginalEntry -->|"Replaced with"| JumpInstruction
    JumpInstruction -->|"Jumps to"| Trampoline
    Trampoline -->|"Calls"| BridgeMethod
    BridgeMethod -->|"Processes hook"| DexposedBridge
    BridgeMethod -->|"Can call original via"| BackupMethod
    BackupMethod -->|"Contains copy of"| OriginalCode
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:119-129](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:106-129]()

## Trampoline Design

The `Trampoline` class is central to Epic's implementation, managing the code that redirects method calls to the hooking framework.

```mermaid
classDiagram
    class Trampoline {
        -ShellCode shellCode
        -long jumpToAddress
        -byte[] originalCode
        -int trampolineSize
        -long trampolineAddress
        -boolean active
        -Set~ArtMethod~ segments
        +install(ArtMethod)
        -getTrampolineAddress()
        -getTrampolinePc()
        -alloc()
        -free()
        -getSize()
        -create()
        -activate()
        -createTrampoline(ArtMethod)
    }
    
    Trampoline --> ShellCode: uses
    Trampoline --> ArtMethod: references
    Trampoline --> EpicNative: calls
```

A trampoline consists of:

1. **Bridge Jump**: Architecture-specific code to jump to the bridge method
2. **Call Origin**: Code that allows calling the original method implementation
3. **Direct Jump**: Code inserted at the original method entry point that redirects to the trampoline

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java]()

### Trampoline Memory Management

Trampolines require careful memory management:

1. Memory is allocated using `mmap` with executable permissions
2. The trampoline code is constructed in memory
3. For larger methods, the original method code is modified to jump to the trampoline
4. For smaller methods, the entry point is modified directly

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java:74-99](), [library/src/main/cpp/epic.cpp:269-291]()

## Native Implementation

Epic's native component (`epic.cpp`) provides crucial functionality through JNI:

| Native Function | Purpose |
|-----------------|---------|
| `mmap` / `munmap` | Allocate/free executable memory |
| `memput` / `memget` | Read/write memory directly |
| `munprotect` | Change memory protection |
| `cacheflush` | Ensure code changes are visible to CPU |
| `suspendAll` / `resumeAll` | Suspend/resume all threads for atomic changes |
| `compileMethod` | Force JIT compilation of methods |
| `activateNative` | Install hooks atomically |

The native implementation also handles differences between Android versions, with specialized code paths for:
- Android L (API 21-22)
- Android M (API 23)
- Android N+ (API 24+)
- Android R (API 30+)
- Android S (API 31+)

Sources: [library/src/main/cpp/epic.cpp:365-386](), [library/src/main/cpp/epic.cpp:80-135]()

### Thread Management

On Android N and later, Epic must suspend all threads when modifying methods to ensure thread safety:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant EpicNative as "EpicNative"
    participant ART as "ART Runtime"
    
    App->>EpicNative: activateNative()
    EpicNative->>ART: ScopedSuspendAll() 
    Note over ART: All threads suspended
    EpicNative->>EpicNative: munprotect()
    EpicNative->>EpicNative: Modify code memory
    EpicNative->>EpicNative: cacheflush()
    EpicNative->>ART: ~ScopedSuspendAll()
    Note over ART: All threads resumed
    EpicNative->>App: Return result
```

Sources: [library/src/main/cpp/epic.cpp:170-179](), [library/src/main/cpp/epic.cpp:317-363]()

## Architecture Support

Epic implements architecture-specific shellcode for different CPU architectures:

```mermaid
graph TD
    subgraph "ShellCode Interface"
        ShellCode["ShellCode Abstract Base"]
    end
    
    subgraph "Architecture Implementations"
        Thumb2["Thumb2 (ARM 32-bit)"]
        Arm64["Arm64 (ARM 64-bit)"]
    end
    
    ShellCode -->|"implemented by"| Thumb2
    ShellCode -->|"implemented by"| Arm64
    
    Thumb2 -->|"provides"| Thumb2BridgeJump["Bridge Jump Code"]
    Thumb2 -->|"provides"| Thumb2DirectJump["Direct Jump Code"]
    Thumb2 -->|"provides"| Thumb2CallOrigin["Call Origin Code"]
    
    Arm64 -->|"provides"| Arm64BridgeJump["Bridge Jump Code"]
    Arm64 -->|"provides"| Arm64DirectJump["Direct Jump Code"]
    Arm64 -->|"provides"| Arm64CallOrigin["Call Origin Code"]
```

The architecture implementation is selected at runtime based on the device's CPU architecture:

```java
if (isArm) {
    if (Runtime.is64Bit()) {
        ShellCode = new Arm64();
    } else if (Runtime.isThumb2()) {
        ShellCode = new Thumb2();
    } else {
        // ARM32, not supported
    }
}
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:51-72]()

## API-Level Specific Considerations

Epic must adapt to different Android Runtime implementations across API levels:

| API Level | Specific Adaptations |
|-----------|----------------------|
| 21-22 (L) | Uses `AddWeakGlobalReference` symbol |
| 23 (M) | Uses `AddWeakGlobalRef` symbol |
| 24+ (N+) | Uses `fake_dlfcn` to access symbols |
| 29 (Q) | JIT compilation method signature changed |
| 30 (R) | Handles ArtMethod via JniIdManager |
| 31+ (S) | Uses CompilationKind enum |

Sources: [library/src/main/cpp/epic.cpp:80-135](), [library/src/main/cpp/epic.cpp:140-168]()

## Method Information Management

Epic tracks information about hooked methods using a `MethodInfo` class:

```mermaid
classDiagram
    class MethodInfo {
        +boolean isStatic
        +int paramNumber
        +Class<?>[] paramTypes
        +Class<?> returnType
        +ArtMethod method
        +toString()
    }
    
    class Epic {
        -Map~String, ArtMethod~ backupMethodsMapping
        -Map~Long, MethodInfo~ originSigs
        -Map~Long, Trampoline~ scripts
        +hookMethod(Method)
        +getMethodInfo(long)
        +getBackMethod(ArtMethod)
        +setBackMethod(ArtMethod, ArtMethod)
    }
    
    Epic --> MethodInfo: manages
```

This information is used when dispatching calls through the hooking framework to determine how to handle parameters and return values.

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:201-212](), [library/src/main/java/me/weishu/epic/art/Epic.java:84-97]()

In summary, Epic's implementation is a sophisticated combination of Java and native code, carefully managing memory, method pointers, and thread synchronization to enable runtime method hooking on Android.

---

