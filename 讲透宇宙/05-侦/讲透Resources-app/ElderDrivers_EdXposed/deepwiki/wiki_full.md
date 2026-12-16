# Page: Overview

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

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



This page provides an overview of the key features and capabilities of the EdXposed framework, which enables system-level modifications on Android devices without altering system files. For information about installing EdXposed, see [Installation and Setup](#2).

## Core Features

EdXposed is a framework for extending and modifying the behavior of Android system and applications without modifying APK files. Below are the main features that make EdXposed powerful and flexible:

### Non-Intrusive System Modification

- **In-Memory Modifications**: All changes are applied at runtime in memory, leaving the filesystem untouched
- **Reversible Changes**: Deactivating modules and rebooting returns the system to its original state
- **No APK Modifications**: Unlike traditional modding methods, no APK recompilation is required

### Xposed API Compatibility

EdXposed provides full API compatibility with the original Xposed framework, ensuring that existing Xposed modules work seamlessly.

```mermaid
graph TD
    subgraph "API Compatibility"
        XposedBridge["XposedBridge API"] --> XC_MethodHook["XC_MethodHook"]
        XposedBridge --> XC_LoadPackage["XC_LoadPackage"]
        XposedBridge --> XC_InitPackageResources["XC_InitPackageResources"]
        XposedBridge --> XC_InitZygote["XC_InitZygote"]
        XposedBridge --> XSharedPreferences["XSharedPreferences"]
        XposedHelper["XposedHelpers"] --> FindAndHookMethod["findAndHookMethod()"]
        XposedHelper --> FindClass["findClass()"]
    end
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:37-615]()

### Android Version Support

EdXposed supports a wide range of Android versions, from Android 8.0 (Oreo) to Android 11, bridging the gap left by the original Xposed framework which wasn't updated for newer Android versions.

Sources: [README.md:7-7]()

### Multiple Hooking Implementations

EdXposed offers two alternative hooking mechanisms, allowing users to choose the most compatible option for their device:

```mermaid
graph TD
    subgraph "Hook Providers"
        HookProvider["BaseHookProvider"] --> YAHFA["YAHFAHookProvider"]
        HookProvider --> SandHook["SandHookProvider"]
        YAHFA --> ArtMethod1["ART Method Hooking"]
        SandHook --> ArtMethod2["Alternative ART Hooking"]
        YAHFA --> DynamicBridge["Dynamic Bridge"]
        SandHook --> InlineHook["Inline Hooking"]
    end
```

- **YAHFA**: Yet Another Hook Framework for Android, optimized for performance
- **SandHook**: Alternative hooking framework for devices with compatibility issues

Sources: [README.md:79-85]()

## Module System

EdXposed provides a comprehensive module system for loading and managing Xposed modules.

### Module Loading

```mermaid
flowchart TD
    subgraph "Module Loading Process"
        A["loadModules()"] --> B["Read module list from EdXpConfigGlobal"]
        B --> C["For each module APK"]
        C --> D["Create PathClassLoader"]
        D --> E["Read assets/xposed_init"]
        E --> F["Load module classes"]
        F --> G["Instantiate module classes"]
        G --> H["Register callbacks for:"]
        H --> I["Zygote initialization"]
        H --> J["Package loading"]
        H --> K["Resource initialization"]
    end
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:315-515]()

### Callback System

EdXposed provides several callback mechanisms for modules to hook into different stages of the Android system:

- **IXposedHookZygoteInit**: Called during Zygote initialization
- **IXposedHookLoadPackage**: Called when an application is loaded
- **IXposedHookInitPackageResources**: Called when application resources are initialized
- **Module isolation**: Multiple modules can hook the same method without interfering with each other

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:474-493]()

## Hooking Capabilities

### Method Hooking

EdXposed provides a powerful API for hooking methods and constructors:

```mermaid
sequenceDiagram
    participant Module as "Module"
    participant XposedBridge as "XposedBridge"
    participant HookProvider as "HookProvider"
    participant App as "Target Method"
    
    Module->>XposedBridge: hookMethod(method, callback)
    XposedBridge->>XposedBridge: Store callback in sHookedMethodCallbacks
    XposedBridge->>HookProvider: hookMethod(method, additionalInfo)
    HookProvider-->>XposedBridge: Method hooked
    
    App->>HookProvider: Call original method
    HookProvider->>XposedBridge: handleHookedMethod()
    XposedBridge->>Module: beforeHookedMethod()
    Note over Module: Module can modify args or skip original
    XposedBridge->>App: invokeOriginalMethod() (if not skipped)
    XposedBridge->>Module: afterHookedMethod()
    Note over Module: Module can modify result
    XposedBridge->>App: Return result
```

- **Method Hooking**: Hook any method or constructor to execute custom code before and after its execution
- **Return Value Modification**: Modify return values of hooked methods
- **Parameter Manipulation**: Change method parameters before execution
- **Exception Handling**: Catch and modify exceptions thrown by methods

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:308-392]()

### Resource Hooking

EdXposed allows for modifying application resources through its resource hooking system:

- **XResources**: Framework for replacing drawables, layouts, strings, and other resources
- **Resource Callback System**: Callbacks for when application resources are initialized
- **Resource Replacement**: Replace resources with custom implementations

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:99-278]()

## Integration Features

### Riru Integration

EdXposed is implemented as a Riru module, allowing it to inject code into the Zygote process:

```mermaid
graph TD
    subgraph "Integration Architecture"
        Magisk["Magisk"] --> Riru["Riru"]
        Riru --> EdXposed["EdXposed Framework"]
        EdXposed --> ZygoteProcess["Zygote Process"]
        ZygoteProcess --> AppProcess1["App Process 1"]
        ZygoteProcess --> AppProcess2["App Process 2"]
        ZygoteProcess --> AppProcessN["App Process N"]
        EdXposed --> XposedModules["Xposed Modules"]
        XposedModules --> AppProcess1
        XposedModules --> AppProcess2
        XposedModules --> AppProcessN
    end
```

- **Early Injection**: Hooks are applied at the earliest stage of app initialization
- **Zygote Hooking**: All child processes inherit the hooks from the Zygote process
- **System Server Hooking**: Special handling for the System Server process

Sources: [README.md:81-81](), [edxp-core/template_override/sepolicy.rule:1-2]()

### Security and Permissions

EdXposed includes security features to protect and manage module permissions:

- **SELinux Compatibility**: Works with enforcing SELinux
- **Separate Process Contexts**: Maintains process isolation while allowing hooks

Sources: [edxp-core/template_override/sepolicy.rule:1-2]()

## Advanced Features

### Dynamic Configuration

EdXposed offers runtime configuration options:

- **Whitelist/Blacklist**: Control which applications can be hooked
- **Module Management**: Enable/disable individual modules without rebooting
- **Resource Hooking Control**: Enable or disable resource hooking globally

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:100-100]()

### Shared Preferences

EdXposed provides a mechanism for modules to maintain settings across app restarts:

- **XSharedPreferences**: API for modules to store and retrieve preferences
- **Cross-Application Access**: Modules can access their preferences from any application

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:71-71]()

### Native Hooking

EdXposed supports hooking native methods using Dobby:

- **Inline Hooking**: Hook native methods at runtime
- **JNI Method Hooking**: Hook Java methods that call native implementations

Sources: [README.md:85-85]()

## Comparison Table with Original Xposed

| Feature | EdXposed | Original Xposed |
|---------|----------|-----------------|
| Installation Method | Magisk module (non-intrusive) | Custom recovery flash (modifies system) |
| Android Version Support | 8.0 to 11 | Up to 7.1 (Nougat) |
| Hook Implementation | YAHFA / SandHook | Dalvik / ART hooks |
| SELinux Compatibility | Full support with enforcing SELinux | Required SELinux permissive mode |
| Systemless | Yes (no system modification) | No (modifies system files) |
| Resource Hooking | Supported and optimized | Supported |
| API Compatibility | Complete Xposed API implementation | Original API implementation |

Sources: [README.md:5-10]()

EdXposed combines the flexibility of the original Xposed framework with modern hooking techniques and compatibility with newer Android versions, all while maintaining a non-intrusive approach through Magisk integration.

---

# Page: Comparison with Original Xposed

# Comparison with Original Xposed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



This page examines how EdXposed differs from the original Xposed framework in terms of architecture, implementation approach, and technical characteristics. We'll cover the key technical differences while highlighting the compatibility and improvements EdXposed offers.

For installation instructions, see [Installation and Setup](#2).

## Core Architectural Differences

EdXposed maintains API compatibility with the original Xposed Framework while using fundamentally different approaches for implementation and integration with the Android system.

```mermaid
graph TD
    subgraph "Original Xposed"
        OX_Zygote["Zygote Process"]
        OX_Framework["Xposed Framework JAR"]
        OX_App["Modified app_process"]
        OX_SystemMod["System Files Modification"]
        
        OX_SystemMod --> OX_App
        OX_App --> OX_Zygote
        OX_Framework --> OX_Zygote
        OX_Zygote --> OX_Apps["Android Apps"]
    end
    
    subgraph "EdXposed"
        EX_Zygote["Zygote Process"]
        EX_Magisk["Magisk"]
        EX_Riru["Riru Module"]
        EX_Framework["EdXposed Framework"]
        EX_HookProvider["Hook Provider Interface"]
        EX_YAHFA["YAHFA"]
        EX_SandHook["SandHook"]
        
        EX_Magisk --> EX_Riru
        EX_Riru --> EX_Zygote
        EX_Riru --> EX_Framework
        EX_Framework --> EX_HookProvider
        EX_HookProvider --> EX_YAHFA
        EX_HookProvider --> EX_SandHook
        EX_YAHFA & EX_SandHook --> EX_Zygote
        EX_Zygote --> EX_Apps["Android Apps"]
    end
```

Sources: [README.md:5-7](), [README.md:78-85]()

### Original Xposed
- **System Modification**: Required direct modification of system files, particularly `app_process` and framework JARs
- **Recovery Installation**: Required installation via custom recovery (e.g., TWRP)
- **Runtime**: Initially designed for Dalvik, later adapted for early ART versions
- **Android Support**: Official support up to Android 7.x, with development stalled before Android 8.0
- **Single Hooking Method**: Used a single hooking implementation for all platforms

### EdXposed
- **Systemless Approach**: Uses Magisk for systemless modifications (no direct system file changes)
- **Zygote Injection**: Relies on Riru to inject code into the Zygote process
- **Runtime Focus**: Specifically designed for ART (Android Runtime)
- **Android Support**: Targets Android 8.0 through 11
- **Flexible Hooking**: Offers two hooking implementations (YAHFA and SandHook) for different device compatibility

## Installation Method Comparison

| Aspect | Original Xposed | EdXposed |
|--------|----------------|----------|
| Installation Method | Recovery flashable ZIP | Magisk module |
| System Modification | Modifies system files | Systemless (no system modification) |
| Prerequisite | Custom recovery | Magisk v21+ and Riru v23+ |
| Update Process | Reinstall via recovery | Update via Magisk Manager |
| OTA Handling | Breaks OTA updates | Compatible with OTA updates |
| Uninstallation | Restore system backup | Disable module in Magisk |

Sources: [README.md:19-26]()

## API Compatibility

EdXposed maintains complete API compatibility with the original Xposed Framework:

```mermaid
graph TD
    subgraph "API Layer (Same in Both)"
        XposedBridge["XposedBridge"]
        XposedHelpers["XposedHelpers"]
        Callbacks["XC_MethodHook Callbacks"]
        Interfaces["IXposedHook* Interfaces"]
    end
    
    subgraph "Implementation Layer (Different)"
        OX["Original Xposed Implementation"]
        EX["EdXposed Implementation"]
        YAHFA["YAHFA Hooking"]
        SandHook["SandHook Hooking"]
        HookProvider["Hook Provider Abstract Layer"]
    end
    
    XposedBridge --> OX
    XposedBridge --> EX
    EX --> HookProvider
    HookProvider --> YAHFA
    HookProvider --> SandHook
```

Modules written for the original Xposed Framework work on EdXposed without modification. The key API classes and interfaces are identical:

- `XposedBridge` maintains the same public methods
- `XC_MethodHook`, `XC_LoadPackage`, and other callback interfaces remain unchanged
- Same module discovery and loading mechanisms

The internal implementation differs significantly, but these differences are abstracted away from module developers.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:38-42](), [README.md:56-59]()

## Hooking Implementation

### Original Xposed
Original Xposed directly modified method entries in the virtual method table, with a single hooking implementation.

### EdXposed
EdXposed provides an abstraction layer called `HookProvider` that supports two hooking implementations:

1. **YAHFA** (Yet Another Hook Framework for ART)
   - Primary hooking method
   - Optimized for ART runtime
   - Lower overhead for method hooking

2. **SandHook**
   - Alternative implementation
   - May offer better compatibility on some devices
   - Used as a fallback option

The hooking mechanism is abstracted in the codebase:

```mermaid
graph TD
    subgraph "EdXposed Hooking System"
        XBridge["XposedBridge.hookMethod()"]
        Provider["EdXpConfigGlobal.getHookProvider()"]
        HookMethod["hookMethod() in provider"]
        YAHFA["YAHFA Implementation"]
        SandHook["SandHook Implementation"]
        PendingHooks["PendingHooks System"]
    end
    
    XBridge --> Provider
    Provider --> HookMethod
    HookMethod --> YAHFA
    HookMethod --> SandHook
    XBridge --> PendingHooks
```

The abstraction allows EdXposed to be built with different hooking backends while maintaining the same API.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:462-465]()

## Module Loading Process

Both frameworks load modules from APK files, but with implementation differences:

```mermaid
graph TD
    subgraph "EdXposed Module Loading"
        LoadModules["loadModules()"]
        GetList["Get Module List from Config"]
        FilterActive["Filter Active Modules"]
        LoadModule["loadModule() for each APK"]
        ReadInit["Read assets/xposed_init"]
        LoadClasses["Load Module Classes"]
        RegisterCallbacks["Register Callbacks"]
    end
    
    LoadModules --> GetList
    GetList --> FilterActive
    FilterActive --> LoadModule
    LoadModule --> ReadInit
    ReadInit --> LoadClasses
    LoadClasses --> RegisterCallbacks
```

### Key Differences in Module Loading

