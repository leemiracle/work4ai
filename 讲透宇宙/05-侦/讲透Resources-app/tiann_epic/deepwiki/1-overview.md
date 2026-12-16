<!-- source: DeepWiki mcp.deepwiki.com · repo tiann/epic · page 1 Overview · fetched 2026-11-16 -->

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

