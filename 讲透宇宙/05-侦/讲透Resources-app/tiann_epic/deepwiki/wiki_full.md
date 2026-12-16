# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [library/build.gradle](library/build.gradle)
- [library/src/main/java/me/weishu/epic/art/Epic.java](library/src/main/java/me/weishu/epic/art/Epic.java)
- [library/src/main/java/me/weishu/epic/art/Trampoline.java](library/src/main/java/me/weishu/epic/art/Trampoline.java)

</details>



Epic is a runtime Aspect-Oriented Programming (AOP) framework for Android applications that allows hooking Java methods at runtime without modifying the original code. It is the continuation of [Dexposed](https://github.com/alibaba/dexposed) on ART (Android Runtime), supporting Android versions 5.0 through 11.

This page introduces the Epic framework, its purpose, and its high-level architecture.

## Purpose and Scope

Epic provides a non-invasive way to intercept method calls in Android applications. Unlike traditional AOP approaches that require compile-time weaving or bytecode manipulation, Epic works directly with the Android Runtime (ART) to modify method behavior at runtime.

Key capabilities include:
- Intercepting method calls in both your app code and Android framework code
- Executing custom code before and after method execution
- Modifying method parameters and return values
- Supporting both instance and static methods

Common use cases for Epic include:
- Implementing AOP programming patterns
- Instrumentation for testing and performance monitoring
- Security auditing and sensitive API monitoring
- Runtime debugging and analysis

For specific usage examples, see [Example Usage](#5.2).

## High-Level Architecture

Epic operates by manipulating ART internals to redirect method calls to custom bridge methods. The framework is organized into several layers:

```mermaid
graph TD
    subgraph "API Layer"
        DB["DexposedBridge"]
        XCM["XC_MethodHook"]
        MHP["MethodHookParam"]
    end
    
    subgraph "Core Layer"
        Epic["Epic"]
        AM["ArtMethod"]
        TR["Trampoline"]
        OF["Offset"]
    end
    
    subgraph "Entry Layer"
        EN["Entry/Entry64"]
        SC["ShellCode"]
    end
    
    subgraph "Native Layer"
        EN_N["EpicNative"]
    end
    
    subgraph "Android Runtime"
        ART["ART Runtime"]
    end
    
    DB -->|"Uses"| Epic
    Epic -->|"Manages"| AM
    Epic -->|"Creates"| TR
    TR -->|"Uses"| SC
    TR -->|"Redirects to"| EN
    EN -->|"Calls"| EN_N
    EN_N -->|"Modifies"| ART
    AM -->|"Uses"| OF
    XCM -->|"Provides callbacks"| DB
    DB -->|"Creates"| MHP
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java](), [library/src/main/java/me/weishu/epic/art/Trampoline.java]()

## Key Components

### DexposedBridge

This is the primary API class that developers interact with. It provides methods for hooking Java methods and constructors, and is designed to be compatible with the Xposed API.

### Epic Core

The `Epic` class serves as the central component of the framework, managing method hooking operations:

```mermaid
classDiagram
    class Epic {
        -backupMethodsMapping: Map
        -originSigs: Map
        -scripts: Map
        +hookMethod(Method): boolean
        +hookMethod(Constructor): boolean
        +getMethodInfo(long): MethodInfo
    }
    
    class ArtMethod {
        -address: long
        +of(Method): ArtMethod
        +backup(): ArtMethod
        +ensureResolved(): void
        +compile(): boolean
        +getEntryPointFromQuickCompiledCode(): long
        +setEntryPointFromQuickCompiledCode(long): void
    }
    
    class Trampoline {
        -shellCode: ShellCode
        -jumpToAddress: long
        -originalCode: byte[]
        +install(ArtMethod): boolean
        -activate(): boolean
    }
    
    Epic --> ArtMethod: uses
    Epic --> Trampoline: creates
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:42-227]()

### Method Hooking Process

When a method is hooked, the following process occurs:

```mermaid
sequenceDiagram
    participant App as Application
    participant DB as DexposedBridge
    participant Epic as Epic Core
    participant AM as ArtMethod
    participant TR as Trampoline
    participant EN as Entry
    
    App->>DB: findAndHookMethod()
    DB->>Epic: hookMethod()
    Epic->>AM: of(Method)
    Epic->>AM: ensureResolved()
    Epic->>AM: compile()
    Epic->>AM: backup()
    Epic->>TR: create & install()
    
    Note over App,EN: Later, when method is called...
    
    AM->>TR: call via trampoline
    TR->>EN: redirect to bridge method
    EN->>DB: handleHookedArtMethod()
    DB->>App: call beforeHookedMethod callback
    DB->>AM: optionally call original method
    DB->>App: call afterHookedMethod callback
    App-->>DB: return result
    DB-->>EN: return to caller
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:74-141](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:51-72]()

## Supported Platforms and Limitations

Epic supports:
- Android versions 5.0 to 11
- ARM (Thumb-2) and ARM64 architectures

| Component | Supported | Notes |
|-----------|-----------|-------|
| Android Versions | 5.0 - 11 | Compatible with modern Android versions |
| ARM (Thumb-2) | ✓ | Primary supported architecture |
| ARM64 | ✓ | Fully supported |
| ARM32 | ✗ | Not currently supported |
| x86/x86_64 | ✗ | Not supported |
| MIPS/MIPS64 | ✗ | Not supported |

Notable limitations:
- Short methods (instructions less than 8 bytes on Thumb-2 or less than 16 bytes on ARM64) cannot be hooked
- Fully inlined methods cannot be intercepted
- Cannot be used on Android emulators with x86 architecture

Sources: [README.md:100-111](), [README_cn.md:80-87](), [library/build.gradle:14-18]()

## Technical Implementation

Epic manipulates the ART runtime by modifying method entry points and creating trampolines to redirect method calls. This is achieved through a combination of Java reflection, JNI, and native code.

Key technical aspects:
- Uses reflection to obtain method references
- Employs JNI to interact with native code
- Creates architecture-specific shellcode for method redirection
- Manages method backups to allow calling original implementations
- Handles different method return types through specialized bridge methods

For more detailed implementation information, see [Method Hooking Mechanism](#2.1) and [ART Integration](#2.2).

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:83-141](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:146-167]()

---

# Page: System Architecture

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

# Page: Method Hooking Mechanism

# Method Hooking Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/java/me/weishu/epic/art/Epic.java](library/src/main/java/me/weishu/epic/art/Epic.java)
- [library/src/main/java/me/weishu/epic/art/Trampoline.java](library/src/main/java/me/weishu/epic/art/Trampoline.java)
- [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java](library/src/main/java/me/weishu/epic/art/method/ArtMethod.java)

</details>



This document describes the core method hooking mechanism in Epic - how it intercepts and modifies method calls at runtime. The mechanism allows for code to be injected before and/or after a target method executes, without modifying the original application's code.

For information about integration with the Android Runtime, see [ART Integration](#2.2).

## Core Components

The method hooking mechanism consists of several key components:

```mermaid
classDiagram
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        -Map scripts
        +hookMethod(Method)
        +hookMethod(Constructor)
        +getMethodInfo(long)
    }
    
    class ArtMethod {
        -long address
        +of(Method)
        +of(Constructor)
        +backup()
        +ensureResolved()
        +compile()
        +setEntryPointFromQuickCompiledCode(long)
    }
    
    class Trampoline {
        -ShellCode shellCode
        -long jumpToAddress
        -byte[] originalCode
        +install(ArtMethod)
        -activate()
    }
    
    class ShellCode {
        +createDirectJump(long)
        +createBridgeJump(long, long, long, long)
        +createCallOrigin(long, byte[])
    }
    
    class Entry {
        +static getBridgeMethod(Class)
    }
    
    class Entry64 {
        +static getBridgeMethod(Class)
    }
    
    Epic --> ArtMethod : creates
    Epic --> Trampoline : uses
    Trampoline --> ShellCode : uses
    Trampoline --> Entry : calls bridge method
    Trampoline --> Entry64 : calls bridge method for 64-bit
    ArtMethod --> Epic : reports method info
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:42-213](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:41-505](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:32-168]()

### Epic

The central coordinator of the hooking mechanism. It's responsible for:
- Managing the hooking process
- Tracking original methods and their backups
- Providing method information for callbacks

### ArtMethod

Represents a Java method (or constructor) in the ART runtime. Provides functionality to:
- Access and modify method properties
- Create backups of methods
- Manipulate method entry points
- Force method compilation

### Trampoline

Creates and manages the runtime redirection of method calls by:
- Generating architecture-specific machine code
- Installing hooks into memory
- Activating hooks by modifying method entry points or code

### ShellCode

Provides architecture-specific code generation (ARM, ARM64, Thumb2) for:
- Direct jumps to redirect method calls
- Bridge jumps to facilitate callback mechanisms
- Original method invocation

### Entry / Entry64

Contains bridge methods that handle the transition between hooked methods and user callbacks, with different implementations for 32-bit and 64-bit architectures.

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:42-213](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:41-505](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:32-168]()

## Method Hooking Process

The hooking process involves several steps to intercept method execution:

```mermaid
sequenceDiagram
    participant Epic
    participant ArtMethod
    participant Trampoline
    participant ShellCode
    participant NativeLayer

    Epic->>ArtMethod: of(Method/Constructor)
    Epic->>ArtMethod: ensureResolved()
    Note over Epic,ArtMethod: Force static methods to be resolved
    Epic->>ArtMethod: compile()
    Note over Epic,ArtMethod: Ensure method is compiled, not interpreted
    Epic->>ArtMethod: backup()
    Note over Epic,ArtMethod: Create a backup of the original method
    Epic->>Trampoline: new Trampoline(shellCode, entryPoint)
    Epic->>Trampoline: install(artOrigin)
    Trampoline->>ShellCode: createBridgeJump(...)
    Trampoline->>ShellCode: createCallOrigin(...)
    
    alt Small method
        Trampoline->>ArtMethod: setEntryPointFromQuickCompiledCode(trampolineAddress)
        Note over Trampoline,ArtMethod: Direct modification of entry point
    else Large method
        Trampoline->>NativeLayer: activateNative(jumpToAddress, trampolineAddress, ...)
        Note over Trampoline,NativeLayer: Modify method code to jump to trampoline
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:74-141](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:51-72]()

### 1. Method Resolution and Preparation

When `Epic.hookMethod()` is called:

1. It creates an `ArtMethod` representing the target method.
2. For static methods, it ensures the method is resolved by calling `ensureResolved()`.
3. If needed, it compiles the method to avoid interpreter mode using `compile()`.
4. It creates a backup of the original method with `backup()`.

### 2. Trampoline Creation

A `Trampoline` is created to handle the redirection of method calls:

1. It stores the original method's code.
2. It generates architecture-specific shell code for:
   - Jumping to the bridge methods
   - Calling the original method implementation

### 3. Hook Installation

The hook is installed by one of two methods:

1. **For small methods**: The method's entry point is directly modified to point to the trampoline.
2. **For larger methods**: The original method's code is modified to jump to the trampoline, requiring thread suspension during modification.

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:74-141](), [library/src/main/java/me/weishu/epic/art/Trampoline.java:51-72](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:114-188]()

## Runtime Execution Flow

When a hooked method is called, execution follows this path:

```mermaid
flowchart TD
    A["Application calls\nhooked method"] --> B["Jump to Trampoline"]
    B --> C["Execute bridge jump code"]
    C --> D["Call appropriate\nbridge method in Entry/Entry64"]
    D --> E["DexposedBridge.handleHookedArtMethod()"]
    E --> F["Execute beforeHookedMethod\ncallbacks"]
    
    F --> G{{"Return\nEarly?"}}
    G -->|Yes| J["Return modified result"]
    G -->|No| H["Call original method\nusing backup"]
    H --> I["Execute afterHookedMethod\ncallbacks"]
    I --> J
    J --> K["Return to caller"]
```

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java:146-167]()

### 1. Redirection

When the hooked method is called, the execution is redirected:
- Either through a modified entry point
- Or via a jump instruction inserted at the beginning of the method

### 2. Trampoline Execution

The trampoline code:
1. Captures the method context (ArtMethod address, this object, arguments)
2. Calls the appropriate bridge method based on return type

### 3. Bridge Method

The bridge method in `Entry` or `Entry64`:
1. Packages method information and arguments
2. Calls back to `DexposedBridge.handleHookedArtMethod()`

### 4. Hook Callbacks

The `DexposedBridge` handles the execution of callbacks:
1. Executes `beforeHookedMethod` callbacks
2. Optionally calls the original method implementation
3. Executes `afterHookedMethod` callbacks
4. Returns the (possibly modified) result

### 5. Return

The result flows back through the chain:
1. From callbacks back to the bridge method
2. From the bridge method back to the trampoline
3. From the trampoline back to the original caller

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java:146-167]()

## Technical Implementation Details

### Method Backup

One critical aspect of the hooking mechanism is creating a backup of the original method:

```mermaid
flowchart TD
    A["ArtMethod.backup()"] --> B["Create new Method object"]
    B --> C["Copy all fields from\noriginal method"]
    C --> D["Create new ArtMethod\nwrapping the new Method"]
    D --> E["Copy ART native data\n(copy memory data)"]
    E --> F["Make the backup method private"]
    F --> G["Return backup ArtMethod"]
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:114-188]()

The backup process:
1. Creates a new `Method` or `Constructor` object
2. Copies all fields from the original method
3. For Android N and above, copies the native memory associated with the ART method
4. Makes the backup method private to avoid accidental calls

This backup is used when the original method needs to be invoked from hook callbacks.

### Memory Management

The trampoline code requires careful memory management:

1. **Allocation**: Memory is allocated for the trampoline code using `EpicNative.map()`
2. **Code Generation**: Architecture-specific shell code is generated
3. **Installation**: Code is written into the allocated memory
4. **Activation**: For large methods, threads are suspended during code modification

The trampoline memory is managed in a way that:
- Ensures it's executable (has proper memory protection)
- Properly handles finalization to free memory
- Can accommodate multiple hooked methods in a single allocation

Sources: [library/src/main/java/me/weishu/epic/art/Trampoline.java:74-129]()

### Architecture-Specific Considerations

Epic supports different CPU architectures with specific implementations:

| Architecture | Implementation | Notes |
|--------------|----------------|-------|
| ARM64 | Arm64 ShellCode | Used on 64-bit ARM devices |
| ARM32 (Thumb2) | Thumb2 ShellCode | Used on 32-bit ARM devices with Thumb2 |
| ARM32 (non-Thumb2) | Limited support | Noted as "not supported now" |

The framework automatically detects the device architecture and selects the appropriate ShellCode implementation.

Sources: [library/src/main/java/me/weishu/epic/art/Epic.java:53-72]()