- **Configuration Source**: EdXposed loads the module list from EdXpConfigGlobal's config
- **Dynamic Module Management**: EdXposed supports runtime enabling/disabling of modules
- **Module Cleanup**: EdXposed has a pruning mechanism to remove callbacks from disabled modules
- **Classloader Handling**: EdXposed uses specific classloader manipulation for modern Android versions

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-392](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

## Resource Hooking Implementation

Resource hooking allows modules to modify Android resources (layouts, strings, drawables, etc.). The implementation differs significantly:

### Original Xposed
- Direct modification of the Android resource loading system
- Simpler implementation for older Android versions

### EdXposed
- More complex implementation due to changes in Android's resource system
- Can be disabled if causing compatibility issues via a `disableResources` flag
- Special handling for device-specific customizations and Android version differences
- Contains version-specific code paths for Android 8.0 through 11

EdXposed has additional checks to avoid resource hooking issues:

```java
if (!EdXpConfigGlobal.getConfig().isResourcesHookEnabled() || disableResources) {
    return;
}
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:98-108](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:128-146]()

## SELinux Handling

Original Xposed had to handle SELinux permissions through its system modifications. EdXposed works within Magisk's SELinux management system and includes specific SELinux rules:

```
allow system_server system_server process execmem
allow system_server system_server memprotect mmap_zero
```

These rules ensure that the necessary memory manipulations for hooking can occur without being blocked by SELinux.

Sources: [edxp-core/template_override/sepolicy.rule:1-2]()

## Stability and Release Channels

EdXposed offers multiple release channels to balance stability and new features:

| Channel | Purpose | Update Frequency | Target Audience |
|---------|---------|------------------|-----------------|
| Stable  | Thoroughly tested version | Slow updates | General users |
| Alpha   | Test version with multiple commits | Moderate updates | Advanced users |
| Canary  | Automatically built by CI | Frequent updates | Developers and testers |

Original Xposed typically had fewer release channels and a more conservative approach to updates.

Sources: [README.md:30-39]()

## Android Version Support

```mermaid
graph LR
    subgraph "Android Version Support"
        A4["4.x"]
        A5["5.x"]
        A6["6.x"]
        A7["7.x"]
        A8["8.x"]
        A9["9.0"]
        A10["10"]
        A11["11"]
    end
    
    A4 & A5 & A6 & A7 --- OXposed["Original Xposed"]
    A8 & A9 & A10 & A11 --- EXposed["EdXposed"]
```

- **Original Xposed**: Android 4.0.3 through 7.x (API 15-25)
- **EdXposed**: Android 8.0 through 11 (API 26-30)

The gap in support between the two frameworks is intentional, as EdXposed was created specifically to continue Xposed functionality on newer Android versions where the original framework was no longer maintained.

Sources: [README.md:7](), [README.md:11-13]()

## Summary of Key Differences

| Feature | Original Xposed | EdXposed |
|---------|----------------|----------|
| System Integration | Modifies system files | Systemless via Magisk & Riru |
| Android Support | 4.0.3 - 7.x | 8.0 - 11 |
| Installation | Recovery flashable ZIP | Magisk module |
| Hooking Mechanism | Single implementation | Dual implementation (YAHFA/SandHook) |
| API Compatibility | - | Maintains compatibility with original |
| Resource Hooking | Single implementation | Configuration-based with disable option |
| Update Mechanism | Manual via recovery | Via Magisk Manager |
| Development Status | Inactive since ~2017 | Active with multiple release channels |

## Module Developer Impact

For module developers, the differences between Original Xposed and EdXposed are minimal due to the API compatibility. Developers can:

1. Use the same Xposed Framework API
2. Publish to the same module repository
3. Support both frameworks with a single codebase

The only consideration might be targeting newer Android versions that are only supported by EdXposed.

Sources: [README.md:56-63]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This page documents the complete process of installing and configuring EdXposed on your device. EdXposed is a framework that enables Xposed modules to work on Android 8.0 (Oreo) and above, using the Riru injection method and Magisk for system modification. For information about the framework's architecture and internal workings, see [Core Architecture](#3).

## Requirements

Before installing EdXposed, ensure your device meets these requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Android | 8.0 (Oreo) | API level 26 or higher |
| Magisk | v21+ | Required for system modifications |
| Riru | v23+ | Required for code injection into Zygote |
| Architecture | arm, arm64, x86, x64 | Most devices are supported |

Sources: [README.md:12-14](), [README.md:21-22](), [util_functions.sh:53-59](), [util_functions.sh:45-51]()

## Installation Process

The installation process follows these main steps:

```mermaid
flowchart TD
    A["Install Magisk v21+"] --> B["Install Riru v23+"]
    B --> C["Install EdXposed Module"]
    C --> D["Install EdXposed Manager"]
    D --> E["Reboot Device"]
    E --> F["Configure Settings"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:20-26]()

### Step 1: Install Prerequisites

1. **Install Magisk**:
   - Install Magisk v21 or higher if not already installed
   - Ensure Magisk is properly set up and running

2. **Install Riru Core**:
   - Open Magisk Manager
   - Go to the Downloads section
   - Search for "Riru"
   - Install Riru v23 or higher
   - Reboot your device

Sources: [README.md:21-22]()

### Step 2: Install EdXposed

EdXposed is available in three different variants:

| Variant | Description | Where to Download |
|---------|-------------|------------------|
| Stable | Stable version after testing, suitable for general users | Magisk Manager's Downloads tab |
| Alpha | Test version with multiple commits | [Github Releases](https://github.com/ElderDrivers/EdXposed/releases) |
| Canary | Debug version built automatically by CI | EdXposed Manager app |

Choose one of the following methods to install EdXposed:

#### Method A: Install via Magisk Manager

1. Open Magisk Manager
2. Go to the Downloads section
3. Search for "EdXposed"
4. Install the module
5. Reboot your device

#### Method B: Install via Recovery

1. Download the EdXposed zip file
2. Reboot to recovery mode
3. Flash the EdXposed zip file
4. Reboot your device

Sources: [README.md:30-39](), [customize.sh:112-126]()

### Step 3: Install EdXposed Manager

EdXposed Manager is the companion app that allows you to manage modules and configure EdXposed.

1. If not automatically installed, download EdXposed Manager from [GitHub](https://github.com/ElderDrivers/EdXposedManager)
2. Install the APK file
3. Open EdXposed Manager to verify installation

Note: The EdXposed module will attempt to install the manager automatically during installation if it's not detected ([customize.sh:178-188]()).

Sources: [README.md:24](), [customize.sh:178-188](), [post-fs-data.sh:132-142]()

## Installation Architecture

The following diagram shows how EdXposed is installed within the Magisk ecosystem:

```mermaid
graph TD
    subgraph "Magisk Framework"
        Magisk["Magisk Core"]
        Modules["Magisk Modules Directory"]
        Magisk -->|manages| Modules
    end
    
    subgraph "Riru Components"
        RiruCore["Riru Core"]
        RiruModules["Riru Modules Directory<br>/data/adb/riru/modules/"]
        RiruCore -->|provides injection| RiruModules
    end
    
    subgraph "EdXposed Components"
        EdXpMod["EdXposed Magisk Module"]
        EdXpRiru["EdXposed Riru Module<br>(Random Name for Anti-Detection)"]
        EdXpConf["EdXposed Configuration<br>/data/misc/[random_name]/"]
        EdXpLibs["Framework Libraries<br>/data/misc/[random_name]/framework/"]
        EdXpMgr["EdXposed Manager App"]
    end
    
    Modules -->|contains| EdXpMod
    RiruModules -->|contains| EdXpRiru
    EdXpMod -->|installs| EdXpRiru
    EdXpMod -->|creates| EdXpConf
    EdXpMod -->|extracts| EdXpLibs
    EdXpMod -->|installs if missing| EdXpMgr
```

Sources: [customize.sh:30-38](), [customize.sh:137-149](), [customize.sh:190-209](), [customize.sh:216-227]()

## Configuration

After installation, EdXposed can be configured through the EdXposed Manager app and some configuration files.

### Configuration Directory Structure

EdXposed creates a randomized directory structure to store its configurations and cache:

```mermaid
graph TD
    Base["Base Directory<br>/data/misc/[random_name]/"] -->|contains| Conf["Configuration Directory<br>/0/conf/"]
    Base -->|contains| Cache["Cache Directory<br>/cache/"]
    Base -->|contains| Framework["Framework Directory<br>/framework/"]
    Framework -->|contains| Dex["Dex Files<br>eddalvikdx.dex<br>eddexmaker.dex<br>edservice.dex"]
    Framework -->|contains| Lib["Library Directory<br>/lib/"]
    Framework -->|contains| Lib64["64-bit Library Directory<br>/lib64/"]
    Lib -->|contains| SHLib["libsandhook.edxp.so"]
    Lib64 -->|contains| SHLib64["libsandhook.edxp.so"]
    
    Conf -->|contains| Options["Configuration Files<br>disable_verbose_log<br>use_sandhook<br>disable_sandhook"]
```

Sources: [customize.sh:190-209](), [customize.sh:216-231](), [post-fs-data.sh:56-62]()

### Hook Implementation Selection

EdXposed supports two hooking implementations:

1. **YAHFA** (Yet Another Hook Framework for Android)
2. **SandHook**

By default, EdXposed uses YAHFA. To use SandHook instead:

1. Create a file named `use_sandhook` in the configuration directory:
   `/data/misc/[random_name]/0/conf/use_sandhook`

2. Make sure the file `disable_sandhook` does not exist in the same directory.

Note: x86 and x64 architectures automatically disable SandHook as it's not fully supported ([customize.sh:212-214]()).

Sources: [post-fs-data.sh:169-176](), [customize.sh:212-214]()

### Logging Configuration

EdXposed generates detailed logs that can be useful for troubleshooting. 

To disable verbose logging:

1. Create a file named `disable_verbose_log` in the configuration directory:
   `/data/misc/[random_name]/0/conf/disable_verbose_log`

2. Reboot your device

Logs are stored in:
`/data/misc/[random_name]/0/log/`

Two main log files are generated:
- `all.log`: Contains all detailed logs (can be disabled)
- `error.log`: Contains critical error logs (always enabled)

Sources: [post-fs-data.sh:59-62](), [post-fs-data.sh:147-151]()

## Installation Process Under the Hood

The following diagram illustrates what happens behind the scenes during EdXposed installation:

```mermaid
sequenceDiagram
    participant User
    participant Magisk as "Magisk Manager"
    participant EdXpZip as "EdXposed ZIP"
    participant System as "Android System"
    participant Riru as "Riru Module"
    participant EdXp as "EdXposed"
    
    User->>Magisk: Install EdXposed
    Magisk->>EdXpZip: Extract module
    EdXpZip->>System: Run customize.sh
    System->>System: Check Android version
    System->>System: Check Magisk version
    System->>System: Check Riru version
    System->>System: Check architecture
    System->>EdXp: Extract module files
    EdXp->>EdXp: Create random module name
    EdXp->>EdXp: Create configuration directory
    EdXp->>EdXp: Extract framework libraries
    EdXp->>Riru: Register as Riru module
    User->>System: Reboot device
    System->>Riru: Load in Zygote process
    Riru->>EdXp: Initialize EdXposed
    EdXp->>System: Install startup scripts
    EdXp->>System: Set up logging
```

Sources: [customize.sh:112-126](), [customize.sh:128-132](), [customize.sh:137-171](), [customize.sh:190-209](), [customize.sh:216-231](), [customize.sh:250-262](), [post-fs-data.sh:43-47]()

## Troubleshooting Common Installation Issues

### Installation Fails with Riru Error

If installation fails with a message about Riru:

1. Make sure Riru v23+ is installed
2. Check if Riru is active by looking in Magisk Manager's Modules section
3. Try reinstalling Riru and then reinstall EdXposed

Sources: [util_functions.sh:6-27]()

### EdXposed Shows as Installed but Doesn't Work

1. Check if the correct version of EdXposed for your Android version is installed
2. Verify that your device architecture is supported
3. Check logs in EdXposed Manager for specific errors
4. Try using a different variant (Stable, Alpha, or Canary)

Sources: [util_functions.sh:45-51](), [util_functions.sh:53-59]()

### EdXposed Manager Not Installing

If EdXposed Manager isn't installed automatically:

1. Download the APK manually from the [official repository](https://github.com/ElderDrivers/EdXposedManager)
2. Install the APK manually
3. Open the app to verify it detects the EdXposed framework

Sources: [customize.sh:178-188](), [post-fs-data.sh:132-142]()

### SELinux Related Issues

EdXposed requires proper SELinux context settings to function correctly. If you encounter SELinux issues:

1. Make sure Magisk is properly installed and running in Magisk Manager
2. Check if SELinux is in permissive mode (may be required on some devices)
3. The module includes sepolicy.rule to help with SELinux permissions

Sources: [sepolicy.rule:1-2](), [post-fs-data.sh:43-47](), [post-fs-data.sh:159-162]()

## Uninstallation

To uninstall EdXposed:

1. Open Magisk Manager
2. Go to Modules section
3. Find EdXposed and remove it
4. Reboot your device

The uninstallation script will automatically clean up:
- The framework files
- The configuration directory
- The Riru module components

Sources: [uninstall.sh:1-15](), [customize.sh:208-210]()

---

# Page: Requirements

# Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This page outlines the essential prerequisites for installing and running EdXposed Framework. Before proceeding with installation, ensure your device meets all the requirements listed here. For detailed installation steps, see [Installation Steps](#2.2).

## System Requirements

### Android Version

EdXposed requires Android 8.0 (Oreo) or above. Versions below Android 8.0 are not supported.

```mermaid
graph TD
    A["Android Version Support"]
    A -->|"Supported"| B["Android 8.0 - 11 (API 26+)"]
    A -->|"Not Supported"| C["Android 7.1 and below"]
    
    style B fill:white,stroke:#333
    style C fill:white,stroke:#333
```

Sources: [util_functions.sh:53-58](), [README.md:7]()

### Device Architecture

EdXposed supports the following CPU architectures:

| Architecture | Support Status |
|--------------|---------------|
| ARM (32-bit) | Supported     |
| ARM64 (64-bit) | Supported   |
| x86 (32-bit) | Supported     |
| x86_64 (64-bit) | Supported  |
| Other architectures | Not supported |

Sources: [util_functions.sh:45-51](), [customize.sh:152-172]()

### Storage Requirements

Ensure you have sufficient storage space available:

- At least 20MB of free storage space for the EdXposed framework
- Additional space for Xposed modules you may install later

## Prerequisite Software

EdXposed operates as part of a system that includes several components. All of these must be installed for the framework to function properly.

```mermaid
graph TD
    A["Prerequisites"]
    A --> B["Magisk v21+"]
    A --> C["Riru v23+"]
    A --> D["EdXposed Manager"]
    
    B --> E["Provides root access and\nmodule management"]
    C --> F["Provides Zygote process\ninjection capabilities"]
    D --> G["Manages Xposed modules\nand framework settings"]
    
    style A fill:white,stroke:#333
    style B fill:white,stroke:#333
    style C fill:white,stroke:#333
    style D fill:white,stroke:#333
    style E fill:white,stroke:#333
    style F fill:white,stroke:#333
    style G fill:white,stroke:#333
```

Sources: [README.md:20-26](), [customize.sh:30-39](), [customize.sh:128-131]()

### Magisk

- **Version**: v21 or higher
- **Purpose**: Magisk provides the foundation for systemless module installation and root access
- **Installation**: Must be installed before EdXposed

Sources: [README.md:21](), [util_functions.sh:29-35]()

### Riru

- **Version**: v23 or higher
- **API Version**: Must meet minimum required API version (specified in module.prop)
- **Purpose**: Riru enables code injection into the Zygote process, which is necessary for EdXposed to hook into app processes
- **Installation**: Must be installed from Magisk Manager before EdXposed

Riru is essential as it allows EdXposed to modify the app initialization process without modifying the system files directly.

Sources: [README.md:22](), [util_functions.sh:6-27](), [customize.sh:31-37]()

### EdXposed Manager

- **Purpose**: Provides a user interface to manage Xposed modules and EdXposed settings
- **Features**:
  - Module management (enable/disable)
  - Framework settings
  - Logs and diagnostics
  - Module repository access

Sources: [README.md:24](), [customize.sh:177-188]()

## Installation Components Relationship

The following diagram illustrates how the components interact during installation:

```mermaid
sequenceDiagram
    participant User
    participant MagiskManager as "Magisk Manager"
    participant RiruModule as "Riru Module"
    participant EdXposedModule as "EdXposed Module"
    participant EdXposedManager as "EdXposed Manager"
    participant Android as "Android System"
    
    User->>MagiskManager: Install Magisk v21+
    User->>MagiskManager: Install Riru v23+
    MagiskManager->>RiruModule: Install to /data/adb/riru/
    User->>MagiskManager: Install EdXposed
    MagiskManager->>EdXposedModule: Install to /data/adb/modules/
    EdXposedModule->>RiruModule: Register as Riru module
    User->>EdXposedManager: Install EdXposed Manager APK
    
    User->>Android: Reboot device
    Android->>RiruModule: Load during boot
    RiruModule->>EdXposedModule: Initialize EdXposed
    EdXposedModule->>Android: Hook into ART runtime
    
    Note over User, Android: After reboot, use EdXposed Manager to configure modules
```

Sources: [customize.sh:1-264](), [post-fs-data.sh:1-179](), [README.md:20-26]()

## EdXposed Variants

### Hooking Implementation Variants

EdXposed offers two different hooking implementation variants:

| Variant | Description | Best For |
|---------|-------------|----------|
| YAHFA | Yet Another Hook Framework for Android | Default option for most devices |
| SandHook | Alternative hooking framework | Used when YAHFA has compatibility issues |

The system automatically selects the appropriate variant, but it can be manually configured through EdXposed Manager.

```mermaid
graph TD
    A["EdXposed Hooking Implementations"]
    A --> B["YAHFA"]
    A --> C["SandHook"]
    
    B --> D["libriru_edxp.so\n/system/framework/yahfa.dex"]
    C --> E["libriru_edxp.so\nlibsandhook.edxp.so\n/system/framework/sandhook.dex"]
    
    D --> F["Used by default"]
    E --> G["Used when configured\nor for compatibility"]
    
    style A fill:white,stroke:#333
    style B fill:white,stroke:#333
    style C fill:white,stroke:#333
    style D fill:white,stroke:#333
    style E fill:white,stroke:#333
    style F fill:white,stroke:#333
    style G fill:white,stroke:#333
```

Sources: [customize.sh:149-151](), [post-fs-data.sh:169-176]()

### Release Channel Variants

EdXposed is available in three different release channels:

| Channel | Description | Update Frequency | Recommended For |
|---------|-------------|------------------|-----------------|
| Stable | Well-tested, stable version | Slow updates | Regular users |
| Alpha | Test version with multiple commits | Moderate updates | Advanced users |
| Canary | Debug builds automatically generated by CI | Frequent updates | Developers, testers |

Sources: [README.md:30-39]()

## Hidden API Access Requirements

EdXposed requires access to Android's hidden APIs, which are normally restricted by the system. This is handled automatically through the sepolicy rules:

```mermaid
graph TD
    A["Hidden API Access Requirements"]
    A --> B["sepolicy.rule"]
    B --> C["allow system_server system_server process execmem"]
    B --> D["allow system_server system_server memprotect mmap_zero"]
    
    style A fill:white,stroke:#333
    style B fill:white,stroke:#333
    style C fill:white,stroke:#333
    style D fill:white,stroke:#333
```

Sources: [sepolicy.rule:1-2](), [post-fs-data.sh:43-47]()

## System Resources and Permissions

EdXposed requires specific system resources and permissions to operate:

1. **Configuration Directory**: Located at `/data/misc/{random_name}` to store framework configuration
2. **Framework Libraries**: Stored in system-accessible locations
3. **Process Permissions**: Requires the ability to modify memory in system processes
4. **Zygote Access**: Requires access to the Zygote process via Riru

```mermaid
graph TD
    A["EdXposed System Resources"]
    A --> B["Directories"]
    A --> C["Files"]
    A --> D["Permissions"]
    
    B --> E["Configuration: /data/misc/edxp_*"]
    B --> F["Cache: /data/misc/edxp_*/cache"]
    B --> G["Logs: /data/misc/edxp_*/log"]
    
    C --> H["Framework Libraries:\n- eddalvikdx.dex\n- eddexmaker.dex\n- edservice.dex\n- libriru_edxp.so"]
    
    D --> I["File Permissions:\n- SELinux context: u:object_r:magisk_file:s0\n- Owner: root:root"]
    
    style A fill:white,stroke:#333
    style B fill:white,stroke:#333
    style C fill:white,stroke:#333
    style D fill:white,stroke:#333
    style E fill:white,stroke:#333
    style F fill:white,stroke:#333
    style G fill:white,stroke:#333
    style H fill:white,stroke:#333
    style I fill:white,stroke:#333
```

Sources: [customize.sh:190-206](), [customize.sh:216-232](), [post-fs-data.sh:55-69]()

## Hardware and Performance Considerations

While not strict requirements, the following considerations may affect performance:

- **RAM**: At least 2GB recommended for smooth operation
- **Performance Impact**: EdXposed may slightly increase app startup time and memory usage
- **Battery Impact**: Minor impact on battery life, especially when many modules are active

EdXposed is designed to be as efficient as possible, but hooking into system processes inherently requires some system resources.

---

# Page: Installation Steps

# Installation Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/EdXposed.apk](edxp-core/template_override/EdXposed.apk)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This document provides a comprehensive guide for installing EdXposed, a Riru-based implementation of the Xposed Framework that works on Android 8.0 and above. EdXposed delivers consistent APIs with the original Xposed, leveraging YAHFA or SandHook hooking frameworks. For requirements and compatibility information, see [Requirements](2.1).

## Installation Overview

EdXposed requires a specific setup chain to function properly. The installation follows this general pattern:

```mermaid
flowchart TD
    A["Install Magisk v21+"] --> B["Install Riru v23+"]
    B --> C["Install EdXposed Module"]
    C --> D["Install EdXposed Manager"]
    D --> E["Reboot Device"]
    E --> F["Verify Installation"]
```

Sources: [README.md:21-26]()

## Prerequisites Check

Before beginning the installation, ensure your device meets all requirements. EdXposed performs these checks automatically during installation and will abort if requirements are not met:

```mermaid
flowchart TD
    A["Begin Installation"] --> B{"Check Android Version"}
    B -->|"≥ Android 8.0"| C{"Check Magisk Version"}
    B -->|"< Android 8.0"| B1["Abort: Unsupported Android Version"]
    C -->|"≥ v21"| D{"Check Riru Version"}
    C -->|"< v21"| C1["Abort: Upgrade Magisk"]
    D -->|"≥ v23"| E["Continue Installation"]
    D -->|"< v23"| D1["Abort: Upgrade Riru"]
    
    E --> F["Check Architecture"]
    F -->|"arm/arm64/x86/x64"| G["Proceed with Installation"]
    F -->|"Other"| F1["Abort: Unsupported Architecture"]
```

Sources: [edxp-core/template_override/util_functions.sh:6-58](), [edxp-core/template_override/customize.sh:126-131]()

## Detailed Installation Process

### 1. Install Magisk

Magisk provides the foundation for EdXposed by allowing system modifications without altering the system partition.

- Install Magisk v21 or later from the official GitHub repository
- Ensure Magisk is properly installed and functioning
- Reboot your device after installation

### 2. Install Riru Module

Riru provides the ability to inject code into zygote process, which is necessary for EdXposed to function.

- Open Magisk Manager
- Go to Modules > Downloads (or Repository)
- Search for "Riru"
- Install Riru v23 or later
- Reboot your device

### 3. Download and Install EdXposed

EdXposed has three different builds available:

| Version | Description | Where to Download |
|---------|-------------|-------------------|
| Stable | Tested stable version suitable for general users | Magisk Manager's Downloads tab |
| Alpha | Test version with multiple commits | [GitHub Releases](https://github.com/ElderDrivers/EdXposed/releases) |
| Canary | Debug version automatically built by CI | EdXposed Manager |

Sources: [README.md:30-39]()

#### Installation Procedure

1. Download the appropriate EdXposed zip file based on your preference
2. Install using one of these methods:
   - Through Magisk Manager: Modules tab > Install from storage > select the downloaded zip
   - Through recovery: Reboot to recovery mode and flash the zip file

The installation script will:

```mermaid
flowchart TD
    A["Start Installation"] --> B["Verify Package Integrity"]
    B --> C["Extract Module Files"]
    C --> D["Copy Framework Libraries"]
    D --> E["Install Architecture-specific Libraries"]
    E --> F["Create Configuration Directories"]
    F --> G["Setup Random Module ID for Riru"]
    G --> H["Install EdXposed Manager Stub if Needed"]
    H --> I["Installation Complete"]
```

Sources: [edxp-core/template_override/customize.sh:112-264]()

During installation, the EdXposed installer:

1. Creates a random module ID to avoid detection
2. Extracts necessary files based on device architecture
3. Sets up configuration directories in `/data/misc/[random_path]`
4. Copies framework libraries to appropriate locations
5. Configures Riru to load EdXposed

Sources: [edxp-core/template_override/customize.sh:132-172](), [edxp-core/template_override/customize.sh:190-209]()

### 4. Install EdXposed Manager

EdXposed Manager is the GUI for managing modules and settings.

- If not already installed, a stub version is installed during EdXposed installation
- For full functionality, install the complete EdXposed Manager from:
  - GitHub: https://github.com/ElderDrivers/EdXposedManager
  - Or when prompted by the stub version

Sources: [edxp-core/template_override/customize.sh:174-188](), [edxp-core/template_override/post-fs-data.sh:132-142]()

### 5. Reboot Your Device

After installing all components, reboot your device to activate EdXposed.

## File Structure After Installation

After successful installation, EdXposed creates the following directory structure:

```mermaid
flowchart TD
    A["Magisk (/data/adb/modules)"] --> B["EdXposed Module"]
    A --> C["Riru Module"]
    
    C --> D["Riru Modules"]
    D --> E["libriru_[random].so"]
    
    F["/data/misc/[random_path]"] --> G["Framework Libraries"]
    F --> H["Configuration Files"]
    F --> I["Log Files"]
    
    G --> J["edxp.dex"]
    G --> K["yahfa.dex/sandhook.dex"]
    G --> L["framework libraries"]
    
    H --> M["whitelist/blacklist"]
    H --> N["module configurations"]
    
    I --> O["error.log"]
    I --> P["verbose.log"]
```

Sources: [edxp-core/template_override/customize.sh:217-231](), [edxp-core/template_override/post-fs-data.sh:56-62]()

## Verification and Logging

EdXposed creates detailed logs that can help verify successful installation:

- Logs are stored in `/data/misc/[random_path]/0/log/`
- Two main log files:
  - `all.log`: Contains verbose logs (if enabled)
  - `error.log`: Contains essential logs and errors

To verify EdXposed is working:
1. Check EdXposed Manager's status page
2. Look for "Activated" status
3. Examine logs for any error messages

Sources: [edxp-core/template_override/post-fs-data.sh:85-129]()

## EdXposed Manager Initial Setup

After installation, when you first open EdXposed Manager:

1. The application will check if EdXposed framework is properly installed
2. It will prompt for any necessary configuration
3. You can then install and manage Xposed modules

## Uninstallation Process

If you need to uninstall EdXposed:

1. Open Magisk Manager
2. Go to Modules tab
3. Find EdXposed and remove it
4. Reboot your device

This will trigger the uninstallation script which removes:
- The EdXposed module itself
- Configuration directories
- Riru module configurations

Sources: [edxp-core/template_override/uninstall.sh:1-15]()

## Technical Implementation Details

EdXposed uses a combination of techniques to function:

```mermaid
sequenceDiagram
    participant Magisk
    participant Riru
    participant EdXposed
    participant Zygote
    participant App

    Magisk->>Magisk: Load modules at boot
    Magisk->>Riru: Load Riru module
    Riru->>EdXposed: Initialize EdXposed
    EdXposed->>Zygote: Insert hooks
    Zygote->>App: Fork new process
    EdXposed->>App: Apply module hooks
    App->>EdXposed: Execute hooked methods
```

The installation scripts create the necessary directory structure and configure Riru to load EdXposed during system initialization, allowing it to hook into the Android Runtime.

Sources: [edxp-core/template_override/customize.sh:250-261](), [edxp-core/template_override/post-fs-data.sh:153-177]()

## Configuration Options

After installation, you can configure EdXposed through the EdXposed Manager. For more detailed configuration options, see [Configuration Options](2.3).

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java)
- [edxp-core/src/main/cpp/main/src/config_manager.cpp](edxp-core/src/main/cpp/main/src/config_manager.cpp)
- [edxp-core/src/main/cpp/main/src/config_manager.h](edxp-core/src/main/cpp/main/src/config_manager.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java)

</details>



This page documents the available configuration options in EdXposed and how they are managed within the framework. It covers where configurations are stored, what options can be configured, and how the configuration system interacts with other components of EdXposed.

## Configuration Storage Structure

EdXposed uses a specific directory structure to store and manage its configuration files. This structure is designed to maintain proper security and permission isolation between different users and apps.

```mermaid
flowchart TD
    subgraph "Configuration Storage Hierarchy"
        Root["/data/misc/$MISC_PATH"] --> User["/$USER_ID"]
        User --> Conf["/conf"]
        User --> Prefs["/prefs"]
        User --> Log["/log"]
        
        Conf --> ModulesList["modules.list"]
        Conf --> BlacklistDir["blacklist/"]
        Conf --> WhitelistDir["whitelist/"]
        Conf --> ModuleConfs["$MODULE_PKG.conf"]
        Conf --> UseWhitelist["usewhitelist"]
        Conf --> DisableModulesLog["disable_modules_log"]
        Conf --> EnableResources["enable_resources"]
        
        Prefs --> AppPref["/$APP_PACKAGE"]
    end
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:83-82](), [edxp-core/src/main/cpp/main/src/config_manager.h:87-95]()

### Key Configuration Paths

The configuration system uses several key paths to store different types of configuration data:

| Path | Purpose |
|------|---------|
| `/data/adb/edxp/misc_path` | Stores the random path suffix used for configuration |
| `/data/misc/$MISC_PATH` | Base configuration directory |
| `/data/misc/$MISC_PATH/$USER_ID/conf` | User-specific configuration files |
| `/data/misc/$MISC_PATH/$USER_ID/prefs` | App preferences used by `XSharedPreferences` |
| `/data/misc/$MISC_PATH/$USER_ID/log` | Log files |
| `/data/misc/$MISC_PATH/framework` | Framework libraries and DEX files |
| `/data/misc/$MISC_PATH/cache` | Cache directory for EdXposed |

Sources: [edxp-core/template_override/customize.sh:192-209](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:87-95]()

## Core Configuration Options

EdXposed provides several key configuration options that control its behavior. These options are controlled by the presence or absence of specific files in the configuration directory.

### Application Filtering

EdXposed supports two modes for determining which apps should be hooked:

1. **Blacklist Mode (Default)**: Hook all applications *except* those listed in the blacklist
2. **Whitelist Mode**: Only hook applications explicitly listed in the whitelist

```mermaid
flowchart TD
    Start["App Launch"] --> CheckMode{"Whitelist Mode?"}
    CheckMode -->|Yes| CheckWhitelist{"App in Whitelist?"}
    CheckMode -->|No| CheckBlacklist{"App in Blacklist?"}
    
    CheckWhitelist -->|Yes| Hook["Apply Hooks"]
    CheckWhitelist -->|No| Skip["Skip Hooking"]
    
    CheckBlacklist -->|Yes| Skip
    CheckBlacklist -->|No| Hook
    
    subgraph "Configuration Files"
        UseWhitelist["usewhitelist file\n(exists = whitelist mode)"]
        Whitelist["whitelist directory\n(contains app package names)"]
        Blacklist["blacklist directory\n(contains app package names)"]
    end
```

To enable whitelist mode, create the file:
- `/data/misc/$MISC_PATH/$USER_ID/conf/usewhitelist`

Add applications to the blacklist or whitelist by creating files named after their package names in:
- `/data/misc/$MISC_PATH/$USER_ID/conf/blacklist/`
- `/data/misc/$MISC_PATH/$USER_ID/conf/whitelist/`

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:137-151](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:160-167]()

### Module Management

Modules are managed through the `modules.list` file. Each line in this file contains a path to a module's base APK. Module-specific configuration is stored in separate `.conf` files that define which apps each module should affect.

To disable a specific module, simply remove its entry from the `modules.list` file.

Module scope configuration (which apps a module should affect) is defined in:
- `/data/misc/$MISC_PATH/$USER_ID/conf/$MODULE_PACKAGE.conf`

Each line in this file contains a package name of an app that the module should hook. If the file exists but is empty, the module will be applied to all apps.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:213-255](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:257-264]()

### Resource Hooking

EdXposed can optionally hook Android resource loading to enable modules to modify resources. This feature is disabled by default for performance reasons.

To enable resource hooking, create the file:
- `/data/misc/$MISC_PATH/$USER_ID/conf/enable_resources`

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:163](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java:34]()

### Logging Options

EdXposed generates logs to help with troubleshooting and debugging. However, module logs can sometimes be verbose.

To disable module logs, create the file:
- `/data/misc/$MISC_PATH/$USER_ID/conf/disable_modules_log`

Verbose logs can also be disabled by creating:
- `/data/misc/$MISC_PATH/$USER_ID/conf/disable_verbose_log`

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:162](), [edxp-core/template_override/post-fs-data.sh:61-72]()

### Hooking Implementation Selection

EdXposed supports two hooking implementations:

1. **YAHFA (Default)**: Yet Another Hook Framework for Android
2. **SandHook**: Alternative hooking implementation with different compatibility characteristics

To use SandHook, create the file:
- `/data/misc/$MISC_PATH/$USER_ID/conf/use_sandhook`

To force using YAHFA even when SandHook is configured (useful if SandHook is causing issues):
- `/data/misc/$MISC_PATH/$USER_ID/conf/disable_sandhook`

Note: x86/x64 devices automatically use YAHFA as SandHook is not fully supported on these platforms.

Sources: [edxp-core/template_override/customize.sh:212-214](), [edxp-core/template_override/post-fs-data.sh:169-175]()

## Configuration System Architecture

The configuration system in EdXposed consists of several components that work together to manage and apply configuration settings.

```mermaid
classDiagram
    class ConfigManager {
        -string misc_path_
        -uid_t user_
        -bool white_list_enable_
        -bool resources_hook_enabled_
        -bool no_module_log_enabled_
        -unordered_set white_list_
        -unordered_set black_list_
        -unordered_map modules_list_
        +GetInstance()
        +IsAppNeedHook(string)
        +GetAppModuleList(string)
        +IsResourcesHookEnabled()
        +IsNoModuleLogEnabled()
    }
    
    class JNIBridge {
        +isBlackWhiteListEnabled()
        +isResourcesHookEnabled()
        +isNoModuleLogEnabled()
        +getConfigPath(string)
        +getPrefsPath(string)
        +getCachePath(string)
        +getModulesList()
    }
    
    class JavaConfigManager {
        +isBlackWhiteListEnabled()
        +isResourcesHookEnabled()
        +isNoModuleLogEnabled()
        +getConfigPath(string)
        +getPrefsPath(string)
        +getCachePath(string)
        +getModulesList()
    }
    
    class BaseEdxpConfig {
        +getConfigPath(string)
        +isResourcesHookEnabled()
        +isBlackWhiteListMode()
        +isNoModuleLogEnabled()
    }
    
    ConfigManager <-- JNIBridge : native calls
    JNIBridge <-- JavaConfigManager : JNI interface
    JavaConfigManager <|-- BaseEdxpConfig : implements
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.h:18-159](), [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp:9-99](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java:7-57](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java:5-49]()

## Configuration Initialization and Management

The configuration system is initialized during the EdXposed startup process, typically when the Zygote process starts. The configuration paths are created during installation and the configuration is loaded when EdXposed is initialized.

```mermaid
sequenceDiagram
    participant Magisk
    participant InstallScript as "customize.sh"
    participant Zygote
    participant PostFsData as "post-fs-data.sh"
    participant ConfigManager
    
    Magisk->>InstallScript: Execute during installation
    InstallScript->>InstallScript: Generate random MISC_PATH
    InstallScript->>InstallScript: Create base directories
    
    Zygote->>PostFsData: Execute during boot
    PostFsData->>PostFsData: Initialize logging
    PostFsData->>PostFsData: Determine hooking variant
    
    Zygote->>ConfigManager: Init()
    ConfigManager->>ConfigManager: Read MISC_PATH
    ConfigManager->>ConfigManager: Load configuration
    
    Note over ConfigManager: For each app launch
    ConfigManager->>ConfigManager: SetCurrentUser(uid)
    ConfigManager->>ConfigManager: IsAppNeedHook(package)
    ConfigManager->>ConfigManager: GetAppModuleList(package)
```

Sources: [edxp-core/template_override/customize.sh:189-209](), [edxp-core/template_override/post-fs-data.sh:169-176](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:352-370]()

## Permission Management

EdXposed carefully manages the permissions of configuration files to ensure proper access control. Different components have different permission requirements:

| Path | Owner | Group | Permission | SELinux Context |
|------|-------|-------|------------|-----------------|
| `/data/misc/$MISC_PATH` | root | root | 771 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/$USER_ID` | root | root | 771 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/$USER_ID/conf` | [installer app] | root | 770 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/$USER_ID/prefs` | root | root | 771 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/$USER_ID/prefs/$PKG` | [app user] | root | 771 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/$USER_ID/log` | [installer app] | root | 771 | `u:object_r:magisk_file:s0` |
| `/data/misc/$MISC_PATH/cache` | root | root | 777 | `u:object_r:magisk_file:s0` |

EdXposed ensures these permissions are set correctly during installation and when managing configuration files.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:281-302](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-350](), [edxp-core/template_override/post-fs-data.sh:159-168]()

## EdXposed Manager Integration

While EdXposed works without the EdXposed Manager app, the manager provides a user-friendly interface for configuring the framework. When installed, the EdXposed Manager app interacts with the configuration system to provide a graphical interface for managing modules and settings.

The EdXposed Manager can:
- Enable/disable modules
- Configure module scope (which apps each module affects)
- Switch between blacklist and whitelist modes
- Add/remove apps from blacklist or whitelist
- Toggle resource hooking
- View logs

The manager app uses the same configuration paths and files described above.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java:25-84]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java)
- [edxp-core/src/main/cpp/main/include/utils.h](edxp-core/src/main/cpp/main/include/utils.h)
- [edxp-core/src/main/cpp/main/src/config_manager.cpp](edxp-core/src/main/cpp/main/src/config_manager.cpp)
- [edxp-core/src/main/cpp/main/src/config_manager.h](edxp-core/src/main/cpp/main/src/config_manager.h)
- [edxp-core/src/main/cpp/main/src/edxp_context.cpp](edxp-core/src/main/cpp/main/src/edxp_context.cpp)
- [edxp-core/src/main/cpp/main/src/edxp_context.h](edxp-core/src/main/cpp/main/src/edxp_context.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java)

</details>



This page provides a technical overview of the internal architecture of EdXposed, explaining how its various components work together to enable Xposed framework functionality on Android 8.0+ without modifying the system image. This document focuses on the core systems that power EdXposed rather than how to use it (for installation instructions, see [Installation and Setup](#2)).

## Core Components Overview

EdXposed's architecture is built around several key components that work together to enable runtime method hooking and module management.

```mermaid
graph TD
    subgraph "System Integration Layer"
        Magisk["Magisk"] --> Riru["Riru Module"]
        Riru --> |"injects into"| Zygote["Zygote Process"]
        Zygote --> |"forks"| AppProcesses["App Processes"]
    end
    
    subgraph "EdXposed Core Components"
        Riru --> EdXposed["EdXposedManager"]
        EdXposed --> ConfigManager["ConfigManager"]
        EdXposed --> Context["Context"]
        EdXposed --> HookProvider["HookProvider Interface"]
        
        HookProvider --> YahfaProvider["YahfaHookProvider"]
        HookProvider --> SandhookProvider["SandhookProvider"]
        
        Context --> ModuleLoader["Module Loading"]
        ModuleLoader --> XposedBridge["XposedBridge API"]
    end
    
    subgraph "Configuration System"
        ConfigManager --> Whitelist["App Whitelist"]
        ConfigManager --> Blacklist["App Blacklist"]
        ConfigManager --> ModuleList["Module List"]
        ConfigManager --> ModuleScope["Module Scopes"]
    end
    
    AppProcesses <--> |"hooks applied to"| XposedBridge
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp](), [edxp-core/src/main/cpp/main/src/config_manager.h]()

## Configuration System

The `ConfigManager` class is a central component that manages all configuration data for EdXposed on a per-user basis.

```mermaid
classDiagram
    class ConfigManager {
        -static std::unordered_map~uid_t, ConfigManager*~ instances_
        -static uid_t current_user_
        -static filesystem::path misc_path_
        -static vector~filesystem::path~ inject_dex_paths_
        
        -uid_t user_
        -filesystem::path data_path_prefix_
        -filesystem::path base_config_path_
        -bool initialized_
        -string installer_pkg_name_
        -bool white_list_enable_
        -bool resources_hook_enabled_
        -bool no_module_log_enabled_
        -bool selinux_enforcing_
        -unordered_set~string~ white_list_
        -unordered_set~string~ black_list_
        -unordered_map modules_list_
        
        +static ConfigManager* GetInstance()
        +static void SetCurrentUser(uid_t)
        +static std::filesystem::path GetFrameworkPath()
        +IsAppNeedHook(string) bool
        +GetAppModuleList(string) vector~string~
        +IsInstaller(string) bool
        +GetConfigPath(string) auto
        +GetPrefsPath(string) auto
        +IsInitialized() bool
    }
```

The configuration system manages:

1. **Per-user configuration**: Each Android user has a separate configuration instance
2. **App filtering**: Controls which apps get hooked through blacklists or whitelists
3. **Module management**: Tracks installed modules and their scope (which apps they target)
4. **Preference paths**: Manages paths for module preferences via XSharedPreferences
5. **Framework options**: Various system-wide settings like resource hooking

Key files and directories managed by `ConfigManager`:

| Path | Purpose |
|------|---------|
| `/data/misc/$misc_path/$uid/conf/` | Configuration files |
| `/data/misc/$misc_path/$uid/prefs/` | Module preferences |
| `/data/misc/$misc_path/$uid/log/` | Log files |
| `.../conf/whitelist/` | Apps that should be hooked (whitelist mode) |
| `.../conf/blacklist/` | Apps that should not be hooked (blacklist mode) |
| `.../conf/modules.list` | List of installed module APK paths |
| `.../conf/$module_pkg_name.conf` | Module scope configuration |

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:86-103](), [edxp-core/src/main/cpp/main/src/config_manager.h:18-159]()

## Context Management System

The `Context` class is responsible for managing the runtime environment and initialization of EdXposed.

```mermaid
classDiagram
    class Context {
        -static unique_ptr~Context~ instance_
        -bool initialized_
        -Variant variant_
        -jobject inject_class_loader_
        -jclass entry_class_
        -jstring app_data_dir_
        -jstring nice_name_
        -JavaVM* vm_
        -jclass class_linker_class_
        -jmethodID post_fixup_static_mid_
        -bool skip_
        -vector~vector~signed char~~ dexes
        -vector~string~ app_modules_list_
        
        +static Context* GetInstance()
        +static unique_ptr~Context~ ReleaseInstance()
        +PrepareJavaEnv(JNIEnv*)
        +OnNativeForkAndSpecializePre(...)
        +OnNativeForkAndSpecializePost(...)
        +OnNativeForkSystemServerPre(...)
        +OnNativeForkSystemServerPost(...)
        +CallOnPostFixupStaticTrampolines(void*)
        +FindClassFromLoader(JNIEnv*, string)
        +GetAppModulesList() auto
    }
```

Key responsibilities of the `Context` class:

1. **Zygote process hooks**: Intercepts app process creation through Riru's callbacks
2. **Dex injection**: Loads EdXposed's own dex files into new processes
3. **Environment preparation**: Sets up the Java environment for hooking
4. **Module loading**: Determines which modules apply to an app and loads them
5. **App filtering**: Checks if an app should be hooked based on configurations
6. **Variant management**: Handles different hooking implementations (YAHFA/SandHook)

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:37-441](), [edxp-core/src/main/cpp/main/src/edxp_context.h:19-124]()

## Initialization Flow

The following sequence diagram shows how EdXposed initializes and hooks into app processes:

```mermaid
sequenceDiagram
    participant Zygote as "Zygote Process"
    participant Riru as "Riru Module"
    participant Context as "EdXposed Context"
    participant ConfigManager as "ConfigManager"
    participant App as "App Process"
    participant Modules as "Xposed Modules"
    
    Zygote->>Riru: Load Riru
    Riru->>Context: Initialize EdXposed
    Context->>ConfigManager: Init()
    ConfigManager->>ConfigManager: Load configuration paths
    
    Note over Zygote,App: App Launch Process
    
    Zygote->>Riru: Pre-fork callback
    Riru->>Context: OnNativeForkAndSpecializePre
    Context->>ConfigManager: SetCurrentUser
    Context->>ConfigManager: GetAppModuleList
    Context->>Context: Check if app needs hooks
    
    alt App needs to be hooked
        Context->>Context: PreLoadDex(InjectDexPaths)
        Context->>ConfigManager: EnsurePermission
    end
    
    Zygote->>App: Fork process
    
    Zygote->>Riru: Post-fork callback
    Riru->>Context: OnNativeForkAndSpecializePost
    
    alt App needs to be hooked
        Context->>Context: InstallInlineHooks
        Context->>Context: PrepareJavaEnv
        Context->>Context: InjectDexAndInit
        Context->>App: Apply hooks via XposedBridge
        App->>Modules: Load and initialize modules
        Modules->>App: Register method hooks
    end
```

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:386-439](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp:206-320]()

## Module Management

EdXposed has a sophisticated module management system that controls which modules are loaded for each app.

```mermaid
graph TD
    subgraph "Module Loading System"
        ConfigManager["ConfigManager"] --> |"reads"| ModulesList["modules.list"]
        ConfigManager --> |"parses"| ModuleScopes["Module Scope Configs"]
        ConfigManager --> |"generates"| AppModuleList["App-specific Module List"]
        
        ModulesList --> |"contains"| ModulePaths["Module APK Paths"]
        ModuleScopes --> |"contains"| TargetApps["Target App Packages"]
        
        Context["Context"] --> |"uses"| AppModuleList
        Context --> |"injects"| EDDexFiles["EdXposed Dex Files"]
        Context --> |"loads"| ModuleDexes["Module Code"]
        
        ModuleDexes --> |"uses"| XposedBridge["XposedBridge API"]
        XposedBridge --> |"calls"| HookProvider["Hook Provider"]
    end
```

Key aspects of module management:

1. **Module listing**: EdXposed reads the list of installed modules from `modules.list`
2. **Module scoping**: Each module can specify which apps it should affect
3. **Per-app filtering**: EdXposed generates a specific list of modules for each app
4. **Permissions**: EdXposed ensures proper permissions for module preferences

The module loading process:
1. When an app is launched, EdXposed checks if it needs to be hooked
2. If yes, it determines which modules apply to this app
3. It injects its own dex files into the process
4. It loads the relevant modules
5. Modules register method hooks via the XposedBridge API
6. EdXposed applies these hooks using its hooking mechanism

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:213-255](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:257-264](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp:57-188]()

## Hooking Implementation

EdXposed supports two different hooking mechanisms: YAHFA and SandHook.

```mermaid
graph TD
    subgraph "Hook Provider System"
        XposedBridge["XposedBridge"] --> |"uses"| HookProvider["BaseHookProvider"]
        HookProvider --> YahfaProvider["YahfaHookProvider"]
        HookProvider --> SandhookProvider["SandhookProvider"]
        
        YahfaProvider --> |"uses"| YAHFA["YAHFA Implementation"]
        SandhookProvider --> |"uses"| SandHook["SandHook Implementation"]
        
        YAHFA --> |"hooks"| ArtMethod["ART Method Structures"]
        SandHook --> |"hooks"| ArtMethod
        
        XposedBridge --> |"manages"| XC_MethodHook["XC_MethodHook Callbacks"]
        XC_MethodHook --> |"before/after"| OriginalMethod["Original Method"]
    end
```

Key characteristics of the hooking system:

1. **Abstraction layer**: The `BaseHookProvider` interface allows switching between implementations
2. **YAHFA variant**: "Yet Another Hook Framework for Android" uses direct method replacement
3. **SandHook variant**: Alternative implementation with potentially different compatibility
4. **Dynamic selection**: Users can choose which variant to use based on their device compatibility
5. **ART integration**: Both mechanisms hook into the Android Runtime (ART) method structures
6. **Callback system**: Uses the standard Xposed callback mechanism with before/after hooks

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:131-160](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java:36-47]()

## Configuration Java Interface

EdXposed provides a Java interface to access the native configuration system:

```mermaid
classDiagram
    class EdxpConfig {
        <<interface>>
        +getConfigPath(String) String
        +getDataPathPrefix() String
        +getInstallerPackageName() String
        +getLibSandHookName() String
        +isNoModuleLogEnabled() boolean
        +isResourcesHookEnabled() boolean
        +isSELinuxEnforced() boolean
        +isBlackWhiteListMode() boolean
        +getModulesList() String
    }
    
    class BaseEdxpConfig {
        +getConfigPath(String) String
        +getDataPathPrefix() String
        +getInstallerPackageName() String
        +getLibSandHookName() String
        +isNoModuleLogEnabled() boolean
        +isResourcesHookEnabled() boolean
        +isSELinuxEnforced() boolean
        +isBlackWhiteListMode() boolean
        +getModulesList() String
    }
    
    class ConfigManager {
        +static boolean isBlackWhiteListEnabled()
        +static boolean isNoModuleLogEnabled()
        +static boolean isResourcesHookEnabled()
        +static boolean isSELinuxEnforced()
        +static String getInstallerPackageName()
        +static String getLibSandHookName()
        +static String getConfigPath(String)
        +static String getPrefsPath(String)
        +static String getCachePath(String)
        +static String getBaseConfigPath()
        +static String getDataPathPrefix()
        +static String getModulesList()
    }
    
    EdxpConfig <|.. BaseEdxpConfig : implements
    BaseEdxpConfig --> ConfigManager : uses
```

