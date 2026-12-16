<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [zygisk/changelog.md](zygisk/changelog.md)
- [zygisk/module/module.prop](zygisk/module/module.prop)
- [zygisk/update.json](zygisk/update.json)

</details>



Vector is a high-performance **Zygisk module** that provides an **ART hooking framework** for modern Android. It delivers an Xposed-compatible API layer built on top of the [LSPlant](https://github.com/JingMatrix/LSPlant) native hooking engine, allowing developers to modify system and application behavior in-memory [README.md:18-20](). 

The framework supports devices running **Android 8.1 through Android 17 Beta** and requires a root environment with Zygisk enabled, such as Magisk or KernelSU [README.md:26-30](). Vector is licensed under the **GNU General Public License v3 (GPLv3)** [README.md:120-121]().

Sources: [README.md:18-30](), [README.md:120-121]()

---

## Major Subsystems

Vector's architecture is divided into several specialized subsystems coordinated via inter-process communication (IPC) and native libraries:

1. **Zygisk Module (`zygisk/`):** The initial injection vector. It runs inside every forked process via Zygisk, using a C++ IPC bridge (`ipc_bridge.cpp`) to rendezvous with the root daemon and loading the framework DEX in-memory [README.md:18-20]().
2. **Daemon Subsystem (`daemon/`):** A root-privileged out-of-process coordinator launched via `app_process`. It manages module states, application scopes, and provides IPC services (`VectorService`, `ManagerService`) [zygisk/changelog.md:10-15]().
3. **Xposed/Legacy API (`xposed/` & `legacy/`):** The bridge between the native ART hooking engine and module developers. It implements both modern `libxposed` (supporting API 102 hot-reloading) and the classic `de.robv.android.xposed` compatibility layer [README.md:80-88](), [zygisk/changelog.md:10-11]().
4. **Manager App (`manager/` & `manager-ui/`):** A Jetpack Compose-based user interface allowing users to toggle modules, configure scopes, view logs, and monitor framework health [README.md:39-40]().
5. **Native Library (`native/`):** A static C++23 library (`libnative.a`) providing core engine contracts (`core::Context`), ELF symbol resolution, thread-safe method hook maps (`HookBridge`), and binary XML rewriting (`ResourcesHook`) [external/CMakeLists.txt:5]().

**Diagram: System Architecture to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Zygote Process"
        Zygisk["Zygisk Module C++ Entry"]
        ZygiskBridge["zygisk/src/main/cpp/ipc_bridge.cpp"]
        ZygiskBridge -->|"In-Memory Load"| FrameworkDex["Framework DEX"]
    end

    subgraph "Root Daemon Process"
        VectorDaemon["daemon/.../VectorDaemon.kt"]
        VectorService["daemon/.../ipc/VectorService.kt"]
        ConfigCache["daemon/.../data/ConfigCache.kt"]
        VectorDaemon --> VectorService
        VectorService --> ConfigCache
    end

    subgraph "Application Process"
        XposedAPI["xposed/libxposed API 102"]
        LegacyAPI["legacy/ Xposed Compatibility"]
        VectorHooker["VectorNativeHooker JNI"]
        XposedAPI --> VectorHooker
        LegacyAPI --> XposedAPI
    end

    subgraph "Manager Process"
        ManagerApp["org.matrix.vector.manager (manager/)"]
        ServiceLocator["manager/.../ServiceLocator.kt"]
    end

    ZygiskBridge <==>|"Binder IPC"| VectorService
    ServiceLocator <==>|"Binder IPC"| VectorService
    VectorHooker <==>|"LSPlant / Dobby"| ART["Android Runtime (ART)"]
```
Sources: [README.md:18-20](), [zygisk/changelog.md:1-18](), [external/CMakeLists.txt:5]()

---

## Hooking Stack

Vector uses a multi-layered native hooking architecture combining inline hooks, PLT redirection, and ART method instrumentation to intercept both managed Java execution and native code paths [README.md:18]().

**Diagram: Hooking Stack Composition and Code Components**

```mermaid
graph BT
    subgraph "Managed Space"
        XposedBridge["XposedBridge / libxposed"]
    end

    subgraph "Native Space (C++)"
        LSPlant["lsplant (ART Method Hooking)"]
        LSPlt["lsplt (Procedure Linkage Table)"]
        Dobby["dobby (Inline Binary Hooking)"]
    end

    XposedBridge --> LSPlant
    LSPlant --> Dobby
    LSPlant --> LSPlt
    ART_Methods["ART Method Tables"] --- LSPlant
    Native_Symbols["Native Symbol GOT/PLT"] --- LSPlt
    Instruction_Stream["Binary Instructions"] --- Dobby
```
Sources: [README.md:18-22](), [external/CMakeLists.txt:23-30](), [.gitmodules:1-15]()

---

## Child Pages

For detailed information on getting started, building, configuring, and deploying the framework, refer to the child pages:

- **1.1. Getting Started:** Covers cloning with submodules (`.gitmodules`), building with Gradle/NDK, flashing the Zygisk release zip, installing the manager app, and inspecting configuration files like `zygisk/module/module.prop`, `service.sh`, and `update.json` [README.md:33-40](), [zygisk/update.json:1-6](), [zygisk/module/module.prop:1-7]().
- **1.2. Repository Configuration:** Covers repository-level files such as `.gitignore`, `.gitattributes`, GitHub issue templates, Dependabot workflows, Crowdin translation synchronization (`crowdin.yml`), and GPLv3 licensing terms [README.md:120-121]().

Sources: [README.md:33-40](), [.gitmodules:1-27](), [zygisk/update.json:1-6](), [zygisk/module/module.prop:1-7]()

---

