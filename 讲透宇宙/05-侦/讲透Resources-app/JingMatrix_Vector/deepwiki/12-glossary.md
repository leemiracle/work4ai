<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/README.md](daemon/README.md)
- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt)
- [manager/src/main/res/values-it/strings.xml](manager/src/main/res/values-it/strings.xml)
- [manager/src/main/res/values-iw/strings.xml](manager/src/main/res/values-iw/strings.xml)
- [manager/src/main/res/values-ja/strings.xml](manager/src/main/res/values-ja/strings.xml)
- [manager/src/main/res/values-ko/strings.xml](manager/src/main/res/values-ko/strings.xml)
- [manager/src/main/res/values-pl/strings.xml](manager/src/main/res/values-pl/strings.xml)
- [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt](xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used throughout the Vector codebase. It serves as a bridge between high-level architectural concepts and their specific implementations in the code.

## Core Framework and Native Engines

### Zygisk
A feature of Magisk/KernelSU that allows modules to run code in the `zygote` process (the parent of all Android apps). Vector uses this as its primary entry point to inject the framework into every application and the system server.
*   **Code Pointers:** `zygisk/src/main/cpp/module.cpp`, `zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt`.
*   **Sources:** [README.md:16-18](), [zygisk/src/main/cpp/module.cpp:1-50]().

### LSPlant
The primary ART (Android Runtime) hooking engine used by Vector. It provides stable, native-level Java method instrumentation by manipulating ART internal structures.
*   **Code Pointers:** `external/lsplant`.
*   **Sources:** [README.md:18-20](), [external/CMakeLists.txt:25-26]().

### Dobby
A multi-platform instrumentation toolkit used for low-level inline binary hooking. In Vector, it is used to hook native C/C++ functions where PLT hooking is insufficient.
*   **Code Pointers:** `external/dobby`.
*   **Sources:** [README.md:102-102](), [external/CMakeLists.txt:23-23]().

### LSPlt
A Linker/Loader hooking library that intercepts calls at the Procedure Linkage Table (PLT). Vector utilizes this for lightweight native hooking, specifically in the `dex2oat` wrapper.
*   **Code Pointers:** `external/lsplt`, `dex2oat/src/main/cpp/oat_hook.cpp`.
*   **Sources:** [external/CMakeLists.txt:13-15](), [zygisk/src/main/cpp/module.cpp:1-15]().

### VectorModule
The C++ class implementing `zygisk::ModuleBase`. It handles the initial handshake with Zygisk and manages the native context for each process.
*   **Code Pointers:** `zygisk/src/main/cpp/module.cpp`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:76-83]().

### ElfImage
A native parser for ELF files mapped in memory, used alongside symbol caches to resolve functions in libraries like `libbinder.so`.
*   **Code Pointers:** `native/src/elf/elf_image.h`.
*   **Sources:** [zygisk/src/main/cpp/ipc_bridge.cpp:3-5]().

Sources: [README.md:16-20](), [zygisk/src/main/cpp/module.cpp:76-83](), [zygisk/src/main/cpp/ipc_bridge.cpp:3-5](), [external/CMakeLists.txt:13-26]()

---

## Runtime and Hooking APIs

### XposedBridge
The standard Java-side API layer that provides the `de.robv.android.xposed` namespace. It allows legacy modules to interact with Vector using the original Xposed API.
*   **Code Pointers:** `xposed/libxposed/`, `legacy/`.
*   **Sources:** [README.md:83-85](), [.gitmodules:19-21]().

### libxposed
A modern, type-safe hooking API designed to replace the legacy Xposed API. Vector provides a full implementation of both the module-side and service-side `libxposed` specifications.
*   **Code Pointers:** `xposed/`, `services/libxposed`.
*   **Sources:** [README.md:84-91](), [.gitmodules:16-21]().

