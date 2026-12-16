<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 4 Daemon Subsystem · fetched 2026-11-16 -->

# Daemon Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/README.md](daemon/README.md)
- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/AndroidManifest.xml](daemon/src/main/AndroidManifest.xml)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



The **Daemon Subsystem** (implemented in the `daemon/` module) is a standalone, root-privileged Dalvik executable bootstrapped via `app_process` [daemon/README.md:3-3](). It operates outside the standard Android application sandbox to serve as the central coordinator, state manager, and Inter-Process Communication (IPC) asset server for the Vector framework [daemon/README.md:3-5]().

Target processes, which are constrained by SELinux and sandbox restrictions, cannot safely access configuration files or databases directly. The daemon offloads these operations, providing an IPC backend that serves memory-mapped resources, configuration states, and native file descriptors to target applications [daemon/README.md:5-5]().

## Core Components and Entry Point

The daemon's lifecycle is managed by `org.matrix.vector.daemon.VectorDaemon.kt`. It initializes the environment, starts native servers, and establishes the primary IPC bridge with the `system_server`.

*   **Main Entry Point**: `VectorDaemon.main` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:82-83]() initializes the main looper, preloads framework DEX files, and squats on a proxy service name (e.g., `serial`) to intercept `system_server` communication [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:110-120]().
*   **Concurrency Model**: The daemon uses Kotlin Coroutines with a `SupervisorJob` and `Dispatchers.IO` to ensure that background I/O operations do not block the main thread or IPC Binder thread pools [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:38-44]().
*   **System Integration**: It uses `ActivityThread.systemMain()` to initialize system frameworks within the daemon process, allowing it to interact with Android services like `PackageManager` and `ActivityManager` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:125-125]().

### Code Entity Mapping: Daemon Bootstrap
| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Main Entry** | `org.matrix.vector.daemon.VectorDaemon.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:37-37]() | Orchestrates startup, looper, and bridge injection. |
| **Primary Service** | `org.matrix.vector.daemon.VectorService.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-32]() | Implements `IVectorDaemon.Stub()` for system-wide coordination. |
| **System Proxy** | `org.matrix.vector.daemon.ipc.SystemServerService.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:98-98]() | Intercepts system service registration to establish IPC. |
| **State Manager** | `org.matrix.vector.daemon.data.ConfigCache.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-29]() | Manages the atomic swap of the `DaemonState`. |

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:38-126](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-32](), [daemon/README.md:3-5]()

## Architecture Overview

The daemon's architecture is divided into specialized packages handling data, IPC, and environmental monitoring.

Diagram: Daemon Subsystem Entity Mapping
```mermaid
graph TD
    subgraph "RootDaemonProcess"
        VD["VectorDaemon.main()"] --> CC["ConfigCache.requestCacheUpdate()"]
        VD --> VS["VectorService.asBinder()"]
        VD --> SSS["SystemServerService.registerProxyService()"]
        
        subgraph "IPC Services"
            VS --> FS["FrameworkService"]
            VS --> MS["ManagerService"]
            VS --> MAS["ModuleAppService"]
        end
        
        subgraph "Data & State"
            CC --> DS["DaemonState"]
            CC --> MD["ModuleDatabase"]
            CC --> FSYS["FileSystem"]
        end
        
        subgraph "Native Environment"
            VD --> LM["LogcatMonitor.start()"]
            VD --> D2O["Dex2OatServer.start()"]
            VD --> CLI["CliSocketServer.start()"]
        end
    end

    ZygiskModule["ZygiskModule"] <==> SSS
    TargetApp["TargetApp"] <==> FS
    ManagerApp["ManagerApp"] <==> MS
```
Sources: [daemon/README.md:9-23](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:114-120]()

## Key Subsystems

### [Daemon IPC Services](#4.1)
The daemon utilizes a multi-layered IPC design. It does not register standard services with `ServiceManager` but instead intercepts transactions.
*   **VectorService**: Implements `IVectorDaemon.Stub` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-32]() to coordinate process attachments and intent broadcasts.
*   **System Server Bridge**: Uses `SystemServerService` [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:98-98]() to intercept system service registrations and establish early bindings [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:107-124]().
*   **Manager and Module Services**: Provides dedicated AIDL service handlers like `ManagerService` and `ModuleAppService` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:25-28]() for application-level interactions.

For details, see [Daemon IPC Services](#4.1).

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-33](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:98-107]()

### [Native Environment Subsystems](#4.2)
The daemon manages native C++ components to bypass Android limitations and monitor system states:
*   **Logcat Monitoring**: Implemented in `logcat.cpp` [daemon/README.md:13-13]() to provide log parsing and filtering capabilities directly from log buffers.
*   **AOT Compilation & Dex2Oat**: Operates `Dex2OatServer` [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt]() alongside `dex2oat.cpp` [daemon/README.md:13-13]() to intercept ART compiler invocations and prevent method inlining.

For details, see [Native Environment Subsystems](#4.2).

Sources: [daemon/README.md:13-13](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:118-118]()

### [Daemon Data and State Management](#4.3)
The daemon employs an atomic swap pattern for its configuration state to ensure thread safety without heavy locking.
*   **DaemonState**: An immutable snapshot container (`DaemonState.kt`) [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:13-33]() holding enabled modules and process scopes.
*   **ConfigCache**: Monitors configuration changes and updates the global state via conflated coroutine channels (`ConfigCache.kt`) [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-45]().
*   **Database & FileSystem**: Relies on `ModuleDatabase.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt:37-37]() and `Database.kt` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:13-14]() for persistent storage schema management.

For details, see [Daemon Data and State Management](#4.3).

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-64](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:13-33]()

### [Daemon Resources and Localization](#4.4)
The daemon maintains local string resources utilized for system notifications and UI alerts, synchronized across more than 40 translation directories via Crowdin integration.

For details, see [Daemon Resources and Localization](#4.4).

Sources: [daemon/README.md:18-18]()

---

