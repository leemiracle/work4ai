<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [library/build.gradle](library/build.gradle)
- [library/src/main/cpp/epic.cpp](library/src/main/cpp/epic.cpp)
- [library/src/main/java/me/weishu/epic/art/Epic.java](library/src/main/java/me/weishu/epic/art/Epic.java)
- [library/src/main/java/me/weishu/epic/art/Trampoline.java](library/src/main/java/me/weishu/epic/art/Trampoline.java)

</details>



The Epic framework provides a runtime method hooking system for Android applications, enabling Aspect-Oriented Programming (AOP) without requiring modifications to original source code. This page describes the overall architecture of Epic, detailing how it integrates with the Android Runtime (ART) to intercept method calls at runtime.

The architecture spans multiple layers from Java to native code, allowing the framework to modify the behavior of Java methods by redirecting their execution through hook handlers. This document focuses on the structural organization of Epic's components, their interactions, and the underlying mechanisms that enable method hooking.

For details on the specific method hooking mechanisms, see [Method Hooking Mechanism](#2.1).

## Architecture Overview

Epic's architecture is designed to provide a familiar API to developers through a Java interface while making the necessary low-level modifications to the Android Runtime through native code.

```mermaid
graph TD
    subgraph "Application Layer"
        App["User Application"]
        XposedAPI["XposedAPI"]
    end
    
    subgraph "Epic Framework"
        DexposedBridge["DexposedBridge"]
        Epic["Epic Core"]
        ArtMethod["ArtMethod"]
        Offset["Offset"]
        Entry["Entry/Entry64"]
        ShellCode["ShellCode"]
        Trampoline["Trampoline"]
    end
    
    subgraph "Native Layer"
        EpicNative["EpicNative"]
        ArtHelper["ArtHelper"]
    end
    
    subgraph "Android Runtime"
        ART["ART Runtime"]
        JIT["JIT Compiler"]
    end
    
    App -->|"Uses"| DexposedBridge
    XposedAPI -->|"Compatible with"| DexposedBridge
    DexposedBridge -->|"Calls"| Epic
    Epic -->|"Manages"| ArtMethod
    Epic -->|"Uses"| Trampoline
    Trampoline -->|"Uses"| ShellCode
    ArtMethod -->|"Uses"| Offset
    Epic -->|"Dispatches via"| Entry
    Entry -->|"Calls"| EpicNative
    ArtMethod -->|"Uses"| EpicNative
    EpicNative -->|"Uses"| ArtHelper
    EpicNative -->|"Modifies"| ART
    EpicNative -->|"Controls"| JIT
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java](), [library/src/main/java/me/weishu/epic/art/Trampoline.java](), [library/src/main/cpp/epic.cpp]()

## Architectural Layers

Epic is structured in multiple layers, each with specific responsibilities:

```mermaid
classDiagram
    class "Java API Layer" {
        Provides high-level hooking API
        Compatible with Xposed API
    }
    
    class "Epic Core Layer" {
        Manages ArtMethod operations
        Handles method interception
        Creates and manages trampolines
    }
    
    class "JNI Bridge Layer" {
        Bridges Java and native code
        Exposes native functions to Java
    }
    
    class "Native Implementation Layer" {
        Performs low-level memory operations
        Interacts directly with ART
    }
    
    class "Android Runtime Layer" {
        Executes Java methods
        Manages JIT compilation
    }
    
    "Java API Layer" --> "Epic Core Layer"
    "Epic Core Layer" --> "JNI Bridge Layer"
    "JNI Bridge Layer" --> "Native Implementation Layer"
    "Native Implementation Layer" --> "Android Runtime Layer"
```

### Java API Layer

The Java API Layer provides a familiar Xposed-compatible interface for developers to hook methods and define hook callbacks.

| Component | Purpose |
|-----------|---------|
| DexposedBridge | Main entry point for hooking methods |
| XC_MethodHook | Base class for defining hook callbacks |
| MethodHookParam | Holds context for hooked method execution |

Sources: [library/build.gradle:45-45]()

### Epic Core Layer

The Epic Core Layer contains the main logic for method hooking, managing ArtMethod instances, and creating trampolines.

| Component | Purpose |
|-----------|---------|
| Epic | Central class that manages method hooking process |
| ArtMethod | Represents and manipulates ART method structures |
| Trampoline | Creates and installs trampolines for method redirection |
| ShellCode | Generates architecture-specific machine code |
| Entry/Entry64 | Bridge methods to handle method calls |

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:42-227](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:32-168]()

### JNI Bridge Layer

The JNI Bridge Layer connects Java code with native implementations through the JNI interface.

| Component | Purpose |
|-----------|---------|
| EpicNative | Exposes native functions to Java |

Sources: [library/src/main/cpp/epic.cpp:365-386]()

### Native Implementation Layer

The Native Implementation Layer contains the C++ code that directly interacts with the Android Runtime.

| Component | Purpose |
|-----------|---------|
| epic.cpp | Implements native methods for memory operations |
| art.cpp | Provides helper functions for ART interactions |
| fake_dlfcn.cpp | Enables dynamic loading of system libraries |

Sources: [library/src/main/cpp/epic.cpp:1-421]()

## Core Components and Interactions

The following diagram illustrates the relationships between the key components in Epic and how they interact during method hooking:

```mermaid
flowchart TD
    subgraph "Method Hooking Process"
        A["DexposedBridge.findAndHookMethod()"]
        B["Epic.hookMethod()"]
        C["ArtMethod.of()"]
        D["ArtMethod.backup()"]
        E["Create Trampoline"]
        F["Install Trampoline"]
        G["Redirect Method Entry"]
    end

    subgraph "Method Execution"
        H["Original Method Called"]
        I["Execute Trampoline"]
        J["Call Bridge Method"]
        K["Execute Hook Callbacks"]
        L["Optional Original Method"]
        M["Return Result"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    E --> F
    F --> G
    
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:74-84](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:51-72]()

### Epic Core

The `Epic` class serves as the central hub for the method hooking operation. It manages:

1. Method metadata storage
2. Backup method creation and management 
3. Trampoline creation and installation
4. Method entry point manipulation

Key functions:
- `hookMethod(Method/Constructor)`: Entry point for hooking a method
- `getBackMethod(ArtMethod)`: Retrieves the backup of a hooked method
- `getMethodInfo(long)`: Gets information about a hooked method

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:74-87](), [library/src/main/java/me/weishu/epic/art/Epic.java:176-188]()