This Java interface allows modules and the EdXposed Manager app to interact with the native configuration system. Native methods in `ConfigManager` are exposed as JNI functions that communicate with the C++ `ConfigManager` class.

Sources: [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java:1-22](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java:1-49](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java:1-57](), [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp:10-98]()

## Storage Structure

EdXposed organizes its data in a specific directory structure:

| Path | Purpose |
|------|---------|
| `/data/adb/edxp/misc_path` | Path to find the actual configuration directory |
| `/data/misc/$misc_path/` | Base directory for all EdXposed data |
| `/data/misc/$misc_path/$uid/` | User-specific data directory |
| `/data/misc/$misc_path/$uid/conf/` | Configuration files |
| `/data/misc/$misc_path/$uid/prefs/` | Module preferences for XSharedPreferences |
| `/data/misc/$misc_path/$uid/log/` | Log files |
| `/data/misc/$misc_path/framework/` | Framework files including hook implementations |

Each user on the device has their own separate configuration directory to ensure proper isolation between users.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:24-83](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:352-370]()

## Permission Management

EdXposed implements a sophisticated permission system to ensure proper access to configuration files:

```mermaid
graph TD
    subgraph "EdXposed Permission System"
        ConfigManager["ConfigManager"] --> |"calls"| EnsurePermission["EnsurePermission()"]
        
        EnsurePermission --> |"for modules"| ModulePerms["Set module prefs permissions"]
        EnsurePermission --> |"for installer"| InstallerPerms["Set config dir permissions"]
        
        ModulePerms --> |"sets owner to"| AppUid["App UID"]
        ModulePerms --> |"sets permission"| PermFlag771["Permission 771"]
        
        InstallerPerms --> |"sets owner to"| InstallerUid["Installer UID"]
        InstallerPerms --> |"sets permission"| PermFlag770["Permission 770"]
    end
```

The permission system ensures:

1. Module preferences directories (`prefs/$pkg_name/`) are owned by the respective app and have permission 771
2. Configuration directories (`conf/`) are owned by the installer app and have permission 770
3. Log directories (`log/`) are accessible by the installer app
4. Base directories have the proper permissions for system access

This permission system enables the XSharedPreferences functionality, allowing modules to share preferences across different apps, while maintaining proper security isolation.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-350](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:24-83]()

## Conclusion

EdXposed's core architecture is designed for flexibility, modularity, and compatibility with modern Android versions. It uses a sophisticated system to manage configurations, modules, and hooks, while providing different implementation variants to ensure maximum device compatibility.

The key strengths of this architecture include:
1. Per-user configuration isolation
2. Fine-grained module scoping
3. Minimal-invasive hooking through Riru
4. Multiple hooking implementations for compatibility
5. Secure permission management

This design allows EdXposed to provide Xposed framework functionality on Android 8.0+ without requiring system image modifications, making it more accessible and compatible across different devices.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java)
- [edxp-core/src/main/cpp/main/src/config_manager.cpp](edxp-core/src/main/cpp/main/src/config_manager.cpp)
- [edxp-core/src/main/cpp/main/src/config_manager.h](edxp-core/src/main/cpp/main/src/config_manager.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java)

</details>



The EdXposed Configuration System manages settings, preferences, module lists, and app filters that control how EdXposed behaves. This system is responsible for determining which apps get hooked, which modules are loaded for each app, and various other operational parameters of the framework.

For information about installing and setting up EdXposed, see [Installation and Setup](#2).

## Overview of Configuration Architecture

EdXposed uses a multi-layered configuration architecture, with a native (C++) core implementation and Java interfaces that expose this functionality to modules and the EdXposed Manager app.

```mermaid
graph TD
    subgraph "Runtime Components"
        ConfigManager["ConfigManager (C++)"]
        JNIBridge["JNI Bridge"]
        JavaConfigManager["ConfigManager (Java)"]
        EdxpConfig["EdxpConfig Interface"]
        BaseEdxpConfig["BaseEdxpConfig"]
    end

    subgraph "Configuration Storage"
        ConfigPaths["Configuration Paths"]
        ModuleList["Module List"]
        BlackWhiteList["Black/White Lists"]
        PrefsStorage["Module Preferences"]
    end

    ConfigManager --> ConfigPaths
    ConfigManager --> ModuleList
    ConfigManager --> BlackWhiteList
    ConfigManager --> PrefsStorage
    
    ConfigManager --> JNIBridge
    JNIBridge --> JavaConfigManager
    JavaConfigManager --> EdxpConfig
    EdxpConfig --> BaseEdxpConfig

    BaseEdxpConfig -.-> "App & Module Code"
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.h](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java](), [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java]()

## Configuration Storage Structure

EdXposed stores configuration data in a specific directory structure under `/data/misc/`. The exact location is determined at runtime.

```mermaid
graph TD
    root["/data/misc/$misc_path"] --> userID["$uid/ (Per-user configs)"]
    userID --> conf["conf/ (Main configuration)"]
    userID --> prefs["prefs/ (Module preferences)"]
    userID --> log["log/ (Log files)"]
    
    conf --> modulesList["modules.list"]
    conf --> blacklist["blacklist/ directory"]
    conf --> whitelist["whitelist/ directory"]
    conf --> flags["Flag files (e.g., usewhitelist, enable_resources)"]
    conf --> moduleConf["Module config files (pkg_name.conf)"]
    
    prefs --> modPrefs["$pkg_name/ directories (per-module)"]
    
    subgraph "Configuration Path Resolution"
        direction LR
        adbPath["/data/adb/edxp/misc_path"] --> |"contains path"| miscPath["$misc_path"]
        miscPath --> |"constructs"| root
    end
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:24-81](), [edxp-core/src/main/cpp/main/src/config_manager.h:83-95]()

## File-Based Configuration System

EdXposed uses a file-based configuration approach where the presence or absence of files indicates certain settings. This design allows for simple manipulation by the EdXposed Manager app.

### Key Configuration Files

| File/Directory | Purpose |
|----------------|---------|
| `modules.list` | Contains paths to all installed modules |
| `blacklist/` | Directory containing files named after blacklisted apps |
| `whitelist/` | Directory containing files named after whitelisted apps |
| `usewhitelist` | Flag file - if present, whitelist mode is enabled |
| `enable_resources` | Flag file - if present, resource hooking is enabled |
| `disable_modules_log` | Flag file - if present, module logging is disabled |
| `installer` | Contains the package name of the EdXposed Manager app |
| `{module_pkg_name}.conf` | Contains list of apps the module should affect |

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:158-167](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:213-255]()

## App Filtering System

EdXposed features a dual-mode filtering system that determines which apps get hooked by the framework. This includes a whitelist and blacklist mode.

```mermaid
flowchart TD
    app["App Process Starts"] --> configCheck["Check Configuration"]
    configCheck --> modeCheck["Check Filtering Mode"]
    
    modeCheck --> |"Whitelist Mode"| whitelistCheck["Is app in whitelist?"]
    modeCheck --> |"Blacklist Mode"| blacklistCheck["Is app in blacklist?"]
    
    whitelistCheck --> |"Yes"| hookApp["Hook App"]
    whitelistCheck --> |"No"| skipHook["Skip Hooking"]
    
    blacklistCheck --> |"No"| hookApp
    blacklistCheck --> |"Yes"| skipHook
    
    hookApp --> loadModules["Load applicable modules"]
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:137-151](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:110-122]()

### Configuration Manager Implementation

The core configuration logic is implemented in the `ConfigManager` class:

```mermaid
classDiagram
    class ConfigManager {
        -uid_t user_
        -path data_path_prefix_
        -path base_config_path_
        -bool initialized_
        -string installer_pkg_name_
        -bool white_list_enable_
        -bool resources_hook_enabled_
        -set~string~ white_list_
        -set~string~ black_list_
        -map modules_list_
        
        +IsAppNeedHook(string) bool
        +GetAppModuleList(string) vector~string~
        +GetConfigPath(string) path
        +GetLogPath(string) path
        +GetPrefsPath(string) path
        +IsResourcesHookEnabled() bool
        +IsNoModuleLogEnabled() bool
        +IsSELinuxEnforced() bool
        +EnsurePermission(string, uid_t) void
    }
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.h:18-159]()

## Per-User Configuration Management

EdXposed maintains separate configuration instances for each Android user profile on the device:

```mermaid
graph TD
    subgraph "User Configuration Management"
        SetCurrentUser["SetCurrentUser(uid_t)"] --> |"Creates or Updates"| UserConfigMap["Map<uid_t, ConfigManager>"]
        UserConfigMap --> |"Current user gets"| ActiveConfig["Active ConfigManager"]
        GetInstance["GetInstance()"] --> |"returns"| ActiveConfig
    end
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.h:30-45](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:153-168]()

## Module Scoping System

EdXposed implements a module scoping system that allows modules to target specific apps, rather than affecting all apps system-wide:

```mermaid
graph TD
    subgraph "Module Scoping System"
        ModulesList["modules.list file"] --> |"Read paths to"| ModuleApks["Module APKs"]
        ModuleApks --> |"Extract package names"| ModulePkgs["Module Package Names"]
        ModulePkgs --> |"For each module"| ScopeFiles["[moduleName].conf files"]
        ScopeFiles --> |"Contains target"| AppsList["Target Apps List"]
        
        AppProcess["App Process Start"] --> |"Package name"| ModuleFilter["Check which modules apply"]
        ModuleFilter --> |"Load only relevant"| Modules["Modules for this app"]
    end
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:213-254](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:257-263]()

## Configuration Interfaces

EdXposed provides Java interfaces to access the native configuration system:

### Java Configuration API

The native configuration is exposed to Java through JNI methods defined in the `ConfigManager` Java class:

```java
// Key methods in ConfigManager.java
public static native boolean isBlackWhiteListEnabled();
public static native boolean isNoModuleLogEnabled();
public static native boolean isResourcesHookEnabled();
public static native boolean isSELinuxEnforced();
public static native String getInstallerPackageName();
public static native String getConfigPath(String suffix);
public static native String getPrefsPath(String suffix);
public static native String getModulesList();
```

The `EdxpConfig` interface and `BaseEdxpConfig` implementation provide a cleaner API for other components to interact with the configuration system:

```java
// EdxpConfig interface methods
String getConfigPath(String suffix);
String getInstallerPackageName();
boolean isNoModuleLogEnabled();
boolean isResourcesHookEnabled();
boolean isSELinuxEnforced();
boolean isBlackWhiteListMode();
String getModulesList();
```

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java:30-56](), [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java:3-22](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java:3-49]()

## JNI Bridge Implementation

The bridge between Java and native code is implemented in `edxp_config_manager.cpp`:

```mermaid
graph TD
    subgraph "JNI Configuration Bridge"
        JNIMethod["JNI Method Call"] --> NativeImpl["Native Implementation"]
        NativeImpl --> |"Calls"| ConfigManagerInstance["ConfigManager::GetInstance()"]
        ConfigManagerInstance --> |"Returns"| ConfigData["Configuration Data"]
        ConfigData --> |"Converted to"| JavaObj["Java Object/Primitive"]
        JavaObj --> |"Returned to"| JavaCaller["Java Caller"]
    end
```

Sources: [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp:10-98]()

## Initialization and Permission Management

The configuration system initializes itself and manages permissions for configuration files:

```mermaid
flowchart TD
    Init["ConfigManager::Init()"] --> ReadMiscPath["Read misc_path from /data/adb/edxp/misc_path"]
    ReadMiscPath --> SetBasePath["Set base path to /data/misc/$misc_path"]
    
    Constructor["ConfigManager constructor"] --> CheckInitialized["Check if already initialized"]
    CheckInitialized --> |"No"| InitConfigPath["InitConfigPath()"]
    InitConfigPath --> CreateDirs["Create necessary directories"]
    CreateDirs --> SetPermissions["Set appropriate permissions"]
    
    NewApp["App process starts"] --> EnsurePermission["EnsurePermission(pkg, uid)"]
    EnsurePermission --> CheckModulePkg["Check if is module package"]
    EnsurePermission --> CheckInstaller["Check if is installer package"]
    
    CheckModulePkg --> |"Yes"| SetupModulePrefs["Setup module preferences directory"]
    CheckInstaller --> |"Yes"| SetupConfigPerms["Setup configuration permissions"]
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:282-302](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-350](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:352-370]()

## Dynamic Configuration Updates

EdXposed monitors changes to configuration files and updates its in-memory configuration when necessary:

```mermaid
flowchart TD
    SetCurrentUser["SetCurrentUser(uid)"] --> CheckNeedUpdate["Check NeedUpdateConfig()"]
    CheckNeedUpdate --> |"Yes"| RecreateInstance["Create new ConfigManager instance"]
    
    NeedUpdateConfig["NeedUpdateConfig()"] --> CompareTime["Compare last_write_time with current file times"]
    CompareTime --> |"Files newer"| ReturnTrue["Return true"]
    CompareTime --> |"No changes"| ReturnFalse["Return false"]
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.h:36-45](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:266-279](), [edxp-core/src/main/cpp/main/src/config_manager.h:100-103]()

## Installer Integration

The EdXposed Manager app (installer) gets special privileges to modify the configuration:

```mermaid
flowchart TD
    Manager["EdXposed Manager"] --> |"Identified by package name"| SpecialHandling["Special handling in EnsurePermission"]
    SpecialHandling --> ConfigOwnership["Change ownership of config files"]
    SpecialHandling --> PermissionSetting["Set read/write permissions"]
    
    XposedInstallerHooker["XposedInstallerHooker"] --> |"Hooks installer app"| ProvideConfigPath["Provides configuration paths"]
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-350](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java:29-68]()

## XSharedPreferences Implementation

The Configuration System also provides the foundation for XSharedPreferences, allowing modules to store and retrieve preferences:

```mermaid
graph TD
    subgraph "XSharedPreferences System"
        ModulePrefs["Module stores preferences"] --> |"Writes to"| PrefsDir["prefs/$module_pkg directory"]
        OtherApp["Other app with module loaded"] --> |"Can read"| PrefsDir
        PrefsDir --> |"Through"| XSharedPreferences["XSharedPreferences API"]
    end
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-323](), [edxp-core/src/main/cpp/main/src/config_manager.h:93-95]()

## Summary

The EdXposed Configuration System provides a robust foundation for managing:

1. Which apps are hooked by the framework (through blacklists/whitelists)
2. Which modules are loaded for each app (through module scoping)
3. Various framework settings (resource hooking, logging, etc.)
4. Module preferences storage (XSharedPreferences)

The system uses a file-based approach for easy manipulation by the EdXposed Manager, while maintaining per-user isolation and appropriate permission controls.

---

# Page: Module Loading

# Module Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-core/src/main/cpp/main/include/utils.h](edxp-core/src/main/cpp/main/include/utils.h)
- [edxp-core/src/main/cpp/main/src/edxp_context.cpp](edxp-core/src/main/cpp/main/src/edxp_context.cpp)
- [edxp-core/src/main/cpp/main/src/edxp_context.h](edxp-core/src/main/cpp/main/src/edxp_context.h)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



## Introduction

This document explains how EdXposed discovers, loads, and initializes Xposed modules. The module loading system is responsible for reading the list of enabled modules, loading their code into memory, and registering their hooks with the framework.

For information about module development, see [Module Development](#5). For information about the hooking implementation that executes the registered hooks, see [Hooking Mechanisms](#4).

## Module Loading Overview

EdXposed's module loading process involves both native (C++) and Java components working together. The process begins when a process is being forked from Zygote, where EdXposed determines whether to inject Xposed functionality based on configuration. For processes that require Xposed functionality, EdXposed loads its core components, discovers enabled modules, and registers their hooks.

```mermaid
sequenceDiagram
    participant Zygote
    participant EdXposedContext as "EdXposed Context (C++)"
    participant XposedInit as "XposedInit (Java)"
    participant ModuleAPK as "Module APK"
    participant ModuleClass as "Module Class"
    
    Zygote->>EdXposedContext: forkAndSpecialize
    EdXposedContext->>EdXposedContext: Check if app needs Xposed
    Note over EdXposedContext: Filters based on package name, blacklist/whitelist
    
    alt App needs Xposed
        EdXposedContext->>EdXposedContext: PreLoadDex()
        EdXposedContext->>EdXposedContext: InjectDexAndInit()
        EdXposedContext->>XposedInit: loadModules()
        
        loop For each module in module list
            XposedInit->>ModuleAPK: Open APK
            XposedInit->>ModuleAPK: Read assets/xposed_init
            loop For each class in xposed_init
                XposedInit->>ModuleClass: Load class
                XposedInit->>ModuleClass: Create instance
                XposedInit->>ModuleClass: Register hooks based on interfaces
            end
        end
    else App doesn't need Xposed
        EdXposedContext->>EdXposedContext: Skip injection
    end
```

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:387-439](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-362]()

## Native Layer: Dex Injection

Before module loading can occur, EdXposed must first prepare the environment by injecting its core components into the target process. This begins at the native level.

### Preloading and Injection Process

1. **Determining Target Applications**: EdXposed first checks if an application needs Xposed functionality based on the package name, whitelist/blacklist configuration, and whether any modules target it.

2. **Preloading Dex Files**: The `PreLoadDex` method loads the core framework dex files into memory.

3. **Dex Injection**: The `InjectDexAndInit` method injects these dex files using an `InMemoryDexClassLoader` and initializes the framework.

```mermaid
flowchart TD
    A["OnNativeForkAndSpecializePre()"] --> B{"Should Skip Injection?"}
    B -->|"Yes"| C["Skip Injection"]
    B -->|"No"| D["PreLoadDex() - Load dex files"]
    D --> E["OnNativeForkAndSpecializePost()"]
    E --> F["InstallInlineHooks()"]
    F --> G["PrepareJavaEnv() - Inject dex files"]
    G --> H["InjectDexAndInit()"]
    H --> I["Initialize Java Environment"]
    I --> J["Register Native Methods"]
    J --> K["forkAndSpecializePost() Callback"]
```

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:57-161](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp:387-439]()

### Skip Logic

EdXposed includes sophisticated logic to determine whether to inject into a process:

- Skip isolated processes
- Skip child zygote processes
- Skip processes based on whitelist/blacklist
- Skip if no modules hook the application
- Skip if configurations aren't loaded properly

This logic is implemented in the `ShouldSkipInject` method.

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:345-384]()

## Java Layer: Module Discovery and Initialization

Once the native injection is complete, the Java layer takes over to discover and initialize modules.

### Module List Management

EdXposed maintains a list of enabled modules stored in the system configuration. The module loading process reads this list and loads each module APK.

```mermaid
flowchart TD
    A["loadModules()"] --> B["Read module list"]
    B --> C{"Already loaded?"}
    C -->|"Yes"| D["Add to newLoadedApk set"]
    C -->|"No"| E["loadModule()"]
    E -->|"Success"| F["Add to newLoadedApk set"]
    E -->|"Failure"| G["Log error"]
    F --> H["Prune callbacks"]
    D --> H
    G --> H
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-362]()

### Module Loading Process

The `loadModule` method handles the loading of individual modules:

1. Creates a `PathClassLoader` for the module APK
2. Reads the `assets/xposed_init` file to discover module entry point classes
3. Loads and instantiates each class
4. Registers hooks based on implemented interfaces

Modules can implement different interfaces to hook into different parts of the system:
- `IXposedHookZygoteInit`: Called during Zygote initialization
- `IXposedHookLoadPackage`: Called when a package is loaded
- `IXposedHookInitPackageResources`: Called when package resources are initialized

```mermaid
flowchart LR
    subgraph "Module Loading"
        A["loadModule()"] --> B["Create PathClassLoader"]
        B --> C["Read assets/xposed_init"]
        C --> D["Load each entry point class"]
        D --> E["Check implemented interfaces"]
        E --> F1["Register IXposedHookZygoteInit"]
        E --> F2["Register IXposedHookLoadPackage"]
        E --> F3["Register IXposedHookInitPackageResources"]
    end
    
    subgraph "Hook Registration" 
        F1 --> G1["sInitZygoteCallbacks"]
        F2 --> G2["sLoadedPackageCallbacks"]
        F3 --> G3["sInitPackageResourcesCallbacks"]
    end
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:403-450]()

## Module Lifecycle and Hook Registration

Modules progress through several lifecycle stages during the loading process, with different hooks activated at each stage.

### Module Lifecycle

| Lifecycle Stage | Interface | Method | Description |
|-----------------|-----------|--------|-------------|
| Zygote Initialization | `IXposedHookZygoteInit` | `initZygote()` | Called once when Zygote starts |
| Package Loading | `IXposedHookLoadPackage` | `handleLoadPackage()` | Called when an app is loaded |
| Resource Initialization | `IXposedHookInitPackageResources` | `handleInitPackageResources()` | Called when resources are initialized |

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:474-493]()

### Hook Registration System

Hooks are managed by callback sets defined in `XposedBridge`:

```mermaid
classDiagram
    class XposedBridge {
        +static Map<Member, CopyOnWriteSortedSet<XC_MethodHook>> sHookedMethodCallbacks
        +static CopyOnWriteSortedSet<XC_LoadPackage> sLoadedPackageCallbacks
        +static CopyOnWriteSortedSet<XC_InitPackageResources> sInitPackageResourcesCallbacks
        +static CopyOnWriteSortedSet<XC_InitZygote> sInitZygoteCallbacks
        +static hookMethod()
        +static hookLoadPackage()
        +static hookInitPackageResources()
        +static hookInitZygote()
    }
    
    class CopyOnWriteSortedSet~E~ {
        +add(E e)
        +remove(E e)
        +getSnapshot()
        +clear()
    }
    
    XposedBridge --> CopyOnWriteSortedSet : uses
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:71-75](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:557-602]()

## Module Loading Guards and Error Handling

EdXposed includes several safeguards during module loading:

1. **Instant Run Detection**: Skips modules with Instant Run to prevent issues
2. **Self-contained Xposed API Check**: Prevents modules from including their own copy of the Xposed API
3. **ClassLoader Parent Override**: Sets the module class loader's parent to ensure proper class resolution
4. **Interface Validation**: Ensures modules implement the proper interfaces
5. **Error Isolation**: Catches and logs errors during module loading without affecting other modules

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:407-423](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:502-505]()

## Module Callback Management

EdXposed smartly manages module callbacks to ensure only active modules are considered:

1. **Tracking Loaded Modules**: The system maintains a set of currently loaded modules
2. **Pruning Callbacks**: When modules are disabled, their callbacks are removed from the system
3. **Module Context**: Each callback is wrapped to include its module path for identification

```mermaid
flowchart TD
    A["pruneCallbacks()"] --> B["Get snapshots of callback sets"]
    B --> C["Iterate through loadedPkgSnapshot"]
    C --> D{"Is callback from unloaded module?"}
    D -->|"Yes"| E["Remove from sLoadedPackageCallbacks"]
    D -->|"No"| F["Continue"]
    
    B --> G["Iterate through initPkgResSnapshot"]
    G --> H{"Is callback from unloaded module?"}
    H -->|"Yes"| I["Remove from sInitPackageResourcesCallbacks"]
    H -->|"No"| J["Continue"]
    
    B --> K["Iterate through initZygoteSnapshot"]
    K --> L{"Is callback from unloaded module?"}
    L -->|"Yes"| M["Remove from sInitZygoteCallbacks"]
    L -->|"No"| N["Continue"]
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:365-392]()

## Summary

The EdXposed module loading system implements a robust pipeline for discovering, loading, and initializing Xposed modules. It begins at the native layer during process forking, where it decides whether to inject Xposed functionality based on configuration. For target processes, it injects its core components, discovers enabled modules, and registers their hooks based on implemented interfaces. The system includes safeguards for error handling and maintains a set of loaded modules, pruning callbacks from disabled modules.

---

# Page: Preferences Management

# Preferences Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java)
- [xposed-bridge/build.gradle](xposed-bridge/build.gradle)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java](xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java)
- [xposed-bridge/src/main/java/pxb/android/ResConst.java](xposed-bridge/src/main/java/pxb/android/ResConst.java)
- [xposed-bridge/src/main/java/pxb/android/StringItem.java](xposed-bridge/src/main/java/pxb/android/StringItem.java)
- [xposed-bridge/src/main/java/pxb/android/StringItems.java](xposed-bridge/src/main/java/pxb/android/StringItems.java)

</details>



## Introduction

This page documents how EdXposed manages shared preferences between Xposed modules and their target applications. The preferences management system allows Xposed modules to store configuration data that can be accessed by the modules when they run within hooked applications.

For information about developing modules that use shared preferences, see [Using Shared Preferences](#5.3).

## Overview

EdXposed implements a custom shared preferences system that overcomes the security restrictions in Android which normally prevent applications from accessing each other's private data. This is primarily achieved through the `XSharedPreferences` class that provides a read-only interface to preference files.

```mermaid
graph TD
    subgraph "Module App"
        ModuleSettings["Module Settings UI"]
        SharedPrefs["Android SharedPreferences API"]
    end
    
    subgraph "Target App (Hooked)"
        ModuleCode["Module Code Running in Target"]
        XSharedPrefs["XSharedPreferences"]
    end
    
    subgraph "File System"
        OriginalPrefsFile["Original Preferences File</br>/data/data/module.package/shared_prefs/prefs.xml"]
        EdxpPrefsFile["EdXposed Preferences File</br>/data/user_de/0/module.package/prefs.xml"]
    end
    
    ModuleSettings --> SharedPrefs
    SharedPrefs --> OriginalPrefsFile
    
    XSharedPrefs --> EdxpPrefsFile
    ModuleCode --> XSharedPrefs
    
    OriginalPrefsFile -.-> |"Migration (optional)"| EdxpPrefsFile
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:40-558](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:1-135]()

## XSharedPreferences Implementation

The core of the preferences management system is the `XSharedPreferences` class, which is essentially a read-only implementation of Android's `SharedPreferences` interface. It allows modules to access their own preference files when running inside hooked applications.

```mermaid
classDiagram
    class SharedPreferences {
        <<interface>>
        +getAll() Map~String,?~
        +getString(String, String) String
        +getInt(String, int) int
        +getBoolean(String, boolean) boolean
        +contains(String) boolean
        +edit() Editor
        +registerOnSharedPreferenceChangeListener()
    }
    
    class XSharedPreferences {
        -File mFile
        -Map~String,Object~ mMap
        -boolean mLoaded
        -WatchKey mWatchKey
        +XSharedPreferences(File)
        +XSharedPreferences(String)
        +XSharedPreferences(String, String)
        +makeWorldReadable() boolean
        +reload()
        +hasFileChanged() boolean
    }
    
    class PrefsData {
        +XSharedPreferences mPrefs
        -long mSize
        -byte[] mHash
        +hasChanged() boolean
    }
    
    SharedPreferences <|-- XSharedPreferences
    XSharedPreferences *-- PrefsData
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:40-488]()

Key features of `XSharedPreferences`:

1. **Read-only Access**: The class throws an `UnsupportedOperationException` when `edit()` is called, preventing writes from target applications
2. **File-based Loading**: Preferences are loaded directly from XML files rather than through Context
3. **Caching Mechanism**: Data is cached in memory to improve performance
4. **Change Detection**: Supports detecting when the underlying preference file has changed

## Storage Location and Access

EdXposed provides two mechanisms for storing preferences:

1. **Legacy Mode**: For older modules (API < 92 and without `xposedsharedprefs` flag), preferences are stored in the module's standard location: `/data/data/[package]/shared_prefs/`
2. **New Mode**: For newer modules, preferences are stored in a location managed by EdXposed: `/data/user_de/0/[package]/`

The storage location is determined in the `XSharedPreferences` constructor based on the module's metadata:

```mermaid
flowchart TD
    Start["Module loads"] --> CheckMetadata{"Check AndroidManifest.xml</br>metadata"}
    CheckMetadata -->|"xposedminversion > 92</br>or xposedsharedprefs"| NewPath["Use EdXposed path</br>/data/user_de/0/[pkg]/prefs.xml"]
    CheckMetadata -->|"Otherwise"| LegacyPath["Use standard path</br>/data/data/[pkg]/shared_prefs/prefs.xml"]
    
    NewPath --> CreatePrefs["Create XSharedPreferences"]
    LegacyPath --> CreatePrefs
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:130-170](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:97-124]()

### Preferences Migration

EdXposed supports automatic migration of preferences from the legacy location to the new location. This is enabled by setting the `xposedmigrateprefs` metadata flag in the module's `AndroidManifest.xml`.

When a module with this flag is loaded, EdXposed:

1. Hooks the `ContextImpl.getPreferencesDir()` method
2. Creates symbolic links from the old preference files to the new location
3. Ensures all future preference operations use the new location

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:97-124]()

## File Watching Mechanism

EdXposed implements a file watching system that allows modules to be notified when their preference files change. This is particularly useful for modules that need to react to settings changes without requiring a restart.

```mermaid
sequenceDiagram
    participant Module as "Module Code"
    participant XSharedPrefs as "XSharedPreferences"
    participant WatchService as "File WatchService"
    participant Listener as "OnSharedPreferenceChangeListener"
    
    Module->>XSharedPrefs: registerOnSharedPreferenceChangeListener()
    XSharedPrefs->>WatchService: tryRegisterWatcher()
    activate WatchService
    Note over WatchService: Watches directory for file changes
    
    loop When files change
        WatchService->>WatchService: Detect change
        WatchService->>XSharedPrefs: Notify of change
        XSharedPrefs->>Listener: onSharedPreferenceChanged()
    end
    
    Module->>XSharedPrefs: unregisterOnSharedPreferenceChangeListener()
    XSharedPrefs->>WatchService: tryUnregisterWatcher()
    deactivate WatchService
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:56-216](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:498-523]()

The watching mechanism:

1. Uses Java NIO's `WatchService` to monitor the preferences directory
2. Maintains a daemon thread that processes file change events
3. Uses a `PrefsData` class to track file size and hash for change detection
4. Notifies registered listeners when changes are detected

## Security Considerations

### File Permissions

Android's security model normally prevents applications from accessing each other's private files. EdXposed provides two mechanisms to overcome this:

1. **SELinux File Service**: When SELinux is enforcing, EdXposed provides a service that can access files across security boundaries
2. **World-readable Permissions**: For systems with SELinux disabled, the `makeWorldReadable()` method can be used to make preference files accessible

```mermaid
flowchart TD
    Start["Access preferences"] --> SELinuxCheck{"Is SELinux enforcing?"}
    SELinuxCheck -->|"Yes"| UseService["Use SELinuxHelper's</br>AppDataFileService"]
    SELinuxCheck -->|"No"| CheckPerms{"Are files world-readable?"}
    
    CheckPerms -->|"No"| MakeReadable["Call makeWorldReadable()"]
    CheckPerms -->|"Yes"| AccessFiles["Access files directly"]
    MakeReadable --> AccessFiles
    
    UseService --> LoadPrefs["Load preferences"]
    AccessFiles --> LoadPrefs
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:257-277](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:304-345]()

### MODE_WORLD_READABLE Support

On newer Android versions, the `MODE_WORLD_READABLE` flag for SharedPreferences has been deprecated and disabled. EdXposed hooks `ContextImpl.checkMode()` for module applications to bypass this restriction, allowing modules to create world-readable preference files.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:86-96]()

## Module Development Integration

### Module Manifest Configuration

Modules can control how EdXposed handles their preferences by setting specific metadata in their `AndroidManifest.xml`:

| Metadata Key | Purpose |
|--------------|---------|
| `xposedmodule` | Identifies the app as an Xposed module |
| `xposedminversion` | Specifies minimum Xposed version required |
| `xposedsharedprefs` | Enables the new preferences storage mechanism |
| `xposedmigrateprefs` | Enables automatic migration of preferences |

Example manifest entry:

```xml
<meta-data android:name="xposedmodule" android:value="true" />
<meta-data android:name="xposedminversion" android:value="93" />
<meta-data android:name="xposedsharedprefs" android:value="true" />
<meta-data android:name="xposedmigrateprefs" android:value="true" />
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:138-160](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:64-80](), [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java:1-120]()

### Using XSharedPreferences in Modules