## Summary

The method hooking mechanism in Epic provides a powerful way to intercept method calls at runtime. It works by:

1. Creating a representation of the target method using `ArtMethod`
2. Backing up the original method implementation
3. Creating a trampoline that redirects method calls
4. Installing the hook by modifying either the method entry point or its code
5. Routing execution through bridge methods that handle callbacks

This allows application code to be modified at runtime without changing the original source code, enabling a wide range of dynamic behaviors and modifications.

---

# Page: ART Integration

# ART Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/cpp/art.cpp](library/src/main/cpp/art.cpp)
- [library/src/main/cpp/art.h](library/src/main/cpp/art.h)
- [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java](library/src/main/java/me/weishu/epic/art/method/ArtMethod.java)
- [library/src/main/java/me/weishu/epic/art/method/Offset.java](library/src/main/java/me/weishu/epic/art/method/Offset.java)

</details>



## Purpose and Scope

This document details how the Epic framework integrates with the Android Runtime (ART) to enable method hooking. It covers the memory layout manipulation of ART methods, version-specific compatibility strategies, and the mechanisms used to interact with the Android Runtime across different Android versions. For information about the higher-level method hooking mechanism, see [Method Hooking Mechanism](#2.1).

## ART Architecture Overview

The Android Runtime (ART) is the application runtime environment used by Android since version 5.0 (Lollipop). Unlike its predecessor Dalvik, ART uses ahead-of-time (AOT) compilation to translate application bytecode into native machine code during installation, though it still supports just-in-time (JIT) compilation.

```mermaid
graph TD
    subgraph "Epic Framework"
        Epic["Epic Core"]
        ArtMethod["ArtMethod"]
        Offset["Offset"]
    end
    
    subgraph "JNI Bridge"
        EpicNative["EpicNative"]
    end
    
    subgraph "Native Layer"
        ArtHelper["ArtHelper"]
        Runtime["ART Runtime Instance"]
        ClassLinker["ClassLinker"]
        JitCodeCache["JIT Code Cache"]
        Heap["Heap"]
    end
    
    Epic --> ArtMethod
    ArtMethod --> Offset
    ArtMethod --> EpicNative
    EpicNative --> ArtHelper
    ArtHelper --> Runtime
    Runtime --> ClassLinker
    Runtime --> JitCodeCache
    Runtime --> Heap
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java](), [library/src/main/java/me/weishu/epic/art/method/Offset.java](), [library/src/main/cpp/art.h](), [library/src/main/cpp/art.cpp]()

## ArtMethod and Memory Layout

In ART, Java methods are represented by the internal `art::ArtMethod` structure. Epic's core integration with ART involves manipulating these structures to redirect method execution.

```mermaid
classDiagram
    class ArtMethod {
        -long address
        -Constructor constructor
        -Method method
        -ArtMethod origin
        +of(Method) ArtMethod
        +of(Constructor) ArtMethod
        +backup() ArtMethod
        +compile() boolean
        +getEntryPointFromQuickCompiledCode() long
        +setEntryPointFromQuickCompiledCode(long) void
        +makePrivate() void
        +ensureResolved() void
    }
    
    class Offset {
        +static ART_QUICK_CODE_OFFSET
        +static ART_ACCESS_FLAG_OFFSET
        +static ART_JNI_ENTRY_OFFSET
        +static read(long, Offset) long
        +static write(long, Offset, long) void
        -initFields() void
    }
    
    ArtMethod --> Offset : uses to access/modify memory
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:41-505](), [library/src/main/java/me/weishu/epic/art/method/Offset.java:33-233]()

## Version-Specific Memory Layouts

A key challenge in ART integration is handling different memory layouts across Android versions. The `Offset` class manages these differences by providing version-specific offsets.

### Memory Layout Table

| Android Version | API Level | ART_QUICK_CODE_OFFSET (64/32-bit) | ART_ACCESS_FLAG_OFFSET | ART_JNI_ENTRY_OFFSET (64/32-bit) |
|-----------------|-----------|----------------------------------|------------------------|--------------------------------|
| Android 12 (S)  | 31        | 24/20                            | 4                      | 16/16                           |
| Android 11 (R)  | 30        | 32/24                            | 4                      | 24/20                           |
| Android 10 (Q)  | 29        | 32/24                            | 4                      | 24/20                           |
| Android 9 (P)   | 28        | 32/24                            | 4                      | 24/20                           |
| Android 8.1 (O_MR1) | 27    | 40/28                            | 4                      | 32/24                           |
| Android 8.0 (O) | 26        | 40/28                            | 4                      | 32/24                           |
| Android 7.1 (N_MR1) | 25    | 48/32                            | 4                      | 40/28                           |
| Android 7.0 (N) | 24        | 48/32                            | 4                      | 40/28                           |
| Android 6.0 (M) | 23        | 48/36                            | 12                     | 40/32                           |
| Android 5.1 (LOLLIPOP_MR1) | 22 | 56/44                        | 20                     | 44/40                           |
| Android 5.0 (LOLLIPOP) | 21  | 40/40                           | 56                     | 32/32                           |
| Android 4.4 (KITKAT) | 19   | 32/32                            | 28                     | -                               |

Sources: [library/src/main/java/me/weishu/epic/art/method/Offset.java:111-232]()

## Memory Access Mechanism

Epic reads and writes to ART method memory locations using a combination of Java and native code:

```mermaid
sequenceDiagram
    participant AM as ArtMethod
    participant OS as Offset
    participant EN as EpicNative
    participant Native as Native Memory
    
    AM->>OS: getEntryPointFromQuickCompiledCode()
    OS->>OS: Calculate address (base + offset)
    OS->>EN: get(address, length)
    EN->>Native: memcpy
    Native-->>EN: Return bytes
    EN-->>OS: Return bytes
    OS->>OS: Parse bytes to long
    OS-->>AM: Return entry point
    
    AM->>OS: setEntryPointFromQuickCompiledCode(trampolineAddress)
    OS->>OS: Calculate address (base + offset)
    OS->>OS: Convert long to bytes
    OS->>EN: put(bytes, address)
    EN->>Native: memcpy
```

Sources: [library/src/main/java/me/weishu/epic/art/method/Offset.java:86-109](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:403-412]()

## ART Runtime Access

Epic needs access to the ART runtime instance to interact with various components like the JIT compiler. The `ArtHelper` class provides this access:

```mermaid
graph TD
    subgraph "Native Code"
        Init["ArtHelper::init()"] --> GetJavaVM["Get JavaVM from JNIEnv"]
        GetJavaVM --> ExtractRuntime["Extract runtime from JavaVMExt"]
        ExtractRuntime --> StoreReference["Store runtime_instance_"]
        
        RuntimeAccess["Runtime Access Methods"] --> GetClassLinker["getClassLinker()"]
        RuntimeAccess --> GetJitCodeCache["getJitCodeCache()"]
        RuntimeAccess --> GetHeap["getHeap()"]
        
        VersionSpecific["Version-specific Handling"] --> Pre30["Pre-Android 11"]
        VersionSpecific --> Post30["Android 11+"]
        Post30 --> FindVMOffset["Find java_vm_ offset"]
        FindVMOffset --> CalculateRuntimeAddress["Calculate runtime instance address"]
    end
```

Sources: [library/src/main/cpp/art.h:151-163](), [library/src/main/cpp/art.cpp:40-103]()

## Method Hooking Process

The core of Epic's ART integration is the process of hooking a method by manipulating its entry point:

```mermaid
sequenceDiagram
    participant Epic as Epic Core
    participant AM as ArtMethod
    participant OS as Offset
    participant EN as EpicNative
    
    Epic->>AM: of(Method/Constructor)
    AM->>AM: init()
    AM->>EN: getMethodAddress()
    Epic->>AM: ensureResolved()
    Note over AM: Force static methods to be resolved
    Epic->>AM: compile()
    Note over AM: Force JIT compilation
    Epic->>AM: backup()
    Note over AM: Create backup of original method
    Epic->>AM: getEntryPointFromQuickCompiledCode()
    AM->>OS: read(address, ART_QUICK_CODE_OFFSET)
    Epic->>AM: setEntryPointFromQuickCompiledCode(trampolineAddress)
    AM->>OS: write(address, ART_QUICK_CODE_OFFSET, trampolineAddress)
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:101-112](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:238-244](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:383-397](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:403-412]()

## Method Backup Mechanism

To allow calling the original method after hooking, Epic creates a backup of the ART method:

```mermaid
graph TD
    subgraph "Backup Process"
        BackupMethod["backup() Method"] --> CreateNew["Create new Method object"]
        CreateNew --> CopyFields["Copy fields from original Method"]
        CopyFields --> CopyArtMethod["Copy ArtMethod data"]
        CopyArtMethod --> MakePrivate["Make method private"]
    end
    
    subgraph "API Version Handling"
        CheckAPI["Check Android API Level"] --> Pre23["API < 23"]
        CheckAPI --> Post23["API >= 23"]
        
        Pre23 --> UseArtMethodClass["Use java.lang.reflect.ArtMethod"]
        Post23 --> CreateMethodDirectly["Create Method directly"]
        Post23 --> AllocMemory["Allocate native memory"]
        AllocMemory --> CopyNativeData["Copy native data"]
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:114-188]()

## Runtime Version Detection and Adaptation

Epic adaptively handles different Android versions by detecting the runtime version and adjusting its behavior accordingly:

```mermaid
graph TD
    subgraph "Version Detection"
        CheckBuildVersion["Check Build.VERSION.SDK_INT"] --> ConfigureOffsets["Configure appropriate offsets"]
        ConfigureOffsets --> Check64Bit["Check if 64-bit runtime"]
        Check64Bit --> Set64BitOffsets["Set 64-bit specific offsets"]
        Check64Bit --> Set32BitOffsets["Set 32-bit specific offsets"]
    end
    
    subgraph "Native Runtime Structures"
        Runtime7X["Runtime_7X structure"] --> Pre26["Android < 8.0"]
        Runtime8X["Runtime_8X structure"] --> Pre30["Android 8.0-10"]
        PartialRuntimeR["PartialRuntimeR structure"] --> Post30["Android 11+"]
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/method/Offset.java:111-232](), [library/src/main/cpp/art.h:31-145](), [library/src/main/cpp/art.cpp:40-103]()

## Method Size Determination

Epic needs to know the size of an `art::ArtMethod` structure to properly manipulate it. This is determined using a clever "rule method" technique:

```mermaid
graph TD
    subgraph "ArtMethod Size Determination"
        GetSize["getArtMethodSize()"] --> Rule1["Define rule1() method"]
        GetSize --> Rule2["Define rule2() method"]
        Rule1 --> GetAddresses["Get addresses of both methods"]
        Rule2 --> GetAddresses
        GetAddresses --> CalculateDifference["Calculate address difference"]
        CalculateDifference --> ReturnSize["Return size"]
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:437-449](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:451-457]()

## Challenges and Considerations

### Version Compatibility

ART has evolved significantly across Android versions, with changes to memory layout and behavior. Epic handles this by:

1. Using version-specific offsets defined in the `Offset` class
2. Implementing version-specific strategies for accessing the runtime
3. Providing different implementation approaches for Android versions before and after specific API levels

### Garbage Collection

Android's garbage collector can move objects in memory, potentially affecting method addresses. Epic addresses this by checking method addresses during invocation and updating if needed:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    if (origin != null) {
        byte[] currentAddress = EpicNative.get(origin.address, 4);
        byte[] backupAddress = EpicNative.get(address, 4);
        if (!Arrays.equals(currentAddress, backupAddress)) {
            // Address moved by GC, update the backup
            EpicNative.put(currentAddress, address);
        }
    }
}
```

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:257-272]()

### JIT Compilation

Methods can be interpreted or compiled, and entry points can change. Epic handles this by:

1. Forcing compilation of methods before hooking via the `compile()` method
2. Ensuring static methods are resolved before hooking via `ensureResolved()`

Sources: [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:238-244](), [library/src/main/java/me/weishu/epic/art/method/ArtMethod.java:383-397]()

## Conclusion

Epic's ART integration provides a sophisticated system for method hooking across multiple Android versions. By precisely manipulating the memory layout of ART method structures and adapting to version-specific differences, Epic can reliably intercept and modify method calls at runtime. This integration layer serves as the foundation for the higher-level method hooking API provided by the Epic framework.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [library/build.gradle](library/build.gradle)
- [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java](library/src/main/java/com/taobao/android/dexposed/utility/Logger.java)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the Epic API, which enables runtime method hooking in Android applications. Epic is a powerful runtime Aspect-Oriented Programming (AOP) framework that allows for non-invasive interception and modification of Java method calls at runtime.

This reference covers the public API that developers will use to implement method hooking in their applications. For information about the internal implementation details, see [Implementation Details](#4), and for practical guidance on using Epic in projects, see [Usage Guide](#5).

## API Components Overview

The Epic API consists of several core components that work together to provide method hooking functionality:

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class, String, Object...)
        +hookAllConstructors(Class, XC_MethodHook)
        +findAndHookConstructor(Class, Object...)
        +handleHookedArtMethod(Object, Object, Object[])
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
        +callOriginalMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object)
        +setThrowable(Throwable)
        +hasThrowable()
        +getResult()
    }
    
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        +hookMethod(Method)
        +hookMethod(Constructor)
        +getMethodInfo(long)
    }
    
    DexposedBridge --> XC_MethodHook : uses
    DexposedBridge --> MethodHookParam : creates
    DexposedBridge --> Epic : calls
    XC_MethodHook --> MethodHookParam : manipulates
```

Sources: [README.md:52-96](), [README_cn.md:29-76]()

## API Flow

The following diagram illustrates the typical flow when using the Epic API to hook methods:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Bridge as "DexposedBridge"
    participant Hook as "XC_MethodHook"
    participant Epic as "Epic Core"
    participant Original as "Original Method"
    
    App->>Bridge: findAndHookMethod(Class, methodName, callback)
    Bridge->>Epic: hookMethod(Method/Constructor)
    Epic-->>Bridge: Success/Failure
    
    Note over App, Original: Later, when method is called...
    
    App->>Original: Call method()
    Original->>Bridge: Intercept and redirect
    Bridge->>Hook: beforeHookedMethod(param)
    Hook-->>Bridge: Modified parameters (optional)
    
    alt Original method is called
        Bridge->>Original: Call with (possibly modified) parameters
        Original-->>Bridge: Return result
    else Original method is skipped
        Note over Bridge: Skip original method
    end
    
    Bridge->>Hook: afterHookedMethod(param)
    Hook-->>Bridge: Modified result (optional)
    Bridge-->>App: Return (possibly modified) result
