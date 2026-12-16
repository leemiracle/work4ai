<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



This page describes the high-level multi-layer architecture of the Vector framework. Vector is designed as a modular system bridging low-level native hooking, Zygisk process instrumentation, a root daemon coordinator, developer-facing Xposed APIs, and a Compose-based manager application.

---

## High-Level System Layers

Vector is composed of four primary layers that interact to provide a stable ART instrumentation environment:

| Layer | Component | Language | Role |
|---|---|---|---|
| **Injection** | Zygisk Module (`zygisk/`) | C++ / Kotlin | Entry point for every Android process; bootstraps the framework via Zygisk. |
| **Coordination** | Daemon (`daemon/`) | Kotlin / C++ | Root-privileged out-of-process coordinator managing module state, IPC services, and logging. |
| **API / Hooking** | Xposed / Legacy (`xposed/`, `legacy/`) | Kotlin / Java | Exposes `libxposed` and legacy Xposed APIs to module developers over an ART hooking stack. |
| **UI** | Manager App (`manager/`) | Kotlin | Jetpack Compose user interface for managing modules, scopes, logs, and system settings. |

Sources: [README.md:16-21](), [zygisk/src/main/cpp/module.cpp:76-82](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:1-20]()

---

## Overall Architecture & Data Flow

**Diagram: System Boundaries and Code Entities**

```mermaid
graph TD
    subgraph AndroidSystem["Android System"]
        Zygote["Zygote / Zygisk"]
        SysServer["system_server"]
        AppProc["Application Process"]
    end

    subgraph ZygiskLayer["Zygisk Module zygisk/"]
        VM["VectorModule C++"]
        IB["IPCBridge C++"]
        MK["Main.kt Kotlin"]
    end

    subgraph DaemonLayer["Daemon daemon/"]
        VD["VectorDaemon Kotlin"]
        VS["VectorService AIDL"]
        LM["logcat.cpp Native"]
    end

    subgraph APILayer["API Layer xposed/ & legacy/"]
        VB["VectorBootstrap"]
        VC["VectorChain"]
        LB["VectorHookBuilder"]
    end

    subgraph ManagerLayer["Manager App manager/"]
        MA["MainActivity"]
        CM["ManagerService"]
    end

    Zygote -->|"loads"| VM
    VM -->|"uses"| IB
    IB -->|"finds service"| VS
    VS -->|"managed by"| VD
    VM -->|"calls"| MK
    MK -->|"initializes"| VB
    VB -->|"configures"| LB
    AppProc -->|"executes"| VC
    CM -->|"IPC"| VS
    MA -->|"uses"| CM
```

Sources: [zygisk/src/main/cpp/module.cpp:76-136](), [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-60](), [daemon/src/main/jni/logcat.cpp:61-89](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:20-27]()

---

## Inversion of Control & JNI Boundaries

Vector relies heavily on an **Inversion of Control (IoC)** pattern. The native hooking engine (`libnative.a`) does not decide how or when to load frameworks; instead, consumers implement the `vector::native::Context` contract [native/include/core/context.h:34-76]().

In `VectorModule`, `Context` concrete implementations provide:
- `LoadDex`: Loads the framework DEX into memory using `InMemoryDexClassLoader` [zygisk/src/main/cpp/module.cpp:92-92]().
- `SetupEntryClass`: Resolves the obfuscated Java entry point (`Main.kt`) within the created class loader [zygisk/src/main/cpp/module.cpp:94-102]().

The JNI boundary facilitates cross-language method invocation between native ART hooks and the Kotlin-based `VectorChain` interceptor pipeline.

Sources: [zygisk/src/main/cpp/module.cpp:76-102](), [native/include/core/context.h:34-76](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:54-71]()

---

## Subsystem Overviews and Child Pages

### Hooking Stack
Layered native hooking architecture encompassing Dobby inline hooks, LSPlt PLT hooking, and LSPlant for managing ART-managed Java methods.
For details, see [Hooking Stack](#2.1).
Sources: [README.md:18-18](), [zygisk/src/main/cpp/module.cpp:118-131]()

### IPC Architecture
Multi-layered IPC strategy including daemon binder bootstrapping through `system_server`, app rendezvous via activity service proxying, module binder push, and UNIX/abstract sockets for CLI and `dex2oat`.
For details, see [IPC Architecture](#2.2).
Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:81-95](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:114-144](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:97-124]()

### AIDL Service Contracts
Defines daemon and manager AIDL interfaces including `IVectorDaemon`, `IFrameworkService`, `IModuleService`, `IProcessChannel`, `IRemotePreferenceCallback`, `IManagerService`, and shared parcelables (`LoadedModule`, `ScopeEntry`, `DeviceUser`, `ModuleLoadFailure`, `HotReloadOutcome`).
For details, see [AIDL Service Contracts](#2.3).
Sources: [daemon/proguard-rules.pro:12-14](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:1-30]()

---