Module developers can use `XSharedPreferences` to read their module's preferences when running in target applications:

```java
// In your module's hook method
XSharedPreferences prefs = new XSharedPreferences("com.example.module");
boolean enableFeature = prefs.getBoolean("enable_feature", false);

// For custom preference files
XSharedPreferences customPrefs = new XSharedPreferences("com.example.module", "custom_prefs");
```

Usage best practices:

1. Check if preferences have changed before reading critical values
2. Register a change listener for preferences that may change during runtime
3. Consider using the reload() method periodically for frequently changing preferences

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:110-169](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:353-357]()

## Performance Considerations

Reading preferences with `XSharedPreferences` can be expensive, especially with SELinux enforcing. Key optimizations in the implementation include:

1. In-memory caching of preference values
2. Checking file modification time before reloading
3. Comparing file size and hash to avoid unnecessary reloads
4. Asynchronous loading of preferences 

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:290-345](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:525-557]()

---

# Page: Hooking Mechanisms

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

# Page: YAHFA

# YAHFA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/Yahfa.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/Yahfa.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/yahfa/HookMain.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/yahfa/HookMain.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/BaseRouter.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/BaseRouter.java)
- [edxp-core/src/main/cpp/external/yahfa/include/HookMain.h](edxp-core/src/main/cpp/external/yahfa/include/HookMain.h)
- [edxp-core/src/main/cpp/external/yahfa/include/trampoline.h](edxp-core/src/main/cpp/external/yahfa/include/trampoline.h)
- [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c](edxp-core/src/main/cpp/external/yahfa/src/HookMain.c)
- [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c](edxp-core/src/main/cpp/external/yahfa/src/trampoline.c)
- [edxp-core/src/main/cpp/main/src/jni/edxp_yahfa.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_yahfa.cpp)
- [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/core/SandHookRouter.java](edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/core/SandHookRouter.java)
- [edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/core/YahfaRouter.java](edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/core/YahfaRouter.java)

</details>



YAHFA (Yet Another Hook Framework for Android) is one of the two main method hooking implementations within EdXposed. It provides a way to hook into Android app methods by manipulating their entry points in the Android Runtime (ART). For the alternative hooking implementation, see [SandHook](#4.2).

## Overview

YAHFA is a native hooking framework that modifies ArtMethod structures to redirect method calls. It creates trampolines to handle the execution flow transition between original methods and hook methods. YAHFA is specifically designed to work with the ART runtime on Android 8.0+ but also includes compatibility support for Android versions as early as 5.0 (Lollipop).

```mermaid
graph TD
    subgraph "YAHFA Architecture"
        YahfaAPI["Java API<br>(Yahfa.java)"] --> YahfaJNI["JNI Bridge<br>(edxp_yahfa.cpp)"]
        YahfaJNI --> HookMainC["HookMain.c<br>(Native Implementation)"]
        HookMainC --> Trampoline["trampoline.c<br>(Method Redirection)"]
        
        YahfaAPI --> HookMainJava["HookMain.java<br>(Java Implementation)"]
        HookMainJava --> YahfaAPI
    end
    
    subgraph "Integration with EdXposed"
        YahfaRouter["YahfaRouter"] --> YahfaHookProvider["YahfaHookProvider"]
        YahfaRouter --> BaseRouter["BaseRouter"]
        YahfaAPI --> YahfaHookProvider
    end
```

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/Yahfa.java](), [edxp-core/src/main/cpp/main/src/jni/edxp_yahfa.cpp](), [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c](), [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c](), [edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/core/YahfaRouter.java]()

## Core Components

YAHFA consists of the following key components:

### 1. Native Implementation

The core functionality is implemented in native code:

* **HookMain.c**: Handles ArtMethod structure manipulation and provides the main hooking logic
* **trampoline.c**: Creates architecture-specific trampolines to redirect method calls

These native components manage:
- Memory allocation for trampolines
- ArtMethod structure manipulation
- Architecture-specific code generation
- Android version compatibility adaptations

### 2. Java API

The Java components provide a bridge to the native implementation:

* **Yahfa.java**: Defines native methods for the hooking process
* **HookMain.java**: Provides method compatibility checking and high-level hooking operations

### 3. Integration Components

YAHFA integrates with the rest of EdXposed through:

* **YahfaRouter**: Implements the router for the YAHFA variant
* **YahfaHookProvider**: Provides the hooking implementation for EdXposed's hooking framework

## Method Hooking Process

The YAHFA hooking process involves several steps to redirect method calls from the original method to the hook method.

```mermaid
sequenceDiagram
    participant App as "App Process"
    participant HookMainJava as "HookMain.java"
    participant YahfaJNI as "Yahfa JNI"
    participant HookMainC as "HookMain.c"
    participant Trampoline as "trampoline.c"
    participant ART as "ART Runtime"
    
    App->>HookMainJava: backupAndHook(target, hook, backup)
    HookMainJava->>HookMainJava: checkCompatibleMethods()
    HookMainJava->>HookMainJava: waitForGcToComplete()
    HookMainJava->>YahfaJNI: backupAndHookNative()
    YahfaJNI->>HookMainC: doBackupAndHook()
    HookMainC->>HookMainC: setNonCompilable(target)
    HookMainC->>HookMainC: setNonCompilable(hook)
    HookMainC->>HookMainC: backup original method (if needed)
    HookMainC->>Trampoline: genTrampoline(hookMethod)
    Trampoline->>Trampoline: Create architecture-specific trampoline
    Trampoline-->>HookMainC: Return trampoline address
    HookMainC->>ART: Replace target entry point with trampoline
    HookMainC-->>YahfaJNI: Return hook result
    YahfaJNI-->>HookMainJava: Return hook result
    HookMainJava->>YahfaJNI: recordHooked(target)
```

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/yahfa/HookMain.java:14-47](), [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:129-189](), [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c:76-102]()

## Trampolines

Trampolines are small pieces of architecture-specific machine code that redirect the execution flow. YAHFA generates these trampolines dynamically for each hooked method.

### Trampoline Generation

```mermaid
graph TD
    subgraph "Trampoline Generation Process"
        InitHookCap["doInitHookCap():<br>Allocate memory"] --> SetupTramp["setupTrampoline():<br>Configure offsets"]
        SetupTramp --> GenTramp["genTrampoline(hookMethod):<br>Generate trampoline code"]
        GenTramp --> Flush["FlushCache():<br>Make code executable"]
    end
    
    subgraph "Architecture-Specific Code"
        ARM["ARM Trampoline:<br>Load r0 with hook method,<br>Jump to entry point"]
        ARM64["ARM64 Trampoline:<br>Load x0 with hook method,<br>Jump to entry point"]
        x86["x86 Trampoline:<br>Load eax with hook method,<br>Jump to entry point"]
        x86_64["x86_64 Trampoline:<br>Load rdi with hook method,<br>Jump to entry point"]
    end
    
    GenTramp --> ARM
    GenTramp --> ARM64
    GenTramp --> x86
    GenTramp --> x86_64
```

Sources: [edxp-core/src/main/cpp/external/yahfa/src/trampoline.c:26-140]()

### Trampoline Memory Management

YAHFA maintains a pool of memory for trampolines:

- Memory is allocated using `mmap` with execution permissions
- The capacity can be dynamically increased if needed
- Each trampoline has a fixed size based on the architecture

## Android Version Compatibility

YAHFA handles ART runtime differences across Android versions by adjusting offsets and behaviors accordingly.

| Android Version | API Level | YAHFA Adjustments |
|-----------------|-----------|-------------------|
| Android 5.0-5.1 (L-LMR1) | 21-22 | Special ArtMethod offsets |
| Android 6.0 (M) | 23 | Modified entry point handling |
| Android 7.0-7.1 (N-NMR1) | 24-25 | Support for JIT compilation flags |
| Android 8.0-8.1 (O-OMR1) | 26-27 | Native method handling adjustments |
| Android 9.0 (P) | 28 | Updated access flags and offsets |
| Android 10.0 (Q) | 29 | Similar to P with minor adjustments |
| Android 11.0 (R) | 30 | Special reflection handling via artMethod field |

Sources: [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:42-103]()

## ART Runtime Interaction

YAHFA directly manipulates the ART runtime structures to achieve method hooking:

1. **ArtMethod Structure Modification**:
   - Replaces the entry point to compiled code with the trampoline
   - Modifies access flags to control JIT compilation behavior
   - For some Android versions, may modify interpreter entry point too

2. **Memory Protections**:
   - Ensures memory allocated for trampolines is executable
   - Uses architecture-specific cache flushing to make generated code executable

3. **SDK-specific Adaptations**:
   - Adjusts offsets within ArtMethod structure based on Android version
   - Handles different ArtMethod layouts across Android releases

```mermaid
graph TD
    subgraph "YAHFA ART Runtime Interaction"
        Hook["Hook Request"] --> FindMethod["Find Target ArtMethod"]
        FindMethod --> BackupMethod["Backup Original Method<br>(if needed)"]
        BackupMethod --> SetNonCompilable["Set Method as Non-Compilable"]
        SetNonCompilable --> GenTrampoline["Generate Trampoline"]
        GenTrampoline --> ReplaceEntryPoint["Replace Entry Point with<br>Trampoline Address"]
    end
    
    subgraph "ArtMethod Structure"
        AccessFlags["Access Flags"]
        EntryPointFromQuickCompiledCode["Entry Point From<br>Quick Compiled Code"]
        EntryPointFromInterpreter["Entry Point From<br>Interpreter"]
        DeclaringClass["Declaring Class (GC Root)"]
    end
    
    SetNonCompilable --> AccessFlags
    ReplaceEntryPoint --> EntryPointFromQuickCompiledCode
    ReplaceEntryPoint -.-> EntryPointFromInterpreter
```

Sources: [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:108-127](), [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:129-189]()

## Integration with EdXposed

YAHFA is one of two hooking implementations in EdXposed (the other being SandHook). The YAHFA variant is initialized and configured through the `YahfaRouter`:

1. **Framework Initialization**:
   - EdXposed initializes the YAHFA native library
   - SDK version is passed to configure proper offsets

2. **Hooking Process**:
   - EdXposed uses YAHFA to hook system methods
   - Xposed modules use YAHFA indirectly through XposedBridge

3. **Module Management**:
   - Hooked methods are recorded to prevent duplicate hooking
   - Method compatibility is verified before hooking

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/BaseRouter.java:77-95](), [edxp-core/src/main/cpp/main/src/jni/edxp_yahfa.cpp:12-54](), [edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/core/YahfaRouter.java:1-23]()

## Performance and Limitations

YAHFA offers several advantages but also has some limitations:

### Advantages:
- Direct manipulation of ArtMethod structure provides reliable hooking
- Architecture-specific trampolines ensure proper call redirection
- Compatible with a wide range of Android versions
- Supports both instance and static method hooking

### Limitations:
- Cannot hook methods that have been JIT compiled or inlined
- May interfere with certain ART optimizations
- Requires memory with execution permissions (may be restricted on some systems)
- Must handle Android version differences carefully

## Debugging and Troubleshooting

When debugging YAHFA hooks, consider:

1. **Check Logs**:
   - YAHFA logs detailed information about the hooking process
   - Look for "hook and backup done" message to confirm successful hooks

2. **Common Issues**:
   - Incompatible method signatures between target and hook/backup
   - Method already hooked (check with `isHooked()`)
   - Memory allocation failures for trampolines

3. **Architecture Considerations**:
   - Different behaviors may occur on different CPU architectures
   - ARM64 (aarch64) is the most common target architecture

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/core/yahfa/HookMain.java:49-91](), [edxp-core/src/main/cpp/external/yahfa/src/HookMain.c:129-189]()

---

# Page: SandHook

# SandHook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/yahfa/HandleBindAppHooker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/yahfa/HandleBindAppHooker.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseHookProvider.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseHookProvider.java)
- [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java](edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java)
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java](edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java)
- [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java](edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java)
- [edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/config/YahfaHookProvider.java](edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/config/YahfaHookProvider.java)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdXpConfigGlobal.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdXpConfigGlobal.java)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/hook/HookProvider.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/hook/HookProvider.java)

</details>



## Introduction

SandHook is one of the two primary hooking implementations in EdXposed, functioning as an alternative to YAHFA ([YAHFA](#4.1)). It provides a method hooking mechanism that allows EdXposed to modify the behavior of Java methods in Android applications by intercepting method calls and executing custom code before or after the original method.

This document describes SandHook's architecture, implementation details, and how it integrates with the rest of the EdXposed framework.

Sources: [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java:1-87](), [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:1-152]()

## SandHook Architecture

SandHook serves as a hooking implementation within EdXposed's abstraction layer for method hooking. It follows the hook provider interface defined by EdXposed and provides SandHook-specific implementations for hooking methods, invoking original methods, and other related operations.

```mermaid
graph TD
    subgraph "EdXposed Framework"
        XposedBridge["XposedBridge API"]
        HookProviderInterface["HookProvider Interface"]
        ConfigManager["Configuration Manager"]
    end
    
    subgraph "SandHook Implementation"
        SandHookProvider["SandHookProvider"]
        SandHookXposedBridge["SandHookXposedBridge"]
        HookStubManager["HookStubManager"]
        SandHookFramework["SandHook Framework"]
    end
    
    XposedBridge --> HookProviderInterface
    HookProviderInterface --> SandHookProvider
    SandHookProvider --> SandHookXposedBridge
    SandHookXposedBridge --> SandHookFramework
    SandHookXposedBridge --> HookStubManager
    ConfigManager --> SandHookProvider
```

SandHook implementation diagram

Sources: [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java:1-87](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseHookProvider.java:1-52](), [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/hook/HookProvider.java:1-32]()

## Core Components

### SandHookProvider

`SandHookProvider` is the main implementation of the `BaseHookProvider` interface for the SandHook hooking mechanism. It serves as the entry point for EdXposed to perform method hooking operations using SandHook.

Key responsibilities:
- Hooking Java methods
- Invoking original methods
- Checking if methods are hooked
- Integration with the Android Runtime

```mermaid
classDiagram
    class HookProvider {
        <<interface>>
        +hookMethod(Member, AdditionalHookInfo)
        +unhookMethod(Member)
        +invokeOriginalMethod(Member, long, Object, Object[])
        +findMethodNative(Member)
        +methodHooked(Member)
        +other methods...
    }
    
    class BaseHookProvider {
        <<abstract>>
        +unhookMethod(Member)
        +findMethodNative(Member)
        +getMethodId(Member)
        +deoptMethods(String, ClassLoader)
        +methodHooked(Member)
    }
    
    class SandHookProvider {
        +hookMethod(Member, AdditionalHookInfo)
        +invokeOriginalMethod(Member, long, Object, Object[])
        +findMethodNative(Member)
        +findMethodNative(Class, String, String)
        +deoptMethodNative(Object)
        +methodHooked(Member)
    }
    
    HookProvider <|.. BaseHookProvider
    BaseHookProvider <|-- SandHookProvider
```

SandHookProvider class hierarchy

Sources: [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java:1-87](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseHookProvider.java:1-52](), [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/hook/HookProvider.java:1-32]()

### SandHookXposedBridge

`SandHookXposedBridge` is the core component that bridges SandHook with the Xposed framework, providing implementations for method hooking, backup method invocation, and other related operations.

Key functionalities:
- Method hooking implementation
- Original method invocation
- Hook management
- Initialization of SandHook

```java
public static synchronized void hookMethod(Member hookMethod, XposedBridge.AdditionalHookInfo additionalHookInfo)
```

This method handles the actual hooking of methods using either internal stubs or DexMaker, depending on various conditions such as method characteristics and configuration settings.

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:1-152]()

### HookStubManager

`HookStubManager` manages the stub methods used for hooking. It creates and manages the stub methods that intercept calls to the original methods.

Key responsibilities:
- Creating hook stubs
- Managing stub method pairs (hook and backup)
- Processing hook callbacks
- Bridging between hook stubs and original methods

```mermaid
graph TD
    subgraph "HookStubManager"
        StubMethodInfo["StubMethodsInfo"]
        HookMethodEntity["HookMethodEntity"]
        StubsRegistration["Stub Method Registration"]
        CallOriginBridge["Call Origin Bridge"]
    end
    
    subgraph "Method Hooks"
        OriginalMethod["Original Method"]
        HookMethod["Hook Method"]
        BackupMethod["Backup Method"]
        Callbacks["XC_MethodHook Callbacks"]
    end
    
    HookStubManager --> StubMethodInfo
    HookStubManager --> HookMethodEntity
    StubMethodInfo --> HookMethod
    StubMethodInfo --> BackupMethod
    HookMethodEntity --> OriginalMethod
    HookMethodEntity --> Callbacks
    CallOriginBridge --> BackupMethod
```

HookStubManager component diagram

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java:1-424]()

## Hooking Mechanism

SandHook supports two primary methods for hooking:

1. **Internal Stub Method** - Uses pre-generated stub methods for faster hooking
2. **DexMaker** - Dynamically generates hook implementation methods

The hooking mechanism follows these steps:

1. Check if the method can be hooked
2. Determine the appropriate hooking method (internal stub or DexMaker)
3. Create hook and backup methods
4. Register the hook information
5. When the hooked method is called, the hook method is executed instead
6. Before and after callbacks are processed around the original method execution

```mermaid
sequenceDiagram
    participant XP as XposedBridge
    participant SP as SandHookProvider
    participant SB as SandHookXposedBridge
    participant HSM as HookStubManager
    participant SH as SandHook Framework
    
    XP->>SP: hookMethod(Member, AdditionalHookInfo)
    SP->>SB: XposedCompat.hookMethod()
    SB->>SB: checkMember(hookMethod)
    SB->>SB: Check if already hooked
    SB->>HSM: getHookMethodEntity() if using internal stub
    HSM->>HSM: Find appropriate stub method
    HSM->>HSM: Create HookMethodEntity
    SB->>SH: SandHook.hook(HookEntity)
    SB->>SB: Use HookerDexMaker if not using stub
    SB->>SB: Register hook information
```

Method hooking sequence diagram

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:47-87](), [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java:63-121]()

## Method Invocation Process

When a hooked method is called, the following process occurs:

1. The hook method intercepts the call
2. The "before" callbacks are executed in registration order
3. If none of the callbacks requested early return, the original method is called
4. The "after" callbacks are executed in reverse registration order
5. The result is returned to the caller

This process is managed by the `hookBridge` methods in `HookStubManager`:

```mermaid
flowchart TD
    A["Method Called"] --> B["Hook Method Executed"]
    B --> C["Process 'Before' Callbacks"]
    C --> D{"Return Early?"}
    D -->|Yes| F["Skip Original Method"]
    D -->|No| E["Call Original Method"]
    E --> G["Process 'After' Callbacks"]
    F --> G
    G --> H["Return Result"]
```

Method invocation flow diagram

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java:235-335](), [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java:337-408]()

## Comparison with YAHFA

SandHook and YAHFA ([YAHFA](#4.1)) are the two hooking mechanisms supported by EdXposed. Here are the key differences:

| Feature | SandHook | YAHFA |
|---------|----------|-------|
| Implementation | Uses both internal stubs and DexMaker | Uses DynamicBridge with HookerDexMaker |
| Architecture Support | Better 64-bit support | Originally designed for 32-bit |
| Hooking Approach | Offers two hooking strategies | Uses a single approach |
| Method Backup | Can use stub backup methods | Always generates backup methods |
| Android 10+ Support | Has some limitations on Android 10+ | Less affected by Android 10+ changes |

SandHook provides an alternative when YAHFA might not be compatible with specific devices or Android versions.

Sources: [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java:1-87](), [edxp-yahfa/src/main/java/com/elderdrivers/riru/edxp/yahfa/config/YahfaHookProvider.java:1-52]()

## Initialization and Configuration

SandHook requires initialization before it can be used. The initialization process is handled by the `init` method in `SandHookXposedBridge`:

```java
public static void init()
```

This method configures SandHook by:

1. Setting the path to the SandHook native library
2. Configuring the library loader
3. Setting debugging and compiler flags
4. Configuring method blacklists
5. Adjusting settings based on Android version

On Android 10 and above, internal stubs are disabled due to compatibility issues.

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:124-151]()

## Integration with EdXposed

SandHook integrates with EdXposed through the hook provider abstraction layer. The `SandHookProvider` class is registered as the hook provider implementation when the SandHook variant of EdXposed is used.

The global configuration in `EdXpConfigGlobal` holds the reference to the active hook provider:

```mermaid
graph TD
    subgraph "EdXposed Framework"
        EdXpConfigGlobal["EdXpConfigGlobal"]
        HookProviderInterface["HookProvider Interface"]
        XposedBridge["XposedBridge"]
    end
    
    subgraph "Hook Implementations"
        SandHookProvider["SandHookProvider"]
        YahfaProvider["YahfaHookProvider"]
    end
    
    EdXpConfigGlobal -->|"sHookProvider"| HookProviderInterface
    HookProviderInterface -.->|"when using SandHook"| SandHookProvider
    HookProviderInterface -.->|"when using YAHFA"| YahfaProvider
    XposedBridge -->|"uses"| EdXpConfigGlobal
```

EdXposed hook provider integration diagram

Sources: [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdXpConfigGlobal.java:1-24]()

## Technical Limitations and Considerations

When using SandHook, there are several important technical considerations:

1. **Stub Method Limitations**: There is a maximum number of arguments that stub methods can support:
   - For 64-bit systems, maximum of 7 arguments
   - Limited by the number of pre-generated stub methods

2. **Android Version Compatibility**: 
   - On Android 10 and above, internal stubs are disabled due to compatibility issues
   - Some methods cannot be hooked by stubs or bridge as defined in the HookBlackList

3. **Method Types**: 
   - Only methods and constructors can be hooked
   - Cannot hook interfaces or abstract methods

4. **Performance Considerations**:
   - Internal stubs generally perform better than DexMaker
   - Logging shows the time taken to hook methods and which approach was used

Sources: [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:101-117](), [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/hookstub/HookStubManager.java:25-59]()

## Summary

SandHook is one of two hooking mechanisms in EdXposed, providing method interception capabilities that are essential for the Xposed framework functionality. It offers two approaches to method hooking - internal stubs and DexMaker - allowing for flexibility and better compatibility across different Android versions and device architectures.

SandHook integrates with the EdXposed framework through the hook provider abstraction layer, implementing the required interfaces to hook methods, invoke original methods, and manage the hook lifecycle.

Understanding SandHook is important for comprehending how EdXposed enables the modification of app behavior without requiring app modification, as well as for troubleshooting issues specific to the SandHook variant of EdXposed.

Sources: [edxp-sandhook/src/main/java/com/elderdrivers/riru/edxp/sandhook/config/SandHookProvider.java:1-87](), [edxp-sandhook/src/main/java/com/swift/sandhook/xposedcompat/methodgen/SandHookXposedBridge.java:1-152]()

---

# Page: Native Hooks

# Native Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-core/src/main/cpp/main/include/art/runtime/gc/heap.h](edxp-core/src/main/cpp/main/include/art/runtime/gc/heap.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/hidden_api.h](edxp-core/src/main/cpp/main/include/art/runtime/hidden_api.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/jni_env_ext.h](edxp-core/src/main/cpp/main/include/art/runtime/jni_env_ext.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/runtime.h](edxp-core/src/main/cpp/main/include/art/runtime/runtime.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/thread.h](edxp-core/src/main/cpp/main/include/art/runtime/thread.h)
- [edxp-core/src/main/cpp/main/include/base/object.h](edxp-core/src/main/cpp/main/include/base/object.h)
- [edxp-core/src/main/cpp/main/include/config.h](edxp-core/src/main/cpp/main/include/config.h)
- [edxp-core/src/main/cpp/main/src/native_hook.cpp](edxp-core/src/main/cpp/main/src/native_hook.cpp)

</details>



Native Hooks are a critical component of EdXposed that operate at the C/C++ level to modify Android Runtime (ART) behaviors. Unlike Java-based hooking mechanisms such as YAHFA ([see YAHFA](#4.1)) or SandHook ([see SandHook](#4.2)), Native Hooks directly interact with ART's internal native structures to bypass restrictions and enable functionality required by the EdXposed framework.

## Purpose and Scope

The primary purposes of Native Hooks in EdXposed are:

1. Bypass Android's hidden API restrictions
2. Modify core ART runtime behaviors to facilitate method hooking
3. Inject into the Zygote process to ensure hooks apply to all forked app processes
4. Provide low-level support for the Java-based hooking implementations

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:27-90](), [edxp-core/src/main/cpp/main/include/art/runtime/hidden_api.h:10-54]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Native Hooks System"
        IH["InstallInlineHooks()"]
        IAH["InstallArtHooks()"]
        DobbyHook["DobbyHook"]
    end

    subgraph "ART Runtime Hooks"
        DisableHiddenApi["hidden_api::DisableHiddenApi()"]
        RuntimeSetup["Runtime::Setup()"]
        HeapSetup["Heap::Setup()"]
        ArtMethodSetup["art_method::Setup()"]
        ThreadSetup["Thread::Setup()"]
        ClassLinkerSetup["ClassLinker::Setup()"]
        MirrorClassSetup["mirror::Class::Setup()"]
        JNIEnvExtSetup["JNIEnvExt::Setup()"]
        DisableInstrumentation["instrumentation::DisableUpdateHookedMethodsCode()"]
        PermissiveAccess["PermissiveAccessByReflection()"]
    end

    subgraph "Platform Integration"
        RiruHooks["InstallRiruHooks()"]
        LibArtHandle["libart.so Handle"]
    end

    IH --> RiruHooks
    IH --> LibArtHandle
    LibArtHandle --> IAH
    IAH --> DisableHiddenApi
    IAH --> RuntimeSetup
    IAH --> HeapSetup
    IAH --> ArtMethodSetup
    IAH --> ThreadSetup
    IAH --> ClassLinkerSetup
    IAH --> MirrorClassSetup
    IAH --> JNIEnvExtSetup
    IAH --> DisableInstrumentation
    IAH --> PermissiveAccess
    
    DobbyHook --> DisableHiddenApi
    DobbyHook --> RuntimeSetup
    DobbyHook --> HeapSetup
    DobbyHook --> ArtMethodSetup
    DobbyHook --> ThreadSetup
    DobbyHook --> ClassLinkerSetup
    DobbyHook --> MirrorClassSetup
    DobbyHook --> JNIEnvExtSetup
    DobbyHook --> DisableInstrumentation
    DobbyHook --> PermissiveAccess
```

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:32-90](), [edxp-core/src/main/cpp/main/include/base/object.h:22-225]()

## Hook Installation Flow

```mermaid
sequenceDiagram
    participant EdXp as "EdXposed Core"
    participant NH as "Native Hooks"
    participant Dobby as "Dobby Hook Library"
    participant Riru as "Riru Hooks"
    participant libart as "libart.so"
    participant ART as "ART Runtime Components"

    EdXp->>NH: Call InstallInlineHooks()
    Note over NH: Check if already installed

    NH->>Riru: InstallRiruHooks()
    
    alt Android 10+ (API ≥ 29)
        NH->>NH: Get libart.so from solist via linker_get_solist()
        NH->>libart: Find in memory using kLibArtName
    else Android 9- (API < 29)
        NH->>libart: Direct dlopen using kLibArtLegacyPath
    end

    NH->>NH: InstallArtHooks(art_handle)
    
    loop For each ART component
        NH->>Dobby: hook_func (DobbyHook)
        Dobby->>ART: Modify native function implementation
    end

    NH-->>EdXp: Hooks installed successfully
```

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:34-71](), [edxp-core/src/main/cpp/main/src/native_hook.cpp:73-90]()

## Native Hook Components

The Native Hooks system in EdXposed consists of several key components that target different aspects of the Android Runtime:

| Component | Purpose | Implementation | Affected ART Component |
|-----------|---------|---------------|------------------------|
| Hidden API Hooks | Bypass restrictions on non-SDK interfaces | Replace access restriction functions with permissive versions | `art::hiddenapi` |
| Runtime Hooks | Modify core runtime behaviors | Hook into runtime methods | `art::Runtime` |
| Heap Hooks | Manage garbage collection and memory | Intercept GC operations | `art::gc::Heap` |
| ArtMethod Hooks | Enable method replacement | Modify method structures | `art::ArtMethod` |
| Thread Hooks | Access Android thread information | Hook thread operations | `art::Thread` |
| ClassLinker Hooks | Influence class loading | Modify class linking behavior | `art::ClassLinker` |
| Mirror Class Hooks | Affect class representation | Hook class internals | `art::mirror::Class` |
| JNI Environment Hooks | Modify JNI behavior | Hook JNI methods | `art::JNIEnvExt` |
| Instrumentation Disabling | Prevent instrumentation from affecting hooks | Disable code updates for hooked methods | `art::instrumentation` |

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:77-87](), [edxp-core/src/main/cpp/main/include/art/runtime/hidden_api.h:10-54](), [edxp-core/src/main/cpp/main/include/art/runtime/gc/heap.h:14-97]()

## Implementation Details

### Hooking Mechanism

EdXposed uses Dobby as its primary native hooking engine. Dobby is referenced in [edxp-core/src/main/cpp/main/src/native_hook.cpp:9]() and is used as follows:

```
static HookFunType hook_func = reinterpret_cast<HookFunType>(DobbyHook);
```

The `HookFunType` is defined in [edxp-core/src/main/cpp/main/include/base/object.h:22]() as:

```
typedef void (*HookFunType)(void *, void *, void **);
```

This function pointer type is used to abstract the underlying hooking mechanism, allowing for potential replacement with different hooking engines.

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:30](), [edxp-core/src/main/cpp/main/include/base/object.h:22]()

### API Level Adaptations

Native Hooks have different implementation strategies depending on Android API level:

```mermaid
graph TD
    Start["Install Hooks"]
    CheckAPI["Check API Level"]
    Skip["Skip inline hooks"]
    Android9minus["Android 9- (API < 29)\nUse direct dlopen"]
    Android10plus["Android 10+ (API ≥ 29)\nGet from solist"]
    APInotSupported["API < 21 (Lollipop)\nNot supported"]
    InstallHooks["Install ART Hooks"]
    
    Start --> CheckAPI
    CheckAPI -->|"API < 21"| APInotSupported
    APInotSupported --> Skip
    CheckAPI -->|"API ≥ 21"| Android9minus
    CheckAPI -->|"API ≥ 29"| Android10plus
    Android9minus --> InstallHooks
    Android10plus --> InstallHooks
```

For Android 10+ (API level 29 and above), EdXposed cannot use the traditional `dlopen` approach to get the ART handle, so it retrieves `libart.so` from the soinfo list:

```cpp
auto solist = linker_get_solist();
for (auto & it : solist) {
    const char* real_path = linker_soinfo_get_realpath(it);
    if (real_path != nullptr && std::string(real_path).find(kLibArtName) != std::string::npos) {
        found = true;
        InstallArtHooks(it);
        break;
    }
}
```

For Android 9 and below (API level 28 and below), EdXposed directly uses `dlopen`:

```cpp
ScopedDlHandle art_handle(kLibArtLegacyPath.c_str());
InstallArtHooks(art_handle.Get());
```

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:41-70](), [edxp-core/src/main/cpp/main/include/config.h:37-44]()

### Hidden API Bypass

One of the most critical functions of Native Hooks is bypassing Android's hidden API restrictions. Starting from Android 9 (API level 28), Google restricted access to non-SDK interfaces. EdXposed bypasses these restrictions by hooking the functions that enforce them:

For Android 9 (API level 28):
```cpp
edxp::HookSyms(handle, hook_func, GetMethodActionImpl);
edxp::HookSyms(handle, hook_func, GetFieldActionImpl);
```

For Android 10+ (API level 29+):
```cpp
edxp::HookSyms(handle, hook_func, ShouldDenyAccessToMethodImpl);
edxp::HookSyms(handle, hook_func, ShouldDenyAccessToFieldImpl);
```

The replacement implementations simply return values that allow access to the hidden APIs:

```cpp
Action, GetMethodActionImpl, (), {
    return Action::kAllow;
});

bool, ShouldDenyAccessToMethodImpl, (), {
    return false;
});
```

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/hidden_api.h:17-53]()

## Architecture Considerations

### Thread Safety

Native Hooks need to consider thread safety as they are installed during the early stages of process initialization, potentially in a multi-threaded environment. This is handled by the use of the `volatile` keyword for installation flags:

```cpp
static volatile bool installed = false;
static volatile bool art_hooks_installed = false;
```

Before installing hooks, EdXposed checks these flags to avoid duplicate installations:

```cpp
if (installed) {
    LOGI("Inline hooks have been installed, skip");
    return;
}
installed = true;
```

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:28-39]()

### Memory Management

EdXposed needs to carefully manage memory when dealing with native hooks, particularly when modifying memory that may be read-only. It uses memory protection functions:

```cpp
#define _make_rwx(p, n) ::mprotect(_ptr_align(p), \
                                  _page_align(_uintval(p) + n) != _page_align(_uintval(p)) ? _page_align(n) + _page_size : _page_align(n), \
                                  PROT_READ | PROT_WRITE | PROT_EXEC)