```

Sources: [README.md:52-96](), [README_cn.md:29-76]()

## Core API Classes

### DexposedBridge

The `DexposedBridge` class serves as the main entry point for using Epic. It provides methods for hooking Java methods and constructors.

#### Methods

| Method | Description |
|--------|-------------|
| `findAndHookMethod(Class<?> clazz, String methodName, Object... parameterTypesAndCallback)` | Finds and hooks a method of the specified class with the given name and parameter types. The last argument should be an instance of `XC_MethodHook`. |
| `hookAllConstructors(Class<?> clazz, XC_MethodHook callback)` | Hooks all constructors of the specified class. |
| `findAndHookConstructor(Class<?> clazz, Object... parameterTypesAndCallback)` | Finds and hooks a constructor of the specified class with the given parameter types. The last argument should be an instance of `XC_MethodHook`. |
| `handleHookedArtMethod(Object artMethod, Object thisObject, Object[] args)` | Internal method that handles the invocation of a hooked method. This is called by the framework and generally should not be called directly. |

#### Usage Example

```java
// Hook the Thread class's run method
DexposedBridge.findAndHookMethod(Thread.class, "run", new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " is starting");
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " has finished");
    }
});

// Hook all constructors of the Thread class
DexposedBridge.hookAllConstructors(Thread.class, new XC_MethodHook() {
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " was created");
    }
});
```

Sources: [README.md:52-83](), [README_cn.md:29-58]()

### XC_MethodHook

The `XC_MethodHook` class defines callbacks for hooked methods. Subclass this to implement your own hook behavior.

#### Methods

| Method | Description |
|--------|-------------|
| `beforeHookedMethod(MethodHookParam param)` | Called before the hooked method is executed. Override this to perform operations before the original method. |
| `afterHookedMethod(MethodHookParam param)` | Called after the hooked method is executed. Override this to perform operations after the original method. |

#### Usage Example

See the examples in the DexposedBridge section above, which demonstrate subclassing `XC_MethodHook` and implementing its callback methods.

Sources: [README.md:52-67](), [README_cn.md:29-43]()

### MethodHookParam

The `MethodHookParam` class contains information about the hooked method call, allowing you to access and modify parameters, the return value, and handle exceptions.

#### Properties

| Property | Description |
|----------|-------------|
| `thisObject` | The object instance on which the method was called (null for static methods). |
| `args` | An array of the arguments passed to the method. |
| `result` | The result of the method call. This can be modified in `afterHookedMethod`. |
| `throwable` | Any exception thrown by the method. This can be modified in `afterHookedMethod`. |

#### Methods

| Method | Description |
|--------|-------------|
| `setResult(Object result)` | Sets a custom result that will be returned to the caller. |
| `setThrowable(Throwable throwable)` | Sets a custom exception that will be thrown to the caller. |
| `hasThrowable()` | Returns whether the method threw an exception. |
| `getResult()` | Gets the current result of the method call. |

#### Usage Example

```java
DexposedBridge.findAndHookMethod(SomeClass.class, "someMethod", String.class, int.class, new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Get the parameters
        String stringArg = (String) param.args[0];
        int intArg = (int) param.args[1];
        
        // Modify a parameter
        param.args[0] = stringArg + " (modified)";
        
        // Skip the original method and return a custom result
        param.setResult("Custom result");
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        // Check if the method threw an exception
        if (param.hasThrowable()) {
            // Handle or modify the exception
            param.setThrowable(new RuntimeException("Custom exception"));
        } else {
            // Get and modify the result
            Object originalResult = param.getResult();
            param.setResult("Modified: " + originalResult);
        }
    }
});
```

Sources: [README.md:52-67](), [README_cn.md:29-43]()

## Internal API Components

While the following components are part of Epic's internal implementation, understanding them can be helpful for advanced usage:

```mermaid
classDiagram
    class Epic {
        -Map backupMethodsMapping
        -Map originSigs
        -Map scripts
        +hookMethod(Method)
        +hookMethod(Constructor)
        +getMethodInfo(long)
    }
    
    class ArtMethod {
        -long address
        +static of(Method) ArtMethod
        +static of(Constructor) ArtMethod
        +backup() ArtMethod
        +compile() boolean
        +getEntryPointFromQuickCompiledCode() long
        +setEntryPointFromQuickCompiledCode(long) void
        +makePrivate() void
    }
    
    class Entry {
        +static onHookInt(Object, Object, Object[])
        +static onHookVoid(Object, Object, Object[])
        +static referenceBridge(int, int, int)
        +static getBridgeMethod(Class)
    }
    
    class EpicNative {
        +static get(long, int) byte[]
        +static put(byte[], long) void
        +static getMethodAddress(Method) long
        +static compileMethod(Method) boolean
        +static suspendAll() long
        +static resumeAll(long) void
        +static activateNative(long, long, long, long, byte[]) boolean
    }
    
    Epic --> ArtMethod : manages
    Epic --> Entry : uses
    ArtMethod --> EpicNative : calls
    Entry --> EpicNative : calls
```

### Epic

The `Epic` class is the core implementation of the method hooking mechanism. It's used internally by `DexposedBridge`.

#### Methods

| Method | Description |
|--------|-------------|
| `hookMethod(Method method)` | Hooks a Java method. |
| `hookMethod(Constructor constructor)` | Hooks a Java constructor. |
| `getMethodInfo(long address)` | Gets information about a method at the specified memory address. |

### ArtMethod

The `ArtMethod` class represents methods in the ART runtime. It provides low-level access to method properties.

#### Methods

| Method | Description |
|--------|-------------|
| `of(Method method)` | Creates an ArtMethod instance for a Java method. |
| `of(Constructor constructor)` | Creates an ArtMethod instance for a Java constructor. |
| `backup()` | Creates a backup of the method for later restoration. |
| `compile()` | Forces compilation of the method. |
| `getEntryPointFromQuickCompiledCode()` | Gets the entry point of the compiled method. |
| `setEntryPointFromQuickCompiledCode(long entryPoint)` | Sets the entry point of the compiled method. |
| `makePrivate()` | Changes the method's access flags to make it private. |

Sources: [library/build.gradle:1-59]()

## Limitations and Compatibility

### Supported Android Versions and Architectures

Epic supports:
- Android versions: 5.0 (Lollipop) to 11
- Architectures: ARM Thumb-2 and ARM64

Not supported:
- ARM32
- x86
- x86_64
- MIPS
- MIPS64
- Android emulator (due to architecture limitations)

### Known Issues

1. **Short methods**: Methods with instruction lengths less than 8 bytes on Thumb-2 or less than 16 bytes on ARM64 cannot be hooked.
2. **Fully inlined methods**: Methods that are fully inlined by the compiler cannot be hooked.

Sources: [README.md:103-111](), [README_cn.md:80-87]()

## Logger Utility

The Epic framework includes a Logger utility class for debugging purposes:

```java
// Usage example
Logger.d("TAG", "Debug message");
Logger.i("TAG", "Info message");
Logger.w("TAG", "Warning message");
Logger.e("TAG", "Error message");
```

Note that most logging is only active when the `DEBUG` flag is set to true.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java:1-42]()

## Dependencies

Epic depends on the following external libraries:
- FreeReflection (v3.1.0) - For reflection operations
- Exposed XposedAPI (v0.4.5) - For Xposed-compatible API

Sources: [library/build.gradle:42-46]()

---

# Page: DexposedBridge

# DexposedBridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java](library/src/main/java/com/taobao/android/dexposed/utility/Logger.java)

</details>



## Purpose and Scope

DexposedBridge serves as the primary entry point for applications wishing to use the Epic framework's method hooking capabilities. It provides a Java API that abstracts the complexity of Android Runtime (ART) method manipulation, offering a simple interface for developers to hook methods and constructors at runtime. This page documents the DexposedBridge class, its methods, and usage patterns.

For information about defining hook callbacks, see [XC_MethodHook](#3.2).
For details on how method hooking is implemented at a lower level, see [Method Hooking Mechanism](#2.1).

## Architecture Overview

DexposedBridge sits at the top of the Epic framework stack, providing a clean API while handling the complexities of method interception internally.

```mermaid
graph TD
    subgraph "Application Code"
        App["User Application"]
    end
    
    subgraph "API Layer"
        DB["DexposedBridge"]
        XCM["XC_MethodHook"]
        MHP["MethodHookParam"]
    end
    
    subgraph "Epic Core"
        Epic["Epic"]
        AM["ArtMethod"]
    end
    
    App -->|"findAndHookMethod()"| DB
    App -->|"Implements"| XCM
    DB -->|"Uses"| MHP
    DB -->|"hookMethod()"| Epic
    Epic -->|"Manipulates"| AM
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: Architecture diagrams provided in the prompt

## Core API

DexposedBridge provides several primary methods for method hooking, designed to be simple yet powerful. The interface is intentionally similar to the Xposed framework API to facilitate easy migration.

### Method Hooking Functions

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class<?> clazz, String methodName, Object... params)
        +findAndHookConstructor(Class<?> clazz, Object... params)
        +hookAllConstructors(Class<?> clazz, XC_MethodHook callback)
        +hookAllMethods(Class<?> clazz, String methodName, XC_MethodHook callback)
        -handleHookedArtMethod(Object method, Object thisObject, Object[] args)
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam param)
        #afterHookedMethod(MethodHookParam param)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object result)
        +setThrowable(Throwable throwable)
        +getResult()
        +hasThrowable()
        +getThrowable()
    }
    
    DexposedBridge ..> XC_MethodHook : uses
    XC_MethodHook ..> MethodHookParam : manipulates
```

Sources: Architecture diagrams provided in the prompt

### Method Hooking Flow

The following diagram illustrates how DexposedBridge processes a method hook:

```mermaid
sequenceDiagram
    participant App as Application
    participant DB as DexposedBridge
    participant HC as XC_MethodHook
    participant Epic as Epic Core
    participant Runtime as Android Runtime
    
    App->>DB: findAndHookMethod(Class, "methodName", callback)
    Note over DB: Parse parameters to identify method and callback
    DB->>Epic: hookMethod(Method)
    Epic-->>DB: Success/failure
    
    Note over App,Runtime: Later, when hooked method is called...
    
    Runtime->>DB: handleHookedArtMethod(method, thisObject, args)
    DB->>HC: beforeHookedMethod(params)
    Note over HC: Can modify parameters or skip original method
    
    alt Original method should be called
        DB->>Epic: invokeOriginalMethod(method, thisObject, args)
        Epic-->>DB: result
    end
    
    DB->>HC: afterHookedMethod(params)
    Note over HC: Can modify return value
    DB-->>Runtime: Return final result
```

Sources: Architecture diagrams provided in the prompt

## Public API Methods

### Method Hooking

#### findAndHookMethod

```java
public static XC_MethodHook.Unhook findAndHookMethod(Class<?> clazz, String methodName, Object... params)
```

Hooks a specified method of a class.

**Parameters:**
- `clazz`: The class containing the method to hook
- `methodName`: The name of the method to hook
- `params`: Variable parameter list where:
  - The last parameter is the callback (`XC_MethodHook`)
  - All preceding parameters define the method signature (parameter types)

**Returns:**
- `XC_MethodHook.Unhook`: An object that can be used to unhook the method

**Example usage:**
```java
DexposedBridge.findAndHookMethod(
    Activity.class,           // Target class
    "onCreate",               // Method name
    Bundle.class,             // Parameter type
    new XC_MethodHook() {     // Callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            Bundle bundle = (Bundle) param.args[0];
            Log.d("Hook", "Activity onCreate called with bundle: " + bundle);
        }
    }
);
```

#### findAndHookConstructor

```java
public static XC_MethodHook.Unhook findAndHookConstructor(Class<?> clazz, Object... params)
```

Hooks a constructor of the specified class.

**Parameters:**
- `clazz`: The class whose constructor to hook
- `params`: Variable parameter list where:
  - The last parameter is the callback (`XC_MethodHook`)
  - All preceding parameters define the constructor signature (parameter types)

**Returns:**
- `XC_MethodHook.Unhook`: An object that can be used to unhook the constructor

**Example usage:**
```java
DexposedBridge.findAndHookConstructor(
    Intent.class,             // Target class
    String.class,             // Parameter type
    new XC_MethodHook() {     // Callback
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            Intent intent = (Intent) param.thisObject;
            String action = (String) param.args[0];
            Log.d("Hook", "Intent created with action: " + action);
        }
    }
);
```

#### hookAllConstructors

```java
public static Set<XC_MethodHook.Unhook> hookAllConstructors(Class<?> clazz, XC_MethodHook callback)
```

Hooks all constructors of the specified class.

**Parameters:**
- `clazz`: The class whose constructors to hook
- `callback`: The callback to be executed when any constructor is called

**Returns:**
- `Set<XC_MethodHook.Unhook>`: A set of unhook objects for all hooked constructors

**Example usage:**
```java
DexposedBridge.hookAllConstructors(
    Activity.class,
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            Log.d("Hook", "An Activity constructor was called");
        }
    }
);
```

#### hookAllMethods

```java
public static Set<XC_MethodHook.Unhook> hookAllMethods(Class<?> clazz, String methodName, XC_MethodHook callback)
```

Hooks all methods with the specified name in the given class.

**Parameters:**
- `clazz`: The class containing the methods to hook
- `methodName`: The name of the methods to hook
- `callback`: The callback to be executed when any matching method is called

**Returns:**
- `Set<XC_MethodHook.Unhook>`: A set of unhook objects for all hooked methods

**Example usage:**
```java
DexposedBridge.hookAllMethods(
    View.class,
    "onTouchEvent",
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            MotionEvent event = (MotionEvent) param.args[0];
            Log.d("Hook", "Touch event detected: " + event.getAction());
        }
    }
);
```

## Internal Implementation

### handleHookedArtMethod

```java
private static Object handleHookedArtMethod(Object artMethod, Object thisObject, Object[] args)
```

This internal method is called by the Epic framework when a hooked method is invoked. It manages the callback invocation process.

The method:
1. Identifies the hooked method from its ArtMethod pointer
2. Creates a MethodHookParam object to pass to callbacks
3. Calls beforeHookedMethod callbacks
4. Optionally calls the original method implementation
5. Calls afterHookedMethod callbacks
6. Returns the final result

This method is not meant to be called directly by users of the API.

```mermaid
flowchart TD
    A["handleHookedArtMethod(method, thisObject, args)"] --> B["Create MethodHookParam"]
    B --> C["Identify registered callbacks"]
    C --> D["Call beforeHookedMethod on all callbacks"]
    
    D --> E{"Skip original method?"}
    E -->|"No"| F["Call original method"]
    F --> G["Store result in param"]
    E -->|"Yes"| G
    
    G --> H["Call afterHookedMethod on all callbacks"]
    H --> I["Return final result/throw exception"]
