<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 8 Hidden API Stubs · fetched 2026-11-16 -->

# Hidden API Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hiddenapi/stubs/build.gradle.kts](hiddenapi/stubs/build.gradle.kts)
- [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java](hiddenapi/stubs/src/main/java/android/annotation/NonNull.java)

</details>



The `hiddenapi/` module provides compile-time access to restricted or non-public Android framework APIs. Because the Vector framework operates at a low level—interacting directly with the system server, managing process lifecycles, and manipulating resources—it requires access to classes and methods that are not part of the public Android SDK.

This module is split into two primary components:
1.  **Stubs (`hiddenapi/stubs`)**: Pure Java declarations and annotations (such as `android.annotation.NonNull`) of internal platform classes and interfaces used to satisfy the compiler [hiddenapi/stubs/build.gradle.kts:1-4](), [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38]().
2.  **Bridge (`hiddenapi/bridge`)**: A runtime accessor module providing a stable interface for calling hidden methods without per-call-site reflection overhead.

For a detailed exploration of individual sub-modules, refer to the child pages:
- [Framework Service Stubs](#8.1) — Key stub interfaces (`IActivityManager`, `INotificationManager`, `ActivityThread`, `SELinux`, etc.) and their daemon/zygisk call sites.
- [Hidden API Bridge](#8.2) — Runtime accessors, reflection avoidance strategies, and build configuration via `compileOnly`.

---

### Purpose and Scope

By using stubs instead of heavy reflection for every internal call, the codebase remains type-safe and readable. The daemon and legacy layers can invoke methods on `IActivityManager`, `INotificationManager`, and `ActivityThread` as if they were public APIs. At runtime, these compile-time stubs resolve to the actual framework implementations.

**API Access Path**
```mermaid
graph TD
    subgraph "Vector Framework (Compile Time)"
        A["Daemon / Legacy Layer"] -- "Calls" --> B["Hidden API Stubs"]
    end

    subgraph "Android Framework (Runtime)"
        C["Internal Platform API"]
    end

    subgraph "Bridge Layer"
        D["HiddenApiBridge"] -- "Version Check" --> C
    end

    B -. "Symbol Resolution" .-> C
    A -- "Complex Access" --> D
```
**Sources:**
* [hiddenapi/stubs/build.gradle.kts:1-4]()
* [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38]()

---

### Core Sub-modules and Child Page Links

#### 8.1 Framework Service Stubs
The stubs sub-module contains "shadow" versions of Android framework interfaces and classes. These files declare method signatures without runtime implementations (usually throwing `UnsupportedOperationException`). 

For complete documentation on stub interfaces (`IActivityManager`, `IUidObserver`, `INotificationManager`, `IServiceManager`, `IClientCallback`, `IServiceConnection`, `IContentProvider`, `ActivityThread`, `SELinux`) and their consumer call sites, see [Framework Service Stubs](#8.1).

#### 8.2 Hidden API Bridge
The `hiddenapi/bridge` module supplies runtime accessors (`HiddenApiBridge`) that circumvent strict SDK restrictions on newer Android versions, avoiding per-call-site reflection overhead and leveraging `compileOnly` build wiring (`hiddenapi/stubs/build.gradle.kts`).

For details on the implementation of runtime accessors and build configurations, see [Hidden API Bridge](#8.2).

**Sources:**
* [hiddenapi/stubs/build.gradle.kts:1-4]()
* [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38]()

---

### Key Classes and Interfaces Summary

| Category | Class/Interface | Purpose |
| :--- | :--- | :--- |
| **Activity Manager** | `IActivityManager` | Broadcasts, starting activities, and force-stopping packages [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:35](). |
| **Notification** | `INotificationManager` | Enqueueing and cancelling framework-level notifications [hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:11](). |
| **App Thread** | `ActivityThread` | Accessing the system context and current process metadata [hiddenapi/stubs/src/main/java/android/app/ActivityThread.java:9](). |
| **Annotations** | `NonNull` | Marker annotation denoting non-null constraints on parameters, fields, and methods [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38](). |
| **Bridge** | `HiddenApiBridge` | Static wrappers for version-sensitive internal calls [hiddenapi/bridge/src/main/java/hidden/HiddenApiBridge.java:49](). |

**Sources:**
* [hiddenapi/stubs/build.gradle.kts:1-4]()
* [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38]()

---

### Code Entity Mapping

This diagram maps specific hidden API entities to their roles within the Vector Framework's internal operations.

**System Entity Mapping**
```mermaid
classDiagram
    class "IActivityManager" {
        +broadcastIntent()
        +forceStopPackage()
        +getContentProviderExternal()
    }
    class "ActivityThread" {
        +currentActivityThread()
        +getSystemContext()
    }
    class "HiddenApiBridge" {
        +Resources_setImpl()
        +AssetManager_addAssetPath()
        +Os_ioctlInt()
    }
    class "SELinux" {
        +checkSELinuxAccess()
        +setFileContext()
    }

    "IActivityManager" <.. "VectorService" : "Process Control"
    "ActivityThread" <.. "VectorBootstrap" : "Context Retrieval"
    "HiddenApiBridge" <.. "XResources" : "Resource Injection"
    "SELinux" <.. "FileSystem" : "Labeling"
```

**Sources:**
* [hiddenapi/stubs/src/main/java/android/annotation/NonNull.java:37-38]()
* [hiddenapi/stubs/build.gradle.kts:1-4]()

---