```

This macro makes memory regions readable, writable, and executable, which is necessary for installing hooks.

Sources: [edxp-core/src/main/cpp/main/include/base/object.h:18-20](), [edxp-core/src/main/cpp/main/include/base/object.h:115-116]()

## Integration with EdXposed Framework

Native Hooks serve as the foundation for other hooking mechanisms in EdXposed. They modify the ART runtime to enable higher-level hooking methods to function correctly:

```mermaid
graph BT
    subgraph "High-Level Hooking"
        YAHFA["YAHFA Hooking"]
        SandHook["SandHook Hooking"]
        XposedBridge["Xposed Bridge API"]
    end
    
    subgraph "Native Hooks"
        HiddenAPI["Hidden API Bypass"]
        RuntimeMods["Runtime Modifications"]
        NativeHookEngine["Dobby Hook Engine"]
    end
    
    subgraph "Android Runtime"
        ART["ART Core"]
        HiddenAPIs["Hidden APIs"]
        Methods["ArtMethods"]
        Classes["Classes"]
    end
    
    HiddenAPI --> HiddenAPIs
    RuntimeMods --> ART
    RuntimeMods --> Methods
    RuntimeMods --> Classes
    NativeHookEngine --> HiddenAPI
    NativeHookEngine --> RuntimeMods
    
    YAHFA --> RuntimeMods
    SandHook --> RuntimeMods
    XposedBridge --> YAHFA
    XposedBridge --> SandHook
```

Sources: [edxp-core/src/main/cpp/main/src/native_hook.cpp:76-86]()

## Summary

Native Hooks in EdXposed provide the fundamental modifications to the Android Runtime required for the framework to function. By directly interacting with ART at the native level, they bypass restrictions, modify runtime behaviors, and enable the higher-level hooking mechanisms used by Xposed modules. Without these native hooks, the Java-level hooks like YAHFA and SandHook would not be able to function correctly, particularly on newer Android versions with stricter security measures.

---

# Page: ART Runtime Hooking

# ART Runtime Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/Unsafe.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/Unsafe.java)
- [edxp-core/src/main/cpp/main/include/art/runtime/art_method.h](edxp-core/src/main/cpp/main/include/art/runtime/art_method.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h](edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h)
- [edxp-core/src/main/cpp/main/include/art/runtime/mirror/class.h](edxp-core/src/main/cpp/main/include/art/runtime/mirror/class.h)
- [edxp-core/src/main/cpp/main/include/dl_util.h](edxp-core/src/main/cpp/main/include/dl_util.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp)
- [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h](edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h)
- [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java](xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java)

</details>



## Introduction

This page documents how EdXposed integrates with the Android Runtime (ART) to implement method and resource hooking. ART is the runtime environment that executes all Java code on Android devices since Android 5.0 (Lollipop). EdXposed must hook into ART's internal components to provide Xposed framework functionality without modifying the system image.

For information about specific hooking implementation details, see [YAHFA](#4.1) and [SandHook](#4.2). For information about the pending hooks system used to handle hooks that need to be delayed, see [Pending Hooks System](#4.5).

## ART Components Hooked

EdXposed hooks several critical components of the Android Runtime:

```mermaid
graph TD
    subgraph "EdXposed Framework"
        XposedBridge["XposedBridge API"]
        HookProvider["Hook Provider"]
        PendingHooks["Pending Hooks System"]
    end
    
    subgraph "Android Runtime (ART)"
        ClassLinker["ClassLinker"]
        ArtMethod["ArtMethod"]
        MirrorClass["mirror::Class"]
        Runtime["Runtime"]
    end
    
    XposedBridge --> HookProvider
    HookProvider --> |"hooks"| ClassLinker
    HookProvider --> |"modifies"| ArtMethod
    PendingHooks --> |"monitors"| ClassLinker
    
    ClassLinker --> |"manages"| ArtMethod
    MirrorClass --> |"represents"| ClassLinker
    Runtime --> |"contains"| ClassLinker
    
    ClassLinker -. "FixupStaticTrampolines/\nMarkClassInitialized hooks" .-> PendingHooks
    ClassLinker -. "ShouldUseInterpreterEntrypoint hook" .-> HookProvider
    MirrorClass -. "IsInSamePackage hook" .-> XposedBridge
```

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h](), [edxp-core/src/main/cpp/main/include/art/runtime/art_method.h](), [edxp-core/src/main/cpp/main/include/art/runtime/mirror/class.h]()

### Primary ART components:

1. **ClassLinker**: Responsible for class loading, linking, and initialization
2. **ArtMethod**: Internal representation of Java methods
3. **mirror::Class**: Internal representation of Java classes
4. **Runtime**: The main ART runtime controller

## ClassLinker Hooking

The `ClassLinker` is a critical component for EdXposed. It manages class loading and method preparation, making it an ideal target for hooking.

### Version-specific Hooking Points

EdXposed hooks different methods depending on the Android version:

| Android Version | Main Hook Target | Purpose |
|-----------------|------------------|---------|
| Android 8-10 | FixupStaticTrampolines | Called when static methods are being prepared |
| Android 11+ | MarkClassInitialized | Called when a class is marked as initialized |

The different hooking points are necessary because Android 11 changed how class initialization works, requiring adaptation from EdXposed.

```mermaid
sequenceDiagram
    participant App as App Process
    participant ClassLinker as ART ClassLinker
    participant EdXposed as EdXposed Hooks
    participant PendingHooks as Pending Hooks System
    
    App->>ClassLinker: Load and initialize class
    
    alt Android 8-10
        ClassLinker->>EdXposed: FixupStaticTrampolines hook triggered
    else Android 11+
        ClassLinker->>EdXposed: MarkClassInitialized hook triggered
    end
    
    EdXposed->>PendingHooks: Check if class has pending hooks
    
    alt Has pending hooks
        PendingHooks->>EdXposed: Return pending hooks
        EdXposed->>ClassLinker: Apply hooks to class methods
    end
    
    ClassLinker->>App: Return initialized class
```

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h:41-55](), [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h:81-143]()

### ShouldUseInterpreterEntrypoint Hook

A critical hook for all Android versions is `ShouldUseInterpreterEntrypoint`. This function determines whether a method should use the interpreter or compiled code for execution. EdXposed hooks this function to ensure hooked methods aren't JIT-compiled in ways that would bypass hooks:

```
if (quick_code != nullptr && UNLIKELY(edxp::isHooked(art_method) || edxp::IsMethodPending(art_method))) {
    return false;
}
```

This hook forces hooked methods to stay in interpreter mode, ensuring EdXposed's hooks remain effective.

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h:64-72]()

## ArtMethod Access

EdXposed accesses the `ArtMethod` class to get information about methods and to modify their behavior:

1. **Method Information**: Uses `PrettyMethod` to get method names for logging
2. **Method Status Tracking**: Records hooked methods in `hooked_methods_` set
3. **Method Manipulation**: Performed by the hook provider (YAHFA or SandHook)

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/art_method.h](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:80-89]()

## Package Access Bypassing

ART enforces package access restrictions that could prevent EdXposed from accessing certain classes or methods. EdXposed hooks the `IsInSamePackage` function in `mirror::Class` to bypass these restrictions for:

1. EdXposed-related packages (containing "EdHooker_" or "com/elderdrivers/riru/")
2. MIUI resource classes (for MIUI-specific resource hooking)

This modification makes the runtime believe EdXposed's components are in the same package as the targets they're hooking, enabling access to package-private members.

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/mirror/class.h:25-46]()

## Class Initialization State Detection

EdXposed needs to detect whether a class is initialized to decide if hooking should be immediate or delayed. The `ClassUtils` class provides this functionality:

```mermaid
graph TD
    subgraph "Class Initialization States"
        Uninitialized["Uninitialized"]
        Initialized["Initialized"]
        VisiblyInitialized["Visibly Initialized (Android 11+)"]
    end
    
    subgraph "EdXposed Components"
        ClassUtils["ClassUtils"]
        PendingHooks["Pending Hooks System"]
        HookLogic["Hooking Logic"]
    end
    
    Uninitialized --> |"Class initialization"| Initialized
    Initialized --> |"Android 11+ only"| VisiblyInitialized
    
    ClassUtils --> |"isInitialized()"| HookLogic
    HookLogic --> |"shouldDelayHook() == true"| PendingHooks
    HookLogic --> |"shouldDelayHook() == false"| DirectHook["Direct Hook Application"]
```

The class initialization state is stored differently across Android versions:

| Android Version | Status Storage | Initialized Value |
|-----------------|----------------|-------------------|
| Android 5.0-8.0 | int (status field) | 10 |
| Android 8.1 | int (status field) | 11 |
| Android 9.0-10 | uint8_t (status field) | 14 |
| Android 11+ | uint8_t (status field) | 14 (initialized) or 15 (visibly initialized) |

EdXposed handles these differences through version-specific logic in `ClassUtils.isInitialized()`.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java:15-46]()

## Static Method Hooking Challenge

Static methods present a unique challenge for hooking because they might be referenced before their declaring class is initialized. EdXposed handles this through the Pending Hooks system.

The process works as follows:

1. When `XposedBridge.hookMethod()` is called on a static method in an uninitialized class, `ClassUtils.shouldDelayHook()` returns true
2. The hook is recorded in `PendingHooks` (both Java and native layers)
3. When the class is initialized, the ClassLinker hooks detect this and apply the pending hooks

This approach ensures that static methods are hooked correctly, even if the hook request comes before class initialization.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java:48-55](), [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:11-46]()

## ART Runtime Adaptation

EdXposed adapts to different Android versions by:

1. **Dynamic Offset Calculation**: Determining memory offsets for runtime structures based on Android version
2. **Version-specific Hooks**: Using different hooking methods depending on Android version
3. **Version Detection**: Checking `android.os.Build.VERSION.SDK_INT` in Java and using `GetAndroidApiLevel()` in native code

```
switch (api_level) {
    case __ANDROID_API_O__:
        [[fallthrough]];
    case __ANDROID_API_O_MR1__:
        if constexpr(edxp::is64) {
            OFFSET_classlinker = 464;
        } else {
            OFFSET_classlinker = 284;
        }
        break;
    // More cases...
}
```

This adaptability allows EdXposed to work across multiple Android versions despite significant changes in ART between versions.

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h:85-120]()

## Summary

EdXposed's ART runtime hooking enables it to:

1. Detect class initialization and hook methods at the appropriate time
2. Modify method behavior by intercepting method calls
3. Bypass package access restrictions to enable cross-package hooking
4. Adapt to different Android versions despite significant ART changes

These capabilities form the foundation of EdXposed's ability to provide Xposed framework functionality on modern Android versions without requiring system image modification.

Sources: [edxp-core/src/main/cpp/main/include/art/runtime/class_linker.h](), [edxp-core/src/main/cpp/main/include/art/runtime/art_method.h](), [edxp-core/src/main/cpp/main/include/art/runtime/mirror/class.h](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp]()

---

# Page: Pending Hooks System

# Pending Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/Unsafe.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/Unsafe.java)
- [edxp-core/src/main/cpp/main/include/dl_util.h](edxp-core/src/main/cpp/main/include/dl_util.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp)
- [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h](edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h)
- [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java](xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java)

</details>



## Purpose and Overview

The Pending Hooks System in EdXposed is a specialized mechanism designed to handle method hooks that need to be delayed until their declaring classes are fully initialized. This is particularly important for static methods, which might not be safely hookable during early initialization phases. This page explains how EdXposed manages and applies these delayed hooks.

For information about the general hooking mechanisms, see [Hooking Mechanisms](#4) and its subsections on [YAHFA](#4.1) and [SandHook](#4.2).

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:1-46](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java:1-57]()

## The Class Initialization Problem

When hooking methods in Android, a specific challenge arises with static methods in classes that haven't been fully initialized yet. Attempting to hook these methods prematurely can lead to crashes or unexpected behavior.

### Class Initialization States

In the Android Runtime (ART), classes go through several initialization states:

| State | Description | Status Value (varies by Android version) |
|-------|-------------|------------------------------------------|
| Uninitialized | Class is loaded but not initialized | Various values |
| Initializing | Class initialization in progress | Various values |
| Initialized | Class is fully initialized | 10 (5.0-8.0), 11 (8.1), 14 (9.0+) |
| Visibly Initialized | Class is visibly initialized (Android 11+) | 15 (11.0+) |

The `isInitialized` method in ClassUtils determines if a class has reached the proper initialization state by checking the class status value, which varies across Android versions.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java:29-46]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Java Layer"
        XBridge["XposedBridge"]
        PendingHooks["PendingHooks"]
        ClassUtils["ClassUtils"]
        ClassLinker["ClassLinker"]
    end
    
    subgraph "Native Layer"
        PendingHooksNative["edxp_pending_hooks.cpp"]
        pendingClasses["pending_classes_"]
        pendingMethods["pending_methods_"]
        hookedMethods["hooked_methods_"]
    end
    
    XBridge -->|"hook request"| ClassUtils
    ClassUtils -->|"shouldDelayHook()"| PendingHooks
    PendingHooks -->|"recordPendingMethodNative()"| PendingHooksNative
    PendingHooksNative -->|"store"| pendingClasses
    PendingHooksNative -->|"store"| pendingMethods
    
    ClassLinker -->|"onPostFixupStaticTrampolines()"| PendingHooks
    PendingHooks -->|"hookPendingMethod()"| XBridge
    PendingHooksNative -->|"store hook result"| hookedMethods
```

The Pending Hooks System spans both Java and native layers, with coordination between different components to identify, track, and apply delayed hooks at the appropriate time.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:1-46](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:1-90](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h:1-21]()

## Workflow

```mermaid
sequenceDiagram
    participant XBridge as "XposedBridge"
    participant ClassUtils as "ClassUtils"
    participant PendingHooks as "PendingHooks"
    participant Native as "edxp_pending_hooks.cpp"
    participant ART as "Android Runtime"
    participant ClassLinker as "ClassLinker"
    
    XBridge->>ClassUtils: Hook method request
    ClassUtils->>ClassUtils: shouldDelayHook(method)
    alt Static method in uninitialized class
        ClassUtils->>PendingHooks: recordPendingMethod(method, info)
        PendingHooks->>PendingHooks: Add to sPendingHooks map
        PendingHooks->>Native: recordPendingMethodNative(method, class)
        Native->>Native: Add to pending_classes_ and pending_methods_
    else Method can be hooked immediately
        ClassUtils->>XBridge: Proceed with normal hooking
    end
    
    Note over ART,ClassLinker: Later, during class initialization
    ART->>ClassLinker: Initialize class
    ClassLinker->>ClassLinker: onPostFixupStaticTrampolines(class)
    ClassLinker->>PendingHooks: hookPendingMethod(class)
    
    PendingHooks->>PendingHooks: Retrieve hooks for class
    PendingHooks->>XBridge: hookMethodNative for each pending hook
    PendingHooks->>PendingHooks: Remove from sPendingHooks
    Native->>Native: Remove from pending_classes_
```

This diagram illustrates the complete lifecycle of a pending hook, from the initial decision to delay the hook through to its eventual application when the class is initialized.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:17-39](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:25-46](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java:10-16]()

## Key Components

### 1. PendingHooks (Java)

The PendingHooks class serves as the primary Java interface for the Pending Hooks System. It manages:

- A concurrent map (`sPendingHooks`) that associates classes with their pending hooks
- Methods to record pending hooks (`recordPendingMethod`)
- Methods to apply pending hooks when classes are ready (`hookPendingMethod`)
- Coordination with the native implementation via JNI

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:13-41]()

### 2. edxp_pending_hooks (Native)

The native implementation maintains three key data structures:

- `pending_classes_`: Set of classes with pending hooks
- `pending_methods_`: Set of methods waiting to be hooked
- `hooked_methods_`: Set of methods that have been successfully hooked

It provides methods to check if classes or methods are pending, record new pending hooks, and mark hooks as completed.

Sources: [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:14-23](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.h:8-18]()

### 3. ClassUtils

The ClassUtils class contains the logic to determine whether a hook should be delayed:

```java
public static boolean shouldDelayHook(Member hookMethod) {
    if (!(hookMethod instanceof Method)) {
        return false;
    }
    Class declaringClass = hookMethod.getDeclaringClass();
    return Modifier.isStatic(hookMethod.getModifiers())
            && !ClassUtils.isInitialized(declaringClass);
}
```

It evaluates two key conditions:
1. Is the hook target a static method?
2. Is the declaring class not yet initialized?

If both conditions are true, the hook should be delayed.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/util/ClassUtils.java:48-55]()

### 4. ClassLinker Integration

The ClassLinker class serves as the bridge between the Android Runtime and the Pending Hooks System:

```java
public static void onPostFixupStaticTrampolines(Class clazz) {
    // native flags will be re-set in hooking logic
    PendingHooks.hookPendingMethod(clazz);
}
```

When the Android Runtime initializes a class and fixes its static trampolines, this method is called, triggering the application of any pending hooks for that class.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java:11-16]()

## Implementation Details

### Pending Hook Recording

When the system determines that a hook should be delayed, the following steps occur:

1. The method and its hook information are added to the `sPendingHooks` map
2. `recordPendingMethodNative` is called to register the method in the native layer
3. The method and its declaring class are added to the native pending sets

The native implementation uses shared mutex locks to ensure thread safety when accessing these sets.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:26-39](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:48-69]()

### Hook Application

When a class is initialized:

1. The ClassLinker calls `onPostFixupStaticTrampolines`
2. This triggers `PendingHooks.hookPendingMethod` for the class
3. All pending hooks for this class are retrieved from `sPendingHooks`
4. Each hook is applied using `hookMethodNative`
5. The hooks are removed from `sPendingHooks`
6. The class is removed from `pending_classes_` in the native layer

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:17-23](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/art/ClassLinker.java:11-16](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:43-46]()

## Thread Safety Considerations

The Pending Hooks System implements comprehensive thread safety measures:

- Java side: Uses `ConcurrentHashMap` and synchronized methods
- Native side: Uses `std::shared_mutex` for read-write locks
  - Shared locks for read operations
  - Unique locks for write operations

This approach allows multiple readers to access the pending hooks data simultaneously while ensuring exclusive access during modifications.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/PendingHooks.java:14-15](), [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:16-22]()

## Performance Optimization

The Pending Hooks System includes an optimization for methods that have been checked as pending:

```cpp
bool IsMethodPending(void *art_method) {
    bool result;
    {
        std::shared_lock lk(pending_methods_lock_);
        result = pending_methods_.count(art_method);
    }
    if (result) {
        std::unique_lock lk(pending_methods_lock_);
        pending_methods_.erase(art_method);
    }
    return result;
}
```

When a method is checked and found to be pending, it's immediately removed from the pending set. This prevents redundant checks and reduces overhead.

Sources: [edxp-core/src/main/cpp/main/src/jni/edxp_pending_hooks.cpp:30-41]()

## Conclusion

The Pending Hooks System addresses a critical challenge in the dynamic method hooking process: safely hooking static methods in classes that haven't been fully initialized. By coordinating between Java and native code, and integrating with the Android Runtime's class initialization process, it enables EdXposed to hook methods that would otherwise be problematic.

This system is an essential component of EdXposed's comprehensive hooking infrastructure, working alongside the main hooking mechanisms ([YAHFA](#4.1) and [SandHook](#4.2)) to provide reliable method hooking across the entire Android system.

---

# Page: Module Development

# Module Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java)
- [xposed-bridge/build.gradle](xposed-bridge/build.gradle)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java](xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)
- [xposed-bridge/src/main/java/pxb/android/ResConst.java](xposed-bridge/src/main/java/pxb/android/ResConst.java)
- [xposed-bridge/src/main/java/pxb/android/StringItem.java](xposed-bridge/src/main/java/pxb/android/StringItem.java)
- [xposed-bridge/src/main/java/pxb/android/StringItems.java](xposed-bridge/src/main/java/pxb/android/StringItems.java)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developing modules for the EdXposed framework. It covers the module structure, implementation of hooks, and how to use XSharedPreferences in your modules. For information about the internal hooking mechanisms used by EdXposed, see [Hooking Mechanisms](#4).

## Module Architecture and Lifecycle

A module in EdXposed is an Android application that interacts with the framework to modify the behavior of other applications or the system itself.

### Module Integration with EdXposed

Module integration with the EdXposed framework

```mermaid
graph TD
    subgraph "EdXposed Framework"
        XposedBridge["XposedBridge"]
        HookProvider["Hook Provider"]
        ModuleLoader["Module Loader"]
    end
    
    subgraph "Module Components"
        ModuleAPK["Module APK"]
        EntryClass["Entry Class"]
        Hooks["Method Hooks"]
        Prefs["Module Preferences"]
        XSharedPrefs["XSharedPreferences"]
    end
    
    ModuleAPK --> ModuleLoader
    ModuleLoader --> EntryClass
    EntryClass --> XposedBridge
    XposedBridge --> Hooks
    Hooks --> HookProvider
    Prefs --> XSharedPrefs
    
    subgraph "Target Application"
        TargetApp["Target App Process"]
        HookedMethod["Hooked Method"]
    end
    
    HookProvider --> HookedMethod
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:41-616]()

### Module Loading Process

Module loading and initialization flow

```mermaid
sequenceDiagram
    participant Zygote
    participant XposedInit as "XposedInit"
    participant ModuleAPK as "Module APK"
    participant Module as "Module Class"
    participant TargetApp as "Target Application"
    
    Zygote->>XposedInit: loadModules()
    XposedInit->>ModuleAPK: Read assets/xposed_init
    ModuleAPK-->>XposedInit: Entry class names
    XposedInit->>Module: Load module class
    XposedInit->>Module: Check interfaces
    
    alt implements IXposedHookZygoteInit
        XposedInit->>Module: initZygote(startupParam)
    end
    
    alt implements IXposedHookLoadPackage
        XposedInit->>XposedBridge: hookLoadPackage(callback)
    end
    
    alt implements IXposedHookInitPackageResources
        XposedInit->>XposedBridge: hookInitPackageResources(callback)
    end
    
    Note over TargetApp: Later, when app launches
    TargetApp->>XposedBridge: App process starts
    XposedBridge->>Module: handleLoadPackage(lpparam)
    Module->>TargetApp: Apply hooks
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-362]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

## Module Structure and Requirements

### Required Files and Manifest Entries

A module requires specific files and manifest entries to be recognized by EdXposed:

1. **AndroidManifest.xml metadata**:
   ```xml
   <meta-data android:name="xposedmodule" android:value="true" />
   <meta-data android:name="xposedminversion" android:value="93" />
   <meta-data android:name="xposeddescription" android:value="Your module description" />
   ```

2. **Optional metadata for preferences**:
   ```xml
   <meta-data android:name="xposedsharedprefs" android:value="true" />
   <meta-data android:name="xposedmigrateprefs" android:value="true" />
   ```

3. **Entry point file**:
   Create an `assets/xposed_init` file that contains the fully qualified class names of your module's entry points (one per line).

The metadata is read by the framework's `MetaDataReader` class, which parses the APK's manifest and extracts the relevant metadata entries.

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:437-451]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:64-80]()
- [com/elderdrivers/riru/edxp/util/MetaDataReader.java:18-120]()

### Module Detection and Loading

EdXposed identifies modules by scanning the `assets/xposed_init` file in the APK. When a module is loaded:

1. The framework reads the `xposed_init` file to get entry class names
2. It loads each class and checks if it implements any Xposed interfaces
3. For valid module classes, it creates an instance and registers appropriate callbacks
4. Depending on the interfaces implemented, callbacks will be called at different stages

| Interface | Trigger Point | Purpose |
| --- | --- | --- |
| `IXposedHookZygoteInit` | Zygote initialization | Early system initialization, affect all apps |
| `IXposedHookLoadPackage` | App process creation | Hook into specific app processes |
| `IXposedHookInitPackageResources` | Resource initialization | Modify app resources |

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java:34-75]()

## Implementing Module Functionality

### Entry Point Interfaces

Your module must implement at least one of these interfaces:

1. `IXposedHookLoadPackage`: Most commonly used interface. Triggered when an app is loaded.
   ```java
   public class MyModule implements IXposedHookLoadPackage {
       @Override
       public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lpparam) throws Throwable {
           if (lpparam.packageName.equals("target.package")) {
               // Hook methods in the target package
           }
       }
   }
   ```

2. `IXposedHookZygoteInit`: Called during Android's Zygote initialization.
   ```java
   public class MyModule implements IXposedHookZygoteInit {
       @Override
       public void initZygote(StartupParam startupParam) throws Throwable {
           // Code that affects all apps
       }
   }
   ```

3. `IXposedHookInitPackageResources`: Called when a package's resources are initialized.
   ```java
   public class MyModule implements IXposedHookInitPackageResources {
       @Override
       public void handleInitPackageResources(InitPackageResourcesParam resparam) throws Throwable {
           if (resparam.packageName.equals("target.package")) {
               // Modify resources
           }
       }
   }
   ```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:461-501]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:403-407]()

### Hooking Methods

The primary function of most modules is to hook into methods of target applications. EdXposed provides several ways to hook methods:

Method Hooking Architecture:

```mermaid
graph TD
    subgraph "Module Code"
        findAndHookMethod["findAndHookMethod()"]
        XC_MethodHook["XC_MethodHook"]
        beforeHooked["beforeHookedMethod()"]
        afterHooked["afterHookedMethod()"]
    end
    
    subgraph "XposedBridge"
        hookMethod["hookMethod()"]
        handleHookedMethod["handleHookedMethod()"]
    end
    
    subgraph "Hook Provider"
        hookMethodNative["hookMethodNative()"]
        invokeOriginal["invokeOriginalMethod()"]
    end
    
    subgraph "Target App"
        OriginalMethod["Original Method"]
    end
    
    findAndHookMethod --> hookMethod
    XC_MethodHook --> beforeHooked
    XC_MethodHook --> afterHooked
    hookMethod --> hookMethodNative
    hookMethodNative -.-> OriginalMethod
    OriginalMethod -.-> handleHookedMethod
    handleHookedMethod --> beforeHooked
    beforeHooked --> invokeOriginal
    invokeOriginal --> OriginalMethod
    OriginalMethod --> afterHooked
```

#### Using XposedHelpers for Hooking

The `XposedHelpers` class provides convenient methods for finding and hooking methods:

```java
// Hook a specific method
XposedHelpers.findAndHookMethod(
    "com.target.app.ClassName",   // Target class name
    lpparam.classLoader,          // ClassLoader of the target app
    "methodName",                 // Method name to hook
    String.class, int.class,      // Parameter types
    new XC_MethodHook() {         // Hook callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run before the original method
            
            // Access/modify parameters
            String arg0 = (String) param.args[0];
            param.args[0] = "modified value";
            
            // Skip original method and return custom value
            param.setResult("custom result");
            param.returnEarly = true;
        }
        
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run after the original method
            
            // Access the original result
            Object originalResult = param.getResult();
            
            // Modify the result
            param.setResult("modified result");
            
            // Handle exceptions from the original method
            if (param.hasThrowable()) {
                Throwable thrown = param.getThrowable();
                param.setThrowable(new RuntimeException("Wrapped: " + thrown.getMessage()));
            }
        }
    }
);
```

#### Hooking Constructors

```java
// Hook a constructor
XposedHelpers.findAndHookConstructor(
    "com.target.app.ClassName",
    lpparam.classLoader,
    String.class, int.class,  // Constructor parameter types
    new XC_MethodHook() {
        // Implementation
    }
);
```

#### Hooking All Methods or Constructors

```java
// First, get the target class
Class<?> targetClass = XposedHelpers.findClass(
    "com.target.app.ClassName", 
    lpparam.classLoader
);

// Hook all methods with a specific name
XposedBridge.hookAllMethods(
    targetClass,
    "methodName",
    new XC_MethodHook() {
        // Implementation
    }
);

// Hook all constructors
XposedBridge.hookAllConstructors(
    targetClass,
    new XC_MethodHook() {
        // Implementation
    }
);
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:282-303]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:307-392]()

## Using XSharedPreferences

The `XSharedPreferences` class provides a way for modules to read their preferences across process boundaries, allowing the module's hook code to access settings configured in the module's UI.

Preferences Architecture:

```mermaid
graph TD
    subgraph "Module UI Process"
        ModuleActivity["Module Activity"]
        StandardPrefs["SharedPreferences"]
    end
    
    subgraph "Target App Process"
        ModuleHook["Module Hook Code"]
        XSharedPrefs["XSharedPreferences"]
    end
    
    subgraph "Storage"
        OldPath["Standard Prefs Path<br>/data/data/pkg/shared_prefs"]
        NewPath["EdXposed Prefs Path<br>/data/user_de/0/pkg"]
    end
    
    ModuleActivity --> StandardPrefs
    StandardPrefs --> OldPath
    
    XSharedPrefs --> NewPath
    
    ModuleHook --> XSharedPrefs
    
    OldPath -.-> |"If xposedmigrateprefs=true"| NewPath
```

### Basic Usage

```java
// Create an instance with your package name
XSharedPreferences prefs = new XSharedPreferences("your.package.name");

// Make it world-readable (needed for some Android versions)
prefs.makeWorldReadable();

// Read preferences
boolean enabled = prefs.getBoolean("key_enabled", false);
String value = prefs.getString("key_value", "default");
int number = prefs.getInt("key_number", 0);
Set<String> stringSet = prefs.getStringSet("key_set", null);

// Reload preferences if they might have changed
prefs.reload();
```

### Modern Preferences Support

For newer modules (with `xposedminversion` > 92 or with the `xposedsharedprefs` metadata tag), EdXposed provides enhanced preference handling:

1. Add this metadata to your manifest:
   ```xml
   <meta-data android:name="xposedsharedprefs" android:value="true" />
   ```

2. EdXposed will automatically redirect your preferences to a special location that's accessible to your module's hooks.

3. To migrate existing preferences to the new location, add:
   ```xml
   <meta-data android:name="xposedmigrateprefs" android:value="true" />
   ```

4. Your module's hook code can still use `XSharedPreferences` as before, but with improved security and reliability.

### Detecting Changes

You can register a listener to be notified of preference changes:

```java
XSharedPreferences prefs = new XSharedPreferences("your.package.name");
prefs.registerOnSharedPreferenceChangeListener(new OnSharedPreferenceChangeListener() {
    @Override
    public void onSharedPreferenceChanged(SharedPreferences sharedPreferences, String key) {
        // Handle preference change
        // Note: key will be null; you need to reload all preferences
        if (sharedPreferences.getBoolean("key_enabled", false)) {
            // Feature is now enabled
        }
    }
});

// Don't forget to unregister when done
prefs.unregisterOnSharedPreferenceChangeListener(listener);
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:40-558]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:85-124]()

## Best Practices and Tips

### Error Handling

Always use try/catch blocks to prevent crashes in the target application:

```java
try {
    // Your hooking code
} catch (Throwable t) {
    // Log the error but don't crash the app
    XposedBridge.log("Error in MyModule: " + t.getMessage());
}
```

### Compatibility Checks

Verify Android version and app version before applying hooks:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    // Oreo-specific hooks
} else {
    // Pre-Oreo hooks
}

// Check target app version
PackageInfo pkgInfo = context.getPackageManager().getPackageInfo(packageName, 0);
if (pkgInfo.versionCode >= TARGET_VERSION) {
    // Version-specific hooks
}
```

### Logging

Use `XposedBridge.log()` for debugging:

```java
// Log a message
XposedBridge.log("MyModule: " + someVariable);