```

Sources: Architecture diagrams provided in the prompt

## Integration with Epic Core

DexposedBridge translates its high-level API calls into operations on the Epic core. The following diagram illustrates this relationship:

```mermaid
graph TD
    subgraph "DexposedBridge API"
        find["findAndHookMethod()"]
        findCtor["findAndHookConstructor()"]
        hookAll["hookAllMethods()"]
        hookAllCtor["hookAllConstructors()"]
    end
    
    subgraph "Epic Core"
        hookMethod["Epic.hookMethod()"]
        artMethodOf["ArtMethod.of()"]
        compile["ArtMethod.compile()"]
        backup["ArtMethod.backup()"]
        trampoline["Trampoline.install()"]
    end
    
    find --> hookMethod
    findCtor --> hookMethod
    hookAll --> hookMethod
    hookAllCtor --> hookMethod
    
    hookMethod --> artMethodOf
    hookMethod --> compile
    hookMethod --> backup
    hookMethod --> trampoline
```

Sources: Architecture diagrams provided in the prompt

## Compatibility with Xposed Framework

DexposedBridge is designed to be API-compatible with the Xposed framework, allowing for easier migration of existing Xposed modules to Epic. The class provides similar method signatures, callback patterns, and parameter handling as the Xposed framework's XposedBridge class.

Key similarities include:
- Method naming conventions (findAndHookMethod, hookAllConstructors, etc.)
- Use of XC_MethodHook for defining callbacks
- MethodHookParam for parameter access and modification
- The ability to skip the original method or modify its return value

This compatibility allows developers familiar with Xposed to quickly adapt to using Epic while benefiting from its improved architecture and Android compatibility.

## Thread Safety and Performance Considerations

DexposedBridge handles the complexities of thread synchronization during method hooking. When a method is hooked, the framework ensures that:

1. All threads are properly suspended during hook installation
2. Memory barriers are correctly set to ensure visibility of changes
3. Code cache is properly flushed when necessary

Users of the API do not need to handle these low-level details but should be aware that:

1. Method hooking is a relatively expensive operation and should not be performed frequently
2. Hook callbacks should be designed to be as efficient as possible, as they will be executed on every call to the hooked method
3. Complex operations in hooks may significantly impact application performance

## Summary

DexposedBridge provides a high-level, user-friendly API for method hooking in the Epic framework. By abstracting the complexities of ART method manipulation, it allows developers to focus on the modification logic rather than the hooking mechanism itself. The class serves as the bridge between user applications and the powerful method interception capabilities of Epic.

Its Xposed-compatible API design facilitates migration from Xposed modules while offering the improved compatibility and performance characteristics of Epic. Through careful integration with the Epic core, DexposedBridge enables powerful runtime method hooking with minimal code.

---

# Page: XC_MethodHook

# XC_MethodHook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/java/com/taobao/android/dexposed/utility/Logger.java](library/src/main/java/com/taobao/android/dexposed/utility/Logger.java)

</details>



## Purpose and Overview

`XC_MethodHook` is a fundamental class in the Epic framework that provides the callback mechanism for method hooking. It allows developers to define custom behavior to execute before and after a target method runs. This page explains how to use `XC_MethodHook` to create method hooks, understand its callback flow, and implement effective hooking logic.

For information on how to register these hooks with the system, see [DexposedBridge](#3.1). For deeper implementation details about how hooks are actually dispatched, see [Entry Points and Bridge Methods](#4.1).

## Class Structure and API

`XC_MethodHook` is an abstract class that serves as the base for all method hook callbacks in Epic. It provides two key methods that subclasses should override to implement hook behavior:

```mermaid
classDiagram
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object)
        +setThrowable(Throwable)
        +hasThrowable()
        +getResult()
        +getThrowable()
    }
    
    XC_MethodHook --> MethodHookParam : uses
```

### Core Methods

- `beforeHookedMethod(MethodHookParam param)`: Called before the target method executes
- `afterHookedMethod(MethodHookParam param)`: Called after the target method executes (or would have executed)

### MethodHookParam

The `MethodHookParam` class is the communication channel between your hook and the target method. It contains:

| Property/Method | Description |
|----------------|-------------|
| `thisObject` | The object instance on which the method was called (null for static methods) |
| `args` | Array of arguments passed to the method |
| `result` | The result returned by the method (or set by your hook) |
| `throwable` | Any exception thrown by the method (or set by your hook) |
| `setResult(Object)` | Set a custom return value, bypassing the original method |
| `setThrowable(Throwable)` | Force the method to throw an exception |
| `hasThrowable()` | Check if an exception is set to be thrown |
| `getResult()` | Get the current return value |
| `getThrowable()` | Get the current exception |

## Hook Callback Flow

The following diagram illustrates the flow of execution when a hooked method is called:

```mermaid
sequenceDiagram
    participant App as Application
    participant Method as Target Method
    participant Before as beforeHookedMethod()
    participant After as afterHookedMethod()
    
    App->>Before: Method call intercepted
    
    Note over Before: Examine/modify arguments
    Note over Before: Can set result or throwable
    
    alt Result or throwable set in beforeHookedMethod
        Before-->>After: Original method skipped
    else No early return set
        Before->>Method: Call original method
        Method-->>After: Return result or throwable
    end
    
    Note over After: Can examine/modify result
    Note over After: Can change throwable
    
    After-->>App: Return final result
```

## Implementation Examples

### Basic Hook Example

```java
// Example: Hook a method to log its execution
XC_MethodHook loggingHook = new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Log.d("MyHook", "About to call " + param.method.getName());
        Log.d("MyHook", "Arguments: " + Arrays.toString(param.args));
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Log.d("MyHook", "Method completed");
        if (param.hasThrowable()) {
            Log.e("MyHook", "Method threw exception: " + param.getThrowable());
        } else {
            Log.d("MyHook", "Result: " + param.getResult());
        }
    }
};
```

### Modifying Return Values

```java
// Example: Hook to modify a method's return value
XC_MethodHook returnModifierHook = new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Original method won't be called
        param.setResult("Modified result");
    }
};
```

### Modifying Method Arguments

```java
// Example: Hook to modify input arguments
XC_MethodHook argumentModifierHook = new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Modify the first argument
        if (param.args.length > 0) {
            param.args[0] = "Modified argument";
        }
        // Original method will be called with modified arguments
    }
};
```

### Force Method to Throw Exception

```java
// Example: Make a method throw an exception
XC_MethodHook exceptionHook = new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Force method to "throw" an exception
        param.setThrowable(new RuntimeException("Forced exception"));
    }
};
```

## Integration with Epic Framework

`XC_MethodHook` integrates with the Epic framework primarily through the `DexposedBridge` class, which serves as the main entry point for method hooking:

```mermaid
flowchart TD
    subgraph "API Usage Flow"
        A["User Application"] -->|"findAndHookMethod()"| B["DexposedBridge"]
        B -->|"receives"| C["XC_MethodHook implementation"]
        B -->|"registers with"| D["Epic Core"]
        E["Method Call"] -->|"intercepted by"| F["Trampoline"]
        F -->|"redirects to"| G["Entry/Bridge"]
        G -->|"calls"| H["handleHookedArtMethod()"]
        H -->|"executes"| I["beforeHookedMethod()"]
        I -->|"conditionally calls"| J["Original Method"]
        J -->|"followed by"| K["afterHookedMethod()"]
        K -->|"returns to"| E
    end
```

When the Epic framework processes a method hook:

1. DexposedBridge receives your `XC_MethodHook` instance via its hooking methods
2. When the hooked method is called, the framework intercepts it
3. The `handleHookedArtMethod()` method in DexposedBridge dispatches to your hook callbacks
4. Your `beforeHookedMethod()` callback executes
5. If you didn't set a result or throwable, the original method executes
6. Your `afterHookedMethod()` callback executes
7. The final result or throwable is returned to the caller

## Best Practices

1. **Keep hooks light and fast**: Hooks execute in the call path of the target method, so performance-intensive operations can slow down the application.

2. **Handle exceptions properly**: Always catch exceptions in your hook callbacks to prevent crashes.

3. **Be careful with recursive calls**: If your hook calls methods that are also hooked, you might create infinite recursion.

4. **Use appropriate hook priority**: If using multiple hooks on the same method, understand the order of execution.

5. **Clean up when done**: Unregister hooks when they're no longer needed to avoid memory leaks.

6. **Debug with care**: Use logging sparingly as it can impact performance. Consider conditional logging based on debug flags.

## Limitations

- Cannot hook methods that are inlined by the compiler
- May have compatibility issues with different Android versions or OEM customizations
- Performance overhead increases with complex hook logic

For more information on these limitations and compatibility concerns, see [Limitations and Compatibility](#5.3).

---

# Page: Implementation Details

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

# Page: Entry Points and Bridge Methods

# Entry Points and Bridge Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/main/java/me/weishu/epic/art/arch/Arm64_2.java](library/src/main/java/me/weishu/epic/art/arch/Arm64_2.java)
- [library/src/main/java/me/weishu/epic/art/entry/Entry.java](library/src/main/java/me/weishu/epic/art/entry/Entry.java)
- [library/src/main/java/me/weishu/epic/art/entry/Entry64.java](library/src/main/java/me/weishu/epic/art/entry/Entry64.java)
- [library/src/main/java/me/weishu/epic/art/entry/Entry64_2.java](library/src/main/java/me/weishu/epic/art/entry/Entry64_2.java)

</details>



This page documents the entry points and bridge methods system in the Epic framework, which are crucial components that intercept method calls and redirect them to the hooking mechanism. These components form the intermediary layer between the native code execution and the user-defined hook callbacks.

For information about the overall method hooking process, see [Method Hooking Mechanism](#2.1).

## Overview

When Epic hooks a method, it needs to establish a bridge between the low-level execution environment and the high-level Java hooking API. This is accomplished through a system of entry points and bridge methods that carefully handle argument marshalling, method invocation, and return value processing.

```mermaid
graph TD
    subgraph "Method Call Redirection"
        MC["Method Call"] --> |"Redirected via trampoline"| BM["Bridge Method"]
        BM --> |"Extracts & processes arguments"| HH["Hook Handler"]
        HH --> |"Invokes"| CB["User Callback"]
        CB --> |"May call"| OM["Original Method"]
        CB --> |"Returns result"| BM
        BM --> |"Converts & returns"| MC
    end
    
    subgraph "Responsible Classes"
        E["Entry/Entry64"] --- |"Contains"| BM
        HH --- |"Implemented by"| DB["DexposedBridge"]
        CB --- |"Defined by"| XCM["XC_MethodHook"]
    end
```

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:37-434](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:34-300]()

## Entry Classes Architecture

The Epic framework implements different entry point handlers based on architecture (32-bit vs 64-bit) to properly manage the different calling conventions and register layouts.

```mermaid
classDiagram
    class Entry {
        +static onHook[Type](artmethod, receiver, args)
        +static [type]Bridge(int r1, int self, int struct)
        +static referenceBridge(int r1, int self, int struct)
        +static getBridgeMethod(Class returnType)
    }
    
    class Entry64 {
        +static onHook[Type](artmethod, receiver, args)
        +static [type]Bridge(long r1, long self, long struct, long x4, long x5, long x6, long x7)
        +static referenceBridge(long x1, long self, long struct, long x4, long x5, long x6, long x7)
        +static getBridgeMethod(Class returnType)
    }
    
    class Entry64_2 {
        +static onHook[Type](artmethod, receiver, args)
        +static [type]Bridge(...) with variable parameter counts
        +static referenceBridge(...) with variable parameter counts
        +static getBridgeMethod(Epic.MethodInfo methodInfo)
    }
    
    class DexposedBridge {
        +handleHookedArtMethod(artmethod, receiver, args)
    }
    
    Entry --> DexposedBridge : calls
    Entry64 --> DexposedBridge : calls
    Entry64_2 --> DexposedBridge : calls
```

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:37-434](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:34-300](), [library/src/main/java/me/weishu/epic/art/entry/Entry64_2.java:34-523]()

## Bridge Method Types

Epic provides specialized bridge methods for each return type to handle correct data marshalling between the native and Java environments. The bridge methods are responsible for:

1. Receiving control from the trampoline
2. Extracting method arguments from registers and stack
3. Calling the appropriate hook handler
4. Converting and returning the result

| Return Type | Bridge Method (32-bit) | Bridge Method (64-bit) |
|-------------|------------------------|------------------------|
| `void`      | `voidBridge`           | `voidBridge`           |
| `boolean`   | `booleanBridge`        | `booleanBridge`        |
| `byte`      | `byteBridge`           | `byteBridge`           |
| `char`      | `charBridge`           | `charBridge`           |
| `short`     | `shortBridge`          | `shortBridge`          |
| `int`       | `intBridge`            | `intBridge`            |
| `long`      | `longBridge`           | `longBridge`           |
| `float`     | `floatBridge`          | `floatBridge`          |
| `double`    | `doubleBridge`         | `doubleBridge`         |
| `Object`    | `referenceBridge`      | `referenceBridge`      |

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:85-121](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:80-115]()

## Method Execution Flow

When a hooked method is called, control flows through the entry points and bridge methods to execute the hook callbacks.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HM as "Hooked Method"
    participant Tramp as "Trampoline"
    participant Bridge as "Bridge Method"
    participant Entry as "Entry/Entry64"
    participant DexBridge as "DexposedBridge"
    participant Hook as "XC_MethodHook"
    participant Original as "Original Method"
    
    App->>HM: Call method
    HM->>Tramp: Execution redirected to trampoline
    Tramp->>Bridge: Jump to appropriate bridge method
    Bridge->>Entry: Extract & process arguments
    
    Note over Entry: Extracts method arguments from registers/stack
    Note over Entry: Determines original method info
    
    Entry->>DexBridge: handleHookedArtMethod(artMethod, receiver, args)
    DexBridge->>Hook: beforeHookedMethod(param)
    Hook-->>DexBridge: Return (possibly modified result)
    
    alt Original method should be called
        DexBridge->>Original: Call original implementation
        Original-->>DexBridge: Return result
    end
    
    DexBridge->>Hook: afterHookedMethod(param)
    Hook-->>DexBridge: Return final result
    DexBridge-->>Entry: Return result
    Entry-->>Bridge: Convert result to appropriate type
    Bridge-->>App: Return result to caller
```

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:123-196](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:118-240]()

## How Bridge Methods Work

The heart of the entry point system is the `referenceBridge` method, which:

1. Receives pointers to the original method and execution context
2. Extracts the method arguments from registers and stack
3. Reconstructs Java arguments from the raw data
4. Calls the hook handler
5. Returns the result

For 32-bit systems, bridge methods handle:
- Register parameters (r1, r2, r3)
- Stack parameters (starting at sp+16)
- Reconstructing object references and primitive values

