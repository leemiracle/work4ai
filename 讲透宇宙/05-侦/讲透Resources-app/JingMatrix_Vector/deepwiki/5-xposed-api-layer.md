<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 5 Xposed API Layer · fetched 2026-11-16 -->

# Xposed API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/src/main/java/org/matrix/vector/Startup.java](legacy/src/main/java/org/matrix/vector/Startup.java)
- [xposed/README.md](xposed/README.md)
- [xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorStartup.kt](xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorStartup.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt](xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/LoadedApkHookers.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hookers/LoadedApkHookers.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt)

</details>



The Xposed API Layer bridges the Vector framework's native ART hooking engine and module developers. It comprises two main sub-modules: `xposed/`, which implements the modern `libxposed` standard, and `legacy/`, which maintains backward compatibility with the classic `de.robv.android.xposed` API surface. This layer handles method interception, dependency injection contracts, process initialization, lifecycle event dispatching, and secure in-memory classloading.

---

### Startup Flow and Dependency Injection

Framework initialization begins when the Zygisk native bridge loads the framework into a target process and invokes `Startup.initXposed` [legacy/src/main/java/org/matrix/vector/Startup.java:32-42](). This routine registers the `LegacyDelegateImpl` into `VectorBootstrap` [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt:53-67](), decoupling the modern framework core from legacy module logic. 

Following initialization, `VectorStartup.bootstrap` [xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorStartup.kt:43-125]() deploys core interceptors into key runtime components such as `LoadedApk` [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/LoadedApkHookers.kt:90-165]() and `ActivityThread` [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt:10-23]().

**Startup and Dependency Injection Flow**
```mermaid
graph TD
    A["Startup.initXposed"] --> B["VectorBootstrap.init"]
    B --> C["LegacyDelegateImpl"]
    A --> D["VectorStartup.init"]
    E["Startup.bootstrapXposed"] --> F["VectorStartup.bootstrap"]
    F --> G["AppAttachHooker"]
    G --> H["VectorBootstrap.withLegacy"]
    H --> I["LegacyFrameworkDelegate.loadModules"]
```
Sources: [legacy/src/main/java/org/matrix/vector/Startup.java:12-43](), [xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorStartup.kt:17-126](), [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt:53-67]()

---

### Hooking Stack and Interceptor Chain

The modern implementation uses `VectorHookBuilder` to bundle targets, priorities, and `ExceptionMode` configurations into immutable `VectorHookRecord` objects [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:19-24](). When a hooked method executes, `VectorChain` manages the recursive `proceed()` state machine, enforcing exception policies across interceptors [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:30-142]().

**Interceptor Chain Execution**
```mermaid
graph TD
    A["VectorNativeHooker.callback"] --> B["VectorChain.internalProceed"]
    B --> C{hookIndex >= hooks.size?}
    C -- "Yes" --> D["executeDownstream (Terminal/Original)"]
    C -- "No" --> E["VectorHookRecord.hooker.intercept"]
    E --> F["VectorChain.proceed"]
    F --> B
```
Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:30-142]()

---

### In-Memory Classloading and Isolation

Module DEX files are loaded directly into memory using `VectorModuleClassLoader` via shared memory (`ashmem`) to avoid disk footprints and bypass filesystem-based anti-cheat inspection [xposed/README.md:33-38](). The classloader isolates module classes within the framework's class hierarchy and resolves resources dynamically using a custom stream handler [xposed/README.md:33-38]().

Sources: [xposed/README.md:33-38]()

---

### Sub-Modules

- **[Modern libxposed Implementation](#5.1)** — Details the `xposed/` module, including `VectorHookBuilder`, `VectorNativeHooker`, `VectorChain`, the `Invoker` system, and `VectorModuleClassLoader`.
- **[Legacy Xposed Compatibility Layer](#5.2)** — Details the `legacy/` module, including `de.robv.android.xposed` bindings, structural reflection caching, `XSharedPreferences`, and `XResources`.

---

