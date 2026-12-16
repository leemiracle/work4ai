<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 3 Zygisk Module · fetched 2026-11-16 -->

# Zygisk Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [xposed/build.gradle.kts](xposed/build.gradle.kts)
- [zygisk/build.gradle.kts](zygisk/build.gradle.kts)
- [zygisk/src/main/cpp/include/ipc_bridge.h](zygisk/src/main/cpp/include/ipc_bridge.h)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)
- [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt](zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt)

</details>



The `zygisk/` Gradle module serves as the primary entry point for the Vector framework into the Android OS. It leverages the Zygisk API to inject native and Java components into every forked process, including `system_server` and all third-party applications. Its primary responsibility is to bootstrap the framework environment by establishing a Binder connection to the Vector daemon, fetching the framework DEX, and initializing the hooking engine.

For details on the native IPC bridge, see [Zygisk C++ IPC Bridge (#3.1)](). For details on Kotlin-side hookers and SELinux policies, see [Parasitic Manager and Device Hookers (#3.2)]().

### Core Architecture

The module is a hybrid C++/Kotlin component. The native side handles the low-level Zygisk lifecycle and IPC, while the Kotlin side manages high-level framework initialization and parasitic manager support.

Diagram: Vector Process Injection Flow
```mermaid
graph TD
    Z["zygisk::ModuleBase"] -- "onLoad" --> VM["VectorModule (zygisk/src/main/cpp/module.cpp)"]
    VM -- "preAppSpecialize" --> Filter{"UID Filter"}
    Filter -- "Target Process" --> IPC["IPCBridge::RequestAppBinder (zygisk/src/main/cpp/ipc_bridge.cpp)"]
    IPC -- "Binder Call" --> Daemon["Vector Service (Daemon)"]
    Daemon -- "Return DEX FD" --> VM
    VM -- "LoadDex" --> IMDCL["InMemoryDexClassLoader (Java)"]
    IMDCL -- "Entry Point" --> Main["Main.forkCommon (zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt)"]
    Main -- "Init" --> Xposed["Xposed Framework"]
```
Sources: [zygisk/src/main/cpp/module.cpp:76-136](), [zygisk/src/main/cpp/ipc_bridge.cpp:133-160](), [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-32]()

---

## Native Entry Point: VectorModule

The `VectorModule` class is the central orchestrator in the native layer. It inherits from `zygisk::ModuleBase` to receive lifecycle events and `vector::native::Context` to access the core injection engine.

- **Lifecycle Management**: Implements `onLoad`, `preAppSpecialize`, and `postAppSpecialize` to determine if a process should be injected [zygisk/src/main/cpp/module.cpp:78-82]().
- **UID Filtering**: To maintain system stability, the module explicitly skips isolated processes (UIDs `99000-99999`), application zygotes (`90000-98999`), and specific system UIDs like `SHARED_RELRO_UID` [zygisk/src/main/cpp/module.cpp:21-33]().
- **DEX Loading**: Implements the virtual `LoadDex` method, which creates a `dalvik.system.InMemoryDexClassLoader` using a `DirectByteBuffer` to load the framework DEX directly from memory without writing it to disk [zygisk/src/main/cpp/module.cpp:142-180]().

Sources: [zygisk/src/main/cpp/module.cpp:15-136]()

---

## Zygisk C++ IPC Bridge

The `IPCBridge` class handles low-level Binder transaction interception and communication with the Vector daemon. Because injected modules execute inside arbitrary processes, `IPCBridge` uses a rendezvous pattern via system services like `activity` to negotiate application-specific Binders and retrieve framework components.

For comprehensive technical details on native IPC interception, module specialization callbacks, UID filtering, and in-memory DEX loading, see [Zygisk C++ IPC Bridge (#3.1)]().

Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:34-80](), [zygisk/src/main/cpp/include/ipc_bridge.h:24-93]()

---

## Parasitic Manager and Device Hookers

Vector supports a "parasitic" mode where the Manager UI is injected into an existing host application rather than installed as a standalone APK. The Kotlin layer under `zygisk/` provides specialized hookers like `ParasiticManagerHooker`, `ParasiticManagerSystemHooker`, and `GrapheneDclHooker` to manage process redirection and system service resolution. These are paired with SELinux rules in `zygisk/module/sepolicy.rule` and initialization scripts in `service.sh`.

For details on the parasitic manager architecture, device hookers, and SELinux integration, see [Parasitic Manager and Device Hookers (#3.2)]().

Sources: [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:38-42](), [zygisk/module/sepolicy.rule:1-16]()

---

## Kotlin Entry Point: Main.kt

Once the native layer has loaded the framework DEX, it invokes the Java-side entry point: `org.matrix.vector.core.Main.forkCommon`. This unifies initialization for both `system_server` and standard applications.

Diagram: Code Entity Mapping for Framework Initialization
```mermaid
graph TD
    VM["VectorModule LoadDex (zygisk/src/main/cpp/module.cpp)"] --> Main["Main.forkCommon (zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt)"]
    Main --> SystemBranch{"isSystem == true?"}
    SystemBranch -->|Yes| SysHook["ParasiticManagerSystemHooker & GrapheneDclHooker"]
    SystemBranch -->|No / After| InitX["Startup.initXposed"]
    InitX --> CheckMgr["BuildConfig.ManagerPackageName check"]
    CheckMgr -->|Is Manager Host| Parasitic["ParasiticManagerHooker.start()"]
    CheckMgr -->|Third-Party App| Bootstrap["Startup.bootstrapXposed()"]
```
Sources: [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-65]()

| Code Entity | System Role |
| :--- | :--- |
| `Main.forkCommon` | Unified entry point for apps and `system_server` [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:26]() |
| `Startup.initXposed` | Initializes the Xposed bridge and API mapping [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:40]() |
| `VectorServiceClient` | Fetches global configuration (e.g., log muting) from the daemon [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:43]() |
| `ParasiticManagerHooker` | Applied if the current process is the designated Manager host [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:50]() |

Sources: [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-60]()

---

## Module Packaging Under zygisk/module

The `zygisk/` Gradle module packages its outputs into a flashable Magisk/KernelSU module structure via custom Gradle tasks (such as `zipAll` and variant-specific sync tasks) defined in `zygisk/build.gradle.kts`. 

- **Module Metadata**: `zygisk/module/module.prop` defines module identity, version properties, and descriptions.
- **Service Scripts**: `service.sh` and `action.sh` handle post-boot daemon execution and user actions.
- **Binaries and APKs**: Bundles `libzygisk.so` under `lib/`, the daemon and manager APKs under staging directories, and native binaries under `bin/`.

Sources: [zygisk/build.gradle.kts:91-170]()

---