For 64-bit systems, bridge methods handle:
- Register parameters (x1 through x7)
- Stack parameters
- 64-bit address space considerations

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:123-196](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:118-240]()

## Argument Construction

Extracting and reconstructing method arguments is a complex process that must handle different types and different ABI calling conventions. The process involves:

```mermaid
graph TD
    subgraph "Argument Extraction Process"
        Start["Execution enters bridge method"] --> GetMethod["Get original method info"]
        GetMethod --> ExtractArgs["Extract arguments from registers/stack"]
        ExtractArgs --> IsStatic{"Is static method?"}
        
        IsStatic -- Yes --> BuildArgs["Build arguments array"]
        IsStatic -- No --> ExtractThis["Extract 'this' reference"]
        ExtractThis --> BuildArgs
        
        BuildArgs --> ConvertArgs["Convert raw bytes to Java objects"]
        ConvertArgs --> CallHandler["Pass to hook handler"]
    end
```

The method uses the following process:
1. Determine if the method is static or instance
2. Calculate the number and types of arguments
3. Extract raw bytes from appropriate register or stack locations
4. Convert raw bytes to appropriate Java types (primitive or object references)
5. Construct the final argument array to pass to the hook handler

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:206-370](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:150-240]()

## Bridge Method Selection

Epic must select the appropriate bridge method based on the return type of the hooked method:

```java
public static Method getBridgeMethod(Class<?> returnType) {
    String bridgeMethod = bridgeMethodMap.get(returnType.isPrimitive() ? returnType : Object.class);
    Method method = Entry.class.getDeclaredMethod(bridgeMethod, int.class, int.class, int.class);
    method.setAccessible(true);
    return method;
}
```

The framework maintains a mapping between return types and bridge methods:
- Each primitive type has its own bridge method
- Reference types use the `referenceBridge` method
- Void return type uses the `voidBridge` method

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:403-425](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:277-298]()

## Native Interaction

The bridge methods interact with native code through EpicNative and rely on specific assembly code generated by the ShellCode implementation for each architecture.

```mermaid
graph TD
    subgraph "Native Bridge Interaction"
        Tramp["Trampoline"] -->|"Contains assembly code to"| Jump["Jump to bridge"]
        Jump -->|"Passes"| Struct["Structure Pointer"]
        Struct -->|"Contains"| SP["Stack Pointer"]
        Struct -->|"Contains"| SrcMethod["Source Method Pointer"]
        
        Bridge["Bridge Method"] -->|"Reads from"| Struct
        Bridge -->|"Calls"| EpicNative["EpicNative.get()"]
        Bridge -->|"Calls"| GetObj["EpicNative.getObject()"]
        
        SrcMethod -->|"Used to get"| MethodInfo["Method Info"]
    end
```

The bridge methods use:
- `EpicNative.get()` to access raw memory
- `EpicNative.getObject()` to retrieve Java objects from memory addresses
- Struct pointers that contain vital information like stack pointers and method addresses

The ARM64 architecture implementation generates specific shellcode to:
1. Create direct jumps between methods
2. Set up the bridge mechanism with appropriate register handling
3. Transfer execution context between methods

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:123-196](), [library/src/main/java/me/weishu/epic/art/arch/Arm64_2.java:22-126]()

## Special Considerations

The entry points system must handle several special cases:

1. **Android Version Differences**: Different Android versions may have different register conventions, requiring adjustments in the bridge methods.

2. **Architecture Differences**: The framework provides separate implementations for 32-bit (Entry) and 64-bit systems (Entry64, Entry64_2).

3. **Method Size Handling**: Different approaches are used for small and large methods:
   - Small methods have their entry point directly replaced
   - Larger methods use a jump instruction at the beginning

4. **Register Alignment**: Special handling for register alignment issues, particularly on Android M (API 23), where certain argument combinations require special handling.

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:279-342](), [library/src/main/java/me/weishu/epic/art/entry/Entry64_2.java:34-523]()

## Performance Implications

The bridge methods system introduces some overhead to method invocation:

1. **Argument Marshalling**: Converting between raw bytes and Java objects
2. **Method Resolution**: Looking up original method information
3. **Hook Processing**: Executing before and after hooks
4. **Native Transitions**: Moving between Java and native code

For best performance, avoid hooking frequently called methods or methods in critical paths.

Sources: [library/src/main/java/me/weishu/epic/art/entry/Entry.java:123-196](), [library/src/main/java/me/weishu/epic/art/entry/Entry64.java:118-240]()

---

# Page: Native Components

# Native Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/me/weishu/epic/samples/tests/arguments/AbsArgStaticCase.java](app/src/main/java/me/weishu/epic/samples/tests/arguments/AbsArgStaticCase.java)
- [library/src/main/cpp/epic.cpp](library/src/main/cpp/epic.cpp)
- [library/src/main/cpp/fake_dlfcn.cpp](library/src/main/cpp/fake_dlfcn.cpp)
- [library/src/main/cpp/fake_dlfcn.h](library/src/main/cpp/fake_dlfcn.h)
- [library/src/main/java/me/weishu/epic/art/EpicNative.java](library/src/main/java/me/weishu/epic/art/EpicNative.java)
- [library/src/main/java/me/weishu/epic/art/arch/ShellCode.java](library/src/main/java/me/weishu/epic/art/arch/ShellCode.java)
- [library/src/main/java/me/weishu/epic/art/arch/Thumb2.java](library/src/main/java/me/weishu/epic/art/arch/Thumb2.java)

</details>



This page documents the native components of the Epic framework, which provide the low-level functionality required for method hooking in the Android Runtime (ART). These components form the bridge between Java and native code, enabling memory manipulation, thread management, and direct interaction with ART.

## Overview

The native components in Epic serve several critical purposes:

1. Performing low-level memory operations (read, write, allocate, protect)
2. Managing thread states during method hooking operations
3. Interacting with the JIT compiler
4. Generating and executing architecture-specific machine code
5. Resolving and accessing internal Android Runtime symbols

These capabilities are essential since method hooking requires modifying executable code in memory, which cannot be done from pure Java code.

## Architecture Overview

The following diagram illustrates how the native components fit into the Epic framework:

```mermaid
flowchart TD
    subgraph "Java Layer"
        Epic["Epic Core"]
        DexposedBridge["DexposedBridge"]
        EpicNativeJava["EpicNative.java"]
        ShellCode["ShellCode"]
        Arch["Architecture Implementations"]
    end
    
    subgraph "JNI Bridge"
        JNIInterface["Native Method Interface"]
    end
    
    subgraph "Native Layer"
        EpicCpp["epic.cpp"]
        FakeDlfcn["fake_dlfcn"]
        ArtHelper["ART Helper"]
    end
    
    subgraph "Android Runtime"
        ART["ART VM"]
        JIT["JIT Compiler"]
        MemMgmt["Memory Management"]
    end
    
    Epic --> DexposedBridge
    DexposedBridge --> EpicNativeJava
    ShellCode --> Arch
    EpicNativeJava --> JNIInterface
    JNIInterface --> EpicCpp
    EpicCpp --> FakeDlfcn
    EpicCpp --> ArtHelper
    FakeDlfcn --> ART
    ArtHelper --> ART
    EpicCpp --> MemMgmt
    EpicCpp --> JIT
```

Sources: [library/src/main/java/me/weishu/epic/art/EpicNative.java](), [library/src/main/cpp/epic.cpp]()

## EpicNative Interface

The `EpicNative` Java class serves as the primary interface between Java and native code. It provides methods for memory operations, method manipulation, and thread management.

```mermaid
classDiagram
    class EpicNative {
        +mmap(int length): long
        +munmap(long address, int length): boolean
        +memcpy(long src, long dest, int length): void
        +memput(byte[] bytes, long dest): void
        +memget(long src, int length): byte[]
        +munprotect(long addr, long len): boolean
        +getMethodAddress(Member method): long
        +cacheflush(long addr, long len): boolean
        +malloc(int size): long
        +getObject(long address): Object
        +compileMethod(Member method): boolean
        +suspendAll(): long
        +resumeAll(long cookie): void
        +activateNative(long jumpToAddress, long pc, long sizeOfDirectJump, long sizeOfBridgeJump, byte[] code): boolean
    }
```

Sources: [library/src/main/java/me/weishu/epic/art/EpicNative.java:33-173]()

### Memory Operations

The interface provides essential memory access functions:

| Method | Purpose |
|--------|---------|
| `mmap/munmap` | Allocate and free executable memory |
| `memput/memget` | Write and read from memory |
| `munprotect` | Change memory protection to make it writable/executable |
| `cacheflush` | Clear instruction cache after code modification |

These operations are critical for installing trampolines (code redirections) that enable method hooking.

Sources: [library/src/main/java/me/weishu/epic/art/EpicNative.java:47-56](), [library/src/main/cpp/epic.cpp:269-267]()

### Method Operations

Methods for working with Java method representations:

| Method | Purpose |
|--------|---------|
| `getMethodAddress` | Get the native address of a Java method |
| `compileMethod` | Force compilation of a method by the JIT |
| `activateNative` | Install a hook (trampoline) into a method |

These functions enable Epic to locate, prepare, and modify methods at runtime.

Sources: [library/src/main/java/me/weishu/epic/art/EpicNative.java:59-109](), [library/src/main/cpp/epic.cpp:140-168]()

### Thread Management

Methods for managing thread state during critical operations:

| Method | Purpose |
|--------|---------|
| `suspendAll/resumeAll` | Suspend all threads during critical operations |
| `stopJit/startJit` | Control JIT compilation |
| `MakeInitializedClassVisibilyInitialized` | Ensure class initialization visibility |

Thread suspension is particularly important when modifying method code to prevent other threads from executing partially-modified instructions.

Sources: [library/src/main/java/me/weishu/epic/art/EpicNative.java:85-93](), [library/src/main/cpp/epic.cpp:170-189]()

## Native Implementation

The core native implementation is in `epic.cpp`, which implements the JNI functions declared in `EpicNative.java`.

### JNI Initialization

When the native library is loaded, `JNI_OnLoad` registers native methods and initializes the ART runtime interaction:

```mermaid
sequenceDiagram
    participant Java as "EpicNative"
    participant JNI as "JNI System"
    participant Epic as "epic.cpp"
    participant ART as "Android Runtime"
    
    Java->>JNI: System.loadLibrary("epic")
    JNI->>Epic: JNI_OnLoad()
    Epic->>Epic: registerNativeMethods()
    Epic->>Epic: init_entries()
    Epic->>ART: Resolve runtime symbols based on API level
    Epic-->>JNI: Return JNI_VERSION_1_6
    JNI-->>Java: Library loaded successfully
```

The initialization in `init_entries` function detects the Android API level and resolves appropriate symbols from the ART runtime based on the Android version.

Sources: [library/src/main/cpp/epic.cpp:403-420](), [library/src/main/cpp/epic.cpp:82-138]()

### Method Hooking Implementation

The core of Epic's functionality is method hooking, which involves several steps at the native level:

1. **Retrieving Method Addresses**: Using JNI to get the native ART method pointer
2. **Memory Unprotection**: Making method code memory writable
3. **Trampoline Installation**: Writing jump instructions to memory
4. **Cache Flushing**: Ensuring CPU instruction cache is updated
5. **Thread Management**: Suspending/resuming threads during critical operations

The `epic_activate` function coordinates these steps:

```mermaid
flowchart TD
    Start["epic_activate()"] --> SuspendCheck["API >= 24?"]
    SuspendCheck -->|Yes| Suspend["Suspend all threads"]
    SuspendCheck -->|No| Unprotect
    Suspend --> Unprotect["Unprotect memory"]
    Unprotect --> WriteCheck["Unprotect successful?"]
    WriteCheck -->|Yes| WriteCode["Write trampoline code"]
    WriteCheck -->|No| Fail["Return failure"]
    WriteCode --> FlushCache["Flush instruction cache"]
    FlushCache --> ResumeCheck["Threads suspended?"]
    ResumeCheck -->|Yes| Resume["Resume all threads"]
    ResumeCheck -->|No| Return
    Resume --> Return["Return success"]
    Fail --> ResumeCheck
```

Sources: [library/src/main/cpp/epic.cpp:317-363]()

## Dynamic Symbol Resolution

One of the key challenges in implementing Epic is accessing internal ART runtime functions that aren't exposed through public APIs. To solve this, Epic implements a custom version of `dlopen/dlsym` in `fake_dlfcn.cpp`:

```mermaid
flowchart TD
    Call["dlopen_ex/dlsym_ex"] --> ApiCheck["API Level Check"]
    ApiCheck -->|API < 24| Standard["Use standard dlopen/dlsym"]
    ApiCheck -->|API >= 24| Fake["Use fake implementation"]
    
    Fake --> MapCheck["Find library in /proc/self/maps"]
    MapCheck --> OpenLib["Open library file"]
    OpenLib --> ParseELF["Parse ELF headers"]
    ParseELF --> FindSymbol["Find symbol in memory"]
    FindSymbol --> Return["Return symbol address"]
    
    Standard --> Return
```

This implementation works by:
1. Reading `/proc/self/maps` to find where libraries are loaded in memory
2. Opening the actual library file and parsing its ELF headers
3. Manually locating symbols in memory based on the ELF information
4. Returning the memory address of the found symbols

This allows Epic to access internal ART runtime functions even on Android N (API 24) and above, where direct symbol resolution is restricted.

Sources: [library/src/main/cpp/fake_dlfcn.cpp:79-301]()

## Architecture-Specific Code Generation

Epic supports different CPU architectures through the `ShellCode` abstract class and its implementations (such as `Thumb2` for ARM):

```mermaid
classDiagram
    class ShellCode {
        <<abstract>>
        +createDirectJump(long targetAddress): byte[]
        +sizeOfDirectJump(): int
        +toPC(long code): long
        +toMem(long pc): long
        +createCallOrigin(long address, byte[] prologue): byte[]
        +sizeOfCallOrigin(): int
        +sizeOfBridgeJump(): int
        +createBridgeJump(...): byte[]
        +getName(): String
    }
    
    class Thumb2 {
        +createDirectJump(long targetAddress): byte[]
        +sizeOfDirectJump(): int
        +toPC(long code): long
        +toMem(long pc): long
        +createBridgeJump(...): byte[]
        +sizeOfBridgeJump(): int
        +getName(): String
    }
    
    ShellCode <|-- Thumb2
    ShellCode <|-- Arm64
```

Each architecture implementation generates the appropriate machine code for:

1. **Direct Jumps**: Simple redirections from one address to another
2. **Bridge Jumps**: Complex redirections that preserve method arguments and context
3. **Trampolines**: Sequences of instructions that redirect execution while preserving state