// Log an exception
try {
    // Code that might throw
} catch (Throwable t) {
    XposedBridge.log(t);
}
```

### Performance Considerations

1. Only hook what you need
2. Avoid expensive operations in frequently called hooks
3. Use early returns when possible
4. Keep shared preferences access to a minimum

### Security and Privacy

1. Don't collect or transmit sensitive user data
2. Use the modern preferences system with `xposedsharedprefs`
3. Handle user data securely
4. Clearly document what your module modifies

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

---

# Page: API Overview

# API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



This document provides a comprehensive overview of the Xposed API as implemented in EdXposed. This API serves as the interface that module developers use to hook into Android system components and applications. For information about developing specific modules, see [Module Development](#5).

## Core API Components

The Xposed API is designed to be consistent with the original Xposed Framework API, allowing modules developed for Xposed to work with EdXposed with minimal or no modifications. The API consists of several core components that provide the functionality needed for runtime method hooking and code injection.

```mermaid
classDiagram
    class XposedBridge {
        +hookMethod(Member, XC_MethodHook): Unhook
        +hookAllMethods(Class, String, XC_MethodHook): Set~Unhook~
        +hookAllConstructors(Class, XC_MethodHook): Set~Unhook~
        +invokeOriginalMethod(Member, Object, Object[]): Object
        +log(String): void
        +log(Throwable): void
        +getXposedVersion(): int
    }
    
    class XposedHelpers {
        +findAndHookMethod(Class, String, Object...): Unhook
        +findAndHookMethod(String, ClassLoader, String, Object...): Unhook
        +findAndHookConstructor(Class, Object...): Unhook
        +findClass(String, ClassLoader): Class
        +getObjectField(Object, String): Object
        +setObjectField(Object, String, Object): void
        +callMethod(Object, String, Object...): Object
    }
    
    class XC_MethodHook {
        +beforeHookedMethod(MethodHookParam): void
        +afterHookedMethod(MethodHookParam): void
        +class MethodHookParam
        +class Unhook
    }
    
    class IXposedHookLoadPackage {
        +handleLoadPackage(LoadPackageParam): void
    }
    
    class IXposedHookInitPackageResources {
        +handleInitPackageResources(InitPackageResourcesParam): void
    }
    
    class IXposedHookZygoteInit {
        +initZygote(StartupParam): void
    }
    
    class XC_LoadPackage {
        +class LoadPackageParam
    }
    
    class XSharedPreferences {
        +getFile(): File
        +reload(): void
        +getString(String, String): String
        +getInt(String, int): int
        +getBoolean(String, boolean): boolean
    }
    
    IXposedHookLoadPackage --> XC_LoadPackage
    XC_MethodHook --> XposedBridge
    IXposedHookLoadPackage --> XposedBridge
    IXposedHookInitPackageResources --> XposedBridge
    IXposedHookZygoteInit --> XposedBridge
    XposedHelpers --> XposedBridge
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:37-615]()

## Method Hooking System

The core functionality of the Xposed API is method hooking, which allows modules to intercept method calls, modify parameters, execute custom code before or after the original method, and change return values.

### Hooking Workflow

```mermaid
sequenceDiagram
    participant Module as "Module Code"
    participant XposedHelpers
    participant XposedBridge
    participant HookProvider as "Hook Provider"
    participant TargetMethod as "Target Method"
    
    Module->>XposedHelpers: findAndHookMethod()
    XposedHelpers->>XposedBridge: hookMethod()
    XposedBridge->>XposedBridge: Register callback
    XposedBridge->>HookProvider: hookMethodNative()
    HookProvider-->>TargetMethod: Replace with hook
    
    Note over Module,TargetMethod: When hooked method is called
    
    TargetMethod->>XposedBridge: handleHookedMethod()
    XposedBridge->>Module: beforeHookedMethod()
    alt not returnEarly
        XposedBridge->>TargetMethod: invokeOriginalMethod()
        TargetMethod-->>XposedBridge: Original result
    end
    XposedBridge->>Module: afterHookedMethod()
    XposedBridge-->>TargetMethod: Modified result
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:179-247](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:305-392]()

### Key Hooking Methods

EdXposed provides several methods for hooking methods and constructors:

| Method | Description |
|--------|-------------|
| `XposedBridge.hookMethod()` | The core method to hook any method or constructor |
| `XposedBridge.hookAllMethods()` | Hook all methods with a specific name in a class |
| `XposedBridge.hookAllConstructors()` | Hook all constructors of a class |
| `XposedHelpers.findAndHookMethod()` | Find and hook a method in one step (most commonly used) |
| `XposedHelpers.findAndHookConstructor()` | Find and hook a constructor in one step |

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-303]()

## Module Lifecycle and Callbacks

Modules in EdXposed follow a specific lifecycle, with different callback interfaces serving different purposes.

```mermaid
flowchart TD
    A["Module APK Installation"] --> B["System Reboot"]
    B --> C["Zygote Process Start"]
    C --> D["Riru Inject Into Zygote"]
    D --> E["EdXposed Initialize"]
    E --> F["Load Modules from modules.list"]
    
    F --> G["Call initZygote() for Modules"]
    F --> H["Register Module Callbacks"]
    
    I["New App Process Launch"] --> J["Call handleLoadPackage()"]
    K["App Resource Init"] --> L["Call handleInitPackageResources()"]
    
    subgraph "IXposedHookZygoteInit"
        G
    end
    
    subgraph "IXposedHookLoadPackage"
        J
    end
    
    subgraph "IXposedHookInitPackageResources"
        L
    end
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

### Callback Interfaces

EdXposed provides three main interfaces that modules can implement to hook into different phases of app execution:

| Interface | Method | Purpose |
|-----------|--------|---------|
| `IXposedHookZygoteInit` | `initZygote(StartupParam)` | Called when Zygote initializes. Use to apply system-wide hooks. |
| `IXposedHookLoadPackage` | `handleLoadPackage(LoadPackageParam)` | Called when a package is loaded. Use for app-specific hooks. |
| `IXposedHookInitPackageResources` | `handleInitPackageResources(InitPackageResourcesParam)` | Called when a package's resources are initialized. Use for modifying app resources. |

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:465-493]()

## Hook Implementation

The `XC_MethodHook` class is the central component for implementing hooks. When creating a hook, you extend this class and override either or both of these methods:

- `beforeHookedMethod`: Called before the original method execution
- `afterHookedMethod`: Called after the original method execution

Both methods receive a `MethodHookParam` object that provides access to:

- The original method (`param.method`)
- The target object (`param.thisObject`) for non-static methods
- The method arguments (`param.args`)
- The method result, which can be set using `param.setResult()`
- Exception handling with `param.setThrowable()` and `param.getThrowable()`
- Early return control using `param.returnEarly = true`

Here's how the `MethodHookParam` is used in the hooking process:

```mermaid
classDiagram
    class MethodHookParam {
        +Member method
        +Object thisObject
        +Object[] args
        -Object result
        -Throwable throwable
        +boolean returnEarly
        +setResult(Object): void
        +getResult(): Object
        +setThrowable(Throwable): void
        +getThrowable(): Throwable
        +hasThrowable(): boolean
    }
    
    class XC_MethodHook {
        +beforeHookedMethod(MethodHookParam): void
        +afterHookedMethod(MethodHookParam): void
        +class Unhook
    }
    
    class Unhook {
        +unhook(): void
        +getHookedMethod(): Member
    }
    
    XC_MethodHook --> MethodHookParam: uses
    XC_MethodHook --> Unhook: creates
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:305-392]()

## Module Loading System

EdXposed loads modules at boot time from the list in the module configuration. Each module contains an `assets/xposed_init` file that lists the entry point classes.

```mermaid
flowchart TD
    A["loadModules()"] --> B["Read modules.list"]
    B --> C["For Each Module APK"]
    C --> D["Create PathClassLoader for APK"]
    D --> E["Load assets/xposed_init"]
    E --> F["For Each Class Listed"]
    F --> G{"Implements\nIXposedMod?"}
    G -->|Yes| H["Instantiate Class"]
    G -->|No| F
    
    H --> I{"Implements\nIXposedHookZygoteInit?"}
    I -->|Yes| J["Register Zygote Hook"]
    
    H --> K{"Implements\nIXposedHookLoadPackage?"}
    K -->|Yes| L["Register Package Hook"]
    
    H --> M{"Implements\nIXposedHookInitPackageResources?"}
    M -->|Yes| N["Register Resources Hook"]
    
    J --> O["Call initZygote()\nif callInitZygote=true"]
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-515]()

## Utility Functions

EdXposed provides various utility methods to make module development easier:

### Logging Methods

```java
XposedBridge.log("Message to log");
XposedBridge.log(throwable);  // For logging exceptions
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177]()

### XposedHelpers

A collection of helper methods for common tasks:

- Finding classes: `findClass`, `findClassIfExists`
- Accessing object fields: `getObjectField`, `getBooleanField`, `setObjectField`
- Calling methods: `callMethod`, `callStaticMethod`
- Finding and hooking in one step: `findAndHookMethod`, `findAndHookConstructor`

### Invoking Original Methods

When you need to call the original method implementation from your hook:

```java
Object result = XposedBridge.invokeOriginalMethod(method, thisObject, args);
```

This is useful in cases where you need to perform additional processing on the original method's result.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:500-523]()

## Resource Hooking

EdXposed includes support for modifying Android resources through the `XResources` class. This allows modules to change values, drawables, layouts, and other resources at runtime.

Resource hooking is implemented by replacing Android's `Resources` class with a custom implementation that allows hooking into resource loading. This is managed through the `IXposedHookInitPackageResources` interface.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:99-278]()

## API Versioning

EdXposed maintains compatibility with the original Xposed API version numbering:

```java
int apiVersion = XposedBridge.getXposedVersion();
```

This allows modules to check for API compatibility and adapt their behavior accordingly.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:148-150]()

The EdXposed API, while built on the same principles as the original Xposed Framework, incorporates optimizations and enhancements specific to newer Android versions, all while maintaining backwards compatibility with existing Xposed modules.

---

# Page: Hooking Methods

# Hooking Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



## Purpose and Scope

This document explains how to hook methods in the EdXposed framework, allowing module developers to modify the behavior of existing methods in Android applications. For information about the overall API design, see [API Overview](#5.1), or for information about the internal hooking implementations, see [Hooking Mechanisms](#4).

## Introduction to Method Hooking

Method hooking is the core functionality of the EdXposed framework. It allows you to intercept method calls, execute your own code before and/or after the original method, and even modify the parameters and return values.

```mermaid
flowchart TB
    subgraph "Module Code"
        ModuleClass["Module Class"]
        HookCallback["XC_MethodHook Callback"]
    end
    
    subgraph "Xposed API"
        findAndHookMethod["XposedHelpers.findAndHookMethod()"]
        hookMethod["XposedBridge.hookMethod()"]
    end
    
    subgraph "EdXposed Framework"
        HookRegistry["sHookedMethodCallbacks Map"]
        HookProvider["HookProvider Implementation"]
        MethodHook["Native/Runtime Method Hook"]
    end
    
    ModuleClass --> findAndHookMethod
    findAndHookMethod --> hookMethod
    hookMethod --> HookRegistry
    hookMethod --> HookProvider
    HookProvider --> MethodHook
    HookCallback --> HookRegistry
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:282-303]()

## Core Hooking Methods

EdXposed provides several methods to hook into the execution of target methods.

### Direct Method Hooking

```mermaid
classDiagram
    class XposedBridge {
        +static hookMethod(Member, XC_MethodHook)
        +static hookAllMethods(Class<?>, String, XC_MethodHook)
        +static hookAllConstructors(Class<?>, XC_MethodHook)
        +static invokeOriginalMethod(Member, Object, Object[])
    }
    
    class XposedHelpers {
        +static findAndHookMethod(Class<?>, String, Object...)
        +static findAndHookMethod(String, ClassLoader, String, Object...)
        +static findAndHookConstructor(Class<?>, Object...)
        +static findAndHookConstructor(String, ClassLoader, Object...)
    }
    
    XposedHelpers --> XposedBridge : uses
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:282-303]()

#### hookMethod

The most fundamental method for hooking is `XposedBridge.hookMethod()`, which takes a Member (Method or Constructor) and an XC_MethodHook callback:

```
XC_MethodHook.Unhook hookMethod(Member hookMethod, XC_MethodHook callback)
```

This method registers your callback to be executed when the specified method is called. It returns an Unhook object that can be used to remove the hook later.

Key constraints when using `hookMethod`:
- Only methods and constructors can be hooked (not fields)
- Interface methods cannot be hooked
- Abstract methods cannot be hooked

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248]()

#### hookAllMethods and hookAllConstructors

For hooking multiple methods at once, EdXposed provides:

```
Set<XC_MethodHook.Unhook> hookAllMethods(Class<?> hookClass, String methodName, XC_MethodHook callback)
Set<XC_MethodHook.Unhook> hookAllConstructors(Class<?> hookClass, XC_MethodHook callback)
```

- `hookAllMethods`: Hooks all methods with the specified name in the given class
- `hookAllConstructors`: Hooks all constructors in the given class

Both methods return a Set of Unhook objects for later removal if needed.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:282-288](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:297-303]()

### Helper Methods

XposedHelpers provides convenient methods that combine finding a method and hooking it:

- `findAndHookMethod(Class<?> clazz, String methodName, Object... parameterTypesAndCallback)`
- `findAndHookMethod(String className, ClassLoader classLoader, String methodName, Object... parameterTypesAndCallback)`
- `findAndHookConstructor(Class<?> clazz, Object... parameterTypesAndCallback)`
- `findAndHookConstructor(String className, ClassLoader classLoader, Object... parameterTypesAndCallback)`

The last argument should always be an instance of XC_MethodHook.

## Hook Callbacks

The `XC_MethodHook` class provides the callback mechanism for hooked methods.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant XB as "XposedBridge"
    participant Hook as "XC_MethodHook"
    participant Original as "Original Method"
    
    App->>XB: Method call
    XB->>Hook: beforeHookedMethod()
    Note over Hook: Can modify parameters
    Note over Hook: Can return early
    
    alt Not returning early
        XB->>Original: Call original method
        Original-->>XB: Return result
    end
    
    XB->>Hook: afterHookedMethod()
    Note over Hook: Can modify result
    Hook-->>XB: Final result
    XB-->>App: Return to caller
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:308-392]()

### MethodHookParam

The `MethodHookParam` class is passed to your callback methods and contains information about the method being hooked:

| Field/Method | Description |
|--------------|-------------|
| `method` | The hooked method or constructor |
| `thisObject` | The object instance on which the method was called (null for static methods) |
| `args` | The arguments passed to the method |
| `getResult()` | Get the current result value |
| `setResult(Object)` | Set a custom result value |
| `getThrowable()` | Get any exception that was thrown |
| `setThrowable(Throwable)` | Set a custom exception to be thrown |
| `returnEarly` | If set to true, prevents the original method from being called |

### beforeHookedMethod

This method is called before the original method executes:

```java
protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
    // Your code here
}
```

In this method, you can:
- Inspect or modify the parameters using `param.args`
- Prevent the original method from running by setting `param.returnEarly = true`
- Set a custom return value using `param.setResult(Object)`
- Throw an exception instead using `param.setThrowable(Throwable)`

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:337-356]()

### afterHookedMethod

This method is called after the original method executes:

```java
protected void afterHookedMethod(MethodHookParam param) throws Throwable {
    // Your code here
}
```

In this method, you can:
- Inspect the original method's result using `param.getResult()`
- Modify the result using `param.setResult(Object)`
- Check if the original method threw an exception with `param.hasThrowable()`
- Get the exception with `param.getThrowable()`
- Replace the exception with `param.setThrowable(Throwable)`

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:369-385]()

## Execution Order of Multiple Hooks

When multiple hooks target the same method, they execute in priority order:

```mermaid
flowchart LR
    subgraph "Hook Execution Flow"
        direction LR
        Hook1_Before["Hook1.before()"]
        Hook2_Before["Hook2.before()"] 
        Hook3_Before["Hook3.before()"]
        Original["Original Method"]
        Hook3_After["Hook3.after()"]
        Hook2_After["Hook2.after()"]
        Hook1_After["Hook1.after()"]
        
        Hook1_Before-->Hook2_Before-->Hook3_Before-->Original
        Original-->Hook3_After-->Hook2_After-->Hook1_After
    end
```

Note: The `after` callbacks are executed in reverse order compared to the `before` callbacks.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:337-392]()

## Using the Original Method

Sometimes you need to call the original method from your hook:

```java
Object invokeOriginalMethod(Member method, Object thisObject, Object[] args)
```

This allows you to call the original unmodified method. However, it's generally recommended to avoid this approach as it creates overhead and bypasses other hooks.

As a better approach, use the standard hook pattern and only set `param.returnEarly = true` when you need to skip the original method.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:500-523]()

## Example: Hooking a Method

Here's a complete example of hooking a method:

```java
findAndHookMethod("android.app.Activity", null, "onCreate", 
    Bundle.class, new XC_MethodHook() {
    
    @Override
    protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
        Activity activity = (Activity) param.thisObject;
        Bundle savedInstanceState = (Bundle) param.args[0];
        Log.d("MyModule", "Activity is being created: " + activity.getClass().getName());
    }
    
    @Override
    protected void afterHookedMethod(MethodHookParam param) throws Throwable {
        Activity activity = (Activity) param.thisObject;
        Log.d("MyModule", "Activity created: " + activity.getClass().getName());
    }
});
```

## Best Practices

1. **Use XposedHelpers methods** - They simplify finding and hooking methods.

2. **Handle exceptions** - Wrap your code in try-catch blocks to prevent crashes.

3. **Don't overuse invokeOriginalMethod** - It's more efficient to use the standard hook pattern.

4. **Be aware of hook priority** - Set appropriate priorities if you need certain hooks to run before others.

5. **Be careful with early returns** - When you set `returnEarly = true`, you prevent other hooks from running properly.

6. **Cleanup hooks when no longer needed** - Use the `Unhook.unhook()` method to remove hooks.

## Avoiding Common Pitfalls

1. **Hooking early in the process lifecycle** - Ensure your hooks are registered at the appropriate time.

2. **Avoid infinite recursion** - Be careful when hooking methods that your hook itself calls.

3. **Performance impact** - Be mindful that each hook adds overhead to method execution.

4. **Compatibility issues** - Methods may change across Android versions, so check the API level.

5. **Multiple hooks on the same method** - Be aware of hook priority and how multiple hooks interact.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:308-392]()

---

# Page: Using Shared Preferences

# Using Shared Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java)
- [xposed-bridge/build.gradle](xposed-bridge/build.gradle)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java](xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java)
- [xposed-bridge/src/main/java/pxb/android/ResConst.java](xposed-bridge/src/main/java/pxb/android/ResConst.java)
- [xposed-bridge/src/main/java/pxb/android/StringItem.java](xposed-bridge/src/main/java/pxb/android/StringItem.java)
- [xposed-bridge/src/main/java/pxb/android/StringItems.java](xposed-bridge/src/main/java/pxb/android/StringItems.java)

</details>



This document explains how to use the XSharedPreferences API in EdXposed modules to store and retrieve configuration settings across application boundaries. For general information about hooking methods, see [Hooking Methods](#5.2).

## Overview

XSharedPreferences allows Xposed modules to read their preference files even when running in the context of a different application. Since Android's security model prevents direct access to another application's preferences, EdXposed provides this special implementation to bridge this gap.

```mermaid
graph TD
    subgraph "Module Development Workflow"
        ModuleApp["Module App Process"]
        ModulePrefs["Module's SharedPreferences"]
        ModuleApp -->|"writes to"| ModulePrefs
        
        subgraph "Target App Process"
            XSharedPrefsObj["XSharedPreferences"]
            ModuleCode["Module Code"]
            TargetApp["Target App"]
            
            ModuleCode -->|"reads via"| XSharedPrefsObj
            XSharedPrefsObj -.->|"reads"| ModulePrefs
            ModuleCode -->|"hooks into"| TargetApp
        end
    end
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:35-40]()

## Basic Usage

To use XSharedPreferences in your module:

1. Create SharedPreferences in your module's UI using standard Android methods
2. Make your preferences world-readable
3. Initialize XSharedPreferences in your module's hook code
4. Read values as needed

### Creating an XSharedPreferences Instance

There are three constructors available:

```mermaid
classDiagram
    class XSharedPreferences {
        +XSharedPreferences(File prefFile)
        +XSharedPreferences(String packageName)
        +XSharedPreferences(String packageName, String prefFileName)
        +reload()
        +makeWorldReadable()
        +getBoolean(String key, boolean defValue)
        +getString(String key, String defValue)
        +getInt(String key, int defValue)
        +getLong(String key, long defValue)
        +getFloat(String key, float defValue)
        +getStringSet(String key, Set~String~ defValues)
        +contains(String key)
        +getAll()
    }
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:114-170]()

#### Example Usage

```java
// In your module's hook method
XSharedPreferences prefs = new XSharedPreferences("your.module.package");

// Or for a specific preferences file
XSharedPreferences prefs = new XSharedPreferences("your.module.package", "custom_prefs");

// Read values
boolean enableFeature = prefs.getBoolean("enable_feature", false);
String userName = prefs.getString("user_name", "");
```

## Making Preferences Accessible

For XSharedPreferences to work correctly, your module's preferences must be readable from other processes.

### For Modern Modules

Add the `xposedsharedprefs` metadata tag to your module's AndroidManifest.xml:

```xml
<application ...>
    <meta-data android:name="xposedsharedprefs" android:value="true" />
    ...
</application>
```

This will automatically store preferences in EdXposed's dedicated location, making them accessible to your module code running in any app.

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:64-80]()

### For Legacy Modules

For older modules, you must:

1. Create preferences with `MODE_WORLD_READABLE`
2. Optionally use `makeWorldReadable()` method

```java
// In your module's UI
SharedPreferences prefs = getContext().getSharedPreferences(
    "my_prefs", Context.MODE_WORLD_READABLE);

// In your module's hook code
XSharedPreferences prefs = new XSharedPreferences("your.module.package");
prefs.makeWorldReadable(); // Attempt to make the file readable if needed
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:257-278]()

## Preference Storage Locations

Preferences are stored in different locations depending on the module configuration:

| Module Type | Storage Location |
|-------------|------------------|
| Modern module with `xposedsharedprefs` | `XposedInit.prefsBasePath/packageName/prefFileName.xml` |
| Legacy module | `/data/data/packageName/shared_prefs/prefFileName.xml` |

This distinction is determined during initialization:

```mermaid
flowchart TD
    Start["XSharedPreferences Constructor"] --> CheckModule["Check if module uses new system"]
    CheckModule -->|"xposedminversion > 92 or xposedsharedprefs"| NewLocation["Use EdXposed dedicated location"]
    CheckModule -->|"Legacy module"| LegacyLocation["Use standard app shared_prefs directory"]
    NewLocation --> CreateInstance["Create XSharedPreferences instance"]
    LegacyLocation --> CreateInstance
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:137-167]()

## Migrating Preferences

For existing modules transitioning to the new preference system, EdXposed provides an automatic migration feature:

1. Add both `xposedsharedprefs` and `xposedmigrateprefs` metadata tags to your AndroidManifest.xml
2. EdXposed will automatically move existing preferences to the new location
3. It creates symlinks in the original location to maintain compatibility

Sources: [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:97-124]()

## Reloading Preferences

Since XSharedPreferences reads preferences from files directly, changes made in the module's UI won't be reflected automatically. Use the `reload()` method to refresh the data:

```java
// Check if preferences have changed and reload if necessary
if (prefs.hasFileChanged()) {
    prefs.reload();
}

// Or directly reload
prefs.reload();
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:353-356]()

## Change Notifications

XSharedPreferences provides support for preference change notifications through the standard Android interface:

```java
prefs.registerOnSharedPreferenceChangeListener(new OnSharedPreferenceChangeListener() {
    @Override
    public void onSharedPreferenceChanged(SharedPreferences sharedPreferences, String key) {
        // Handle preference change
        // Note: key will always be null since individual change detection isn't possible
    }
});
```

Internally, this uses a file watcher to monitor changes to the preference file:

```mermaid
flowchart TD
    Register["registerOnSharedPreferenceChangeListener()"] --> SetupWatcher["Setup file watcher if needed"]
    SetupWatcher --> WatcherDaemon["WatcherDaemon thread"] 
    WatcherDaemon -->|"Monitors file changes"| DetectChange["Detect file changes"]
    DetectChange -->|"File changed"| NotifyListeners["Notify registered listeners"]
    NotifyListeners --> Callback["onSharedPreferenceChanged callback"]
```

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:498-507](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:56-107]()

## Limitations and Performance Considerations

1. **Read-Only Access**: XSharedPreferences is read-only. Attempting to call `edit()` will throw an `UnsupportedOperationException`.

2. **Performance Impact**: Reading preferences with XSharedPreferences, especially on devices with enforcing SELinux, can be expensive.

3. **Best Practices**:
   - Cache the XSharedPreferences instance
   - Cache frequently used values
   - Limit calls to `reload()`
   - Consider using an update timestamp in your preferences to optimize reload decisions

4. **SELinux Considerations**: On devices with enforcing SELinux, direct file access may be restricted. EdXposed uses special mechanisms to handle this.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:484-488](), [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:351-352]()

## Internal Implementation Details

XSharedPreferences works by:

1. Locating the appropriate preference XML file
2. Reading and parsing the XML content
3. Caching the content in memory
4. Providing methods to access the cached values
5. Optionally monitoring the file for changes

For newer modules using the `xposedsharedprefs` feature, EdXposed:
1. Hooks Android's `ContextImpl.checkMode()` to allow world-readable access
2. Hooks `ContextImpl.getPreferencesDir()` to redirect to EdXposed's dedicated location
3. Provides file system watching capabilities to detect changes

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:303-345](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:87-124]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [appveyor.yml](appveyor.yml)
- [build.gradle](build.gradle)
- [edxp-common/build.gradle](edxp-common/build.gradle)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java)
- [edxp-core/build.gradle](edxp-core/build.gradle)
- [edxp-sandhook/build.gradle](edxp-sandhook/build.gradle)
- [edxp-yahfa/build.gradle](edxp-yahfa/build.gradle)
- [gradle.properties](gradle.properties)
- [xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java)

</details>