### ArtMethod Manipulation

Epic manipulates ART's internal method structures to redirect method calls:

```mermaid
classDiagram
    class ArtMethod {
        +long address
        +of(Method) ArtMethod
        +of(Constructor) ArtMethod
        +backup() ArtMethod
        +compile() boolean
        +getEntryPointFromQuickCompiledCode() long
        +setEntryPointFromQuickCompiledCode(long) void
        +makePrivate() void
    }
    
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        -Map scripts
        +hookMethod(Method) boolean
        +getMethodInfo(long) MethodInfo
    }
    
    Epic --> ArtMethod : manages
```

During method hooking, Epic:
1. Creates an `ArtMethod` representation of the target method
2. Ensures the method is resolved and compiled
3. Creates a backup of the original method
4. Either directly modifies the method's entry point or uses in-place jump instructions

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:83-141]()

### Trampoline Mechanism

The `Trampoline` class is responsible for creating and installing the code that redirects method execution:

```mermaid
classDiagram
    class Trampoline {
        -ShellCode shellCode
        -long jumpToAddress
        -byte[] originalCode
        +install(ArtMethod) boolean
        -byte[] create()
        -boolean activate()
        -byte[] createTrampoline(ArtMethod)
    }
    
    class ShellCode {
        +sizeOfDirectJump() int
        +sizeOfBridgeJump() int
        +createDirectJump(long) byte[]
        +createBridgeJump(long, long, long, long) byte[]
        +createCallOrigin(long, byte[]) byte[]
    }
    
    Trampoline --> ShellCode : uses
```