For example, the `Thumb2` implementation generates ARM Thumb-2 machine code:

```java
public byte[] createDirectJump(long targetAddress) {
    byte[] instructions = new byte[] {
            (byte) 0xdf, (byte) 0xf8, 0x00, (byte) 0xf0,  // ldr pc, [pc]
            0, 0, 0, 0                                    // target address
    };
    writeInt((int) targetAddress, ByteOrder.LITTLE_ENDIAN, instructions,
            instructions.length - 4);
    return instructions;
}
```

Sources: [library/src/main/java/me/weishu/epic/art/arch/ShellCode.java:22-59](), [library/src/main/java/me/weishu/epic/art/arch/Thumb2.java:22-126]()

## End-to-End Flow

To understand how the native components work together in a method hooking operation:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Bridge as "DexposedBridge"
    participant Epic as "Epic Core"
    participant EpicNative as "EpicNative"
    participant Native as "epic.cpp"
    participant ART as "Android Runtime"
    
    App->>Bridge: findAndHookMethod(Class, methodName, callback)
    Bridge->>Epic: hookMethod(Method)
    Epic->>EpicNative: getMethodAddress(Method)
    EpicNative->>Native: epic_getMethodAddress()
    Native-->>EpicNative: method_address
    
    Epic->>Epic: createTrampolineCode(method_address, targetBridge)
    Epic->>EpicNative: activateNative(methodAddress, pc, directJumpSize, bridgeJumpSize, trampolineCode)
    
    EpicNative->>Native: epic_activate(...)
    Native->>Native: suspendAll() (on API 24+)
    Native->>Native: epic_munprotect()
    Native->>Native: Write trampoline code
    Native->>Native: epic_cacheflush()
    Native->>Native: resumeAll()
    
    Native-->>EpicNative: success/failure
    EpicNative-->>Epic: success/failure
    Epic-->>Bridge: success/failure
    Bridge-->>App: success/failure
```

This shows how a method hook request flows from the application through the various layers down to the native implementation and back.

Sources: [library/src/main/cpp/epic.cpp:317-363](), [library/src/main/java/me/weishu/epic/art/EpicNative.java:108-110]()

## Version Compatibility Management

One of the key challenges Epic addresses is handling different Android versions. The native implementation contains numerous version-specific code paths:

```mermaid
flowchart TD
    ApiCheck["API Level Detection"] --> ApiL["API < 23 (Android L)"]
    ApiCheck --> ApiM["API 23 (Android M)"]
    ApiCheck --> ApiN["API 24-25 (Android N)"]
    ApiCheck --> ApiO["API 26-28 (Android O-P)"] 
    ApiCheck --> ApiQ["API 29 (Android Q)"]
    ApiCheck --> ApiR["API 30 (Android R)"]
    ApiCheck --> ApiS["API 31+ (Android S+)"]
    
    ApiL --> SymbolsL["Load symbols from libart.so\nwith standard dlsym"]
    ApiM --> SymbolsM["Load symbols with\ndifferent function signatures"]
    ApiN --> FakeDl["Use fake_dlfcn\nto access private symbols"]
    ApiO --> FakeDl
    ApiQ --> CompileQ["Use Q-specific\nJIT compile method"]
    ApiR --> CompileR["Use R-specific\nJIT compile and methods"]
    ApiS --> CompileS["Use S-specific\nJIT compile methods"]
```

This version management is primarily handled in `init_entries()` and the various API-specific code paths throughout `epic.cpp`.

Sources: [library/src/main/cpp/epic.cpp:82-138](), [library/src/main/cpp/epic.cpp:140-168]()

## Summary

The native components of Epic form a sophisticated bridge between Java and the Android Runtime, providing the necessary low-level functionality for method hooking:

1. **Memory Operations**: Allocating, reading, writing, and protecting memory
2. **Method Manipulation**: Retrieving method addresses and installing trampolines
3. **Thread Management**: Ensuring thread safety during critical operations
4. **Dynamic Symbol Resolution**: Accessing internal ART functions
5. **Architecture Support**: Generating appropriate machine code for different CPUs
6. **Version Compatibility**: Adapting to different Android versions

Together, these components enable Epic to provide a reliable method hooking mechanism across a wide range of Android versions and devices, forming the foundation upon which the higher-level API is built.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [app/build.gradle](app/build.gradle)
- [library/build.gradle](library/build.gradle)

</details>



This document provides comprehensive instructions for using the Epic framework in Android applications. Epic is a runtime AOP (Aspect-Oriented Programming) framework for Android that enables method hooking at the virtual machine level. For theoretical information about how Epic works internally, see [System Architecture](#2).

## Integration

### Adding Epic to Your Project

To include Epic in your Android project, add it as a Gradle dependency:

```groovy
dependencies {
    compile 'com.github.tiann:epic:0.11.2'
}
```

Epic requires minimal setup, with no annotation processors, bytecode weavers, or complex configurations needed.

Sources: [README.md:35-41](), [README_cn.md:11-21](), [library/build.gradle:42-46]()

## Basic Usage Flow

When using Epic, you typically follow this process:

```mermaid
graph TD
    A["Add Epic dependency"] --> B["Import DexposedBridge and XC_MethodHook"]
    B --> C["Create method hook callback"]
    C --> D["Implement before/after hook methods"]
    D --> E["Use DexposedBridge to hook target method"]
    E --> F["Method gets intercepted at runtime"]
```

Sources: [README.md:45-49](), [README_cn.md:24-29]()

## Core Components

The primary classes you'll work with when using Epic:

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class, String, Object...)
        +hookAllConstructors(Class, XC_MethodHook)
        +hookMethod(Member, XC_MethodHook)
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +Throwable throwable
        +setResult(Object)
        +setThrowable(Throwable)
    }
    
    DexposedBridge ..> XC_MethodHook : uses
    XC_MethodHook ..> MethodHookParam : operates on
```

Sources: [README.md:53-67](), [README_cn.md:29-43]()

## Hooking Methods

### Basic Method Hooking

To hook a specific method, use `DexposedBridge.findAndHookMethod()`:

```java
DexposedBridge.findAndHookMethod(
    TargetClass.class,       // Class containing the method
    "methodName",            // Name of the method to hook
    paramType1.class,        // Parameter types (if any)
    paramType2.class,
    new XC_MethodHook() {    // Hook callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed before the original method
            // Access method parameters via param.args
            // Access the object instance via param.thisObject (for instance methods)
        }

        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed after the original method
            // Access the return value via param.result
            // Modify the return value with param.setResult(newValue)
        }
    }
);
```

Sources: [README.md:52-83](), [README_cn.md:29-59]()

### Hooking Constructors

To hook all constructors of a class:

```java
DexposedBridge.hookAllConstructors(
    TargetClass.class,
    new XC_MethodHook() {
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // The newly constructed object is available as param.thisObject
        }
    }
);
```

Sources: [README.md:69-81](), [README_cn.md:45-57]()

## Method Hook Execution Flow

When a hooked method is called, the execution follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Hook as "Epic Hook"
    participant Original as "Original Method"
    
    App->>Hook: Method call
    Hook->>Hook: Execute beforeHookedMethod
    opt No early return set
        Hook->>Original: Call original method
        Original-->>Hook: Return result
    end
    Hook->>Hook: Execute afterHookedMethod
    Hook-->>App: Return (possibly modified) result
```

Sources: [README.md:48-67](), [README_cn.md:29-43]()

## Common Use Cases

### Example 1: Monitoring Thread Creation and Destruction

This example shows how to track the creation and lifecycle of all Java threads in your application:

```java
// Hook Thread constructors
DexposedBridge.hookAllConstructors(Thread.class, new XC_MethodHook() {
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Class<?> clazz = thread.getClass();
        if (clazz != Thread.class) {
            // Also hook custom Thread subclasses
            DexposedBridge.findAndHookMethod(clazz, "run", new ThreadMethodHook());
        }
        Log.d(TAG, "Thread: " + thread.getName() + " created.");
    }
});

// Hook Thread.run method
DexposedBridge.findAndHookMethod(Thread.class, "run", new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Thread t = (Thread) param.thisObject;
        Log.i(TAG, "Thread " + t.getName() + " started running");
    }

    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread t = (Thread) param.thisObject;
        Log.i(TAG, "Thread " + t.getName() + " finished execution");
    }
});
```

Sources: [README.md:52-83](), [README_cn.md:29-59]()

### Example 2: Intercepting Dex File Loading

This example demonstrates how to monitor when dex files are loaded in your application:

```java
DexposedBridge.findAndHookMethod(
    DexFile.class,
    "loadDex",
    String.class, String.class, int.class,
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            String dex = (String) param.args[0];
            String odex = (String) param.args[1];
            Log.i(TAG, "Loading dex file: " + dex + ", output: " + odex);
        }
    }
);
```

Sources: [README.md:85-96](), [README_cn.md:67-76]()

## Limitations and Compatibility

### Device and Android Version Compatibility

Epic supports:
- Android versions 5.0 (Lollipop) through 11
- Architectures: ARM Thumb-2 and ARM64
- Does not support: x86, x86_64, MIPS, and emulators

### Technical Limitations

1. **Short Methods**: Methods with fewer than 8 bytes of instructions on Thumb-2 or 16 bytes on ARM64 cannot be hooked.
2. **Inlined Methods**: Methods that are fully inlined by the compiler cannot be intercepted.

Sources: [README.md:101-111](), [README_cn.md:79-87](), [library/build.gradle:14-18]()

## Best Practices

### Performance Considerations

Method hooking introduces overhead, especially for frequently called methods. Consider these guidelines:

1. Avoid hooking performance-critical methods when possible
2. Keep hook implementations lightweight, especially in `beforeHookedMethod`
3. Only call the original method when necessary

### Debugging Hook Issues

If your hooks aren't working as expected:

1. Verify the method signature (parameter types must match exactly)
2. Check if the method is eligible for hooking (not too short, not inlined)
3. Implement error handling in your hook callbacks to catch exceptions
4. Use logging in hooks to trace execution flow

Sources: [README.md:114-119]()

## Conclusion

Epic provides a powerful way to intercept and modify method calls at runtime without modifying application code. By following this guide, you should be able to integrate Epic into your project and implement various method hooks for debugging, monitoring, or enhancing your application's functionality.

For more detailed information about the internal architecture of Epic, see [System Architecture](#2) and [Method Hooking Mechanism](#2.1).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [library/build.gradle](library/build.gradle)

</details>



This guide will walk you through the process of incorporating Epic into your Android project and demonstrate its basic usage. Epic is a powerful runtime AOP (Aspect-Oriented Programming) framework that allows you to hook and intercept Java method calls at runtime without modifying source code. If you're looking for a more comprehensive overview of Epic, refer to the [Overview](#1) page.

## System Requirements

Before integrating Epic into your project, ensure your environment meets the following requirements:

- Android 5.0 ~ 11 (API level 21 ~ 30)
- Supported architectures: Thumb-2/ARM64
- Not supported: arm32, x86, x86_64, mips, mips64 (cannot work on standard Android emulators)

```mermaid
graph TD
    subgraph "Epic Compatibility"
        A["Android Version"] --> B["5.0-11 (API 21-30)"]
        C["Architecture"] --> D["Supported: Thumb-2/ARM64"]
        C --> E["Unsupported: arm32/x86/x86_64/mips/mips64"]
    end
```

Sources: [README.md:104-104](), [README_cn.md:81-81]()

## Adding Epic to Your Project

### Gradle Configuration

Add the following dependency to your app's `build.gradle` file:

```groovy
dependencies {
    compile 'com.github.tiann:epic:0.11.2'
}
```

Ensure your project includes jitpack.io in your repositories. Add the following to your root `build.gradle` file if it's not already there:

```groovy
allprojects {
    repositories {
        // other repositories
        maven { url 'https://jitpack.io' }
    }
}
```

Sources: [README.md:37-41](), [README_cn.md:15-19](), [build.gradle:27-27]()

### Architecture Support

Epic supports multiple ABI configurations. By default, it includes support for:

- armeabi-v7a
- arm64-v8a
- x86
- x86_64

Note that while the library includes these ABIs, only Thumb-2 (armeabi-v7a) and ARM64 (arm64-v8a) architectures are functionally supported.

```mermaid
graph LR
    subgraph "Epic Library"
        A["ABI Support"]
        A --> B["Included: armeabi-v7a, arm64-v8a, x86, x86_64"]
        A --> C["Functionally Supported: Thumb-2 (armeabi-v7a), ARM64 (arm64-v8a)"]
    end
```

Sources: [library/build.gradle:14-18](), [README.md:104-104]()

## Basic Usage

Epic provides a straightforward API for method hooking through the `DexposedBridge` class. There are three main parts to using Epic:

1. Find and hook target methods
2. Define method hook behavior
3. Handle method parameters and return values

### Method Hooking Flow

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant DB as "DexposedBridge"
    participant Hook as "XC_MethodHook"
    participant Target as "Target Method"
    
    App->>DB: findAndHookMethod(Class, methodName, callback)
    DB->>Hook: Create method hook
    Note over Hook: Define beforeHookedMethod & afterHookedMethod
    App->>Target: Call target method
    Target->>Hook: beforeHookedMethod(param)
    Note over Hook: Inspect/modify parameters
    Hook->>Target: Execute original method
    Target->>Hook: afterHookedMethod(param)
    Note over Hook: Inspect/modify result
    Hook->>App: Return (modified) result
```

Sources: [README.md:48-49]()

### Example: Hook a Method

Here's a basic example of hooking a method:

```java
// Hook the Thread.run() method
DexposedBridge.findAndHookMethod(
    Thread.class,     // Target class
    "run",            // Target method name
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run before the original method
            Thread thread = (Thread) param.thisObject;
            Log.i("Epic", "Thread " + thread.getName() + " started");
        }

        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run after the original method
            Thread thread = (Thread) param.thisObject;
            Log.i("Epic", "Thread " + thread.getName() + " finished");
        }
    }
);
```

Sources: [README.md:53-66](), [README.md:82-82]()

### Example: Hook All Constructors

You can also hook all constructors of a class:

```java
DexposedBridge.hookAllConstructors(
    Thread.class,
    new XC_MethodHook() {
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            Thread thread = (Thread) param.thisObject;
            Log.d("Epic", "Thread: " + thread.getName() + " is created");
        }
    }
);
```

Sources: [README.md:69-81](), [README_cn.md:45-58]()

## Core Components

Epic consists of several key components that work together to provide method hooking functionality:

