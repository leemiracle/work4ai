<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/README.md](edxp-core/template_override/README.md)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/service.sh](edxp-core/template_override/service.sh)
- [edxp-core/template_override/verify.sh](edxp-core/template_override/verify.sh)
- [edxp-core/tpl/module.prop.tpl](edxp-core/tpl/module.prop.tpl)

</details>



EdXposed is an enhanced implementation of the Xposed Framework for Android 8.0 to 11. It provides a framework for modules that can modify the behavior of Android system and apps without altering APK files. EdXposed works as a Riru module that injects into the Android Zygote process, leveraging either YAHFA (Yet Another Hook Framework for Android) or SandHook as its core hooking mechanism.

For installation instructions and requirements, see [Installation and Setup](#2). For detailed architecture information, see [Core Architecture](#3).

Sources: [README.md:5-10](), [edxp-core/template_override/README.md:6-9]()

## System Overview

EdXposed extends the functionality of the original Xposed Framework while addressing its limitations on newer Android versions. It serves as a bridge between module developers and the Android system, allowing modules to hook into application code at runtime.

```mermaid
graph TD
    subgraph "User Installation"
        Magisk["Magisk"]
        Riru["Riru"]
        EdXposed["EdXposed Framework"]
        EdXposedManager["EdXposed Manager App"]
    end

    subgraph "Core Components"
        XposedBridge["XposedBridge API"]
        HookProvider["HookProvider"]
        ModuleLoader["Module Loading System"]
        ConfigManager["Configuration Manager"]
    end

    subgraph "Hooking Implementations"
        YAHFA["YAHFA"]
        SandHook["SandHook"]
        NativeHooks["Native Hooks (Dobby)"]
    end

    Magisk --> Riru
    Riru --> EdXposed
    EdXposed --> EdXposedManager
    
    EdXposed --> XposedBridge
    EdXposed --> HookProvider
    EdXposed --> ModuleLoader
    EdXposed --> ConfigManager
    
    HookProvider --> YAHFA
    HookProvider --> SandHook
    HookProvider --> NativeHooks
    
    ModuleLoader --> XposedModules["Xposed Modules"]
    XposedModules --> XposedBridge
```

Sources: [README.md:5-10](), [README.md:77-85](), [README_CN.md:77-85]()

## Key Features

EdXposed offers several advantages over the original Xposed Framework:

1. **Full Android Support**: Supports Android 8.0 to 11, while the original Xposed stopped at Android Oreo
2. **App List Mode**: Selectively applies hooks only to specified apps, allowing other apps to run in a clean environment
3. **Dynamic Module Activation**: Most modules don't require system reboot to be activated
4. **Enhanced Security**: Harder to detect as it doesn't modify libart and app_process directly
5. **Compatible API**: Provides the same API as the original Xposed, ensuring compatibility with existing modules

Sources: [edxp-core/template_override/README.md:11-16](), [README.md:5-10]()

## System Architecture

EdXposed is designed with a layered architecture that separates the API from the implementation details, providing flexibility and maintainability.

```mermaid
flowchart TD
    subgraph "Entry Point"
        Zygote["Zygote Process"]
        RiruInjection["Riru Injection"]
    end

    subgraph "EdXposed Framework"
        XposedInit["XposedInit"]
        XposedBridge["XposedBridge"]
        BaseHookProvider["BaseHookProvider"]
        ModuleSystem["Module System"]
        ConfigurationManager["Configuration Manager"]
    end

    subgraph "Hooking Implementations"
        YAHFAHookProvider["YAHFAHookProvider"]
        SandHookProvider["SandHookProvider"]
        YAHFA["YAHFA Core"]
        SandHook["SandHook Core"]
        DynamicBridge["DynamicBridge"]
        Trampolines["Trampolines"]
    end

    subgraph "Android Runtime"
        ARTRuntime["ART Runtime"]
        ClassLinker["ClassLinker"]
        ArtMethod["ArtMethod"]
    end

    Zygote --> RiruInjection
    RiruInjection --> XposedInit
    
    XposedInit --> XposedBridge
    XposedInit --> ModuleSystem
    XposedInit --> ConfigurationManager
    
    XposedBridge --> BaseHookProvider
    
    BaseHookProvider --> YAHFAHookProvider
    BaseHookProvider --> SandHookProvider
    
    YAHFAHookProvider --> YAHFA
    YAHFAHookProvider --> DynamicBridge
    SandHookProvider --> SandHook
    
    YAHFA --> Trampolines
    SandHook --> Trampolines
    
    Trampolines --> ARTRuntime
    ARTRuntime --> ClassLinker
    ARTRuntime --> ArtMethod
```

Sources: [README.md:77-85](), [README_CN.md:77-85]()

## Installation and Module Loading Flow

The following diagram illustrates the process flow from installation to module execution:

```mermaid
sequenceDiagram
    participant User
    participant MagiskManager as "Magisk Manager"
    participant Zygote as "Zygote Process"
    participant EdXposed as "EdXposed Framework"
    participant EdXposedManager as "EdXposed Manager"
    participant Module as "Xposed Module"
    participant App as "Target Application"

    User->>MagiskManager: Install Riru
    User->>MagiskManager: Install EdXposed
    User->>EdXposedManager: Install EdXposed Manager
    User->>EdXposedManager: Install Xposed module
    User->>EdXposedManager: Configure module scope
    
    User->>MagiskManager: Reboot system
    MagiskManager->>Zygote: Load Riru
    Zygote->>EdXposed: Initialize framework
    EdXposed->>EdXposed: Setup hooks
    EdXposed->>EdXposed: Load modules
    
    Zygote->>App: Fork new process
    EdXposed->>Module: Initialize module
    Module->>EdXposed: Register hooks
    EdXposed->>App: Apply hooks
    App->>Module: Execute hooked method with callback
```

Sources: [README.md:15-26](), [edxp-core/template_override/README.md:18-26]()

## Variants and Releases

EdXposed offers multiple variants and release channels to accommodate different use cases and stability requirements:

| Variant/Release | Purpose | Distribution Channel | Target Audience |
|-----------------|---------|----------------------|-----------------|
| YAHFA | Default hooking implementation | All release channels | General users |
| SandHook | Alternative hooking implementation | All release channels | Users with compatibility issues |
| Stable | Thoroughly tested, stable release | Magisk Manager Downloads | General users |
| Alpha | Test version with multiple updates | GitHub Releases | Advanced users, testers |
| Canary | Debug version, auto-built by CI | EdXposed Manager | Developers, early testers |

Sources: [README.md:30-39](), [README_CN.md:30-39]()

## Comparison with Original Xposed

EdXposed maintains API compatibility with the original Xposed Framework while adding significant improvements.

| Feature | Original Xposed | EdXposed |
|---------|----------------|----------|
| Android Support | Up to Android 8.0 (partial) | Android 8.0 to 11 |
| Installation Method | System image modification | Magisk module (non-invasive) |
| Selective Hooking | No | Yes (App List mode) |
| Runtime Activation | Requires reboot | Most modules don't need reboot |
| Implementation | Modifies libart and app_process | Uses Riru for injection |
| Hook Framework | Direct ART modification | YAHFA or SandHook |
| Detection Difficulty | Easier to detect | Harder to detect |

For more detailed comparisons, see [Comparison with Original Xposed](#1.2).

Sources: [edxp-core/template_override/README.md:11-16](), [README.md:5-10]()

## Technical Components

EdXposed consists of several key technical components that work together to provide its functionality:

1. **Riru Integration**: 
   - Uses Riru to inject code into the Zygote process
   - Enables code execution early in the Android boot process

2. **Hooking Mechanisms**:
   - YAHFA (Yet Another Hook Framework for Android)
   - SandHook (alternative implementation)
   - Dobby (for inline hooking)

3. **Module Management**:
   - Dynamic module loading
   - Configuration and scope control
   - XSharedPreferences implementation

4. **Runtime Hooks**:
   - ClassLinker hooks
   - ArtMethod hooks
   - Hidden API access

Sources: [README.md:77-85](), [README_CN.md:77-85]()

## Related Projects and Dependencies

EdXposed builds upon and depends on several other projects:

```mermaid
graph LR
    EdXposed["EdXposed Framework"]
    EdXposedManager["EdXposed Manager"]
    Riru["Riru"]
    Magisk["Magisk"]
    YAHFA["YAHFA"]
    SandHook["SandHook"]
    XposedBridge["XposedBridge"]
    Dobby["Dobby"]
    DexMaker["DexMaker"]
    DalvikDX["DalvikDX"]
    
    EdXposed --> Riru
    EdXposed --> YAHFA
    EdXposed --> SandHook
    EdXposed --> XposedBridge
    EdXposed --> Dobby
    EdXposed --> DexMaker
    EdXposed --> DalvikDX
    
    EdXposed <--> EdXposedManager
    Riru --> Magisk
```

Sources: [README.md:77-85](), [README_CN.md:77-85]()

## Use Cases and Module Development

EdXposed is designed to support a wide range of module use cases, including:

1. **System Modifications**: Changing system behavior without modifying system files
2. **Application Enhancements**: Adding or modifying features in third-party apps
3. **Security Research**: Analyzing app behavior and security mechanisms
4. **System Debugging**: Monitoring system internals and API calls

Module development uses the standard Xposed API, making EdXposed fully compatible with existing Xposed modules.

For module development guidelines, see [Module Development](#5).

Sources: [README.md:55-62](), [README_CN.md:55-62]()

---