The trampoline mechanism works by:
1. Creating architecture-specific machine code to jump to bridge methods
2. Installing this code either by modifying method entry points or inserting jump instructions
3. Preserving the original code to allow calling the original method implementation

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java:32-168]()

### Native Support

Epic relies heavily on native code to interact with the ART runtime. The native component:

1. Performs memory operations (allocation, reading, writing)
2. Manages thread suspension during critical operations
3. Interacts with the JIT compiler
4. Modifies memory protection to allow code modification

Key native functions exposed to Java:
- Memory operations: `memget`, `memput`, `mmap`, `munmap`
- Method compilation: `compileMethod`
- Thread management: `suspendAll`, `resumeAll`
- Code modification: `activateNative`, `cacheflush`

Sources: [library/src/main/cpp/epic.cpp:365-386]()

## Architecture-Specific Support

Epic provides different implementations for different CPU architectures:

```mermaid
graph TD
    ShellCode["ShellCode (Abstract)"]
    Thumb2["Thumb2 (32-bit ARM)"]
    Arm64["Arm64 (64-bit ARM)"]
    
    ShellCode --> Thumb2
    ShellCode --> Arm64
```

The framework determines the appropriate implementation during initialization:

```java
static {
    boolean isArm = true; // TODO: 17/11/21 TODO
    int apiLevel = Build.VERSION.SDK_INT;
    boolean thumb2 = true;
    if (isArm) {
        if (Runtime.is64Bit()) {
            ShellCode = new Arm64();
        } else if (Runtime.isThumb2()) {
            ShellCode = new Thumb2();
        } else {
            thumb2 = false;
            ShellCode = new Thumb2();
            Logger.w(TAG, "ARM32, not support now.");
        }
    }
}
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:53-72](), [library/build.gradle:14-18]()

## Cross-Version Support

Epic supports Android versions 5.0 (API 21) through 11 (API 30) by adapting to different ART implementations:

```mermaid
graph LR
    Epic["Epic Framework"] --> AdaptL["Android 5.0 (Lollipop)"]
    Epic --> AdaptM["Android 6.0 (Marshmallow)"]
    Epic --> AdaptN["Android 7.0-7.1 (Nougat)"]
    Epic --> AdaptO["Android 8.0-8.1 (Oreo)"]
    Epic --> AdaptP["Android 9.0 (Pie)"]
    Epic --> AdaptQ["Android 10 (Q)"]
    Epic --> AdaptR["Android 11 (R)"]
```

The native component detects the API level and adjusts its behavior accordingly:

```cpp
void init_entries(JNIEnv *env) {
    char api_level_str[5];
    __system_property_get("ro.build.version.sdk", api_level_str);
    api_level = atoi(api_level_str);
    LOGV("api level: %d", api_level);
    ArtHelper::init(env, api_level);
    // API-specific adaptations...
}
```

Sources: [library/src/main/cpp/epic.cpp:82-138](), [library/build.gradle:6-13]()

## Architecture Limitations

The Epic framework has several inherent limitations due to its approach:

1. **Short methods**: Methods with fewer than 8 bytes of instructions on Thumb2 or 16 bytes on ARM64 cannot be hooked directly.
2. **Fully inlined methods**: Methods that are completely inlined by the compiler cannot be hooked.
3. **Architecture support**: Only Thumb-2 and ARM64 architectures are supported; x86, x86_64, MIPS, and MIPS64 are not supported.

These limitations are inherent to the inline hooking approach used by Epic and affect its usability in certain scenarios.

Sources: [README.md:107-111](), [README_cn.md:84-87]()

## Summary

Epic provides a comprehensive method hooking framework for Android by combining:

1. A Java API layer compatible with Xposed, making it familiar to developers
2. A core layer that manages method information and hooking logic
3. A native implementation layer that performs the necessary low-level operations

This architecture allows Epic to intercept method calls at runtime, enabling aspect-oriented programming without modifying application source code. The framework supports Android 5.0 through 11 on ARM-based devices, with specific implementations for 32-bit (Thumb2) and 64-bit (ARM64) architectures.

---