```mermaid
classDiagram
    class DexposedBridge {
        +findAndHookMethod(Class, String, Object...)
        +hookAllConstructors(Class, XC_MethodHook)
    }
    
    class XC_MethodHook {
        #beforeHookedMethod(MethodHookParam)
        #afterHookedMethod(MethodHookParam)
    }
    
    class MethodHookParam {
        +Object thisObject
        +Object[] args
        +Object result
        +setResult(Object)
        +setThrowable(Throwable)
    }
    
    DexposedBridge --> XC_MethodHook: uses
    XC_MethodHook --> MethodHookParam: manipulates
```

Sources: [README.md:48-49]()

### DexposedBridge

The main entry point for Epic. Provides methods to find and hook methods or constructors.

### XC_MethodHook

The abstract class you extend to define the behavior when a hooked method is called. It provides two main callbacks:

- `beforeHookedMethod`: Called before the original method execution
- `afterHookedMethod`: Called after the original method execution

### MethodHookParam

Provides information about the current method call, including:

- `thisObject`: The object instance on which the method was called
- `args`: The method arguments
- `result`: The method return value (available in `afterHookedMethod`)
- `setResult()`: Change the method return value
- `setThrowable()`: Throw an exception from the method

## Common Use Cases

Epic can be used for various scenarios. Here are two common examples:

### Monitoring Thread Creation and Destruction

```java
// Hook Thread.run() method
DexposedBridge.findAndHookMethod(Thread.class, "run", new ThreadMethodHook());

// Hook all Thread constructors
DexposedBridge.hookAllConstructors(Thread.class, new XC_MethodHook() {
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Class<?> clazz = thread.getClass();
        if (clazz != Thread.class) {
            // Also hook run() in Thread subclasses
            DexposedBridge.findAndHookMethod(clazz, "run", new ThreadMethodHook());
        }
        Log.d("Epic", "Thread: " + thread.getName() + " created");
    }
});

class ThreadMethodHook extends XC_MethodHook {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " started");
    }

    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Thread thread = (Thread) param.thisObject;
        Log.i("Epic", "Thread " + thread.getName() + " finished");
    }
}
```

Sources: [README.md:53-82](), [README_cn.md:29-58]()

### Intercepting Dex Loading

```java
DexposedBridge.findAndHookMethod(
    DexFile.class,
    "loadDex",
    String.class,
    String.class,
    int.class,
    new XC_MethodHook() {
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            String dex = (String) param.args[0];
            String odex = (String) param.args[1];
            Log.i("Epic", "Loading dex: " + dex + ", output: " + odex);
        }
    }
);
```

Sources: [README.md:87-96](), [README_cn.md:67-76]()

## Known Limitations

There are a few limitations to be aware of when using Epic:

1. **Short Methods**: Methods with instructions less than 8 bytes on Thumb-2 or less than 16 bytes in ARM64 cannot be hooked.
2. **Fully Inlined Methods**: Methods that have been fully inlined by the compiler cannot be hooked.

```mermaid
graph TD
    subgraph "Epic Limitations"
        A["Unsupported Methods"]
        A --> B["Short Methods (<8 bytes on Thumb-2, <16 bytes on ARM64)"]
        A --> C["Fully Inlined Methods"]
    end
```

Sources: [README.md:109-111](), [README_cn.md:86-87]()

## Next Steps

For more detailed examples and advanced usage scenarios, see the [Example Usage](#5.2) page. To understand Epic's limitations and compatibility with different Android versions and devices, see the [Limitations and Compatibility](#5.3) page.

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java](app/src/main/java/me/weishu/epic/samples/tests/TestManager.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case14_GC.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case14_GC.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case15_StopJit.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case15_StopJit.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case16_SameEntry.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case16_SameEntry.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case17_SameMethod.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case17_SameMethod.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case18_returnConst.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case18_returnConst.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java)
- [library/src/main/cpp/CMakeLists.txt](library/src/main/cpp/CMakeLists.txt)

</details>



This page provides practical examples of using the Epic framework for method hooking in Android applications. Epic allows you to intercept method calls and modify their behavior at runtime through its API. For information on getting started with Epic, see [Getting Started](#5.1).

## Basic Method Hooking

Epic provides two primary ways to hook methods:

1. Using `DexposedBridge.findAndHookMethod()` - when you know the class and method name
2. Using `DexposedBridge.hookMethod()` - when you have a Method object reference

### Hook Method by Name

The most common way to hook a method is using the `findAndHookMethod()` API:

```java
DexposedBridge.findAndHookMethod(
    Target.class,                  // Target class
    "methodName",                  // Method name
    paramType1.class, paramType2.class,  // Parameter types (optional)
    new XC_MethodHook() {          // Hook callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed before the original method
        }

        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code executed after the original method
        }
    }
);
```

Sources: [me/weishu/epic/samples/tests/custom/Case17_SameMethod.java:17-29]()

### Hook Method by Reference

If you already have a Method reference, you can hook directly:

```java
Method method = XposedHelpers.findMethodExact(Target.class, "methodName", paramType1.class);
DexposedBridge.hookMethod(method, new XC_MethodHook() {
    // Hook implementation
});
```

Sources: [me/weishu/epic/samples/tests/custom/Case16_SameEntry.java:23-46]()

## Method Hook Workflow

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Bridge as "DexposedBridge"
    participant Hook as "XC_MethodHook"
    participant Original as "Original Method"
    
    App->>Bridge: findAndHookMethod()
    Bridge->>Bridge: Setup method hooking
    Note over Bridge: Method is now hooked
    
    App->>Original: Call method
    Original->>Hook: beforeHookedMethod()
    Note over Hook: Examine/modify parameters
    
    alt Modified execution flow
        Hook->>App: Return early with setResult()
    else Continue execution
        Hook->>Original: Call original implementation
        Original->>Hook: afterHookedMethod()
        Note over Hook: Examine/modify result
        Hook->>App: Return (possibly modified) result
    end
```

Sources: [me/weishu/epic/samples/tests/custom/Case18_returnConst.java:17-30](), [me/weishu/epic/samples/tests/custom/Case17_SameMethod.java:17-43]()

## Working with Method Parameters

The `XC_MethodHook.MethodHookParam` object provides access to method context:

- `param.thisObject` - The object instance on which the method was called (`null` for static methods)
- `param.args` - Array of method arguments
- `param.method` - The Method object being hooked
- `param.result` - Return value (available in `afterHookedMethod`)

### Accessing and Modifying Parameters

```java
@Override
protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
    // Get the first parameter (index 0)
    int firstArg = (int) param.args[0];
    
    // Modify the parameter
    param.args[0] = 42;
    
    // Log the method call
    Log.d("Epic", "Method called with: " + Arrays.toString(param.args));
}
```

Sources: [me/weishu/epic/samples/tests/custom/Case18_returnConst.java:19-23]()

## Modifying Method Results

You can modify the return value or make a method throw an exception:

### Changing Return Value

```java
@Override
protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
    // Skip original method execution and return a constant value
    param.setResult(124);
}
```

Sources: [me/weishu/epic/samples/tests/custom/Case18_returnConst.java:21]()

### Example: Modifying a Constant Return Value

```mermaid
flowchart TD
    subgraph "Original Code Flow"
        A1["Call Target.returnConst(123)"]
        B1["Execute method body"]
        C1["Return 123"]
    end
    
    subgraph "Hooked Code Flow"
        A2["Call Target.returnConst(123)"]
        B2["beforeHookedMethod runs"]
        C2["param.setResult(124)"]
        D2["Original method skipped"]
        E2["Return 124"]
    end
    
    A1-->B1-->C1
    A2-->B2-->C2-->D2-->E2
```

Sources: [me/weishu/epic/samples/tests/custom/Case18_returnConst.java:16-40]()

## Advanced Usage Examples

### Multiple Hooks on the Same Method

You can register multiple hooks for the same method. They will execute in the order they were registered:

```java
// First hook
DexposedBridge.findAndHookMethod(Target.class, "add", int.class, int.class, new XC_MethodHook() {
    // First hook implementation
});

// Second hook for the same method
DexposedBridge.findAndHookMethod(Target.class, "add", int.class, int.class, new XC_MethodHook() {
    // Second hook implementation
});
```

Sources: [me/weishu/epic/samples/tests/custom/Case17_SameMethod.java:17-43]()

### Hook Execution Order

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook1 as "First Hook"
    participant Hook2 as "Second Hook"
    participant Method as "Original Method"
    
    App->>Method: Call method
    Method->>Hook1: beforeHookedMethod()
    Hook1->>Hook2: beforeHookedMethod()
    
    alt No early return
        Hook2->>Method: Execute original method
        Method->>Hook2: afterHookedMethod()
        Hook2->>Hook1: afterHookedMethod()
    else Early return in Hook2
        Hook2-->>Hook1: Return with setResult()
        Hook1-->>App: Return result
    end
    
    Hook1->>App: Return final result
```

Sources: [me/weishu/epic/samples/tests/custom/Case17_SameMethod.java:31-43](), [me/weishu/epic/samples/tests/custom/Case12_MultiCallback.java]() (referenced in TestManager)

### Hooking Different Return Types

Epic supports hooking methods with various return types. The example suite in TestManager demonstrates this:

| Return Type    | Example Class in Test Suite |
|----------------|----------------------------|
| void           | VoidType                   |
| Primitives     | ByteType, ShortType, IntType, LongType, FloatType, DoubleType, BooleanType, CharType |
| Objects        | StringType                 |
| Arrays         | StringArrayType            |
| Custom Objects | CustomType                 |

Sources: [me/weishu/epic/samples/tests/TestManager.java:94-107]()

### Hooking Methods with Different Parameters

Epic can hook methods with varying parameter counts and types. The test suite includes extensive tests for different parameter combinations:

```mermaid
classDiagram
    class ParameterTestCases {
        +ArgStatic0: No parameters
        +ArgStatic4: Single 4-byte parameter
        +ArgStatic8: Single 8-byte parameter
        +ArgStatic44: Two 4-byte parameters
        +ArgStatic48: 4-byte and 8-byte parameters
        +ArgStatic88: Two 8-byte parameters
        +ArgStatic444: Three 4-byte parameters
        +ArgStatic888: Three 8-byte parameters
        +ArgStatic8888: Four 8-byte parameters
    }
```

Sources: [me/weishu/epic/samples/tests/TestManager.java:112-145]()

## Platform-Specific Examples

Some features are only available on specific Android versions:

### Android N (7.0) and Above

```java
// Thread suspension (only works on Android N+)
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    // Suspend all threads example
    CaseManager.getInstance().getCase(Case11_SuspendAll.class);
    
    // Garbage Collection example
    CaseManager.getInstance().getCase(Case14_GC.class);
}
```

Sources: [me/weishu/epic/samples/tests/TestManager.java:169-172]()

### Android O (8.0) and Above

```java
// FastNative method hooking (Android O+)
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    CaseManager.getInstance().getCase(Case13_FastNative.class);
}
```

Sources: [me/weishu/epic/samples/tests/TestManager.java:175-177](), [me/weishu/epic/samples/tests/custom/Case13_FastNative.java:15-20]()

## Complete Example: Modifying Return Value

This complete example demonstrates how to hook a method and modify its return value:

```java
// Target method in some class
public int returnConst(int a) {
    return a;
}

// Hooking code
DexposedBridge.findAndHookMethod(Target.class, "returnConst", int.class, new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        // Log original parameters
        Log.d("TAG", "Original parameter: " + Arrays.toString(param.args));
        
        // Change the return value to 124, regardless of input
        param.setResult(124);
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        // This won't be called if setResult() was used in beforeHookedMethod
        Log.d("TAG", "Method executed with result: " + param.getResult());
    }
});

// Testing the hook
int result = target.returnConst(123);
// result will be 124 instead of 123
```

Sources: [me/weishu/epic/samples/tests/custom/Target.java:38-40](), [me/weishu/epic/samples/tests/custom/Case18_returnConst.java:16-39]()

## Example Use Cases

Epic is designed for various use cases, including:

1. **Method Tracing and Logging**: Monitor method calls without changing behavior
2. **Parameter Validation**: Add validation to existing methods
3. **Return Value Modification**: Change what a method returns
4. **Method Behavior Replacement**: Completely replace method implementation
5. **Testing**: Hook methods to simulate different conditions for testing
6. **Runtime Permissions**: Add permission checks to sensitive methods
7. **Performance Measurement**: Track method execution time
8. **Activity Lifecycle Monitoring**: Hook onCreate and other lifecycle methods

Sources: [me/weishu/epic/samples/tests/custom/Case8_Activity_onCreate.java]() (referenced in TestManager)

---

# Page: Limitations and Compatibility

# Limitations and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [library/build.gradle](library/build.gradle)
- [library/src/main/java/com/taobao/android/dexposed/DeviceCheck.java](library/src/main/java/com/taobao/android/dexposed/DeviceCheck.java)
- [library/src/main/java/com/taobao/android/dexposed/utility/Runtime.java](library/src/main/java/com/taobao/android/dexposed/utility/Runtime.java)
- [library/src/main/java/com/taobao/android/dexposed/utility/Unsafe.java](library/src/main/java/com/taobao/android/dexposed/utility/Unsafe.java)

</details>



This page documents the limitations and compatibility constraints of the Epic framework. As a runtime AOP hook framework, Epic has specific requirements and limitations that developers should be aware of. This includes supported Android versions, CPU architectures, and limitations on method hooking capabilities.

## Supported Android Versions

Epic supports Android versions from 5.0 (Lollipop) to Android 11. This corresponds to Android API levels 21 through 30.

```mermaid
graph TD
    subgraph "Android Version Compatibility"
        A["Android < 5.0 (API < 21)"] -->|"Not Supported"| X["❌"]
        B["Android 5.0 - 11 (API 21-30)"] -->|"Supported"| Y["✓"]
        C["Android > 11 (API > 30)"] -->|"Not Officially Supported"| Z["⚠️"]
    end
```

The build configuration in the project specifies:
- Minimum SDK version: 21 (Android 5.0)
- Target SDK version: 31 (Android 12, though support is officially documented up to Android 11)

Sources: [library/build.gradle:6-8](), [README.md:9](), [README_cn.md:3]()

## Architecture Compatibility

Epic is architecture-dependent and supports specific CPU architectures. Understanding these constraints is essential for developers using Epic in their applications.

### Supported Architectures

```mermaid
graph TD
    subgraph "CPU Architecture Support"
        CPU["Device CPU Architecture"]
        Thumb2["Thumb-2 (ARM 32-bit)"]
        ARM64["ARM64 (AArch64)"]
        X86["x86"]
        X64["x86_64"]
        MIPS["MIPS/MIPS64"]
        
        CPU -->|"Supported"| Thumb2
        CPU -->|"Supported"| ARM64
        CPU -->|"Not Supported"| X86
        CPU -->|"Not Supported"| X64
        CPU -->|"Not Supported"| MIPS
    end
```

