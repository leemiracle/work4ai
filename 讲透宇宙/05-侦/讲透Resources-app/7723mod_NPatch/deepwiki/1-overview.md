<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)

</details>



## Purpose and Scope

This document provides a high-level introduction to NPatch, a rootless Xposed framework implementation. It covers the fundamental architecture, core concepts, distribution artifacts, and operational workflow. For detailed information about specific subsystems, refer to:
- Build system and development: [Build System](#6.1)
- Patching internals: [Patching Engine](#4.1)
- Runtime initialization: [Runtime Loading System](#4.2)
- Manager application: [Manager Android Application](#5.2)

**Sources:** [README.md:1-52]()

---

## What is NPatch

NPatch is a rootless implementation of the LSPosed framework that integrates Xposed API functionality by injecting DEX files and native libraries directly into target APKs [README.md:7-9](). Unlike traditional Xposed frameworks that require system-level modifications, NPatch operates entirely within the Android application sandbox. It is based on the **Vector** core foundation [manager/src/main/res/values/strings.xml:30]().

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Root-free Operation** | No system modifications required; operates in application space [README.md:9]() |
| **Vector Core** | Built on the Vector framework architecture [manager/src/main/res/values/strings.xml:30](), [manager/src/main/res/values/strings.xml:45]() |
| **APK Patching** | Modifies target applications by inserting DEX and SO files [README.md:7]() |
| **Android Support** | Minimum Android 9, maximum aligned with LSPosed core [README.md:13-14]() |
| **Dual Interfaces** | Command-line tool (`npatch.jar`) and Android manager app (`manager.apk`) [README.md:24-31]() |

**Sources:** [README.md:7-14](), [README.md:24-31](), [manager/src/main/res/values/strings.xml:30-45]()

---

## Distribution Artifacts

NPatch produces two primary distribution artifacts from the build pipeline:

### npatch.jar (Command-Line Interface)

A standalone Java archive providing command-line access to the patching engine.

**Usage:**
```bash
java -jar npatch.jar [options] <input.apk>
```
[README.md:25-26]()

### manager.apk (Android Application)

A full-featured Android application with a modern UI for patching and managing applications. It initializes via `LSPApplication` [manager/src/main/AndroidManifest.xml:21]().

**Package:** `top.nkbe.npatch.manager` (implied by provider authority [manager/src/main/AndroidManifest.xml:92]())

**Sources:** [README.md:28-30](), [manager/src/main/AndroidManifest.xml:20-101]()

---

## Core Concepts

### Patch Modes

NPatch supports two distinct operational modes that determine how patched applications interact with modules:

#### Local Mode
- Modules are **not embedded** in the patched APK [manager/src/main/res/values/strings.xml:97]().
- Module scope can be changed dynamically without re-patching [manager/src/main/res/values/strings.xml:98]().
- Requires NPatch Manager to be installed on the device [manager/src/main/res/values/strings.xml:98]().
- Uses `ConfigProvider` [manager/src/main/AndroidManifest.xml:91-94]() for runtime module configuration.

#### Integrated Mode
- Modules are **embedded** directly into the patched APK [manager/src/main/res/values/strings.xml:99]().
- Patched app operates standalone without requiring the Manager [manager/src/main/res/values/strings.xml:100]().
- Module configuration is static; changes require re-patching [manager/src/main/res/values/strings.xml:100]().

**Sources:** [manager/src/main/res/values/strings.xml:97-101](), [manager/src/main/AndroidManifest.xml:91-94]()

### Signature Bypass Levels

NPatch implements graduated signature verification bypass to allow patched apps to run despite signature mismatches:

| Level | Name | Mechanism |
|-------|------|-----------|
| **lv0** | None | No bypass processing [manager/src/main/res/values/strings.xml:102-103]() |
| **lv1** | Basic | Java IO and Native `openat`/`openat64` redirection to original APK [manager/src/main/res/values/strings.xml:104-105]() |
| **lv2** | High | Restores `AppComponentFactory`, hooks `getPackageArchiveInfo` and `hasSigningCertificate` [manager/src/main/res/values/strings.xml:106-107]() |
| **lv3** | Extreme | Hooks `PackageInfo(Parcel)` constructor to cover Binder deserialization [manager/src/main/res/values/strings.xml:108-109]() |

**Sources:** [manager/src/main/res/values/strings.xml:101-109]()

---

## High-Level Architecture

### Three-Phase System Operation

```mermaid
graph TB
    subgraph Phase1["Phase 1: Build & Distribution"]
        MetaLoaderModule["meta-loader module<br/>produces metaloader.dex"]
        PatchLoaderModule["patch-loader module<br/>produces loader.dex + libnpatch.so"]
        
        MetaLoaderModule --> AssetBundle["out/assets/npatch/<br/>metaloader.dex<br/>loader.dex<br/>libnpatch.so"]
        PatchLoaderModule --> AssetBundle
        
        AssetBundle --> ManagerAPK["manager.apk<br/>LSPApplication"]
        AssetBundle --> CLIJAR["npatch.jar<br/>CLI Tool"]
    end
    
    subgraph Phase2["Phase 2: Application Patching"]
        UserInput["User Input<br/>Target APK + Config"]
        NPatchClass["NPatch.java<br/>Main Orchestrator"]
        ApkZLib["apkzlib<br/>ZIP manipulation"]
        
        UserInput --> NPatchClass
        NPatchClass --> ApkZLib
        
        NPatchClass --> ManifestMod["AndroidManifest.xml<br/>inject appComponentFactory"]
        NPatchClass --> InjectDex["Inject metaloader.dex<br/>as classes.dex"]
        NPatchClass --> EmbedAssets["Embed assets/npatch/<br/>config.json<br/>loader.dex<br/>libnpatch.so"]
        
        ManifestMod --> PatchedAPK["Patched APK"]
        InjectDex --> PatchedAPK
        EmbedAssets --> PatchedAPK
    end
    
    subgraph Phase3["Phase 3: Runtime Execution"]
        AndroidLaunch["Android System<br/>App Launch"]
        StubFactory["LSPAppComponentFactoryStub<br/>Entry Point"]
        PatchLoaderCpp["patch_loader.cpp<br/>PatchLoader::Load()"]
        LSPAppLoad["LSPApplication.java<br/>onLoad()"]
        
        AndroidLaunch --> StubFactory
        StubFactory --> PatchLoaderCpp
        PatchLoaderCpp --> LSPAppLoad
        
        LSPAppLoad --> ModuleService{Mode?}
        ModuleService -->|Local| ConfigProviderIPC["ConfigProvider<br/>top.nkbe.npatch.manager.provider.config"]
        ModuleService -->|Integrated| EmbeddedModules["Embedded Modules"]
        
        ConfigProviderIPC --> XposedInit["Xposed Initialization"]
        EmbeddedModules --> XposedInit
    end
```

**Diagram: Three-Phase Architecture with Code Entity Mapping**

This diagram shows the NPatch lifecycle. The system operates in three phases: (1) **Build** where components are compiled into assets, (2) **Patching** where `NPatch.java` uses `apkzlib` to modify target APKs, and (3) **Runtime** where `LSPAppComponentFactoryStub` triggers the loading of native code (`patch_loader.cpp`) and initialization of the Xposed environment.

**Sources:** [README.md:7-31](), [manager/src/main/AndroidManifest.xml:21-94]()

---

### Core Component Topology

```mermaid
graph TB
    subgraph PatchingComponents["Patching Components (patch module)"]
        NPatchJava["NPatch.java<br/>Main patching orchestrator"]
    end
    
    subgraph MetaLoaderComponents["meta-loader Module"]
        LSPAppComponentFactoryStub["LSPAppComponentFactoryStub.java<br/>AppComponentFactory proxy"]
    end
    
    subgraph PatchLoaderComponents["patch-loader Module"]
        LSPApplicationLoader["LSPApplication.java<br/>Java initialization entry"]
        PatchLoaderCpp["patch_loader.cpp<br/>Native JNI entry point"]
    end
    
    subgraph ManagerComponents["manager Module"]
        MainActivity["MainActivity.kt<br/>UI entry point"]
        ConfigProviderClass["ConfigProvider.kt<br/>top.nkbe.npatch.manager.provider.config"]
        ModuleService["ModuleService.kt<br/>Binder service"]
        
        MainActivity --> ConfigProviderClass
    end
    
    NPatchJava --> LSPAppComponentFactoryStub
    LSPAppComponentFactoryStub --> PatchLoaderCpp
    PatchLoaderCpp --> LSPApplicationLoader
    LSPApplicationLoader -.->|"IPC Query"| ConfigProviderClass
    LSPApplicationLoader -.->|"IPC Binder"| ModuleService
```

**Diagram: Core Component Topology with Code Entities**

This diagram maps the major subsystems to their implementing classes. `NPatch.java` orchestrates the injection of `LSPAppComponentFactoryStub`. At runtime, this stub calls native code in `patch_loader.cpp`, which initializes `LSPApplication`. The patched application communicates with the Manager's `ConfigProvider` and `ModuleService` for configuration and module management.

**Sources:** [manager/src/main/AndroidManifest.xml:67-94](), [README.md:7-30]()

---

## Operational Workflow Overview

```mermaid
sequenceDiagram
    participant User
    participant Manager as manager.apk
    participant Patcher as NPatch.java
    participant Target as Target APK
    participant Patched as Patched App
    
    User->>Manager: Select APK + Configure
    Manager->>Patcher: patch(inputApk, config)
    
    Patcher->>Target: Modify Manifest<br/>(inject appComponentFactory)
    Patcher->>Target: Inject metaloader.dex<br/>(as classes.dex)
    Patcher->>Target: Embed assets/npatch/
    
    User->>Patched: Launch App
    Patched->>Patched: LSPAppComponentFactoryStub starts
    Patched->>Patched: Load libnpatch.so
    Patched->>Patched: Load loader.dex
    
    alt Local Mode
        Patched->>Manager: Query ConfigProvider IPC
        Manager-->>Patched: Return Config
    end
    
    Patched->>Patched: Initialize Xposed
```

**Diagram: End-to-End Operational Workflow**

This sequence diagram illustrates the flow from patching to execution. `NPatch.java` handles the APK modification. At runtime, the injected `LSPAppComponentFactoryStub` acts as the bootstrap, loading native and Java components before querying the Manager (in Local Mode) to finalize the environment setup.

**Sources:** [manager/src/main/res/values/strings.xml:94-101](), [manager/src/main/AndroidManifest.xml:91-94]()

---

## Credits and Attribution

NPatch is built upon the following projects:
- **LSPosed**: Core framework foundation [README.md:43]()
- **Vector**: Framework core foundation [manager/src/main/res/values/strings.xml:30](), [manager/src/main/res/values/strings.xml:45]()
- **Xpatch**: Fork source [README.md:44]()
- **Apkzlib**: Repacking tool [README.md:45]()
- **Shizuku**: Optional extension for privileged operations [manager/src/main/res/values/strings.xml:20]()

**Sources:** [README.md:41-47](), [manager/src/main/res/values/strings.xml:20-45]()

---