This document provides a comprehensive guide to building EdXposed from source code. It covers the prerequisites, build system structure, and build processes for the various variants of EdXposed. For information about installing the pre-built versions, see [Installation and Setup](#2).

## Prerequisites

Before you begin building EdXposed from source, ensure you have the following software installed:

| Requirement | Version/Details |
|-------------|----------------|
| Java JDK | 1.8 |
| Android SDK | compileSdkVersion 30 |
| Android NDK | 22.0.7026061 |
| Gradle | 4.1.2 or compatible |
| Git | For cloning repository with submodules |

Sources: [gradle.properties:1-6](), [.github/workflows/android.yml:14-19](), [build.gradle:10]()

## Getting the Source Code

To get the EdXposed source code:

```bash
git clone https://github.com/ElderDrivers/EdXposed.git
cd EdXposed
git submodule update --init --recursive
```

The last command is crucial as EdXposed relies on several submodules that need to be initialized.

Sources: [.github/workflows/android.yml:11-13](), [appveyor.yml:7-8]()

## Build System Structure

### Module Organization

EdXposed is composed of several modules, each responsible for different aspects of the framework:

```mermaid
graph TD
    subgraph "Main Modules"
        A["edxp-core"] --> B["edxp-common"]
        A --> C["edxp-yahfa"]
        A --> D["edxp-sandhook"]
        A --> E["edxp-service"]
    end
    
    subgraph "Supporting Libraries"
        F["dexmaker"]
        G["dalvikdx"]
        H["xposed-bridge"]
        I["hiddenapi-stubs"]
        J["sandhook-hooklib"]
    end
    
    B --> H
    C --> B
    C --> F
    D --> B
    D --> J
    D --> F
    J --> I
    B --> I
```

Sources: [edxp-yahfa/build.gradle:28-33](), [edxp-sandhook/build.gradle:28-33](), [edxp-common/build.gradle:29-34](), [build.gradle:32-44]()

### Build Variants

EdXposed supports two main hooking implementations:

1. **YAHFA** (Yet Another Hook Framework for Android) - Default implementation
2. **SandHook** - Alternative hooking implementation 

When building from source, both variants are generated by default.

Sources: [edxp-core/build.gradle:107-109]()

## Building EdXposed

### Basic Build Commands

To build EdXposed from source, use one of the following commands from the root directory of the project:

For a release build:
```bash
./gradlew :edxp-core:zipRelease
```

For a debug build:
```bash
./gradlew :edxp-core:zipDebug
```

On Windows, use `gradlew.bat` instead of `./gradlew`.

Sources: [appveyor.yml:20-22](), [.github/workflows/android.yml:23]()

### Build Output

After a successful build, the output ZIP files will be generated in the `edxp-core/release/` directory. These ZIP files are flashable Magisk modules that contain both YAHFA and SandHook variants.

Sources: [edxp-core/build.gradle:177-181](), [.github/workflows/android.yml:25-28]()

### Build Process Flow

```mermaid
flowchart TD
    A["Start Build Process"] --> B["Compile Java/Kotlin Code"]
    B --> C["Compile Native Code"]
    C --> D["Prepare Magisk Module Files"]
    D --> E1["Build YAHFA Variant"]
    D --> E2["Build SandHook Variant"]
    E1 --> F["Package into ZIP"]
    E2 --> F
    F --> G["Output: EdXposed-vX.X.X-XXXX-release.zip"]
```

Sources: [edxp-core/build.gradle:90-215]()

## Building Different Variants

Although both variants are built by default, you can focus on building a specific variant by understanding the build task dependencies.

### YAHFA Build Process

```mermaid
graph TD
    A["edxp-core:zipRelease"] --> B["prepareMagiskFiles"]
    B --> C["prepareJars"]
    C --> D1["edxp-yahfa:copyDexRelease"]
    D1 --> E["Assemble YAHFA Variant"]
    E --> F["Package into ZIP"]
```

The YAHFA variant is the original hooking implementation in EdXposed.

Sources: [edxp-core/build.gradle:108](), [edxp-yahfa/build.gradle:60-71]()

### SandHook Build Process

```mermaid
graph TD
    A["edxp-core:zipRelease"] --> B["prepareMagiskFiles"]
    B --> C["prepareJars"]
    C --> D2["edxp-sandhook:copyDexRelease"]
    D2 --> E["Assemble SandHook Variant"] 
    E --> F["Package into ZIP"]
```

The SandHook variant provides an alternative hooking implementation that may work better on some devices.

Sources: [edxp-core/build.gradle:109](), [edxp-sandhook/build.gradle:62-79]()

## Testing Your Build

EdXposed provides Gradle tasks to push and install your built module to a connected device:

```bash
# Push the built ZIP to the device
./gradlew :edxp-core:pushRelease

# Flash the module using Magisk
./gradlew :edxp-core:flashRelease

# Flash and reboot the device
./gradlew :edxp-core:flashAndRebootRelease
```

These commands require ADB to be set up and working with your device.

Sources: [edxp-core/build.gradle:183-215]()

## Native Code Compilation

EdXposed includes native components that are compiled using CMake:

```mermaid
graph TD
    A["Native Code"] --> B["CMake Build System"]
    B --> C1["arm64-v8a library"]
    B --> C2["armeabi-v7a library"]
    B --> C3["x86 library"]
    B --> C4["x86_64 library"]
    C1 --> D["Magisk Module Structure"]
    C2 --> D
    C3 --> D
    C4 --> D
```

The native code is compiled for multiple architectures to ensure compatibility across different devices.

Sources: [edxp-core/build.gradle:50-86](), [edxp-core/build.gradle:147-165]()

## Continuous Integration

### GitHub Actions

EdXposed uses GitHub Actions for continuous integration:

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["GitHub Actions Workflow Triggered"]
    B --> C["Setup JDK 1.8"]
    C --> D["Install NDK"]
    D --> E["Build Release and Debug Variants"]
    E --> F["Prepare Artifacts"]
    F --> G["Upload Artifacts"]
```

The workflow builds both release and debug versions and makes them available as artifacts.

Sources: [.github/workflows/android.yml:1-38]()

### AppVeyor

AppVeyor is also used for CI/CD, particularly for Windows builds:

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["AppVeyor Build Triggered"]
    B --> C["Setup Android SDK/NDK"]
    C --> D["Build Release and Debug Variants"]
    D --> E["Upload Artifacts"]
```

AppVeyor automatically sets the version code and name based on the build number.

Sources: [appveyor.yml:1-50](), [build.gradle:17-30]()

## Version Management

The version code and name are managed in `build.gradle` and can be overridden by CI environment variables:

```gradle
def buildVersionName = 'v0.5.2.2'
def buildVersionCode = 233

if (System.env.APPVEYOR_BUILD_VERSION != null) {
    buildVersionName = "v${System.getenv('appveyor_build_version')}"
}

if (System.env.APPVEYOR_BUILD_NUMBER != null) {
    def parts = System.env.APPVEYOR_BUILD_NUMBER.split('-')
    buildVersionCode = Integer.valueOf(parts[0])
}
```

This ensures that each build has a unique version for tracking.

Sources: [build.gradle:17-30]()

## Building for Development and Debugging

When developing or debugging EdXposed, you may want to use the debug build variant:

```bash
./gradlew :edxp-core:zipDebug
```

The debug build includes additional debugging information and is less optimized, making it easier to troubleshoot issues.

Sources: [edxp-core/build.gradle:62-70](), [.github/workflows/android.yml:33-38]()

## Conclusion

This guide covers the essential aspects of building EdXposed from source. By following these instructions, you should be able to build both YAHFA and SandHook variants of EdXposed and flash them to your device via Magisk. For more information about using the built module, see [Installation and Setup](#2) and [Core Architecture](#3).

---

# Page: Build System Structure

# Build System Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [appveyor.yml](appveyor.yml)
- [build.gradle](build.gradle)
- [edxp-common/build.gradle](edxp-common/build.gradle)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java)
- [edxp-core/build.gradle](edxp-core/build.gradle)
- [edxp-sandhook/build.gradle](edxp-sandhook/build.gradle)
- [edxp-yahfa/build.gradle](edxp-yahfa/build.gradle)
- [gradle.properties](gradle.properties)
- [xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java)

</details>



This document details the Gradle build system structure and module organization of the EdXposed framework. It explains how the codebase is organized into modules, how the build system produces different variants, and the key build tasks used for development and release.

For information about building specific variants, see [Building Different Variants](#6.2).

## Module Organization

EdXposed uses a multi-module Gradle build system with specialized modules for different components of the framework.

```mermaid
graph TD
    subgraph "Core Modules"
        edxp_core["edxp-core (Main Module)"]
        edxp_common["edxp-common (Shared Code)"]
        edxp_yahfa["edxp-yahfa (YAHFA Variant)"]
        edxp_sandhook["edxp-sandhook (SandHook Variant)"]
    end
    
    subgraph "Supporting Libraries"
        xposed_bridge["xposed-bridge (API)"]
        dexmaker["dexmaker (Runtime Code Generation)"]
        dalvikdx["dalvikdx (Bytecode Manipulation)"]
        hiddenapi["hiddenapi-stubs (Hidden API Access)"]
        sandhook_lib["sandhook-hooklib"]
        sandhook_ann["sandhook-annotation"]
    end
    
    subgraph "Output Artifacts"
        magisk_module["Magisk Module ZIP"]
        service_dex["edxp-service.dex"]
        yahfa_dex["yahfa.dex"]
        sandhook_dex["sandhook.dex"]
    end
    
    edxp_core --> magisk_module
    edxp_common --> edxp_yahfa
    edxp_common --> edxp_sandhook
    xposed_bridge --> edxp_common
    hiddenapi --> edxp_common
    hiddenapi --> edxp_yahfa
    hiddenapi --> edxp_sandhook
    dexmaker --> edxp_yahfa
    dexmaker --> edxp_sandhook
    sandhook_lib --> edxp_sandhook
    edxp_yahfa --> yahfa_dex
    edxp_sandhook --> sandhook_dex
    
    yahfa_dex --> magisk_module
    sandhook_dex --> magisk_module
    service_dex --> magisk_module
```

**Diagram: Module Dependency Structure**

Sources: [build.gradle](), [edxp-core/build.gradle:30-38](), [edxp-common/build.gradle:29-34](), [edxp-yahfa/build.gradle:28-33](), [edxp-sandhook/build.gradle:28-33]()

### Key Modules

| Module | Purpose |
|--------|---------|
| `edxp-core` | Main module that builds the native components and assembles the final Magisk module |
| `edxp-common` | Shared Java code used by both hooking implementation variants |
| `edxp-yahfa` | Implementation of EdXposed using the YAHFA hooking method |
| `edxp-sandhook` | Implementation of EdXposed using the SandHook hooking method |
| `xposed-bridge` | Implementation of the Xposed Bridge API |
| `dexmaker` | Dynamic class generation utility |
| `dalvikdx` | Dalvik bytecode manipulation utility |
| `hiddenapi-stubs` | Stubs for accessing hidden Android APIs |
| `sandhook-hooklib` | SandHook hooking library implementation |
| `sandhook-annotation` | Annotations for SandHook |

Sources: [settings.gradle](), [appveyor.yml:33-45]()

## Build Process

The EdXposed build system compiles both Java and native C/C++ code, packages them into an appropriate directory structure, and creates a Magisk module zip file for installation.

```mermaid
flowchart TD
    subgraph "Build Initialization"
        start["gradle zipRelease/zipDebug"]
        props["Load Properties (gradle.properties)"]
        version["Set Version Information"]
    end
    
    subgraph "Compilation"
        java_compile["Compile Java Code"]
        native_compile["Compile Native Libraries (C/C++)"]
        dex["Generate DEX Files"]
    end
    
    subgraph "Module Assembly"
        prepare_jars["prepareJars Task"]
        prepare_magisk["prepareMagiskFiles Task"] 
        copy_libs["Copy Native Libraries"]
        create_module_prop["Create module.prop"]
        calc_sha["Calculate SHA-256 Checksums"]
    end
    
    subgraph "Packaging"
        zip_task["zip Task"]
        release_artifact["Final ZIP Artifact"]
    end
    
    start --> props --> version
    version --> java_compile
    version --> native_compile
    java_compile --> dex
    native_compile --> prepare_magisk
    dex --> prepare_jars
    prepare_jars --> prepare_magisk
    prepare_magisk --> copy_libs
    copy_libs --> create_module_prop
    create_module_prop --> calc_sha
    calc_sha --> zip_task
    zip_task --> release_artifact
```

**Diagram: EdXposed Build Process Flow**

Sources: [edxp-core/build.gradle:90-216](), [.github/workflows/android.yml:22-28]()

### Key Build Tasks

The build system defines several important tasks for development and release:

| Task | Purpose |
|------|---------|
| `zipRelease` / `zipDebug` | Main build tasks that produce the final installable ZIP in release/debug configuration |
| `prepareJars${Variant}` | Prepares the JAR files for a specific build variant |
| `prepareMagiskFiles${Variant}` | Prepares the Magisk module structure for packaging |
| `push${Variant}` | Pushes the built module to a connected device |
| `flash${Variant}` | Installs the module on a connected device using Magisk |
| `flashAndReboot${Variant}` | Installs the module and reboots the device |

Sources: [edxp-core/build.gradle:103-215]()

## Output Structure

The build system produces a Magisk module with a specific directory structure that conforms to the Magisk module format.

```mermaid
graph TD
    subgraph "Magisk Module ZIP"
        root["/ (Root)"]
        meta["META-INF/"]
        system["system/"]
        system_x86["system_x86/"]
        util["util_functions.sh"]
        module_prop["module.prop"]
    end
    
    subgraph "Core Components"
        framework["system/framework/"]
        lib["system/lib/"]
        lib64["system/lib64/"]
        x86_lib["system_x86/lib/"]
        x86_lib64["system_x86/lib64/"]
    end
    
    subgraph "Framework Files"
        edxp_service["edxp-service.dex"]
        yahfa_dex["yahfa.dex"]
        sandhook_dex["sandhook.dex"]
        dexmaker_dex["dexmaker.dex"]
        dalvik_dex["dalvikdx.dex"]
    end
    
    subgraph "Native Libraries"
        riru_edxp_arm["libriru_edxp.so (arm)"]
        riru_edxp_arm64["libriru_edxp.so (arm64)"]
        riru_edxp_x86["libriru_edxp.so (x86)"]
        riru_edxp_x86_64["libriru_edxp.so (x86_64)"]
    end
    
    root --> meta
    root --> system
    root --> system_x86
    root --> util
    root --> module_prop
    
    system --> framework
    system --> lib
    system --> lib64
    
    system_x86 --> x86_lib
    system_x86 --> x86_lib64
    
    framework --> edxp_service
    framework --> yahfa_dex
    framework --> sandhook_dex
    framework --> dexmaker_dex
    framework --> dalvik_dex
    
    lib --> riru_edxp_arm
    lib64 --> riru_edxp_arm64
    x86_lib --> riru_edxp_x86
    x86_lib64 --> riru_edxp_x86_64
```

**Diagram: Magisk Module Structure**

Sources: [edxp-core/build.gradle:18-19](), [edxp-core/build.gradle:125-172](), [build.gradle:35-43]()

## Build Variants

EdXposed supports multiple build variants through its build system configuration.

### Implementation Variants

EdXposed has two primary implementation variants:

1. **YAHFA** - Uses the "Yet Another Hook Framework for Android" method
2. **SandHook** - Uses the SandHook implementation for method hooking

Both variants share the same core functionality but use different hooking mechanisms under the hood.

Sources: [edxp-yahfa/build.gradle](), [edxp-sandhook/build.gradle]()

### Build Types

Like standard Android projects, EdXposed supports two build types:

1. **Debug** - Includes additional debugging information and less optimization
2. **Release** - Optimized and minified for release

Sources: [edxp-core/build.gradle:62-81](), [edxp-yahfa/build.gradle:18-23](), [edxp-sandhook/build.gradle:18-23]()

## Native Code Build Configuration

EdXposed includes native C/C++ code built using CMake. The build system configures specific flags and optimizations for this native code.

```mermaid
graph TD
    subgraph "Native Build Configuration"
        cmake["CMake Build System"]
        android_cmake["Android CMake Plugin"]
        compile_flags["Compiler Flags and Options"]
    end
    
    subgraph "Target ABIs"
        arm64["arm64-v8a"]
        arm["armeabi-v7a"]
        x86["x86"]
        x86_64["x86_64"]
    end
    
    subgraph "Build Types"
        debug_native["Debug Build"]
        release_native["Release Build"]
    end
    
    android_cmake --> cmake
    cmake --> compile_flags
    compile_flags --> arm64
    compile_flags --> arm
    compile_flags --> x86
    compile_flags --> x86_64
    
    compile_flags --> debug_native
    compile_flags --> release_native
    
    debug_native --> |"-O0"| optimization_none["No Optimization"]
    release_native --> |"-O2 -s"| optimization_size["Size Optimization"]
    release_native --> |"-fvisibility=hidden"| symbol_hiding["Symbol Hiding"]
```

**Diagram: Native Build Configuration**

Sources: [edxp-core/build.gradle:50-86]()

## Continuous Integration

The project uses both GitHub Actions and AppVeyor for continuous integration. These systems automatically build the project when changes are pushed to the repository.

### GitHub Actions Configuration

The GitHub Actions workflow:
1. Checks out the repository with submodules
2. Sets up the Java development environment
3. Installs the required Android NDK
4. Builds both release and debug variants
5. Uploads artifacts

Sources: [.github/workflows/android.yml]()

### AppVeyor Configuration

The AppVeyor configuration:
1. Sets up the Android SDK environment
2. Builds release and debug variants
3. Manages version numbers based on build number
4. Uploads artifacts for releases

Sources: [appveyor.yml]()

## Global Properties

The build system uses several global properties defined in `gradle.properties` and the root `build.gradle` file:

| Property | Purpose |
|----------|---------|
| `androidCompileSdkVersion` | Android SDK version to compile against |
| `androidMinSdkVersion` | Minimum supported Android version (API 26, Android 8.0) |
| `androidTargetSdkVersion` | Target Android SDK version |
| `androidCompileNdkVersion` | NDK version used for native code compilation |
| `versionName` | Current version name (e.g., "v0.5.2.2") |
| `versionCode` | Current version code (numeric) |
| `templateRootPath` | Path to template files for the Magisk module structure |

Sources: [gradle.properties](), [build.gradle:16-44]()

## Development Workflow

The build system supports a streamlined development workflow for testing changes:

1. Build the module using `gradlew :edxp-core:zipRelease` or `gradlew :edxp-core:zipDebug`
2. Push the ZIP to a device using `gradlew :edxp-core:pushRelease`
3. Install via Magisk using `gradlew :edxp-core:flashRelease`
4. Optionally reboot automatically using `gradlew :edxp-core:flashAndRebootRelease`

This makes testing changes to the framework more efficient during development.

Sources: [edxp-core/build.gradle:183-215]()

---

# Page: Building Different Variants

# Building Different Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [appveyor.yml](appveyor.yml)
- [build.gradle](build.gradle)
- [edxp-common/build.gradle](edxp-common/build.gradle)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java)
- [edxp-core/build.gradle](edxp-core/build.gradle)
- [edxp-sandhook/build.gradle](edxp-sandhook/build.gradle)
- [edxp-yahfa/build.gradle](edxp-yahfa/build.gradle)
- [gradle.properties](gradle.properties)
- [xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java)

</details>



This page explains how to build EdXposed from source code, specifically focusing on the different variants supported by the framework. EdXposed incorporates two distinct hooking implementation variants (YAHFA and SandHook) within the same module, allowing users to select their preferred implementation after installation based on device compatibility and performance needs.

For general information about building the project, see [Build System Structure](#6.1). For information about the continuous integration pipeline, see [CI/CD Pipeline](#6.3).

## EdXposed Variants Overview

EdXposed includes two different hooking implementation variants packaged into each build:

| Variant | Description | Implementation Location |
|---------|-------------|-------------------------|
| **YAHFA** | Yet Another Hook Framework for Android | `edxp-yahfa` module |
| **SandHook** | SandHook hooking framework | `edxp-sandhook` module |

Both variants provide the same functionality but use different technical approaches to method hooking, offering varying compatibility with different Android versions and devices.

Sources: [edxp-yahfa/build.gradle](), [edxp-sandhook/build.gradle]()

## Build System Architecture

The EdXposed build system compiles both variants simultaneously and packages them together in a single Magisk module. This allows users to switch between implementations without reinstalling the module.

```mermaid
graph TD
    subgraph "Source Modules"
        Common["edxp-common<br>Shared Code"]
        YAHFA["edxp-yahfa<br>YAHFA Implementation"]
        SandHook["edxp-sandhook<br>SandHook Implementation"]
        Core["edxp-core<br>Native Libraries"]
        Service["edxp-service<br>Background Service"]
    end
    
    subgraph "Build Tasks"
        CompileJava["Java Compilation"]
        CompileNative["Native/C++ Compilation"]
        PrepareJars["prepareJars Task"]
        PrepareMagisk["prepareMagiskFiles Task"]
        ZipTask["zip Task"]
    end
    
    subgraph "Output Components"
        NativeLibs["libriru_edxp.so"]
        YAHFADex["yahfa.dex"]
        SandHookDex["sandhook.dex"]
        ServiceDex["edxposed.dex"]
    end
    
    subgraph "Final Output"
        MagiskModule["EdXposed-{version}-{build_type}.zip"]
    end
    
    Common --> CompileJava
    YAHFA --> CompileJava
    SandHook --> CompileJava
    Core --> CompileNative
    Service --> CompileJava
    
    CompileJava --> PrepareJars
    CompileNative --> PrepareMagisk
    PrepareJars --> PrepareMagisk
    
    PrepareMagisk --> ZipTask
    
    ZipTask --> MagiskModule
    
    NativeLibs -.-> MagiskModule
    YAHFADex -.-> MagiskModule
    SandHookDex -.-> MagiskModule
    ServiceDex -.-> MagiskModule
```

Sources: [edxp-core/build.gradle:96-216](), [edxp-yahfa/build.gradle:49-74](), [edxp-sandhook/build.gradle:50-81]()

## Building Process Flow

The following diagram illustrates the flow of the build process from source code to final Magisk module:

```mermaid
sequenceDiagram
    participant Developer
    participant Gradle as Gradle Build System
    participant YAHFA as YAHFA Module
    participant SandHook as SandHook Module
    participant Core as Core Module
    participant MagiskTemplate as Magisk Module Template
    
    Developer->>Gradle: ./gradlew :edxp-core:zipRelease
    
    Gradle->>YAHFA: Build YAHFA variant
    YAHFA-->>Gradle: Generate yahfa.dex
    
    Gradle->>SandHook: Build SandHook variant
    SandHook-->>Gradle: Generate sandhook.dex
    
    Gradle->>Core: Build native libraries
    Core-->>Gradle: Generate libriru_edxp.so
    
    Gradle->>MagiskTemplate: Prepare module template
    Gradle->>MagiskTemplate: Copy native libraries (all architectures)
    Gradle->>MagiskTemplate: Copy DEX files (both variants)
    Gradle->>MagiskTemplate: Generate module.prop
    
    Gradle->>Developer: Create ZIP file (EdXposed-{version}-release.zip)
```

Sources: [edxp-core/build.gradle:102-181](), [build.gradle:15-31]()

## Prerequisites

Before building EdXposed, ensure you have the following:

- JDK 8
- Android SDK with build tools
- Android NDK version 22.0.7026061 (as specified in gradle.properties)
- Git (for cloning the repository and submodules)

Sources: [gradle.properties:1-5](), [edxp-core/build.gradle:87]()

## Building From Command Line

### Step 1: Clone the Repository

```bash
git clone https://github.com/ElderDrivers/EdXposed.git
cd EdXposed
git submodule update --init --recursive
```

### Step 2: Build the Module

To build the release version (containing both YAHFA and SandHook variants):

```bash
./gradlew :edxp-core:zipRelease
```

To build the debug version (with additional logging):

```bash
./gradlew :edxp-core:zipDebug
```

To build both versions:

```bash
./gradlew :edxp-core:zipRelease :edxp-core:zipDebug
```

The output files will be located in the `edxp-core/release/` directory:
- `EdXposed-{version}-release.zip`
- `EdXposed-{version}-debug.zip`

Sources: [appveyor.yml:21-22](), [.github/workflows/android.yml:23](), [edxp-core/build.gradle:176-182]()

## Build Task Details

The build process involves several key Gradle tasks:

| Task | Description | Source |
|------|-------------|--------|
| `prepareJars` | Collects DEX files from all modules | [edxp-core/build.gradle:103-110]() |
| `prepareMagiskFiles` | Prepares the Magisk module structure | [edxp-core/build.gradle:112-174]() |
| `zip` | Creates the final ZIP file | [edxp-core/build.gradle:176-181]() |
| `copyDex` (in YAHFA) | Copies YAHFA DEX to module | [edxp-yahfa/build.gradle:60-71]() |
| `copyDex` (in SandHook) | Copies SandHook DEX to module | [edxp-sandhook/build.gradle:62-79]() |

### YAHFA Variant Build

The YAHFA variant is built through the `edxp-yahfa` module:
1. Java code is compiled
2. DEX is generated from compiled classes
3. `copyDex` task renames `classes.dex` to `yahfa.dex` and copies it to the module template

```bash
./gradlew :edxp-yahfa:assembleRelease
```

Sources: [edxp-yahfa/build.gradle:9-15](), [edxp-yahfa/build.gradle:60-71]()

### SandHook Variant Build

The SandHook variant is built through the `edxp-sandhook` module:
1. Java code is compiled
2. DEX is generated from compiled classes
3. `copyDex` task renames `classes.dex` to `sandhook.dex` and copies it to the module template
4. SandHook library files are also copied to the module template

```bash
./gradlew :edxp-sandhook:assembleRelease
```

Sources: [edxp-sandhook/build.gradle:9-15](), [edxp-sandhook/build.gradle:62-79]()

## Core Native Libraries Build

The core native components are built using CMake:

1. Native code is compiled for multiple architectures:
   - arm64-v8a (64-bit ARM)
   - armeabi-v7a (32-bit ARM)
   - x86 (32-bit x86)
   - x86_64 (64-bit x86)
2. The resulting libraries are copied to architecture-specific directories in the module template

Sources: [edxp-core/build.gradle:50-87](), [edxp-core/build.gradle:146-165]()

## Testing the Built Module

The build system includes tasks for testing the built module on a connected device:

### Pushing to Device

```bash
./gradlew :edxp-core:pushRelease
```

This copies the ZIP file to `/data/local/tmp/` on your device.

### Installing via Magisk

```bash
./gradlew :edxp-core:flashRelease
```

### Installing and Rebooting

```bash
./gradlew :edxp-core:flashAndRebootRelease
```

Sources: [edxp-core/build.gradle:183-215]()

## Build Configuration

The build configuration is defined across several files:

### Version Information

Version information is defined in the root `build.gradle`:

```groovy
def buildVersionName = 'v0.5.2.2'
def buildVersionCode = 233
```

These values can be overridden by CI environment variables.

Sources: [build.gradle:19-30](), [appveyor.yml:1]()

### Android SDK/NDK Configuration

Android SDK and NDK configuration is defined in `gradle.properties`:

```properties
androidCompileSdkVersion=30
androidMinSdkVersion=26
androidTargetSdkVersion=30
androidCompileNdkVersion=22.0.7026061
```

Sources: [gradle.properties:1-5]()

## Continuous Integration

EdXposed uses two CI systems for automated builds:

### AppVeyor

AppVeyor is configured to:
- Build both release and debug versions
- Create artifacts for the release builds

```bash
gradlew.bat :edxp-core:zipRelease
gradlew.bat :edxp-core:zipDebug
```

Sources: [appveyor.yml:21-22]()

### GitHub Actions

GitHub Actions is configured to:
- Build both release and debug versions
- Create artifacts for both release and debug builds

```bash
bash ./gradlew zipRelease zipDebug
```

Sources: [.github/workflows/android.yml:23-38]()

## Troubleshooting

If you encounter issues during the build process:

1. Make sure all submodules are initialized:
   ```bash
   git submodule update --init --recursive
   ```

2. Verify your NDK version matches the one in `gradle.properties`

3. For native build errors, check the CMake logs in:
   ```
   edxp-core/build/intermediates/cmake/
   ```

4. For Java compilation errors, ensure you're using JDK 8

Sources: [appveyor.yml:7-8](), [.github/workflows/android.yml:11-13]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [appveyor.yml](appveyor.yml)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/proxy/Router.java)
- [edxp-core/build.gradle](edxp-core/build.gradle)
- [xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/IXposedHookZygoteInit.java)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the EdXposed project. The pipeline automates the build, test, and deployment processes to ensure consistent and reliable releases. For information about the build system structure, see [Build System Structure](#6.1).

## CI/CD Overview

EdXposed employs a dual CI/CD system utilizing both GitHub Actions and AppVeyor to ensure cross-platform build compatibility. The pipeline automates the building of both release and debug variants of the framework.

```mermaid
flowchart TD
    subgraph "CI/CD Systems"
        GitHub["GitHub Actions"]
        AppVeyor["AppVeyor CI"]
    end

    subgraph "Build Process"
        checkout["Code Checkout"]
        setup["Environment Setup"]
        build["Build Process"]
        artifacts["Artifact Generation"]
    end

    subgraph "Deployment"
        release["Release Artifacts"]
        debug["Debug Artifacts"]
        publish["Publish to Repository"]
    end

    GitHub --> checkout
    AppVeyor --> checkout
    checkout --> setup
    setup --> build
    build --> artifacts
    artifacts --> release
    artifacts --> debug
    release --> publish
    debug --> publish
```

Sources: [.github/workflows/android.yml](), [appveyor.yml]()

## GitHub Actions Configuration

GitHub Actions serves as the primary CI/CD system for Linux-based builds. The workflow is configured to trigger on both push and pull request events and performs a complete build of the project, generating both release and debug artifacts.

### Workflow Steps

```mermaid
flowchart TD
    trigger["Trigger: Push or Pull Request"]
    checkout["Checkout with Submodules"]
    jdk["Setup JDK 1.8"]
    ndk["Install NDK"]
    version["Generate Version Code"]
    build["Build with Gradle"]
    prepare["Prepare Artifacts"]
    upload["Upload Artifacts"]

    trigger --> checkout
    checkout --> jdk
    jdk --> ndk
    ndk --> version
    version --> build
    build --> prepare
    prepare --> upload
```

Sources: [.github/workflows/android.yml:1-38]()

The GitHub Actions workflow:
1. Runs on an Ubuntu environment
2. Checks out the repository with all submodules
3. Sets up Java Development Kit 1.8
4. Installs Android NDK version 22.0.7026061
5. Calculates version code based on GitHub run number
6. Executes Gradle tasks to build both release and debug variants
7. Prepares and uploads build artifacts

### Artifact Management

The workflow generates and uploads two primary artifacts:
- EdXposed-release: Production-ready module
- EdXposed-debug: Debug version with additional logging

Sources: [.github/workflows/android.yml:24-38]()

## AppVeyor Configuration

AppVeyor CI provides Windows-based builds to ensure cross-platform compatibility. Similar to GitHub Actions, it builds both release and debug variants.

### Configuration Details

```mermaid
flowchart TD
    version["Set Version Format"]
    subgraph "Environment Setup"
        sdk["Set Android SDK Path"]
        checkout["Checkout with Submodules"]
        tools["Download SDK Tools"]
        licenses["Accept SDK Licenses"]
        platforms["Install Platform 28"]
        platformtools["Install Platform Tools"]
        buildtools["Install Build Tools 28.0.3"]
        cmake["Install CMake"]
        patcher["Install Patcher v4"]
        ndk["Install NDK 22.0.7026061"]
    end
    build["Run Gradle Build Tasks"]
    artifacts["Collect Artifacts"]

    version --> sdk
    sdk --> checkout
    checkout --> tools
    tools --> licenses
    licenses --> platforms
    platforms --> platformtools
    platformtools --> buildtools
    buildtools --> cmake
    cmake --> patcher
    patcher --> ndk
    ndk --> build
    build --> artifacts
```

Sources: [appveyor.yml:1-25]()

AppVeyor provides additional filtering to only trigger builds when relevant files change:

| Category | Files |
|----------|-------|
| Core Components | dalvikdx/, dexmaker/, edxp-common/, edxp-core/, edxp-sandhook/, edxp-service/, edxp-yahfa/ |
| Support Libraries | hiddenapi-stubs/, sandhook-annotation/, sandhook-hooklib/, xposed-bridge/ |
| Build Files | .gitmodules, appveyor.yml, build.gradle, gradle.properties, settings.gradle |

Sources: [appveyor.yml:32-49]()

## Build Process

The core build process is defined in the Gradle build files, particularly `edxp-core/build.gradle`, which contains tasks for preparing and building the module.

### Module Variant Building

```mermaid
flowchart TD
    subgraph "Build Configuration"
        androidLib["Android Library Plugin"]
        minAPI["Minimum SDK Version"]
        targetAPI["Target SDK Version"]
        abis["ABI Filters: arm64-v8a, armeabi-v7a, x86, x86_64"]
        riruAPI["Riru API Version Settings"]
    end

    subgraph "Build Tasks"
        prepareJars["prepareJars Task"]
        prepareMagisk["prepareMagiskFiles Task"] 
        zip["zip Task"]
        push["push Task"]
        flash["flash Task"]
        flashReboot["flashAndReboot Task"]
    end

    androidLib --> minAPI
    minAPI --> targetAPI
    targetAPI --> abis
    abis --> riruAPI
    riruAPI --> prepareJars
    prepareJars --> prepareMagisk
    prepareMagisk --> zip
    zip --> push
    push --> flash
    flash --> flashReboot
```

Sources: [edxp-core/build.gradle:6-88](), [edxp-core/build.gradle:103-215]()

### Build Tasks Execution Flow

The build process includes several key tasks:

1. **prepareJars**: Prepares JAR files from various modules (dexmaker, dalvikdx, edxp-service, edxp-yahfa, edxp-sandhook)
2. **prepareMagiskFiles**: Prepares Magisk module files including:
   - Generating module.prop with version information
   - Copying template files
   - Copying shared libraries for different architectures
   - Generating SHA-256 checksums
3. **zip**: Creates the final ZIP package for distribution
4. **push**: Pushes the ZIP file to a connected device
5. **flash**: Installs the module using Magisk
6. **flashAndReboot**: Flashes the module and reboots the device

Sources: [edxp-core/build.gradle:103-215]()

## Artifact Structure

The build process generates ZIP artifacts with the following structure:

```mermaid
graph TD
    subgraph "EdXposed Module ZIP"
        module["module.prop"]
        system["system/"]
        system_x86["system_x86/"]
        meta["META-INF/"]
        util["util_functions.sh"]
    end

    subgraph "system/"
        framework["framework/"]
        lib["lib/"]
        lib64["lib64/"]
    end

    subgraph "system_x86/"
        x86lib["lib/"]
        x86lib64["lib64/"]
    end

    module --> system
    module --> system_x86
    module --> meta
    module --> util

    system --> framework
    system --> lib
    system --> lib64

    system_x86 --> x86lib
    system_x86 --> x86lib64
```

Sources: [edxp-core/build.gradle:124-165]()

## Local Development Integration

The CI/CD pipeline includes tasks specifically designed for local development and testing:

### Device Testing Tasks

For developers working locally, the build system provides several convenience tasks:

- **push{Variant}**: Pushes the built module to a connected device
- **flash{Variant}**: Installs the module using Magisk on the connected device
- **flashAndReboot{Variant}**: Installs the module and reboots the device

These tasks work on both Windows and non-Windows platforms through platform detection and command-line adaptation.

Sources: [edxp-core/build.gradle:183-215]()

## Version Management

Version information is handled differently between CI systems:

1. **GitHub Actions**: Calculates version code based on GitHub run number
   ```
   APPVEYOR_BUILD_NUMBER = GITHUB_RUN_NUMBER + 4999
   ```

2. **AppVeyor**: Uses a version format string
   ```
   0.5.2.2_{build}-{branch}
   ```

Sources: [.github/workflows/android.yml:21](), [appveyor.yml:1]()

## Cross-Platform Compatibility

The dual CI system ensures that the build process works correctly across different platforms:

| CI System | Platform | Primary Purpose |
|-----------|----------|-----------------|
| GitHub Actions | Ubuntu (Linux) | Main build environment, artifact generation |
| AppVeyor | Windows | Windows-specific compatibility testing |

This dual approach ensures that the codebase remains compatible with both development environments and helps identify platform-specific issues early in the development process.

Sources: [.github/workflows/android.yml:7](), [appveyor.yml:3-18]()

## Potential Future Enhancements

The codebase contains commented-out code for automatic publishing of builds to a repository website. This functionality could be enabled in the future to automate the release process further.

Sources: [.github/workflows/android.yml:39-52]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This guide addresses common issues encountered with EdXposed framework installation, configuration, and runtime operation. It provides systematic approaches to diagnose and resolve problems that may arise while using EdXposed. For information about building EdXposed from source, see [Building from Source](#6).

## EdXposed Troubleshooting Overview

```mermaid
flowchart TD
    Start["Issue Detected"] --> InstallQ{"Installation or Runtime Issue?"}
    
    InstallQ -->|"Installation"| PreReq["Check Prerequisites"]
    InstallQ -->|"Runtime"| ModuleQ{"Module-Related?"}
    
    PreReq --> MagiskV["Check Magisk Version (v21+)"]
    PreReq --> RiruV["Check Riru Version (v23+)"]
    PreReq --> AndroidV["Check Android Version (8.0-11)"]
    
    MagiskV -->|"Outdated"| UpdateM["Update Magisk"]
    RiruV -->|"Missing/Outdated"| UpdateR["Install/Update Riru"]
    AndroidV -->|"Unsupported"| NoFix["No Fix Available - Use Supported Version"]
    
    ModuleQ -->|"Yes"| ModuleIssue["Check Individual Modules"]
    ModuleQ -->|"No"| CoreIssue["Check EdXposed Core"]
    
    ModuleIssue --> DisableAll["Disable All Modules"]
    DisableAll --> TestOne["Enable One by One to Identify Issue"]
    
    CoreIssue --> CheckLogs["Check EdXposed Logs"]
    CheckLogs --> SELinux["Check SELinux Status"]
    SELinux --> Variant["Try Alternative Variant (YAHFA/SandHook)"]
    
    Variant --> CleanInstall["Perform Clean Reinstallation"]
```

Sources: [README.md](), [customize.sh](), [post-fs-data.sh]()

## Common Issues

### Installation Issues

#### Prerequisite Problems

EdXposed requires specific prerequisites to function properly:

| Requirement | Minimum Version | Error If Missing | File Reference |
|-------------|-----------------|------------------|----------------|
| Magisk | v21+ | Installation may fail | [customize.sh:39-42]() |
| Riru | v23+ | "Riru is not installed" | [util_functions.sh:4-27]() |
| Android | 8.0 (Oreo) | "Unsupported Android version" | [util_functions.sh:53-59]() |
| Architecture | arm, arm64, x86, x64 | "Unsupported platform" | [util_functions.sh:45-51]() |

If any of these requirements aren't met, the installation will abort with a specific error message.

#### Installation Error Messages

| Error Message | Cause | Solution |
|---------------|-------|----------|
| "Unable to extract verify tool!" | Corrupted installation ZIP | Re-download the EdXposed ZIP from official sources |
| "Riru is not installed" | Missing Riru module | Install Riru from Magisk Manager |
| "Riru x.x or above is required" | Outdated Riru version | Update Riru from Magisk Manager |
| "Unsupported Android version" | Android version below 8.0 | Use a supported Android version (8.0-11) |
| "Unsupported platform" | CPU architecture not supported | EdXposed supports arm, arm64, x86, and x64 only |
| "Can't create configuration path" | Permission or storage issues | Check storage permissions and available space |
| "Can't set permission" | Root or SELinux issues | Check root access and SELinux status |

Sources: [customize.sh:113-161](), [util_functions.sh:6-58]()

#### SELinux-Related Issues

EdXposed requires specific SELinux permissions to function properly. If SEPolicy rules cannot be applied during installation, the framework will attempt a live patch:

```bash
supolicy --live "allow system_server system_server process execmem" \
                "allow system_server system_server memprotect mmap_zero"
```

This is handled automatically in [post-fs-data.sh:43-47]() and the rules are defined in [sepolicy.rule]().

If you continue to experience SELinux-related issues:
1. Check your SELinux mode: `getenforce`
2. If set to enforcing, you can try temporarily setting it to permissive: `setenforce 0` (not recommended for daily use)
3. Check if the EdXposed SEPolicy rules were properly applied

Sources: [post-fs-data.sh:43-47](), [sepolicy.rule]()

### Runtime Issues

#### EdXposed Manager Not Showing Modules

1. **Issue**: EdXposed is installed but no modules appear in the manager
   - **Cause**: EdXposed service might not be running properly
   - **Solution**: Check the EdXposed logs (see [Logs and Debugging](#logs-and-debugging) section)

2. **Issue**: Modules are listed but show as "not activated"
   - **Cause**: Module might be disabled or incompatible
   - **Solution**: Enable the module and ensure it's compatible with your Android version

#### Bootloop Issues

If your device gets stuck in a bootloop after installing EdXposed:

1. Boot into recovery mode (usually by holding Volume Up + Power)
2. Use Magisk Manager in recovery mode or TWRP file manager to:
   - Disable the EdXposed module in Magisk by renaming the module.prop file
   - Or uninstall the module completely

#### Performance Issues

EdXposed can impact system performance, especially with many modules enabled:

1. Try using the YAHFA variant instead of SandHook for better performance:
   - Create a file at `/data/misc/[your_edxp_folder]/0/conf/disable_sandhook`
   - Reboot your device

2. Use a targeted whitelist approach instead of hooking all applications:
   - In EdXposed Manager, go to "White/Blacklist"
   - Enable whitelist mode and only select apps you want to modify

Sources: [post-fs-data.sh:169-176]()

## EdXposed Logging System

The EdXposed framework has a comprehensive logging system that can help diagnose issues:

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        LogCatcher["start_log_cather() Function"]
        VerboseLogConf["disable_verbose_log File"]
        LogFilters["Log Tag Filters"]
    end
    
    subgraph "Components Generating Logs"
        Bridge["EdXposed-Bridge"]
        XSharedPrefs["XSharedPreferences"]
        Modules["Xposed Modules"]
        EManager["EdXposedManager"]
    end
    
    subgraph "Log Storage"
        AllLog["/data/misc/edxp_*/0/log/all.log"]
        ErrorLog["/data/misc/edxp_*/0/log/error.log"]
    end
    
    Bridge --> LogCatcher
    XSharedPrefs --> LogCatcher
    Modules --> LogCatcher
    EManager --> LogCatcher
    
    VerboseLogConf --> LogCatcher
    LogFilters --> LogCatcher
    
    LogCatcher --> AllLog
    LogCatcher --> ErrorLog
```

Sources: [post-fs-data.sh:59-130](), [post-fs-data.sh:147-151]()

### Accessing Logs

EdXposed generates two main log files:

1. **Verbose log**: Contains detailed information about all EdXposed operations
   - Located at: `/data/misc/[your_edxp_folder]/0/log/all.log`
   - Contains system information, module loading details, and hook operations

2. **Error log**: Contains only errors from EdXposed Bridge and XSharedPreferences
   - Located at: `/data/misc/[your_edxp_folder]/0/log/error.log`
   - Focus on critical issues that might cause modules to malfunction

You can view these logs using:
- EdXposed Manager's built-in log viewer
- Terminal app with elevated permissions
- By pulling the logs via ADB:
  ```bash
  adb pull /data/misc/[your_edxp_folder]/0/log/all.log
  ```

### Understanding Log Content

The log files contain valuable information for troubleshooting:

1. **System information section**: At the beginning of the log file, you'll find details about your device and EdXposed installation:
   ```
   EdXposed Log
   Powered by Log Catcher
   --------- beginning of information
   Manufacturer: [your device manufacturer]
   Brand: [your device brand]
   Device: [your device codename]
   ...
   EdXposed version: [version]
   EdXposed api: [api version]
   Riru version: [version]
   ```
   This information is important when reporting issues.

2. **Error messages**: Look for lines containing "error", "exception", or "failed" to identify problems.

3. **Module loading messages**: Messages related to module loading indicate whether modules are being properly recognized and initialized.

Sources: [post-fs-data.sh:105-127]()

### Disabling Verbose Logging

If verbose logging is causing performance issues, you can disable it:

1. Create a file named `disable_verbose_log` in the config directory:
   ```bash
   touch /data/misc/[your_edxp_folder]/0/conf/disable_verbose_log
   ```
2. Reboot your device

The logging system checks for this file in [post-fs-data.sh:61-71]().

## EdXposed Variants

EdXposed offers two hooking mechanisms, each with different characteristics:

### YAHFA vs SandHook

| Feature | YAHFA | SandHook |
|---------|-------|----------|
| Full Name | Yet Another Hook Framework for Android | SandHook |
| Architecture Support | All supported architectures | arm and arm64 only |
| Performance | Generally better | May have higher overhead |
| Compatibility | May have issues with some apps | Generally more compatible |
| Default on | x86/x64 devices | arm/arm64 devices (if not disabled) |
| Configuration File | N/A | `/data/misc/[edxp_folder]/0/conf/disable_sandhook` to disable |

The variant selection logic is implemented in [post-fs-data.sh:169-176]():

```bash
if [[ -f "${BASE_PATH}/0/conf/use_sandhook" ]]; then
    if [[ ! -f "${BASE_PATH}/0/conf/disable_sandhook" ]]; then
        VARIANT="sandhook"
    fi
fi
```

For x86/x64 devices, SandHook is automatically disabled during installation ([customize.sh:212-214]()).

Sources: [post-fs-data.sh:169-176](), [customize.sh:212-214]()

## Installation Verification Flow

Understanding the installation process can help troubleshoot installation issues:

```mermaid
flowchart TD
    Start["Installation Started"] --> ExtractVerify["Extract Verification Tool"]
    ExtractVerify --> CheckMagisk["Check Magisk Version"]
    CheckMagisk --> CheckRiru["Check Riru Version"]
    CheckRiru --> CheckAndroid["Check Android Version"]
    CheckAndroid --> CheckArch["Check Device Architecture"]
    
    CheckArch --> ExtractFiles["Extract Module Files"]
    ExtractFiles --> SetupPaths["Setup Random Path for Security"]
    SetupPaths --> MoveFramework["Move Framework Libraries"]
    MoveFramework --> ManagerInstall["Install EdXposed Manager if Missing"]
    ManagerInstall --> SetupPermissions["Setup Permissions"]
    SetupPermissions --> Finish["Installation Complete"]
    
    ExtractVerify -->|"Failure"| AbortInstall1["Abort: Corrupted ZIP"]
    CheckMagisk -->|"Failure"| AbortInstall2["Abort: Magisk Version"]
    CheckRiru -->|"Failure"| AbortInstall3["Abort: Riru Missing/Outdated"]
    CheckAndroid -->|"Failure"| AbortInstall4["Abort: Unsupported Android"]
    CheckArch -->|"Failure"| AbortInstall5["Abort: Unsupported Architecture"]
    SetupPaths -->|"Failure"| AbortInstall6["Abort: Cannot Create Directories"]
    SetupPermissions -->|"Failure"| AbortInstall7["Abort: Permission Error"]
```

Sources: [customize.sh:31-262](), [util_functions.sh:6-58]()

## EdXposed Framework Recovery

If EdXposed is completely broken and standard troubleshooting doesn't help:

### Clean Reinstallation Process

1. Uninstall EdXposed through Magisk Manager
2. Remove leftover files:
   ```bash
   rm -rf /data/adb/edxp
   rm -rf /data/misc/[your_edxp_folder]
   ```
3. Reboot your device
4. Reinstall EdXposed following the standard installation procedure

The uninstallation script [uninstall.sh]() removes some EdXposed files but might not clean up everything.

### Identifying Your EdXposed Folder Name

EdXposed uses a randomized folder name for security. To find your specific folder:

```bash
cat /data/adb/edxp/misc_path
```

This will output the random folder name used in the `/data/misc/` directory.

Sources: [customize.sh:194-199](), [uninstall.sh]()

## Reporting Issues

If you encounter issues that aren't resolved by the steps in this guide:

1. Collect detailed information:
   - EdXposed logs (all.log and error.log)
   - Device information (available in the logs)
   - Steps to reproduce the issue
   
2. Submit an issue on GitHub:
   - Visit the [Issues page](https://github.com/ElderDrivers/EdXposed/issues)
   - Use the issue template and include all collected information
   
3. Alternative support channels (mentioned in [README.md:49-53]()):
   - For Chinese users: Read the Chinese issue reporting guidelines first
   - QQ Group: 855219808 (not for bug reports)
   - Telegram: @Code_of_MeowCat (not for bug reports)

Sources: [README.md:46-70]()

## Frequently Asked Questions

### Why does EdXposed use a random folder name?

EdXposed uses a randomized folder name in `/data/misc/` for security purposes, making it harder for malicious apps to detect or tamper with EdXposed's files.

### Can I use EdXposed with Xposed modules designed for the original Xposed?

Yes, EdXposed aims to maintain compatibility with modules created for the original Xposed framework. However, some modules designed specifically for older Android versions might not work correctly.

### Why choose between YAHFA and SandHook variants?

- YAHFA: Generally offers better performance but may have compatibility issues with some apps or modules
- SandHook: Generally offers better compatibility but may have slightly higher performance overhead

### Why aren't my modules working after a system update?

After a system update, Android's internal structures might change, potentially breaking EdXposed hooks. Try:
1. Reinstalling EdXposed
2. Checking for EdXposed updates that support your new system version
3. Disabling and re-enabling problematic modules

---

# Page: Common Issues

# Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [art/README_EN.png](art/README_EN.png)
- [edxp-core/.gitignore](edxp-core/.gitignore)
- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/sepolicy.rule](edxp-core/template_override/sepolicy.rule)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)

</details>



This page documents common issues encountered when using EdXposed and their solutions. For module-specific issues, please refer to [Troubleshooting](#7) or [Logs and Debugging](#7.2).

## Installation Issues

EdXposed has several dependencies and requirements that must be met for successful installation. Most installation issues stem from missing or incompatible components.

### Riru Dependency Problems

EdXposed relies on Riru to inject code into the Zygote process. Missing or outdated Riru is a common cause of issues.

| Problem | Symptoms | Solution |
|---------|----------|----------|
| Riru not installed | Installation fails with "Riru is not installed" | Install Riru v23+ from Magisk Manager |
| Outdated Riru | Installation fails with "Riru version too low" | Update Riru to v23+ from Magisk Manager |
| Wrong Riru API | EdXposed doesn't load after installation | Make sure Riru API version matches requirements in module.prop |

```mermaid
flowchart TD
    Start["Installation Start"]
    RiruCheck["Check Riru Presence\nand Version"]
    MagiskCheck["Check Magisk Version"]
    AndroidCheck["Check Android Version"]
    ArchCheck["Check Architecture"]
    Success["Installation Success"]
    
    Error1["Error: Riru Not Found"]
    Error2["Error: Riru Too Old"]
    Error3["Error: Unsupported Android"]
    Error4["Error: Unsupported Architecture"]
    
    Start --> RiruCheck
    RiruCheck --> MagiskCheck
    MagiskCheck --> AndroidCheck
    AndroidCheck --> ArchCheck
    ArchCheck --> Success
    
    RiruCheck -->|"Missing"| Error1
    RiruCheck -->|"< v23"| Error2
    AndroidCheck -->|"< Android 8.0"| Error3
    ArchCheck -->|"Unsupported"| Error4
    
    Error1 -->|"Install Riru"| RiruCheck
    Error2 -->|"Update Riru"| RiruCheck
```

Sources: [edxp-core/template_override/util_functions.sh:6-27](), [edxp-core/template_override/customize.sh:30-38]()

### Magisk Compatibility Issues

| Problem | Symptoms | Solution |
|---------|----------|----------|
| Magisk too old | SELinux rules not applied correctly | Update Magisk to v21+ |
| Magisk Lite | Modules path is different | No action needed, handled automatically |

Sources: [edxp-core/template_override/util_functions.sh:29-35](), [edxp-core/template_override/customize.sh:39-42]()

### Android Version Unsupported

EdXposed only works on Android 8.0 (Oreo) and above. Installation will fail on older Android versions.

```mermaid
flowchart LR
    subgraph "Supported Android Versions"
        A8.0["Android 8.0"]
        A8.1["Android 8.1"]
        A9.0["Android 9.0"]
        A10["Android 10"]
        A11["Android 11"]
    end
    
    subgraph "Unsupported"
        A7.1["Android 7.1 and below"]
    end
    
    Check["Version Check"]
    Fail["Installation Fails"]
    Success["Installation Proceeds"]
    
    Check -->|"SDK ≥ 26"| Success
    Check -->|"SDK < 26"| Fail
```

Sources: [edxp-core/template_override/util_functions.sh:37-43](), [edxp-core/template_override/util_functions.sh:53-59]()

### Architecture Incompatibility

EdXposed supports only arm, arm64, x86, and x64 architectures.

Sources: [edxp-core/template_override/util_functions.sh:45-51](), [edxp-core/template_override/customize.sh:152-172]()

## Boot and Runtime Issues

### Boot Loops and Startup Problems

```mermaid
flowchart TD
    Boot["Device Boot"]
    Magisk["Magisk Loads"]
    Riru["Riru Injected into Zygote"]
    EdXposed["EdXposed Initialization"]
    HookFramework["Hooking Framework Loaded"]
    SystemServer["System Server Starts"]
    
    Boot --> Magisk
    Magisk --> Riru
    Riru --> EdXposed
    EdXposed --> HookFramework
    HookFramework --> SystemServer
    
    SELinux["SELinux Denial"]
    HookFailure["Hook Implementation Failure"]
    ConfigIssue["Configuration Path Issue"]
    
    EdXposed -->|"Missing sepolicy.rule"| SELinux
    HookFramework -->|"Memory access issues"| HookFailure
    EdXposed -->|"Bad permissions"| ConfigIssue
    
    SELinux -->|"Apply livePatch"| SystemServer
    SELinux -->|"Install sepolicy.rule"| SystemServer
```

Sources: [edxp-core/template_override/post-fs-data.sh:43-47](), [edxp-core/template_override/post-fs-data.sh:145](), [edxp-core/template_override/sepolicy.rule:1-2]()

### SELinux Denials

A common cause of boot loops and crashes is SELinux denials.

| Problem | Symptoms | Solution |
|---------|----------|----------|
| Missing sepolicy.rule | Boot loop or EdXposed not working | Reinstall EdXposed or enable "Live patching" |
| SELinux denials in logs | Random crashes | Check logs and ensure sepolicy.rule is properly installed |

The SELinux rules needed:
```
allow system_server system_server process execmem
allow system_server system_server memprotect mmap_zero
```

Sources: [edxp-core/template_override/sepolicy.rule:1-2](), [edxp-core/template_override/post-fs-data.sh:43-47]()

### EdXposed Manager Not Installed

If EdXposed Manager is not installed, EdXposed will try to install it automatically during boot:

| Problem | Symptoms | Solution |
|---------|----------|----------|
| Manager installation fails | No configuration options available | Manually install EdXposed Manager APK |
| Manager cannot access modules | Modules not showing up | Check permissions and reinstall Manager |

Sources: [edxp-core/template_override/post-fs-data.sh:132-142](), [edxp-core/template_override/customize.sh:174-188]()

### Miscellaneous Path Issues

EdXposed creates several directories for its configuration and operation. Permission or path issues can cause problems.

| Path | Purpose | Common Issue | Solution |
|------|---------|--------------|----------|
| /data/adb/edxp | EdXposed core files | Permission denied | Check and fix permissions with `chmod/chown` |
| /data/misc/$MISC_PATH | Configuration data | Cannot be created | Ensure storage has space and permissions |
| /data/misc/$MISC_PATH/cache | Cache directory | Writing fails | Check path permissions |

Sources: [edxp-core/template_override/customize.sh:190-214](), [edxp-core/template_override/post-fs-data.sh:56-62]()

## Module-Related Issues

### Module Loading Problems

```mermaid
flowchart TD
    EdXposed["EdXposed Framework"]
    ConfigManager["Configuration Manager\n/data/misc/$MISC_PATH/0/conf"]
    ModuleList["Module List"]
    WhitelistBlacklist["Whitelist/Blacklist\nSettings"]
    
    ModuleA["Module A"]
    ModuleB["Module B"]
    ModuleC["Module C"]
    
    issue1["Issue: Module Not Loading"]
    issue2["Issue: Module Compatibility"]
    issue3["Issue: Module Conflicts"]
    
    EdXposed --> ConfigManager
    ConfigManager --> ModuleList
    ConfigManager --> WhitelistBlacklist
    
    ModuleList --> ModuleA
    ModuleList --> ModuleB
    ModuleList --> ModuleC
    
    ModuleA -->|"Not whitelisted"| issue1
    ModuleB -->|"Android version mismatch"| issue2
    ModuleA -->|"Conflicts with"| ModuleC
    ModuleC --> issue3
```

Sources: [edxp-core/template_override/customize.sh:190-214](), [edxp-core/template_override/post-fs-data.sh:56-62]()

### YAHFA vs SandHook Variant Issues

EdXposed has two hooking implementation variants: YAHFA and SandHook. Different devices may work better with one or the other.

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Hooks not working | Apps not being modified | Try switching to the other variant |
| Crashes with YAHFA | Random crashes in hooked apps | Switch to SandHook variant |
| Crashes with SandHook | Performance issues or crashes | Switch to YAHFA variant |
| x86/x64 architecture issues | SandHook incompatibility | YAHFA is forced on x86/x64 devices |

To switch variants:
- For YAHFA: Create file `/data/misc/$MISC_PATH/0/conf/disable_sandhook`
- For SandHook: Create file `/data/misc/$MISC_PATH/0/conf/use_sandhook` and ensure `disable_sandhook` doesn't exist

Sources: [edxp-core/template_override/customize.sh:212-214](), [edxp-core/template_override/post-fs-data.sh:169-176]()

## Logging and Debugging Issues

### Log File Problems

EdXposed creates several log files to help with debugging:

| Log File | Purpose | Common Issue | Solution |
|----------|---------|--------------|----------|
| all.log | Verbose framework logs | Permissions issue | Check path permissions |
| error.log | Error-level logs | File too large | Periodically clear logs |

Issues with log files:
- Permission denied when writing logs
- Log files grow too large
- Logs not being captured

Sources: [edxp-core/template_override/post-fs-data.sh:77-85](), [edxp-core/template_override/post-fs-data.sh:148-151]()

### Verbose Logging Control

By default, EdXposed enables verbose logging, which can consume storage space and slightly impact performance.

To disable verbose logging:
- Create file `/data/misc/$MISC_PATH/0/conf/disable_verbose_log`

Sources: [edxp-core/template_override/post-fs-data.sh:61-62](), [edxp-core/template_override/post-fs-data.sh:70-72]()

## Uninstallation Issues

### Incomplete Uninstallation

```mermaid
flowchart TD
    Uninstall["Uninstall EdXposed"]
    
    RemoveModule["Remove Magisk Module"]
    RemoveRiru["Remove Riru Module Path"]
    RemoveConfig["Remove Configuration"]
    RemoveMisc["Remove Misc Path"]
    
    issue1["Issue: Leftover Files"]
    issue2["Issue: Configuration Remains"]
    
    Uninstall --> RemoveModule
    RemoveModule --> RemoveRiru
    RemoveRiru --> RemoveConfig
    RemoveConfig --> RemoveMisc
    
    RemoveRiru -->|"Failed"| issue1
    RemoveMisc -->|"Failed"| issue2
```

Sources: [edxp-core/template_override/uninstall.sh:1-16](), [edxp-core/template_override/customize.sh:203-210]()

### Common Uninstallation Problems

| Problem | Symptoms | Solution |
|---------|----------|----------|
| Configuration files remain | New installation has old settings | Manually remove `/data/misc/$MISC_PATH` |
| Riru module path not removed | Conflicts with new installation | Manually remove Riru EdXposed directories |
| EdXposed files in /data/adb/edxp remain | Potential conflicts | Delete /data/adb/edxp directory |

Sources: [edxp-core/template_override/uninstall.sh:1-16](), [edxp-core/template_override/customize.sh:209-210]()

## Additional Troubleshooting

For more detailed troubleshooting, check the logs at `/data/misc/$MISC_PATH/0/log/`. If you need help understanding the logs, refer to [Logs and Debugging](#7.2).

If issues persist after trying the solutions above, please check the [GitHub Issues](https://github.com/ElderDrivers/EdXposed/issues) page for similar reported problems or submit a new issue with detailed information about your problem.

---

# Page: Logs and Debugging

# Logs and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-core/template_override/customize.sh](edxp-core/template_override/customize.sh)
- [edxp-core/template_override/post-fs-data.sh](edxp-core/template_override/post-fs-data.sh)
- [edxp-core/template_override/uninstall.sh](edxp-core/template_override/uninstall.sh)
- [edxp-core/template_override/util_functions.sh](edxp-core/template_override/util_functions.sh)
- [edxp-core/template_override/zh_CN.sh](edxp-core/template_override/zh_CN.sh)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)

</details>



This page documents the logging and debugging capabilities of EdXposed, explaining how to access logs, configure logging behavior, and use these logs for troubleshooting issues. For information about common issues and their solutions, see [Common Issues](#7.1).

## Logging System Overview

EdXposed implements a comprehensive logging system that captures information at various levels, from framework initialization to module operations. This system helps developers and users diagnose issues when working with EdXposed and Xposed modules.

```mermaid
flowchart TD
    subgraph "EdXposed Logging System"
        A["Initialization"] --> B["Log Catcher"]
        B --> C["Verbose Log"]
        B --> D["Error Log"]
        E["XposedBridge API"] --> F["Module Logs"]
        F --> C
        G["System Info"] --> C
    end

    subgraph "Log Storage"
        H["/data/misc/$MISC_PATH/0/log/all.log"] <-- "All logs" --- C
        I["/data/misc/$MISC_PATH/0/log/error.log"] <-- "Errors only" --- D
    end

    subgraph "Configuration"
        J["/data/misc/$MISC_PATH/0/conf/disable_verbose_log"] --> |"Controls"| C
    end
```

Sources: [edxp-core/template_override/post-fs-data.sh:87-130](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177]()

## Log Types and Locations

EdXposed generates several types of logs that are stored in specific locations:

| Log Type | Description | File Location | Content |
|----------|-------------|--------------|---------|
| Verbose Log | Detailed logs including module activities | `/data/misc/$MISC_PATH/0/log/all.log` | All logs with verbose details |
| Error Log | Critical errors and exceptions | `/data/misc/$MISC_PATH/0/log/error.log` | XSharedPreferences and Bridge errors |
| Module Logs | Logs created by modules using XposedBridge API | Included in verbose log | Module-specific messages |

The log files contain valuable system information that can help with debugging:

- Device information (manufacturer, brand, model)
- Android version and SDK level
- EdXposed version and API code
- Riru version and API code
- Magisk version

Sources: [edxp-core/template_override/post-fs-data.sh:92-126]()

## Log Collection Mechanism

EdXposed implements a robust log collection system that captures different types of log events and ensures logs persist across app restarts.

```mermaid
sequenceDiagram
    participant S as System Startup
    participant P as post-fs-data.sh
    participant LC as LogCatcher
    participant APK as Modules/Apps
    participant XB as XposedBridge
    participant LF as Log Files

    S->>P: Execute post-fs-data.sh
    P->>LC: Initialize log catchers
    LC->>LF: Create log files
    LC->>LF: Write system information
    
    Note over LC: Starts two logcat processes
    
    LC->>LF: Monitor "all" logs (if verbose enabled)
    LC->>LF: Monitor "error" logs

    APK->>XB: Call XposedBridge.log()
    XB->>LC: Output to logcat
    LC->>LF: Capture and write to log files
```

Sources: [edxp-core/template_override/post-fs-data.sh:77-130]()

### Log Catcher Implementation

The log catcher is implemented as a shell function that monitors logcat output with specific tag filters:

- All logs: `EdXposed:V XSharedPreferences:V EdXposed-Bridge:V EdXposedManager:V XposedInstaller:V *:F`
- Error logs: `XSharedPreferences:V EdXposed-Bridge:V`

The log catcher also implements an automatic restart mechanism if it's kicked out by the klogd server, ensuring continual log capture.

Sources: [edxp-core/template_override/post-fs-data.sh:74-85]()

## Log Configuration

### Enabling/Disabling Verbose Logging

Verbose logging can be controlled by creating or removing a specific file:

1. To disable verbose logging: Create the file `/data/misc/$MISC_PATH/0/conf/disable_verbose_log`
2. To enable verbose logging: Delete the file `/data/misc/$MISC_PATH/0/conf/disable_verbose_log`

When verbose logging is disabled, only error logs will be collected, which can reduce CPU usage and battery drain.

Sources: [edxp-core/template_override/post-fs-data.sh:61-72](), [edxp-core/template_override/post-fs-data.sh:148]()

### Permission and Context Configuration

EdXposed sets specific permissions and SELinux contexts for log files to ensure proper operation:

```
chcon -R ${PATH_CONTEXT} "${LOG_PATH}"
chown -R ${PATH_OWNER} "${LOG_PATH}"
chmod -R 666 "${LOG_PATH}"
```

These settings ensure that logs are readable by the EdXposed Manager app and other authorized processes.

Sources: [edxp-core/template_override/post-fs-data.sh:159-162]()

## Logging APIs for Module Developers

Module developers can use the XposedBridge logging API to write to the EdXposed logs. These methods are designed for reporting errors, not for general information or debugging messages.

### XposedBridge Log Methods

```java
// Log a text message
XposedBridge.log("Your error message here");

// Log a throwable with stack trace
try {
    // code that might throw an exception
} catch (Throwable t) {
    XposedBridge.log(t);
}
```

Important note from the API documentation:

> **DON'T FLOOD THE LOG!!!** This is only meant for error logging. If you want to write information/debug messages, use logcat.

The logging API uses the tag `EdXposed-Bridge` in the Android logcat system.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177]()

### Module Log Filtering

Module logs can be selectively disabled through EdXposed configuration. The `isNoModuleLogEnabled()` setting can prevent module logs from being written to the log files, which can be useful when a module is generating excessive log entries.

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:161-163]()

## Using Logs for Debugging

### Reading Log Files

You can access log files in several ways:

1. Using the EdXposed Manager app (recommended)
2. Using a root file explorer to browse to `/data/misc/$MISC_PATH/0/log/`
3. Using ADB shell commands:
   ```bash
   adb shell
   su
   cat /data/misc/*/0/log/all.log
   ```

### Understanding Log Format

Log entries follow this general format:

```
MM-DD HH:MM:SS.mmm PID/TID TAG: Message
```

Where:
- MM-DD: Month and day
- HH:MM:SS.mmm: Time with milliseconds
- PID/TID: Process ID and Thread ID
- TAG: The log tag (e.g., EdXposed-Bridge)
- Message: The actual log message

### Common Issues and Log Signatures

| Log Message | Potential Issue | Troubleshooting Step |
|-------------|-----------------|----------------------|
| Failed to load module from [path] | Module APK not found or corrupted | Reinstall the module |
| Cannot load module: The Xposed API classes are compiled into the module's APK | Incorrect module development | Module developer needs to fix their module |
| Class not found | Module trying to hook a class that doesn't exist | Check if the target app changed its class structure |
| Cannot hook abstract methods | Incorrect hook target | Target a concrete implementation of the method |
| Cannot set permission | SELinux or permission issues | Check Magisk and SELinux settings |

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:402-404](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:195-200]()

## Advanced Debugging Techniques

### Debug-Related Properties

EdXposed maintains certain properties for debugging purposes:

```mermaid
classDiagram
    class XposedBridge {
        +TAG: String = "EdXposed-Bridge"
        +disableHooks: boolean
        +log(String text): void
        +log(Throwable t): void
    }
    
    class XposedInit {
        +disableResources: boolean
        +loadedPackagesInProcess: HashSet~String~
    }
```

These properties can be useful when troubleshooting specific issues:

- `XposedBridge.disableHooks`: When set to true, all hooks are bypassed
- `XposedInit.disableResources`: Indicates whether resource hooking is disabled
- `XposedInit.loadedPackagesInProcess`: Tracks which packages have been loaded in the current process

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:64](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:69-517]()

### Installing Manager for Debugging

EdXposed will automatically try to install the EdXposed Manager app if it's not already installed, which can be useful for debugging after a fresh installation:

```bash
# From post-fs-data.sh
if [[ "$(pm path org.meowcat.edxposed.manager 2>&1)" == "" ]]; then
    cp "${MODDIR}/EdXposed.apk" "/data/local/tmp/EdXposed.apk"
    # Set correct permissions and context
    pm install "/data/local/tmp/EdXposed.apk"
    rm -f "/data/local/tmp/EdXposed.apk"
fi
```

Sources: [edxp-core/template_override/post-fs-data.sh:132-142](), [edxp-core/template_override/customize.sh:174-188]()

## Uninstallation and Log Cleanup

When uninstalling EdXposed, logs and related files are cleaned up by the uninstall script. The cleanup process removes:

1. Log directories
2. Configuration files
3. Module-related files in the Riru module paths

This ensures a clean uninstallation without leftover log files consuming storage space.

Sources: [edxp-core/template_override/uninstall.sh:1-15]()

## Best Practices for Logging and Debugging

1. **Keep verbose logs disabled in normal operation**
   - Enable verbose logging only when troubleshooting an issue
   - Disable verbose logging after troubleshooting to conserve battery and CPU

2. **For module developers:**
   - Use `XposedBridge.log()` sparingly and only for actual errors
   - Use Android's standard logcat for debug and informational messages
   - Include enough context in your log messages to understand the issue

3. **When reporting issues:**
   - Enable verbose logging before reproducing the issue
   - Provide the complete log file rather than snippets
   - Include device information (which is already in the log header)

4. **Understanding hook failures:**
   - Check logs for specific hook failure messages
   - Look for initialization errors in specific modules
   - Check for version compatibility between the module and target app

Sources: [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177](), [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()