### VectorChain
The execution engine for Java hooks. It manages a recursive state machine that allows multiple modules to hook the same method and decide whether to call the original implementation via `proceed()`.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt`.
*   **Sources:** [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:1-30]()

### VectorNativeHooker
The bridge component responsible for invoking native JNI methods to establish hooks within the runtime via `HookBridge`.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/hookers/`
*   **Sources:** [README.md:80-84]()

### VectorModuleClassLoader
A specialized class loader used to isolate and load module DEX contents into memory without triggering standard file-system lookups for module classes.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/VectorModuleClassLoader.kt`
*   **Sources:** [zygisk/src/main/cpp/module.cpp:142-173]()

### HookBridge & ResourcesHook
**HookBridge** manages the mapping between ART `ArtMethod` pointers and Java hook callbacks. **ResourcesHook** rewrites binary Android XML resources (`resources.arsc` / layout XMLs) via `libandroidfw` internals to support `XResources`.
*   **Code Pointers:** `native/src/jni/HookBridge.cpp`, `native/src/jni/ResourcesHook.cpp`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:118-131]()

Sources: [README.md:80-91](), [.gitmodules:16-21](), [zygisk/src/main/cpp/module.cpp:118-173]()

---

## Android Runtime and Compilation Concepts

### ART / dex2oat
**ART** is the Android Runtime. **dex2oat** is the ahead-of-time (AOT) compiler that converts DEX files into OAT (machine code) files. Vector intercepts `dex2oat` to prevent method inlining, which would otherwise break hooks.
*   **Code Pointers:** `dex2oat/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:38-39]()

### OAT / DEX
**DEX** (Dalvik Executable) contains Java bytecode. **OAT** is the ELF-wrapped compiled code used by ART. Vector spoofs OAT headers to hide its instrumentation.
*   **Code Pointers:** `dex2oat/src/main/cpp/include/oat.h`.
*   **Sources:** [dex2oat/src/main/cpp/oat_hook.cpp:68-85]()

### PreloadedDex
An RAII wrapper in native code that manages memory allocations for preloaded framework DEX bytes before they are handed over to `InMemoryDexClassLoader`.
*   **Code Pointers:** `native/src/core/context.h`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:142-145]()

### XResources & XSharedPreferences
Xposed-compatible subsystems. **XResources** intercepts resource inflation to let modules swap out drawables/layouts. **XSharedPreferences** provides direct file-based shared preferences reading across process boundaries with SELinux context handling.
*   **Code Pointers:** `xposed/src/main/kotlin/de/robv/android/xposed/XResources.java`, `xposed/src/main/kotlin/de/robv.android.xposed.XSharedPreferences.java`.
*   **Sources:** [README.md:83-85]()

### SELinux xposed_data Context
A specific SELinux security context (`u:object_r:xposed_data:s0`) used to label Vector's configuration and data directories under `/data/misc`.
*   **Code Pointers:** `zygisk/module/sepolicy.rule`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:130-132]()

Sources: [manager/src/main/res/values-pl/strings.xml:38-39](), [zygisk/src/main/cpp/module.cpp:142-145](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:130-132]()

---

## Daemon, State, and Configuration

### VectorDaemon & VectorService
**VectorDaemon** is the root-privileged out-of-process coordinator launched via `app_process`. **VectorService** is the main Binder service implementation (`IVectorDaemon.Stub`) living inside the daemon.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt`, `daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35]()

### DaemonState & ProcessScope
**DaemonState** represents the immutable snapshot of the current daemon configurations, loaded modules, and system statuses. **ProcessScope** defines a particular target process (`processName`, `uid`) being evaluated for hook injection.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ProcessScope.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-37]()

### ConfigCache
The realization pipeline that reads module databases, evaluates scopes, resolves package managers, and atomically swaps out `DaemonState` instances.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83]()