- **Supported**:
  - **Thumb-2**: Used in most 32-bit ARM devices
  - **ARM64**: Used in 64-bit ARM devices

- **Not Supported**:
  - x86/x86_64 architectures (common in emulators)
  - MIPS/MIPS64 architectures

The native code is compiled for multiple ABIs, but full functionality is only available on ARM architectures:

```
abiFilters 'armeabi-v7a', 'arm64-v8a', 'x86', 'x86_64'
```

### Architecture Detection

Epic includes runtime architecture detection to ensure compatibility:

- Detects 64-bit environments using `VMRuntime.is64Bit()`
- Determines if code is running in Thumb2 mode by examining entry points
- Avoids x86 CPUs which are detected via `ro.product.cpu.abi` property

Sources: [library/build.gradle:14-18](), [README.md:104-105](), [README_cn.md:81](), [library/src/main/java/com/taobao/android/dexposed/utility/Runtime.java:30-70](), [library/src/main/java/com/taobao/android/dexposed/DeviceCheck.java:95-133]()

## Method Hooking Limitations

Epic has several technical limitations related to the methods it can hook, primarily due to the constraints of inline hooking techniques.

### Short Method Limitations

```mermaid
graph TD
    subgraph "Method Size Limitations"
        Method["Java Method"]
        SizeCheck{"Size Check"}
        TooSmall["Too Small: Cannot Hook"]
        CanHook["Hookable"]
        
        Method --> SizeCheck
        SizeCheck -->|"Thumb-2: < 8 bytes"| TooSmall
        SizeCheck -->|"ARM64: < 16 bytes"| TooSmall
        SizeCheck -->|"Otherwise"| CanHook
    end
```

- In **Thumb-2** mode (32-bit ARM): Methods with instruction size less than 8 bytes cannot be hooked
- In **ARM64** mode: Methods with instruction size less than 16 bytes cannot be hooked

### Inline Method Limitations

```mermaid
graph TD
    subgraph "Method Inlining Impact"
        Method["Java Method"]
        Compiler["JIT/AOT Compiler"]
        Inlined["Fully Inlined Method"]
        NotInlined["Not Fully Inlined"]
        Result{"Can Hook?"}
        
        Method --> Compiler
        Compiler -->|"Decides to fully inline"| Inlined
        Compiler -->|"Does not fully inline"| NotInlined
        Inlined --> Result
        NotInlined --> Result
        Result -->|"No"| X["❌ Cannot Hook"]
        Result -->|"Yes"| Y["✓ Can Hook"]
    end
```

- **Fully inlined methods** cannot be hooked because they no longer exist as separate methods in the compiled code
- The ART compiler may decide to inline methods based on various optimization criteria

Sources: [README.md:107-111](), [README_cn.md:85-87]()

## Implementation Compatibility

The compatibility of Epic is influenced by the Android Runtime implementation, which varies across Android versions.

### Runtime Environment Detection

Epic performs several runtime checks to ensure compatibility:

- Detects if the device is running ART (rather than Dalvik)
- Determines if YunOS (Alibaba's Android fork) is present, which may have compatibility issues
- Checks various runtime properties to adapt to different Android implementations

```mermaid
flowchart TD
    subgraph "Epic Compatibility Checks"
        Start["Application Start"]
        CheckART{"Running ART?"}
        CheckOS{"YunOS/Custom Android?"}
        CheckArch{"Supported Architecture?"}
        Support["Epic Supported"]
        NoSupport["Epic Not Supported"]
        
        Start --> CheckART
        CheckART -->|"No"| NoSupport
        CheckART -->|"Yes"| CheckOS
        CheckOS -->|"YunOS"| NoSupport
        CheckOS -->|"Standard Android"| CheckArch
        CheckArch -->|"ARM/ARM64"| Support
        CheckArch -->|"x86/MIPS"| NoSupport
    end
```

Sources: [library/src/main/java/com/taobao/android/dexposed/DeviceCheck.java:30-172](), [library/src/main/java/com/taobao/android/dexposed/utility/Runtime.java:1-71]()

## Memory and Performance Considerations

### Memory Access Requirements

Epic requires specific memory access capabilities to function:

- Uses memory manipulation via JNI to modify method entry points
- Requires the ability to make memory executable (for trampolines)
- May use reflection and `sun.misc.Unsafe` for some operations when available

### Native Memory Operations

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Epic as "Epic Framework"
    participant ART as "Android Runtime"
    participant Memory as "Native Memory"
    
    App->>Epic: hookMethod()
    Epic->>ART: Get method structure
    Epic->>Memory: Allocate trampoline memory
    Epic->>Memory: Make memory executable
    Epic->>Memory: Install hook code
    Epic->>ART: Modify method entry point
    
    Note over Epic,Memory: Memory operations can fail on some devices or OS configurations
```

The framework needs to manipulate memory using native code operations, which might be restricted on some devices or Android configurations.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Unsafe.java:23-154]()

## Testing Recommendations

When using Epic in your applications, consider the following recommendations:

1. **Test on real ARM-based devices** - Emulators typically use x86 architecture and won't work with Epic
2. **Test across Android versions** - Different Android versions may have different ART implementations
3. **Test with various method types** - Small methods and methods that might be inlined should be tested carefully
4. **Check for specific device incompatibilities** - Some device manufacturers modify Android in ways that may affect Epic

## Summary of Compatibility

| Feature | Compatibility Status |
|---------|---------------------|
| **Android Versions** | Android 5.0 (API 21) - Android 11 (API 30) |
| **Supported Architectures** | ARM (Thumb-2), ARM64 |
| **Unsupported Architectures** | x86, x86_64, MIPS, MIPS64 |
| **Method Limitations** | Cannot hook methods < 8 bytes (Thumb-2) or < 16 bytes (ARM64) |
| | Cannot hook fully inlined methods |
| **Environment Limitations** | May not work on heavily customized Android variants (e.g., YunOS) |
| | Does not work on Android emulators (x86-based) |

Sources: [README.md:104-111](), [README_cn.md:81-87](), [library/build.gradle:6-18]()

---

# Page: Development and Debugging

# Development and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java](app/src/main/java/me/weishu/epic/samples/tests/TestCase.java)
- [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java](app/src/main/java/me/weishu/epic/samples/tests/TestManager.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java)
- [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java](app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java)
- [library/proguard-rules.pro](library/proguard-rules.pro)
- [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java](library/src/main/java/com/taobao/android/dexposed/utility/Debug.java)

</details>



This page provides technical guidance for developers who want to contribute to the Epic framework or debug issues when using it. It covers the development environment, debugging tools, testing framework, and common troubleshooting scenarios for Epic's method hooking system.

For information about the general usage of Epic in Android projects, refer to the [Usage Guide](#5) page. For detailed API reference information, see the [API Reference](#3) page.

## Development Environment Setup

Epic is structured as a standard Android project with a library module (containing the core Epic framework) and an app module (containing sample applications and tests).

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Epic Repository"]
        LibModule["library/ - Core Framework"]
        AppModule["app/ - Sample and Tests"]
        
        Root --> LibModule
        Root --> AppModule
        
        LibModule --> JavaComponent["Java Components<br>(Epic Core, DexposedBridge)"]
        LibModule --> NativeComponent["Native Components<br>(JNI Implementation)"]
        
        AppModule --> SampleApp["Sample Application"]
        AppModule --> TestFramework["Testing Framework"]
    end
```

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java]()

### Building the Project

The project uses standard Android build tools. The library module has specific ProGuard rules to maintain the functionality in release builds:

- Preserves signatures, source files, line numbers, and exceptions
- Keeps all classes in the core packages
- Removes logging in release mode

Sources: [library/proguard-rules.pro:26-37]()

## Debugging Tools

Epic provides several debugging utilities to assist with development and troubleshooting.

### Debug Mode and Logging

The framework provides a central `Debug` class with utilities for debugging, controlled by the `DEBUG` flag which is tied to `BuildConfig.DEBUG`:

```mermaid
classDiagram
    class Debug {
        +boolean DEBUG
        +String addrHex(long)
        +String longHex(long)
        +String intHex(int)
        +String byteHex(byte)
        +String dump(byte[], long)
        +String hexdump(byte[], long)
        +String methodDescription(Method)
        +void dumpMaps()
    }
```

These utilities help developers inspect memory addresses, byte arrays, method descriptions, and process memory maps.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:30-118]()

### Release vs. Debug Mode

Debug information is only available in debug builds. In release mode:
- Detailed logging is removed via ProGuard rules
- Debug information methods return a placeholder text: `"none in release mode"`

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:33-41](), [library/proguard-rules.pro:31-41]()

### Method Inspection

Epic includes utilities to inspect method-specific details:

```java
Debug.methodDescription(method)
```

This provides information about a method including:
- Declaring class name
- Method name
- Entry point address (from compiled code)
- Memory address of the ArtMethod structure

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:93-97]()

### Memory Mapping

For low-level debugging of native components, Epic can dump the process memory map:

```java
Debug.dumpMaps()
```

This reads and logs the contents of `/proc/self/maps`, which shows the memory layout of the process including all loaded libraries.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:99-118]()

## Testing Framework

Epic includes a comprehensive testing framework to verify its functionality across different scenarios.

### Test Structure

```mermaid
classDiagram
    class TestManager {
        -static TestManager sManager
        -List~TestSuite~ suites
        +static TestManager getInstance()
        +void addSuite(TestSuite)
        +List~TestSuite~ getAllSuites()
        -void initAllSuites()
    }
    
    class TestSuite {
        -String name
        -List~TestCase~ cases
        +TestSuite(String)
        +void addCase(TestCase)
        +List~TestCase~ getAllCases()
    }
    
    class TestCase {
        #String name
        +TestCase(String)
        +abstract void test()
        +abstract boolean predicate()
        +boolean validate()
        +String getName()
    }
    
    TestManager "1" --> "*" TestSuite : contains
    TestSuite "1" --> "*" TestCase : contains
```

The testing framework is organized into:
- `TestManager`: Singleton that manages all test suites
- `TestSuite`: Collection of related test cases
- `TestCase`: Individual test with implementation and validation logic

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:72-198](), [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java:11-41]()

### Test Categories

Epic's tests are organized into several categories:

1. **Return Value Tests**: Test hooking methods with different return types
   - Primitive types (int, long, float, double, boolean, etc.)
   - Object types (String, arrays, custom objects)
   - Void methods

2. **Arguments Tests**: Test methods with different parameter combinations
   - Various combinations of primitive types
   - Object parameters

3. **Invocation Type Tests**: Test different method invocation patterns
   - Constructor invocation

4. **Custom Tests**: Test specific hooking scenarios
   - Activity lifecycle methods
   - Thread monitoring
   - Multi-callback scenarios
   - Garbage collection interactions
   - Version-specific behaviors

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:93-197]()

### Version-Specific Tests

The test framework conditionally includes tests based on Android version:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    // Nougat-specific tests
    CaseManager.getInstance().getCase(Case11_SuspendAll.class);
    CaseManager.getInstance().getCase(Case14_GC.class);
}

if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    // Oreo-specific tests
    CaseManager.getInstance().getCase(Case13_FastNative.class);
}
```

This ensures that version-specific features are only tested on compatible devices.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:169-177]()

### Test Target Class

The `Target` class serves as the primary target for method hooking during tests:

```mermaid
classDiagram
    class Target {
        +Target()
        +int test1(Object, int)
        +int returnConst(int)
        +int add(int, int)
        +int plus(int, int)
        +int test3(Object, int)
        +static int test4(int)
        +static float add(int, float)
        +static int test2(Object, int)
        +long longRunMethod()
        +static void validate()
    }
```

This class provides various method signatures for testing different hooking scenarios, including:
- Instance methods vs. static methods
- Methods with different parameter types
- Methods with different return types
- Methods with the same name but different signatures (overloading)
- Long-running methods for testing thread suspension

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:15-85]()

## Common Debugging Scenarios

### Runtime Method Compilation Status

Epic's hooking can be affected by whether a method is compiled (JIT) or interpreted. The framework provides utilities to check a method's compilation status:

```java
Method method = getClass().getEnclosingMethod();
long entry = ArtMethod.of(method).getEntryPointFromQuickCompiledCode();
if (entry != ArtMethod.getQuickToInterpreterBridge()) {
    Log.w("mylog", "method compiled....");
}
```

This code checks if a method is using the quick-to-interpreter bridge (interpreted) or has been compiled.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:25-31]()

### Fast Native Methods (Android O+)

On Android Oreo and above, Epic needs special handling for "fast native" methods:

```java
// Only run on Android Oreo or higher
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    CaseManager.getInstance().getCase(Case13_FastNative.class);
}
```

The `Case13_FastNative` test provides a specific test case for this scenario.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:175-177](), [app/src/main/java/me/weishu/epic/samples/tests/custom/Case13_FastNative.java:13-28]()

### Thread Suspension (Android N+)

On Android Nougat and above, Epic can suspend all threads during certain operations:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
    CaseManager.getInstance().getCase(Case11_SuspendAll.class);
    CaseManager.getInstance().getCase(Case14_GC.class);
}
```

This functionality is important for operations that need to modify code that might be executing in other threads.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestManager.java:169-172]()

## Troubleshooting

### Validating Hooks

The framework uses a validation mechanism to verify that hooks are working correctly:

```java
public boolean validate() {
    boolean validate;
    try {
        validate = predicate();
    } catch (Throwable e) {
        validate = false;
        Log.e(TAG, "error happened:", e);
    }
    if (!validate) {
        Toast.makeText(MainApplication.getAppContext(), "测试不通过。", Toast.LENGTH_SHORT).show();
    }
    return validate;
}
```

Each test case implements a `predicate()` method that returns true if the test passes and false otherwise. The `validate()` method calls this predicate and handles any exceptions.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/TestCase.java:24-36]()

### Diagnosing Method Compilation Issues

When a method is not being hooked correctly, check its compilation status:

```java
long entry = ArtMethod.of(method).getEntryPointFromQuickCompiledCode();
Log.i("mylog", method + "entry: point: 0x" + Long.toHexString(entry));
```

This can help determine if the method is using the expected entry point.

Sources: [app/src/main/java/me/weishu/epic/samples/tests/custom/Target.java:78-83]()

## Architecture-Specific Considerations

Epic supports multiple CPU architectures (ARM, ARM64, x86), and each may have specific debugging considerations. When debugging architecture-specific issues, the framework provides utilities to handle architecture detection:

```java
if (Runtime.is64Bit()) {
    return longHex(i);  // 64-bit format
} else {
    return intHex((int) i);  // 32-bit format
}
```

This code adjusts the hexadecimal representation based on the CPU architecture.

Sources: [library/src/main/java/com/taobao/android/dexposed/utility/Debug.java:44-48]()