### Module Scope & ScopeOrigin
**Module Scope** defines the whitelist of applications a module is allowed to hook. **ScopeOrigin** designates how a scope was populated (e.g., static declaration via `module.prop` vs. dynamic user configuration).
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt`, `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt`.
*   **Sources:** [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:27-51]()

### Parasitic Manager
A deployment mode where the Manager UI is hosted inside another application process to avoid detection by apps scanning for the Vector Manager package name.
*   **Code Pointers:** `zygisk/src/main/kotlin/org/matrix/vector/core/ParasiticManagerHooker.kt`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:64-70]()

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:27-51]()

---

## IPC, Services, and Build Tooling

### IPCBridge
A C++ utility facilitating Binder transactions from native code to rendezvous with the system server and fetch the daemon's Binder handle.
*   **Code Pointers:** `zygisk/src/main/cpp/ipc_bridge.cpp`.
*   **Sources:** [zygisk/src/main/cpp/ipc_bridge.cpp:133-137]()

### IVectorDaemon & IManagerService
AIDL service interfaces defining the communication contract between native/manager modules and the core daemon subsystems.
*   **Code Pointers:** `services/daemon-service/`, `services/manager-service/`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35]()

### ServiceLocator
A dependency injection container used across the Compose manager application to supply repositories, clients, and state controllers.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt`.
*   **Sources:** [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:95-95]()

### Ambience
Visual canvas renderers (Snow, Maze, Circuit, Matrix) used in the manager home screen to provide interactive themes.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/ui/appearance/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:123-128]()

### Canary Build
Automated CI pre-releases generated via GitHub Actions workflows on pushes to the `master` branch.
*   **Code Pointers:** `.github/workflows/core.yml`.
*   **Sources:** [README.md:48-52]()

### Soft Reboot
A quick restart of Android's runtime environment (`zygote` and user services via `setprop sys.boot_anim 0`) without rebooting the kernel.
*   **Sources:** [README.md:20-22]()

### SignInfo
A build metadata utility task used to embed APK signing credentials and validation info during the Gradle build pipeline.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/` (GenerateSignInfoTask).
*   **Sources:** [README.md:7-10]()

### Crowdin
The localization platform used to synchronize translations across 40+ language resource directories.
*   **Code Pointers:** `crowdin.yml`.
*   **Sources:** [README.md:8-8]()

### Navigation 3
The modern Jetpack Navigation library providing navigation state and route routing across Compose screens in the manager app.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/navigation/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:11-14]()

Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:133-137](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:95-95](), [manager/src/main/res/values-pl/strings.xml:11-128](), [README.md:7-52]()

---

## Architecture Diagrams

### System Entity Mapping: IPC and Daemon Flow
This diagram maps high-level architecture components to the underlying code entities handling IPC transactions.

```mermaid
graph TD
    subgraph "Application Process"
        A["VectorModule (cpp)"] -- "Uses" --> B["ipc_bridge.cpp"]
        B -- "transact('activity')" --> C["Binder Driver"]
    end

    subgraph "System Server"
        C -- "Intercepted by" --> D["SystemServerService.kt"]
        D -- "Proxies" --> E["IVectorDaemon (AIDL)"]
    end

    subgraph "Daemon Process"
        E -- "Implemented by" --> F["VectorService.kt"]
        F -- "Maintains" --> G["ConfigCache.kt"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-dasharray: 5 5
```
Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:81-95](), [zygisk/src/main/cpp/module.cpp:76-83](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83]()

### Hooking Stack: From Java Hookers to ART Engines
This diagram illustrates how API layers bridge user modules down to the runtime hooking engine.

```mermaid
graph BT
    subgraph "Java Space"
        H1["XposedBridge / libxposed"] --> H2["VectorChain.kt"]
        H2 --> H3["VectorNativeHooker.kt"]
    end

    subgraph "JNI / Native Space"
        H3 -- "JNI Call" --> N1["HookBridge.cpp"]
        N1 -- "Uses" --> N2["LSPlant (external/lsplant)"]
        N2 -- "Inline Hook Fallback" --> N3["Dobby (external/dobby)"]
        N2 -- "PLT Hooking" --> N4["LSPlt (external/lsplt)"]
    end

    N2 --> ART["ART ArtMethod"]
```
Sources: [README.md:18-22](), [README.md:100-103](), [external/CMakeLists.txt:23-28](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:1-30]()