# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/res/values-ar/strings.xml](manager/src/main/res/values-ar/strings.xml)
- [manager/src/main/res/values-ru/strings.xml](manager/src/main/res/values-ru/strings.xml)
- [manager/src/main/res/values-zh-rHK/strings.xml](manager/src/main/res/values-zh-rHK/strings.xml)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)

</details>



This page provides technical guidance for users and developers to begin using NPatch. It covers installation, basic usage through both the command-line interface and Android manager app, and explains fundamental concepts needed to successfully patch applications.

For detailed information about NPatch's architecture and internal components, see [System Architecture]().

## Overview

NPatch is a rootless implementation of the LSPosed/LSPatch-style framework. It functions by injecting DEX files and native libraries into a target APK to provide Xposed API support within the application's own process [README.md:7-7](). The framework is built upon the **Vector** core [README.md:30-30]().

NPatch provides two primary interfaces:
- **Command-line tool** (`npatch.jar`): A Java-based utility for patching [README.md:25-26]().
- **Manager app** (`manager.apk`): An Android application for on-device management and patching [README.md:28-30]().

## Installation and Requirements

### System Support
- **Minimum Android version**: Android 9 [README.md:13-13]().
- **Maximum Android version**: In theory, consistent with LSPosed supported versions [README.md:14-14]().

### Obtaining NPatch
| Release Type | Location | Description |
|--------------|----------|-------------|
| Stable | [GitHub Releases](https://github.com/7723mod/NPatch/releases) | Production-ready builds [README.md:18-18](). |
| Canary | [GitHub Actions](https://github.com/7723mod/NPatch/actions) | Automated builds from latest commits [README.md:19-19](). |
| Debug | Telegram Channel | Development builds via `@ONPatch` TG channel [README-ZH.md:32-32](). |

**Sources:** [README.md:11-20](), [README-ZH.md:23-33]()

## Command-Line Usage

The CLI tool `npatch.jar` allows for patching APKs in desktop or server environments using Java.

### Basic CLI Workflow
```mermaid
flowchart TD
    START["User starts CLI"] --> EXECUTE["java -jar npatch.jar"]
    EXECUTE --> PARSE["JCommander parses arguments"]
    PARSE --> SELECT["Select target APK (-f)"]
    SELECT --> CONFIG["Set PatchConfig (Mode, SigBypass)"]
    CONFIG --> ENGINE["NPatch Engine modifies APK"]
    ENGINE --> SIGN["Sign with Keystore"]
    SIGN --> OUTPUT["Generate patched APK (-o)"]
```
**CLI Execution Diagram**

To start the tool, run:
`java -jar npatch.jar` [README.md:26-26]().

**Sources:** [README.md:24-26]()

## Manager App Usage

The `manager.apk` provides a graphical interface for users to patch apps and manage Xposed module scopes on-device.

### Application Architecture (UI to Code)
```mermaid
graph TB
    subgraph "UI Space (strings.xml)"
        HOME_UI["screen_home"]
        MANAGE_UI["screen_manage"]
        NEW_UI["screen_new_patch"]
        REPO_UI["screen_repo"]
    end

    subgraph "Code Entity Space"
        APP_CLASS["LSPApplication"]
        MAIN_ACT["MainActivity"]
        MOD_SVC["ModuleService"]
        CFG_PROV["ConfigProvider"]
    end

    MAIN_ACT --> HOME_UI
    MAIN_ACT --> MANAGE_UI
    MAIN_ACT --> NEW_UI
    MAIN_ACT --> REPO_UI
    
    APP_CLASS -- "Application Class" --> LSPApplication
    NEW_UI -- "Triggers" --> CFG_PROV
    MANAGE_UI -- "Queries" --> MOD_SVC
```
**Manager Interface Mapping**

### Shizuku Integration
The Manager supports **Shizuku** to automate installation and provide enhanced control [manager/src/main/res/values/strings.xml:11-12]().
- **Available**: Manager can perform operations like force-stopping apps or automated installs [manager/src/main/res/values/strings.xml:67-72]().
- **Unavailable**: Optional extension; core patching remains functional without it [manager/src/main/res/values/strings.xml:20-20]().

**Sources:** [manager/src/main/AndroidManifest.xml:21-21](), [manager/src/main/AndroidManifest.xml:67-69](), [manager/src/main/AndroidManifest.xml:91-94](), [manager/src/main/res/values/strings.xml:11-20]()

## Understanding Patch Modes

NPatch supports two primary modes, defined by how modules and configurations are handled at runtime.

### Local vs. Integrated
| Feature | Local Mode (`patch_local`) | Integrated Mode (`patch_integrated`) |
|---------|---------------------------|-------------------------------------|
| **Module Storage** | Not embedded in APK [manager/src/main/res/values/strings.xml:98-98](). | Embedded inside APK [manager/src/main/res/values/strings.xml:100-100](). |
| **Management** | Dynamic scope changes via Manager [manager/src/main/res/values/strings.xml:98-98](). | Static; requires re-patch to change [manager/src/main/res/values/strings.xml:100-100](). |
| **Portability** | Requires Manager on device [manager/src/main/res/values/strings.xml:98-98](). | Standalone; runs without Manager [manager/src/main/res/values/strings.xml:100-100](). |

**Sources:** [manager/src/main/res/values/strings.xml:96-101]()

## Basic Patching Workflow

### Step-by-Step Logic
```mermaid
sequenceDiagram
    participant U as User
    participant M as Manager/CLI
    participant E as NPatch Engine
    participant A as Apkzlib (ZFile)

    U->>M: Select APK & Mode
    U->>M: Choose SigBypass Level
    M->>E: Initialize PatchConfig
    E->>A: Open original APK
    E->>E: Replace AppComponentFactory in Manifest
    E->>E: Inject loader.dex & libnpatch.so
    E->>E: Add config.json
    E->>A: Write & Sign new APK
    M->>U: Request Install/Uninstall
```
**Patching Pipeline Diagram**

### Advanced Options
During patching, users can configure:
- **Signature Bypass**: Levels ranging from `NONE` (Level 0) to `EXTREME` (Level 3) [manager/src/main/res/values/strings.xml:102-109]().
- **Version Code Override**: Forces version code to a custom value (default 1) to facilitate downgrade installation [manager/src/main/res/values/strings.xml:110-112]().
- **MicroG Support**: Redirects GMS requests for apps like YouTube to community versions [manager/src/main/res/values/strings.xml:117-118]().
- **MT Provider**: Injects a file provider to manage data directory files without root [manager/src/main/res/values/strings.xml:115-116]().

**Sources:** [manager/src/main/res/values/strings.xml:102-118]()

## Essential Configuration

### Storage and Signing
- **Output Directory**: Patched APKs are stored in a user-defined directory, managed via `PREFS_STORAGE_DIRECTORY` [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:15-15](), [manager/src/main/res/values/strings.xml:90-91]().
- **Keystore**: Supports default or custom **BKS** keystores. Custom keys require a file path, password, alias, and alias password [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:11-14](), [manager/src/main/res/values/strings.xml:126-134]().

### Logging
Users can enable **Detailed Patch Logs** via `PREFS_DETAIL_PATCH_LOGS` or output runtime Xposed logs to the device's `Media` directory for debugging [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:16-16](), [manager/src/main/res/values/strings.xml:119-120]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:11-16](), [manager/src/main/res/values/strings.xml:90-91](), [manager/src/main/res/values/strings.xml:119-134]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [gradle.properties](gradle.properties)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [settings.gradle.kts](settings.gradle.kts)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This document provides a detailed explanation of NPatch's multi-component architecture, data flow, and component interactions. NPatch is a rootless implementation of the LSPosed/LSPatch-style framework that provides Xposed API support via in-process injection.

## Architecture Overview

NPatch is designed around a two-component system: the **Manager** (`manager.apk`) and the **CLI** (`npatch.jar`). Both utilize a shared patching engine to inject DEX and native libraries into target APKs. Unlike system-wide Xposed, NPatch operates entirely within the target application's process.

### High-Level System Components

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["npatch.jar (CLI)"]
        MGR["manager.apk (Android App)"]
    end
    
    subgraph "Core Components"
        PATCH["patch module (Engine)"]
        PATCHLDR["patch-loader (Runtime)"]
        METLDR["meta-loader (Bootstrap)"]
        SHARE["share (Constants/Config)"]
    end
    
    subgraph "Supporting Infrastructure"
        VECTOR["Vector Core (LSPosed)"]
        APKZLIB["apkzlib (ZIP Lib)"]
        SIGBYPASS["Signature Bypass System"]
    end
    
    CLI --> PATCH
    MGR --> PATCH
    PATCH --> APKZLIB
    PATCH --> VECTOR
    PATCHLDR --> VECTOR
    PATCHLDR --> SIGBYPASS
    
    SHARE --> PATCH
    SHARE --> PATCHLDR
    SHARE --> MGR
```

Sources: [README.md:9-21](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:1-23](), [settings.gradle.kts:28-49]()

## Injection Pipeline

The transformation from a standard APK to a patched application involves a sophisticated pipeline that modifies the package structure and injects a multi-stage loading mechanism. The patching engine handles the static modification of the APK file using `apkzlib` for ZIP manipulation and `ManifestEditor` for binary XML changes.

### Data Flow: Patching to Runtime

```mermaid
graph TD
    subgraph "Patching Phase (Static - NPatch.java)"
        ORIG["Original APK"] --> ENGINE["NPatch Engine"]
        CONFIG["PatchConfig"] --> ENGINE
        ENGINE --> MOD["Modify AndroidManifest.xml"]
        ENGINE --> INJECT["Inject assets/npatch/"]
        INJECT --> LDR_BIN["loader.bin"]
        INJECT --> META_DEX["metaloader.dex"]
        INJECT --> SO_LIB["libnpatch.so"]
        MOD --> OUT["Patched APK"]
    end

    subgraph "Runtime Phase (Dynamic - Bootstrap)"
        OUT --> START["App Start"]
        START --> STUB["LSPAppComponentFactoryStub"]
        STUB --> META["Load metaloader.dex"]
        META --> NATIVE["Load libnpatch.so"]
        NATIVE --> RUNTIME["Load loader.bin (Runtime)"]
        RUNTIME --> XPOSED["Initialize Xposed API"]
    end
```

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:149-156](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-13](), [patch-loader/build.gradle.kts:57-88]()

## Patching Modes

NPatch supports two primary modes of operation, defined by how modules and configurations are accessed at runtime. This is controlled via the `useManager` flag in the patching parameters.

| Mode | Description | Manager Requirement | Persistence |
| :--- | :--- | :--- | :--- |
| **Local** | Patches apps without embedding modules. Scope is managed dynamically via the Manager. | Required for config sync via `ConfigProvider`. | Config changes without re-patching. |
| **Integrated** | Modules are built directly into the APK (`assets/npatch/modules/`). Suitable for standalone distribution. | Not required at runtime. | Requires re-patching to change modules. |

Sources: [manager/src/main/res/values/strings.xml:97-100](), [README.md:17-21](), [patch/src/main/java/top/nkbe/patch/NPatch.java:117-130]()

## Component Interactions

### Manager-to-App Communication
The Manager (`top.nkbe.npatch.manager`) communicates with patched applications through several mechanisms:
1.  **ConfigProvider**: A Content Provider (`top.nkbe.npatch.manager.provider.config`) used by patched apps to query module scopes and configurations. [manager/src/main/AndroidManifest.xml:91-94]()
2.  **ModuleService**: An IPC Binder service for in-depth module management. [manager/src/main/AndroidManifest.xml:66-69]()
3.  **PatchConfig**: A JSON configuration file (`assets/npatch/config.json`) embedded in the app that points the app back to the Manager's package name. [patch/src/main/java/top/nkbe/patch/NPatch.java:3-8]()

### Signature Bypass Interaction
The signature bypass system is integrated at the engine level and activated at runtime based on the `sigbypassLevel` defined in `PatchConfig`.

| Level | Name | Implementation Detail |
| :--- | :--- | :--- |
| 0 | NONE | No processing. |
| 1 | BASIC | Java IO and Native `openat` redirection to `origin.apk`. |
| 2 | HIGH | Level 1 + `AppComponentFactory` restoration and `getPackageArchiveInfo` hooks. |
| 3 | EXTREME | Level 2 + `PackageInfo(Parcel)` constructor hooks for Binder bypass. |

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:90-92](), [manager/src/main/res/values/strings.xml:101-109]()

## Code Entity Mapping

This diagram maps natural language system concepts to specific code entities within the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ENTRY["Entry Point"]
        CFG["Configuration"]
        LDR["DEX Loader"]
        BOOT["Bootstrap"]
    end

    subgraph "Code Entity Space"
        ENTRY -- "defined as" --> STUB["top.nkbe.npatch.share.Constants.PROXY_APP_COMPONENT_FACTORY"]
        CFG -- "class" --> P_CFG["top.nkbe.npatch.share.PatchConfig"]
        CFG -- "path" --> A_PATH["top.nkbe.npatch.share.Constants.CONFIG_ASSET_PATH"]
        LDR -- "asset name" --> L_BIN["loader.bin"]
        BOOT -- "module" --> M_LDR[":meta-loader"]
    end
```

Sources: [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-14](), [patch/src/main/java/top/nkbe/patch/NPatch.java:3-8](), [meta-loader/build.gradle.kts:32-37]()

## Data Structure: PatchConfig

The `PatchConfig` class is the central data structure governing the behavior of a patched application. It is serialized to JSON and stored in the APK assets.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `useManager` | boolean | Determines if the app should attempt to sync with NPatch Manager. |
| `sigBypassLevel` | int | The level of signature verification bypass to apply (0-3). |
| `originalSignature` | String | The original signing certificate hash of the APK. |
| `appComponentFactory` | String | The original `AppComponentFactory` class name to restore at runtime. |
| `useMicroG` | boolean | Force redirection of GMS requests to MicroG. |

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:84-124](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14]()

For deeper technical dives into specific subsystems, please refer to the following sections:
*   [Patching Engine](4.1)
*   [Runtime Loading System](4.2)
*   [Signature Bypass System](4.5)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java)
- [gradle.properties](gradle.properties)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp](patch-loader/src/main/jni/src/jni/bypass_sig.cpp)
- [patch-loader/src/main/jni/src/patch_loader.cpp](patch-loader/src/main/jni/src/patch_loader.cpp)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [settings.gradle.kts](settings.gradle.kts)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This document provides an architectural overview of NPatch's major subsystems and how they interact during the patching and runtime phases. Each subsystem is introduced with references to key code entities and file locations.

For detailed information about specific subsystems, see the child pages:
- Patching operations: [Patching Engine](#4.1)
- Runtime initialization: [Runtime Loading System](#4.2)
- Bootstrap mechanism: [Bootstrap and Meta-loader](#4.3)
- Native functionality: [Native Components](#4.4)
- Signature bypass: [Signature Bypass System](#4.5)
- APK manipulation: [APK Manipulation with apkzlib](#4.6)

For user-facing interfaces, see [User Interfaces](#5). For the overall system architecture context, see [System Architecture](#3).

---

## Component Architecture Overview

NPatch's architecture consists of six major subsystems that work together during two distinct phases: the patching phase (build-time) and the runtime phase (execution-time).

### System Component Diagram
Title: System Component Interaction
```mermaid
graph TB
    subgraph "Patching Phase"
        NPatch["NPatch<br/>(top.nkbe.npatch.patch.NPatch)"]
        ZFile["ZFile/SigningExtension<br/>(apkzlib library)"]
        ManifestEditor["ManifestEditor<br/>(meditor library)"]
        Assets["Asset Bundle<br/>(metaloader.dex, loader.dex, libnpatch.so)"]
        
        NPatch --> ZFile
        NPatch --> ManifestEditor
        NPatch --> Assets
    end
    
    subgraph "Runtime Phase"
        LSPAppComponentFactoryStub["LSPAppComponentFactoryStub<br/>(meta-loader entry point)"]
        PatchLoader["PatchLoader::Load<br/>(libnpatch.so JNI)"]
        LSPApplication["LSPApplication<br/>(top.nkbe.npatch.loader.LSPApplication)"]
        SigBypass["SigBypass<br/>(bypass_sig.cpp, SigBypass.java)"]
        ModuleService["Module Services<br/>(ModuleLoader.java, NPatchRemoteStore.java)"]
        
        LSPAppComponentFactoryStub --> PatchLoader
        PatchLoader --> LSPApplication
        LSPApplication --> SigBypass
        LSPApplication --> ModuleService
    end
    
    subgraph "Data Flow"
        PatchConfig["PatchConfig<br/>(assets/npatch/config.json)"]
        OriginApk["origin.apk<br/>(assets/npatch/origin.apk)"]
        Modules["Embedded Modules<br/>(assets/npatch/modules/)"]
    end
    
    NPatch -.->|"generates"| PatchConfig
    NPatch -.->|"embeds if sigbypass > 1"| OriginApk
    NPatch -.->|"embeds if integrated"| Modules
    
    LSPApplication -.->|"reads"| PatchConfig
    ModuleService -.->|"loads"| Modules
```

**Sources:**
- [patch/src/main/java/top/nkbe/patch/NPatch.java:54-156]()
- [patch-loader/src/main/jni/src/patch_loader.cpp:140-186]()
- [patch-loader/src/main/jni/src/patch_loader.h:1-24]()

---

## Key Code Entity Mapping

The following table maps NPatch's conceptual subsystems to their primary code entities, making it easier to navigate the codebase:

| Subsystem | Primary Class/File | Package/Path | Key Methods/Functions |
|-----------|-------------------|--------------|----------------------|
| **Patching Engine** | `NPatch` | `top.nkbe.npatch.patch` | `patch()`, `modifyManifestFile()` |
| **Runtime Loading** | `LSPApplication` | `top.nkbe.npatch.loader` | `onLoad()`, `createLoadedApkWithContext()` |
| **Bootstrap** | `LSPAppComponentFactoryStub` | `top.nkbe.npatch.metaloader` | (meta-loader entry point) |
| **Native Layer** | `patch_loader.cpp` | `patch-loader/src/main/jni/src` | `PatchLoader::Load()`, `InitArtHooker()` |
| **Signature Bypass** | `SigBypass`, `bypass_sig.cpp` | `top.nkbe.npatch.loader` / `jni` | `enableOpenatHook()`, `RegisterBypass()` |
| **APK Manipulation** | `ZFile`, `SigningExtension` | `com.android.tools.build.apkzlib` | `add()`, `addNestedZip()` |

**Sources:**
- [patch/src/main/java/top/nkbe/patch/NPatch.java:72-131]()
- [patch-loader/src/main/jni/src/patch_loader.cpp:84-138]()
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:6-128]()

---

## Asset Structure and Constants

NPatch uses a well-defined asset structure for embedding components into patched APKs. The `Constants` class defines all asset paths:

Title: Assets Directory Structure
```mermaid
graph LR
    subgraph "Assets Directory Structure"
        assets["assets/npatch/"]
        
        config["config.json<br/>(CONFIG_ASSET_PATH)"]
        loader["loader.bin<br/>(LOADER_DEX_ASSET_PATH)"]
        origin["origin.apk<br/>(ORIGINAL_APK_ASSET_PATH)"]
        modules["modules/<br/>(EMBEDDED_MODULES_ASSET_PATH)"]
        native["so/<arch>/libnpatch.so"]
        
        assets --> config
        assets --> loader
        assets --> origin
        assets --> modules
        assets --> native
    end
```

**Asset Path Constants (from Constants.java):**

| Constant | Value | Purpose |
|----------|-------|---------|
| `CONFIG_ASSET_PATH` | `"assets/npatch/config.json"` | Patch configuration (PatchConfig serialized) |
| `LOADER_DEX_ASSET_PATH` | `"assets/npatch/loader.bin"` | LSPApplication and loader classes |
| `ORIGINAL_APK_ASSET_PATH` | `"assets/npatch/origin.apk"` | Original APK (for sigbypass levels) |
| `EMBEDDED_MODULES_ASSET_PATH` | `"assets/npatch/modules/"` | Embedded Xposed modules (Integrated Mode) |
| `PROXY_APP_COMPONENT_FACTORY` | `"top.nkbe.npatch.metaloader.LSPAppComponentFactoryStub"` | Manifest appComponentFactory value |

**Sources:**
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-14]()
- [patch/src/main/java/top/nkbe/patch/NPatch.java:3-7]()

---

## Patching Engine (`NPatch` class)

The `NPatch` class orchestrates APK modification by coordinating manifest editing, asset injection, and APK signing. It is the entry point for both the CLI (`npatch.jar`) and the Manager application.

### Core Patching Flow

Title: Patching Engine Workflow
```mermaid
graph TD
    Start["NPatch.patch()"] --> ModifyManifest["Modify Manifest<br/>(appComponentFactory replacement)"]
    ModifyManifest --> InjectMetaloader["Inject metaloader.dex<br/>as classes.dex"]
    InjectMetaloader --> AddConfig["Add config.json<br/>(PatchConfig)"]
    AddConfig --> CheckMode{useManager?}
    
    CheckMode -->|No| AddLoader["Add loader.bin, libnpatch.so"]
    CheckMode -->|Yes| SkipAssets["Skip loader assets"]
    
    AddLoader --> CheckEmbed{Has modules?}
    CheckEmbed -->|Yes| EmbedModules["Embed module APKs"]
    CheckEmbed -->|No| LinkFiles
    EmbedModules --> LinkFiles
    SkipAssets --> LinkFiles
    
    LinkFiles["Link original files<br/>(via ZFile)"] --> Sign["Sign APK<br/>(SigningExtension)"]
    Sign --> End["Output patched APK"]
```

**Sources:**
- [patch/src/main/java/top/nkbe/patch/NPatch.java:149-156]()
- [patch/src/main/java/top/nkbe/patch/NPatch.java:158-172]()

---

## Native Components

Native code provides low-level Android runtime manipulation through the `libnpatch.so` library. The primary entry point is `PatchLoader::Load` which is called from the meta-loader.

### Native Initialization Sequence

Title: Native Loader Sequence
```mermaid
graph LR
    subgraph "libnpatch.so (PatchLoader)"
        Load["PatchLoader::Load"]
        InitArt["InitArtHooker<br/>(lsplant)"]
        MemFd["CreateDexMemFd<br/>(loader.bin)"]
        LoadDex["LoadDex<br/>(InMemoryDexClassLoader)"]
        Entry["SetupEntryClass<br/>(LSPApplication)"]
    end
    
    Load --> InitArt
    InitArt --> MemFd
    MemFd --> LoadDex
    LoadDex --> Entry
    Entry -->|"onLoad()"| LSPApp["LSPApplication.java"]
```

### Key Native Operations

1. **Art Hooking**: Uses `lsplant` to `DisableInline` and `DisableBackgroundVerification` [patch-loader/src/main/jni/src/patch_loader.cpp:121-122]().
2. **In-Memory DEX Loading**: Uses `memfd_create` and `InMemoryDexClassLoader` to load the runtime loader without leaving traces on the filesystem [patch-loader/src/main/jni/src/patch_loader.cpp:57-82]().
3. **Signature Bypass**: Implements `openat`/`openat64` hooks via `HookInline` (Dobby) to redirect file access to the original APK [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:44-94]().

**Sources:**
- [patch-loader/src/main/jni/src/patch_loader.cpp:140-186]()
- [patch-loader/build.gradle.kts:12-19]()
- [patch-loader/src/main/jni/src/patch_loader.cpp:104-115]()

---

## Signature Bypass System

NPatch implements a multi-level signature bypass system. The native layer handles file redirection to fool signature checks that read the APK file directly.

### Native OpenAt Hook Implementation

The system hooks `openat` and `openat64` to redirect calls targeting the patched APK back to the original (unmodified) APK stored in assets. It uses a `thread_local` guard `g_openat_reentry` to prevent recursive hook calls [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:132-134]().

| Level | Mode | Mechanism |
|-------|------|-----------|
| 0 | NONE | No bypass applied. |
| 1 | BASIC | Java-side PackageManager hooks. |
| 2 | HIGH | Level 1 + Native `openat` redirection. |
| 3 | EXTREME | Advanced hooking techniques. |
| 4 | SECCOMP | Syscall-level interception via `FunPatchSeccomp`. |

**Sources:**
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:44-128]()
- [patch/src/main/java/top/nkbe/patch/NPatch.java:90-91]()
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:19-22]()

---

## APK Manipulation with apkzlib

NPatch uses the `apkzlib` library for ZIP/APK manipulation. This provides precise control over entry placement and alignment, which is critical for Android's `mmap` requirements for native libraries and resources.

### Alignment Rules
NPatch defines specific alignment rules via `AlignmentRules.compose`:
- `.so` files: 16384 bytes (16KB) for compatibility with various page sizes.
- `ORIGINAL_APK_ASSET_PATH`: 4096 bytes (4KB).
- `.arsc` files: 4 bytes.

**Sources:**
- [patch/src/main/java/top/nkbe/patch/NPatch.java:149-156]()
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:113-118]()

---

## Summary

NPatch's core components work together in a two-phase architecture:

**Patching Phase:**
1. `NPatch` class modifies APK structure and injects the `LSPAppComponentFactoryStub`.
2. `ZFile` and `apkzlib` handle ZIP manipulation and V2/V3 signing.
3. Assets (metaloader, loader, config) are embedded into the `assets/npatch/` directory.

**Runtime Phase:**
1. `LSPAppComponentFactoryStub` (meta-loader) triggers the extraction of `libnpatch.so`.
2. `libnpatch.so` initializes ART hooks and loads `loader.bin` into memory.
3. `LSPApplication` (runtime loader) manages module loading and signature bypass.
4. Xposed modules are loaded either from the Manager (Local Mode) or from internal assets (Integrated Mode).

For detailed implementation of each subsystem, refer to the child pages ([Patching Engine](#4.1) through [APK Manipulation with apkzlib](#4.6)).

---

# Page: Patching Engine

# Patching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jar/build.gradle.kts](jar/build.gradle.kts)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch/build.gradle.kts](patch/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



## Purpose and Scope

The Patching Engine is the core APK modification system that transforms original Android applications into NPatch-compatible applications. This document covers the `NPatch` class and its supporting utilities that handle manifest parsing, APK signing, asset injection, and file manipulation operations. The engine is used by both the command-line interface ([CLI](5.1)) and the Manager application ([Manager](5.2)) to perform patching operations.

For information about the APK manipulation library itself, see [APK Manipulation with apkzlib](4.6). For details on what gets injected during patching, see [Bootstrap and Meta-loader](4.3) and [Runtime Loading System](4.2).

---

## Architecture Overview

The Patching Engine operates as a transformation pipeline that takes an original APK and produces a patched APK with injected loader components and modified metadata.

### Patching Pipeline Flow

```mermaid
graph TB
    InputAPK["Input: Original APK<br/>(srcApkFile)"]
    OutputAPK["Output: Patched APK<br/>(outputFile)"]
    
    NPatchClass["top.nkbe.patch.NPatch<br/>Main Orchestrator"]
    
    subgraph "Phase 1: Parsing"
        ManifestParser["ManifestParser.parseManifestFile()<br/>Extract metadata"]
        GetSignature["ApkSignatureHelper.getApkSignInfo()<br/>Extract original signature"]
    end
    
    subgraph "Phase 2: File Operations"
        OpenZFiles["ZFile.openReadWrite(outputFile)<br/>ZFile.openReadOnly(srcApkFile)"]
        EmbedOriginal["NestedZip.addNestedZip()<br/>Embed origin.apk if lv2+"]
    end
    
    subgraph "Phase 3: Modification"
        CreateConfig["new PatchConfig()<br/>Generate config.json"]
        ModifyManifest["modifyManifestFile()<br/>Inject appComponentFactory"]
        InjectMetaLoader["Add metaloader.dex<br/>as classes.dex"]
        InjectAssets["Add Assets:<br/>config.json, loader.bin,<br/>libnpatch.so"]
        EmbedModules["embedModules()<br/>Add modules/*.apk"]
    end
    
    subgraph "Phase 4: Finalization"
        CopyEntries["Copy remaining entries<br/>via NestedZip.addFileLink()"]
        RegisterSigner["SigningExtension.register()<br/>APK v2 signing"]
        Realign["ZFile.realign()<br/>Align .so files to 16384"]
    end
    
    InputAPK --> NPatchClass
    NPatchClass --> ManifestParser
    NPatchClass --> GetSignature
    
    ManifestParser --> OpenZFiles
    GetSignature --> OpenZFiles
    OpenZFiles --> EmbedOriginal
    
    EmbedOriginal --> CreateConfig
    CreateConfig --> ModifyManifest
    ModifyManifest --> InjectMetaLoader
    InjectMetaLoader --> InjectAssets
    InjectAssets --> EmbedModules
    
    EmbedModules --> CopyEntries
    CopyEntries --> RegisterSigner
    RegisterSigner --> Realign
    Realign --> OutputAPK
```

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:214-460]()

---

## Core Components

### NPatch Class Structure

The `NPatch` class is the primary orchestrator for the patching process. It manages command-line parameters via `JCommander`, coordinates file operations, and ensures all components are correctly injected.

```mermaid
graph TB
    NPatch["top.nkbe.patch.NPatch<br/>Main patching class"]
    
    subgraph "Configuration Fields (JCommander)"
        ApkPaths["apkPaths: List&lt;String&gt;<br/>Input APK files"]
        OutputPath["outputPath: String<br/>Output directory"]
        NewPackageName["newPackageName: String<br/>Renamed package"]
        SigBypassLevel["sigbypassLevel: int<br/>0-3 bypass level"]
        UseManager["useManager: boolean<br/>Local vs Integrated mode"]
        Modules["modules: List&lt;String&gt;<br/>Embedded module paths"]
        DebugFlag["debuggableFlag: boolean"]
        KeystoreArgs["keystoreArgs: List&lt;String&gt;<br/>Signing keystore params"]
    end
    
    subgraph "Core Methods"
        NPatchInit["NPatch(Logger, args)<br/>JCommander setup"]
        Patch["patch(srcApkFile, outputFile)<br/>Main patching logic"]
        ModifyManifest["modifyManifestFile()<br/>Manifest transformation"]
        EmbedModules["embedModules(ZFile)<br/>Add module APKs"]
    end
    
    subgraph "Helper Classes"
        ManifestParser["top.nkbe.patch.util.ManifestParser<br/>Parse AndroidManifest.xml"]
        ApkSignatureHelper["top.nkbe.patch.util.ApkSignatureHelper<br/>Extract APK signatures"]
        ZFile["com.android.tools.build.apkzlib.zip.ZFile<br/>ZIP file manipulation"]
        SigningExtension["com.android.tools.build.apkzlib.sign.SigningExtension<br/>APK signing"]
    end
    
    NPatch --> ApkPaths
    NPatch --> OutputPath
    NPatch --> UseManager
    NPatch --> Modules
    
    NPatchInit --> Patch
    Patch --> ModifyManifest
    Patch --> EmbedModules
    
    Patch --> ManifestParser
    Patch --> ApkSignatureHelper
    Patch --> ZFile
    Patch --> SigningExtension
```

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:53-171]()

---

## Patching Workflow

The `patch()` method in the `NPatch` class implements the complete transformation pipeline.

### File Preparation Phase

| Step | Operation | Code Reference |
|------|-----------|----------------|
| **1. Validate Input** | Check source APK exists | [patch/src/main/java/top/nkbe/patch/NPatch.java:215-216]() |
| **2. Open Output File** | Create output file with `ZFile.openReadWrite()` | [patch/src/main/java/top/nkbe/patch/NPatch.java:227]() |
| **3. Handle Origin APK** | If `sigbypassLevel >= 2`, embed original APK as nested ZIP | [patch/src/main/java/top/nkbe/patch/NPatch.java:225-230]() |
| **4. Register Signer** | Load keystore and register `SigningExtension` | [patch/src/main/java/top/nkbe/patch/NPatch.java:233-272]() |
| **5. Extract Signature** | If bypass enabled, get original signature with `ApkSignatureHelper` | [patch/src/main/java/top/nkbe/patch/NPatch.java:274-281]() |

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:214-281]()

### Metadata Extraction Phase

The `ManifestParser` extracts critical metadata from the original APK's manifest:

```mermaid
graph LR
    ManifestXML["AndroidManifest.xml<br/>(binary XML)"]
    AxmlParser["pxb.android.axml.AxmlParser<br/>(via axml library)"]
    
    subgraph "Extracted Data"
        PackageName["packageName<br/>App identifier"]
        AppComponentFactory["appComponentFactory<br/>Original factory class"]
        MinSdkVersion["minSdkVersion<br/>Minimum Android version"]
        Permissions["permissions: List&lt;String&gt;<br/>Custom permissions"]
        UsePermissions["use_permissions: List&lt;String&gt;<br/>Required permissions"]
        Authorities["authorities: List&lt;String&gt;<br/>Content provider authorities"]
    end
    
    PairObject["ManifestParser.Pair<br/>Container for metadata"]
    
    ManifestXML --> AxmlParser
    AxmlParser --> PackageName
    AxmlParser --> AppComponentFactory
    AxmlParser --> MinSdkVersion
    AxmlParser --> Permissions
    AxmlParser --> UsePermissions
    AxmlParser --> Authorities
    
    PackageName --> PairObject
    AppComponentFactory --> PairObject
    MinSdkVersion --> PairObject
    Permissions --> PairObject
    UsePermissions --> PairObject
    Authorities --> PairObject
```

**Sources:** [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java:19-103](), [patch/src/main/java/top/nkbe/patch/NPatch.java:284-311]()

---

## Configuration Generation

The `PatchConfig` object is created with parameters that control runtime behavior:

```mermaid
graph TB
    ConfigParams["Configuration Parameters"]
    
    subgraph "PatchConfig Fields"
        UseManager["useManager<br/>Query Manager for modules"]
        Debuggable["debuggable<br/>Enable debugging"]
        OverrideVersion["overrideVersionCode<br/>Set custom versionCode"]
        SigBypass["sigBypassLevel<br/>0: NONE, 1: BASIC, 2: HIGH, 3: EXTREME"]
        OriginalSig["originalSignature<br/>Original APK signature hash"]
        OriginalFactory["appComponentFactory<br/>Original factory class name"]
        InjectProvider["injectProvider<br/>Add MT file provider"]
        OutputLog["outputLog<br/>Enable logging to media"]
        NewPackage["newPackage<br/>Renamed package name"]
        UseMicroG["useMicroG<br/>Redirect GMS to MicroG"]
    end
    
    ConfigJSON["config.json<br/>(serialized as JSON)"]
    MetadataBase64["metadata<br/>(Base64 in manifest)"]
    
    ConfigParams --> UseManager
    ConfigParams --> Debuggable
    ConfigParams --> SigBypass
    ConfigParams --> OriginalSig
    ConfigParams --> OriginalFactory
    
    UseManager --> ConfigJSON
    Debuggable --> ConfigJSON
    SigBypass --> ConfigJSON
    OriginalSig --> ConfigJSON
    OriginalFactory --> ConfigJSON
    InjectProvider --> ConfigJSON
    OutputLog --> ConfigJSON
    NewPackage --> ConfigJSON
    UseMicroG --> ConfigJSON
    
    ConfigJSON --> MetadataBase64
    ConfigJSON -.->|"Embedded at"| AssetsPath["assets/npatch/config.json"]
    MetadataBase64 -.->|"Embedded in"| ManifestMeta["&lt;meta-data name='npatch'/&gt;"]
```

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:335-350](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5]()

---

## Manifest Modification

The `modifyManifestFile()` method uses the `ManifestEditor` library to transform the `AndroidManifest.xml` binary file.

### Modifications Applied

| Modification | Purpose | Condition |
|--------------|---------|-----------|
| **appComponentFactory** | Set to `PROXY_APP_COMPONENT_FACTORY` (`top.nkbe.npatch.metaloader.LSPAppComponentFactoryStub`) | Always |
| **debuggable** | Enable debugging flag | If `debuggableFlag` enabled |
| **package** | Rename to `newPackageName` | If package name changed |
| **minSdkVersion** | Override to 27 (Android 8.1) | If original < 28 |
| **versionCode** | Override to custom value | If `overrideVersionCode` enabled |
| **meta-data** | Add `npatch` metadata with Base64 config | Always |
| **uses-permission** | Add `QUERY_ALL_PACKAGES` | If `useManager` enabled |
| **provider** | Add `MTDataFilesProvider` | If `isInjectProvider` enabled |

**Permission Mapping:** When renaming the package, permissions and authorities are remapped to avoid conflicts. Third-party permissions are prefixed with the new package name.

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:483-539](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14]()

---

## Asset Injection

The patching process injects multiple components into the APK.

### Meta-Loader Injection

The meta-loader DEX file is injected as the primary entry point. It is added as the last DEX file to the APK to avoid interfering with existing classes.

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:352-366](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:7]()

### Asset Embedding Matrix

| Asset | Path | Condition | Compression | Purpose |
|-------|------|-----------|-------------|---------|
| **config.json** | `assets/npatch/config.json` | Always | Yes | Runtime configuration |
| **loader.bin** | `assets/npatch/loader.bin` | `!useManager` | Yes | Runtime loader bytecode |
| **libnpatch.so** | `assets/npatch/so/{arch}/libnpatch.so` | `!useManager` | No | Native hooks library |
| **mtprovider.dex** | `assets/npatch/mtprovider.dex` | `isInjectProvider` | Yes | File provider for data |
| **origin.apk** | `assets/npatch/origin.apk` | `sigbypassLevel >= 2` | No (4096-aligned) | Original APK for sig bypass |
| **modules/{pkg}.apk** | `assets/npatch/modules/{packageName}.apk` | `!useManager && modules` | Yes | Embedded Xposed modules |

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:344-421](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:3-11]()

### Native Library Injection

Native libraries are injected for `arm64-v8a` and `x86_64`. They are stored in `assets/npatch/so/` to avoid installation conflicts and are aligned to 16384 bytes for page-boundary compatibility.

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:144-147](), [patch/src/main/java/top/nkbe/patch/NPatch.java:387-404](), [patch/src/main/java/top/nkbe/patch/NPatch.java:150-155]()

---

## Module Embedding

The `embedModules()` method is used in Integrated Mode (when `--manager` is not used) to embed Xposed modules directly into the APK.

```mermaid
graph TB
    ModulesList["modules: List&lt;String&gt;<br/>Module APK file paths"]
    
    subgraph "For each module"
        OpenModuleAPK["ZFile.openReadOnly(moduleFile)"]
        ParseManifest["ManifestParser.parseManifestFile()<br/>Extract package name"]
        EmbedAPK["ZFile.add()<br/>assets/npatch/modules/{pkg}.apk"]
    end
    
    ModulesList --> OpenModuleAPK
    OpenModuleAPK --> ParseManifest
    ParseManifest --> EmbedAPK
```

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:462-481](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:10]()

---

## Signature Extraction

The `ApkSignatureHelper` extracts the original APK's signature for use in signature bypass mechanisms. It first attempts to parse the **APK Signing Block v2**, falling back to **v1 (JAR signature)** if necessary.

**Sources:** [patch/src/main/java/top/nkbe/patch/util/ApkSignatureHelper.java:49-156]()

---

## File Copying and Linking

After injecting new components, the remaining files from the original APK are copied to the output.

### Nested ZIP Optimization

When embedding the original APK (`sigbypassLevel >= 2`), the source `ZFile` is opened as a `NestedZip`, enabling efficient file linking via `addFileLink()`. This avoids decompression/recompression cycles for existing entries.

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:423-454]()

---

## APK Signing

The `SigningExtension` from `apkzlib` handles APK v2 signature generation. NPatch includes built-in keystores (NPatch and FPA) or accepts custom keystore arguments.

| Keystore Type | Password | Alias |
|---------------|----------|-------|
| **NPatch** | `khinol` | `M?#h` |
| **FPA** | `khinolmb` | `***` |

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:55-60](), [patch/src/main/java/top/nkbe/patch/NPatch.java:233-272]()

---

## Alignment and Finalization

NPatch applies specific alignment rules to the output ZIP file to optimize performance:
- **.so files**: 16384 bytes (16KB) for modern Android page alignment.
- **origin.apk**: 4096 bytes (4KB).
- **.arsc files**: 4 bytes.

**Sources:** [patch/src/main/java/top/nkbe/patch/NPatch.java:149-155]()

---

# Page: Runtime Loading System

# Runtime Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java](patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPLoader.java](patch-loader/src/main/java/top/nkbe/npatch/loader/LSPLoader.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/ModuleNativeCache.java](patch-loader/src/main/java/top/nkbe/npatch/loader/ModuleNativeCache.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java](patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/XposedLogPrinter.java](patch-loader/src/main/java/top/nkbe/npatch/loader/XposedLogPrinter.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/util/XLog.java](patch-loader/src/main/java/top/nkbe/npatch/loader/util/XLog.java)
- [patch-loader/src/main/java/top/nkbe/npatch/service/FallbackModuleServiceWrapper.java](patch-loader/src/main/java/top/nkbe/npatch/service/FallbackModuleServiceWrapper.java)
- [share/android/src/main/java/top/nkbe/npatch/util/LocalInjectedModuleService.java](share/android/src/main/java/top/nkbe/npatch/util/LocalInjectedModuleService.java)
- [share/android/src/main/java/top/nkbe/npatch/util/ManagerRemoteServiceBridge.java](share/android/src/main/java/top/nkbe/npatch/util/ManagerRemoteServiceBridge.java)
- [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java](share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java)
- [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java](share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java)

</details>



The Runtime Loading System is responsible for initializing the Xposed framework and loading modules within the target application's process. It bridges the gap between the initial bootstrap (triggered by `AppComponentFactory`) and the execution of Xposed module code.

## Architecture Overview

The system operates across Native (C++), Java, and Service layers to ensure the environment is correctly prepared before the application's logic begins.

### Component Architecture

```mermaid
graph TB
    subgraph "Native Layer (libnpatch.so)"
        PatchLoader["lspd::PatchLoader"]
        ArtHooks["lsplant / ART Hooks"]
        BypassNative["lspd::SigBypass (Native)"]
        Seccomp["lspd::FunPatchSeccomp"]
    end
    
    subgraph "Java Runtime Layer (loader.dex)"
        LSPApp["top.nkbe.npatch.loader.LSPApplication"]
        SigBypass["top.nkbe.npatch.loader.SigBypass"]
        RemoteStore["top.nkbe.npatch.util.NPatchRemoteStore"]
    end
    
    subgraph "Service Layer"
        IntegrSvc["top.nkbe.npatch.service.IntegrApplicationService"]
        NeoLocalSvc["top.nkbe.npatch.service.NeoLocalApplicationService"]
        RemoteSvc["top.nkbe.npatch.service.RemoteApplicationService"]
        LocalInjected["top.nkbe.npatch.util.LocalInjectedModuleService"]
    end
    
    subgraph "Module System"
        ModuleLoader["top.nkbe.npatch.util.ModuleLoader"]
        Modules["Xposed Modules (Modern/Legacy)"]
    end
    
    PatchLoader -- "onLoad()" --> LSPApp
    PatchLoader --> ArtHooks
    LSPApp --> SigBypass
    LSPApp --> IntegrSvc
    LSPApp --> NeoLocalSvc
    LSPApp --> RemoteSvc
    
    RemoteSvc -- "IPC" --> Manager["NPatch Manager"]
    IntegrSvc --> ModuleLoader
    
    ModuleLoader --> Modules
    LocalInjected --> RemoteStore
    Modules -- "Preferences/Files" --> LocalInjected
```

Sources: [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:230-260](), [share/android/src/main/java/top/nkbe/npatch/util/LocalInjectedModuleService.java:19-30](), [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:31-35]()

## Runtime Loading Sequence

The loading sequence starts in the native layer via `libnpatch.so` and transitions to Java once the ART environment is stabilized.

### Loading Flow Diagram

```mermaid
sequenceDiagram
    participant Native as "lspd::PatchLoader"
    participant Java as "LSPApplication"
    participant Svc as "ILSPApplicationService"
    participant ML as "ModuleLoader"
    participant ART as "Android Runtime"
    
    Native->>Native: "CreateDexMemFd (loader.dex)"
    Native->>Native: "LoadDex (InMemoryDexClassLoader)"
    Native->>Native: "InitArtHooker (DisableInline/Verify)"
    Native->>Native: "InitHooks (SigBypass/Seccomp)"
    Native->>Java: "onLoad()"
    
    Java->>Java: "createLoadedApkWithContext()"
    Java->>Svc: "Initialize Service (Remote/Integr/NeoLocal)"
    Svc-->>Java: "Return Module List"
    Java->>Java: "registerModuleCallerPrefixes()"
    Java->>ART: "Startup.initXposed()"
    Java->>ML: "loadModule() for each APK"
    ML->>ML: "Determine Pipeline (Modern vs Legacy)"
    Java->>ART: "XposedBridge.main()"
```

Sources: [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:230-310](), [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:176-200](), [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPLoader.java:64-91]()

### Java Entry Point: LSPApplication
The `LSPApplication` class acts as the primary coordinator for the Java-side initialization. It is invoked by the native loader via the `onLoad` method.

Key responsibilities include:
*   **Signature Bypass Resolution**: Resolves the `sigBypassLevel` from manifest metadata to configure the appropriate protection level [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:168-191]().
*   **Service Selection**: Based on the `PatchConfig`, it initializes one of three service modes: `RemoteApplicationService` (Manager-backed), `IntegrApplicationService` (Embedded modules), or `NeoLocalApplicationService` (Standalone) [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:240-258]().
*   **Crash Interception**: Installs a custom `UncaughtExceptionHandler` to capture and log framework-level crashes [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:464-486]().

## Module Loading System

NPatch supports two module pipelines: **Modern** (libxposed based) and **Legacy** (standard Xposed).

### ModuleLoader Pipeline Selection
`ModuleLoader.determinePipeline` inspects the module APK to choose the correct loading strategy [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:176-200]().

| Pipeline | Required Files | API Version Constraints |
| :--- | :--- | :--- |
| **Modern** | `META-INF/xposed/java_init.list` | `minApiVersion` <= 101, `targetApiVersion` >= 101 |
| **Legacy** | `assets/xposed_init` | `minApiVersion` <= 94 |

Sources: [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:25-32](), [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:176-200]()

### DEX Loading via SharedMemory
To avoid file-based detection, `ModuleLoader` reads module DEX files into `android.os.SharedMemory` [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:40-68](). It iterates through `classes.dex` and all secondary DEX files, mapping them into memory with `PROT_READ` protection [share/android/src/main/java/top/nkbe/npatch/util/ModuleLoader.java:51-59]().

## Config and State Management

### NPatchRemoteStore
`NPatchRemoteStore` serves as the canonical storage backend for module preferences and files [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:31](). It uses `SharedPreferences` internally and provides a `Bundle`-based API for remote access [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:85-94]().

Key features include:
*   **Preference Snapshots**: Captures the state of `SharedPreferences` to send across IPC [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:86-87]().
*   **Dynamic Updates**: Allows updating preferences via a `Bundle` diff, supporting `clear`, `delete`, and `put` operations [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:97-126]().
*   **File Access**: Provides `ParcelFileDescriptor` for reading/writing module-specific files in the application's data directory [share/android/src/main/java/top/nkbe/npatch/util/NPatchRemoteStore.java:143-164]().

### LocalInjectedModuleService
This class implements `ILSPInjectedModuleService.Stub` to provide an in-process service for modules [share/android/src/main/java/top/nkbe/npatch/util/LocalInjectedModuleService.java:19](). It delegates all operations to `NPatchRemoteStore` while enforcing UID-based security checks via `enforceCaller()` [share/android/src/main/java/top/nkbe/npatch/util/LocalInjectedModuleService.java:59-63]().

### Fallback and Bridging
For manager-backed modes, `FallbackModuleServiceWrapper` provides a mechanism to downgrade to a local `NPatchRemoteStore` if the Manager service dies [patch-loader/src/main/java/top/nkbe/npatch/service/FallbackModuleServiceWrapper.java:14-27](). It also synchronizes dynamic preference updates from the Manager into the local cache [patch-loader/src/main/java/top/nkbe/npatch/service/FallbackModuleServiceWrapper.java:48-60]().

Sources: [patch-loader/src/main/java/top/nkbe/npatch/service/FallbackModuleServiceWrapper.java:14-41](), [share/android/src/main/java/top/nkbe/npatch/util/ManagerRemoteServiceBridge.java:22-42]()

## Signature Bypass (Java Layer)

The Java-side `SigBypass` class coordinates hooks for the Package Manager and application metadata.

### Hook Mechanism
`SigBypass` uses `XposedBridge` to hook various system methods to hide the patched nature of the APK:
*   **PackageInfo/ApplicationInfo**: Hooks constructors and `getPackageInfo` to return the original signature and paths [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:55-62]().
*   **Caller Verification**: `isModuleCaller()` uses stack trace inspection to determine if a request for signature data is coming from an Xposed module or the target application [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:139-170]().
*   **Path Redirection**: Maps the patched APK path back to the original APK path for sensitive callers [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:111-114]().

Sources: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:44-109](), [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:139-173]()

---

# Page: Bootstrap and Meta-loader

# Bootstrap and Meta-loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [meta-loader/proguard-rules.pro](meta-loader/proguard-rules.pro)
- [meta-loader/src/main/AndroidManifest.xml](meta-loader/src/main/AndroidManifest.xml)
- [patch-loader/src/main/AndroidManifest.xml](patch-loader/src/main/AndroidManifest.xml)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



The bootstrap and meta-loader system provides the initial entry point and loading mechanism for NPatch-patched applications. This system bridges the gap between a modified APK launch and the full activation of the LSPosed/Xposed framework runtime. The meta-loader serves as a minimal bootstrap component that is embedded into target APKs, while the bootstrap process handles the transition from application startup to full patch loader initialization.

For information about the runtime loading system that follows bootstrap, see **4.2 Runtime Loading System**. For details about the patching engine that embeds these components, see **4.1 Patching Engine**.

## System Overview

The bootstrap and meta-loader system consists of two main components that work together to initialize NPatch functionality in target applications:

### Bootstrap Architecture
The following diagram illustrates the relationship between the Android system startup and the NPatch bootstrap entities.

```mermaid
graph TD
    subgraph "Android System Space"
        SYSTEM_START["App Process Start"]
        MANIFEST["AndroidManifest.xml"]
    end
    
    subgraph "Meta-loader Entity Space (top.nkbe.npatch.metaloader)"
        ACF["LSPAppComponentFactoryStub"]
        BOOTSTRAP["bootstrap()"]
        DEX_FIELD["static byte[] dex"]
    end
    
    subgraph "Asset Storage (assets/npatch/)"
        CONFIG["config.json"]
        LOADER_BIN["loader.bin"]
        SO_LIB["so/libnpatch.so"]
    end
    
    subgraph "Native Layer (libnpatch.so)"
        JNI_LOAD["JNI_OnLoad"]
        PATCH_LOADER["PatchLoader::Load()"]
    end
    
    SYSTEM_START --> MANIFEST
    MANIFEST -- "appComponentFactory" --> ACF
    ACF -- "Static Initializer" --> BOOTSTRAP
    BOOTSTRAP -- "Reads" --> CONFIG
    BOOTSTRAP -- "Populates" --> DEX_FIELD
    BOOTSTRAP -- "Extracts & Loads" --> SO_LIB
    SO_LIB --> JNI_LOAD
    JNI_LOAD -- "Invokes" --> PATCH_LOADER
    PATCH_LOADER -- "Loads via InMemoryDexClassLoader" --> DEX_FIELD
```

**Sources:** [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-14](), [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:151-155](), [meta-loader/proguard-rules.pro:1-5]()

### Bootstrap Flow Sequence
The sequence below details the logic flow within the `LSPAppComponentFactoryStub`.

```mermaid
sequenceDiagram
    participant Android as "Android System"
    participant Stub as "LSPAppComponentFactoryStub"
    participant FS as "File System / Assets"
    participant Manager as "NPatch Manager APK"
    participant Native as "libnpatch.so"
    
    Android->>Stub: "Instantiate AppComponentFactory"
    Stub->>Stub: "Static initializer execution"
    
    Note over Stub: "Check ActivityThread.currentActivityThread()"
    alt is AppZygote (null thread)
        Stub-->>Android: "Skip (Return early)"
    else Standard Process
        Stub->>Stub: "bootstrap()"
        Stub->>FS: "Open npatch/config.json"
        FS-->>Stub: "PatchConfig (useManager flag)"
        
        alt useManager == true
            Stub->>Android: "Query IPackageManager for top.nkbe.npatch"
            Android-->>Stub: "Manager sourceDir"
            Stub->>Manager: "Extract loader.bin"
        else useManager == false
            Stub->>FS: "Read embedded loader.bin"
        end
        
        Stub->>Stub: "Detect ABI (arm64-v8a / x86_64)"
        Stub->>FS: "Extract architecture-specific libnpatch.so"
        Stub->>FS: "Write to temp file in /data/data/.../cache"
        Stub->>Native: "System.load(temp_so_path)"
    end
```

**Sources:** [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14-15](), [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:90-118]()

## Meta-loader Architecture

The meta-loader is a specialized, minimal DEX file (`metaloader.dex`) produced by the `:meta-loader` module. It is designed to have zero dependencies on the target application's code.

### LSPAppComponentFactoryStub Class
This class is the "Stub" that the `ManifestEditor` injects into the `AndroidManifest.xml` under the `android:appComponentFactory` attribute.

| Component | Role | Reference |
|:---|:---|:---|
| `LSPAppComponentFactoryStub` | Primary entry point for bootstrap. | [Constants.java:14]() |
| `static byte[] dex` | A memory buffer that holds the content of `loader.bin` (the actual runtime loader). | [proguard-rules.pro:2]() |
| `static boolean hideLibs` | Configuration flag for ART/Library sanitization. | [proguard-rules.pro:3]() |

### AppZygote Skip Logic
NPatch specifically avoids initializing the native hooks within an `AppZygote` process. This is detected by checking the `ActivityThread`. If the process is identified as a zygote child intended for isolated services, the bootstrap sequence is aborted to prevent instability in the system's isolated process model.

**Sources:** [meta-loader/proguard-rules.pro:1-5](), [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:105-106]()

## Asset Loading Strategies

The meta-loader handles two distinct modes defined in `PatchConfig`.

### 1. Manager Mode (Integrated)
When `useManager` is enabled, the bootstrap DEX does not rely on components inside the patched APK. Instead:
- It uses `IPackageManager` (often via `HiddenApiBypass` or reflection) to find the installation path of the NPatch Manager (`top.nkbe.npatch`).
- It opens the Manager APK as a `ZipFile` to extract the latest `loader.bin`.
- This allows for "Integrated Mode" where updating the Manager updates the hooks for all patched apps without re-patching.

### 2. Local Mode (Embedded)
When `useManager` is disabled:
- `loader.bin` is sourced from the patched APK's own assets at `assets/npatch/loader.bin`.
- `libnpatch.so` is sourced from `assets/npatch/so/`.
- This mode is entirely self-contained.

**Sources:** [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10](), [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:117-118]()

## Native Library Extraction

Android's `System.loadLibrary` typically looks in the standard `lib/` directories. However, NPatch stores its native core in `assets/` to avoid detection and for easier manipulation during patching.

1. **ABI Detection**: The bootstrap identifies the device architecture (e.g., `arm64-v8a`).
2. **Temp File Creation**: It creates a temporary file in the application's internal cache directory.
3. **Extraction**: The `libnpatch.so` corresponding to the ABI is copied from the assets (or Manager APK) to this temporary file.
4. **Loading**: `System.load()` is called with the absolute path of the temporary file.

**Sources:** [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:144-147](), [patch/src/main/java/top/nkbe/npatch/patch/NPatch.java:151-155]()

## Build and Packaging

The meta-loader is built with specific constraints to ensure it can be injected into any APK.

### Gradle Pipeline
The `:meta-loader` build script includes a custom task to prepare the asset for the patching engine:
- **Task `copyDex`**: Locates the R8-minified DEX, renames it to `metaloader.dex`, and moves it to the project's global `out/assets` directory.
- **Minification**: `isMinifyEnabled` is set to `true` with `multiDexEnabled = false` to keep the bootstrap entry point as small as possible.

### Asset Paths
The following paths are defined in `Constants.java` and used by both the `NPatch` engine and the `LSPAppComponentFactoryStub`:

| Constant | Value |
|:---|:---|
| `LOADER_DEX_ASSET_PATH` | `assets/npatch/loader.bin` |
| `META_LOADER_DEX_ASSET_PATH` | `assets/npatch/metaloader.dex` |
| `ORIGINAL_APK_ASSET_PATH` | `assets/npatch/origin.apk` |
| `CONFIG_ASSET_PATH` | `assets/npatch/config.json` |

**Sources:** [meta-loader/build.gradle.kts:9-37](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10]()

---

# Page: Native Components

# Native Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch-loader/src/main/jni/CMakeLists.txt](patch-loader/src/main/jni/CMakeLists.txt)
- [patch-loader/src/main/jni/include/art/runtime/jit/profile_saver.h](patch-loader/src/main/jni/include/art/runtime/jit/profile_saver.h)
- [patch-loader/src/main/jni/include/art/runtime/oat_file_manager.h](patch-loader/src/main/jni/include/art/runtime/oat_file_manager.h)
- [patch-loader/src/main/jni/src/config_impl.h](patch-loader/src/main/jni/src/config_impl.h)
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp](patch-loader/src/main/jni/src/jni/bypass_sig.cpp)
- [patch-loader/src/main/jni/src/patch_loader.cpp](patch-loader/src/main/jni/src/patch_loader.cpp)
- [patch-loader/src/main/jni/src/patch_loader.h](patch-loader/src/main/jni/src/patch_loader.h)

</details>



This page documents NPatch's native C++ components in `libnpatch.so` that provide low-level runtime functionality including ART runtime hooks, signature bypass mechanisms, and JNI interfaces. These components work in conjunction with the Java-based patch loader to inject Xposed functionality into target applications.

For information about the Java-based runtime loading system, see [Runtime Loading System](). For details about the bootstrap process, see [Bootstrap and Meta-loader]().

## Architecture Overview

The native components form the foundational layer that enables NPatch to hook into the Android Runtime (ART) and manipulate system behavior at the native level.

### Native Initialization Flow

```mermaid
graph TB
    subgraph "libnpatch.so (Native Layer)"
        [JNI_OnLoad] --> [PatchLoader::Init]
        [PatchLoader::Init] --> [PatchLoader::Load]
        [PatchLoader::Load] --> [CreateDexMemFd]
        [PatchLoader::Load] --> [InitArtHooker]
        [PatchLoader::Load] --> [LoadDex]
        [PatchLoader::Load] --> [InitHooks]
        [PatchLoader::Load] --> [SetupEntryClass]
    end
    
    subgraph "Hooking & Runtime"
        [InitArtHooker] --> [ProfileSaver::DisableInline]
        [InitArtHooker] --> [FileManager::DisableBackgroundVerification]
        [InitHooks] --> [RegisterBypass]
    end
    
    subgraph "Java Bootstrap"
        [LoadDex] --> [InMemoryDexClassLoader]
        [SetupEntryClass] --> [LSPApplication::onLoad]
    end
```

Sources: [patch-loader/src/main/jni/src/patch_loader.cpp:140-186](), [patch-loader/src/main/jni/src/patch_loader.h:34-36]()

## Core Native Components

### PatchLoader Class

The `PatchLoader` class serves as the main orchestrator for native functionality, extending the `vector::native::Context` base class.

```mermaid
classDiagram
    class Context {
        <<abstract>>
        +InitArtHooker(env, initInfo)
        +InitHooks(env)
        +LoadDex(env, dex)
        +SetupEntryClass(env)
    }
    
    class PatchLoader {
        -inject_class_loader_: jobject
        -entry_class_: jclass
        -hide_libs_: bool
        +Init()
        +GetInstance() PatchLoader*
        +Load(env)
        #InitArtHooker(env, initInfo)
        #InitHooks(env)
        #LoadDex(env, dex)
        #SetupEntryClass(env)
    }
    
    Context <|-- PatchLoader
    
    class InitInfo {
        +inline_hooker: function
        +inline_unhooker: function
        +art_symbol_resolver: function
        +art_symbol_prefix_resolver: function
    }
    
    PatchLoader --> InitInfo : uses
```

The `PatchLoader::Load` method coordinates the entire native initialization process:

1.  **Hook Configuration**: Sets up `lsplant::InitInfo` using Dobby for `inline_hooker` (via `HookInline`) and `art_symbol_resolver` via `GetArt()`. [patch-loader/src/main/jni/src/patch_loader.cpp:141-151]()
2.  **DEX Retrieval**: Extracts the embedded `loader.dex` from the `top.nkbe.npatch.metaloader.LSPAppComponentFactoryStub.dex` byte array field. [patch-loader/src/main/jni/src/patch_loader.cpp:160-169]()
3.  **MemFd Creation**: Uses `CreateDexMemFd` to create an anonymous file in memory (`memfd_create`) to hold the DEX bytes, avoiding disk I/O. [patch-loader/src/main/jni/src/patch_loader.cpp:57-82]()
4.  **ART Hooker Initialization**: Calls `InitArtHooker` to disable ART optimizations that interfere with hooking. [patch-loader/src/main/jni/src/patch_loader.cpp:117-124]()
5.  **DEX Loading**: Instantiates an `InMemoryDexClassLoader` to load the patch-loader logic. [patch-loader/src/main/jni/src/patch_loader.cpp:84-115]()
6.  **Hook Registration**: Registers native signature bypass hooks. [patch-loader/src/main/jni/src/patch_loader.cpp:126-129]()
7.  **Entry Point**: Locates `top.nkbe.npatch.loader.LSPApplication` and prepares for its execution. [patch-loader/src/main/jni/src/patch_loader.cpp:131-138]()

Sources: [patch-loader/src/main/jni/src/patch_loader.cpp:140-186](), [patch-loader/src/main/jni/src/patch_loader.h:32-55]()

### InMemoryDexClassLoader Setup

The `LoadDex` implementation performs manual JNI calls to resolve the application's `stub_classloader` from `ActivityThread` and uses it as the parent for the new `InMemoryDexClassLoader`.

| Step | Entity/Field | Purpose |
| :--- | :--- | :--- |
| Find Class | `android/app/ActivityThread` | Entry point for process info [patch-loader/src/main/jni/src/patch_loader.cpp:85]() |
| Get Field | `mBoundApplication` | Access `AppBindData` [patch-loader/src/main/jni/src/patch_loader.cpp:91]() |
| Get Field | `info` | Access `LoadedApk` [patch-loader/src/main/jni/src/patch_loader.cpp:92]() |
| Call Method | `getClassLoader()` | Get the original application's `ClassLoader` [patch-loader/src/main/jni/src/patch_loader.cpp:90]() |
| New Object | `dalvik/system/InMemoryDexClassLoader` | Load the patch loader DEX from a `ByteBuffer` [patch-loader/src/main/jni/src/patch_loader.cpp:104-108]() |

Sources: [patch-loader/src/main/jni/src/patch_loader.cpp:84-115]()

## ART Runtime Hooks (lsplant)

NPatch implements strategic hooks into the Android Runtime to prevent detection and ensure hook stability.

### Profile Saver (Disable Inline)
The `art::ProfileSaver` hooks prevent ART from generating new profiles or performing background optimization (`dex2oat`) that might "bake in" methods and make them unhookable.
*   **Method Hooks**: Intercepts `ProcessProfilingInfo` and `ProcessProfilingInfoWithBool` to always return `true` without processing. [patch-loader/src/main/jni/include/art/runtime/jit/profile_saver.h:15-27]()
*   **Execve Hook**: Intercepts `execve` calls. If `dex2oat` is detected in the path, it appends `--inline-max-code-units=0` to the arguments to disable inlining during background compilation. [patch-loader/src/main/jni/include/art/runtime/jit/profile_saver.h:29-46]()

### OAT File Manager (Disable Background Verification)
The `art::FileManager` hooks disable background verification of DEX files which could trigger security alerts or slow down the process.
*   **Targets**: Hooks `RunBackgroundVerification` and `RunBackgroundVerificationWithContext` (for API level >= 29). [patch-loader/src/main/jni/include/art/runtime/oat_file_manager.h:34-60]()
*   **Logic**: Skips verification if the `Context` classloader is initialized. [patch-loader/src/main/jni/include/art/runtime/oat_file_manager.h:41-44]()

Sources: [patch-loader/src/main/jni/include/art/runtime/jit/profile_saver.h:49-53](), [patch-loader/src/main/jni/include/art/runtime/oat_file_manager.h:63-70]()

## Signature Bypass System

The native layer implements file redirection for signature verification by hooking file system access in `libc.so`.

### Redirection Logic
The system maintains a list of target paths (like the patched APK) and redirects access to the original APK paths to bypass signature checks.

```mermaid
graph TD
    [App/System Call] --> [hooked_openat]
    [hooked_openat] --> [g_openat_reentry Check]
    [g_openat_reentry Check] --> |No Reentry| [resolve_redirect_path]
    [resolve_redirect_path] --> |Match| [Return original APK path]
    [resolve_redirect_path] --> |No Match| [Return input path]
    [Return Path] --> [call_openat]
    [call_openat] --> [openat_backup]
```

*   **Re-entry Guard**: Uses `thread_local bool g_openat_reentry` to prevent infinite recursion if the hook itself triggers an `openat` call. [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:132]()
*   **Library Hiding**: Maintains a `LibSnapshot` of sensitive libraries like `libnpatch.so` and `libart.so` to prevent detection. [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:153-160]()
*   **Sensitive Words**: Filters access to paths containing keywords like `frida`, `lsposed`, or `npatch`. [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:162-176]()

Sources: [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:6-134]()

## Build Configuration (CMakeLists.txt)

The native library `libnpatch.so` is built using CMake with the following key configurations:

*   **Standard**: C++23 (`CMAKE_CXX_STANDARD 23`). [patch-loader/src/main/jni/CMakeLists.txt:4]()
*   **Dependencies**: Links against `native` and `log` libraries. It includes headers for `dobby`, `lsplant`, and the NPatch `core` library. [patch-loader/src/main/jni/CMakeLists.txt:16-21]()
*   **Optimization**: Uses `-ffunction-sections`, `-fdata-sections`, and hidden visibility to reduce binary size and improve security. [patch-loader/src/main/jni/CMakeLists.txt:25-29]()
*   **Post-Build**: Automatically strips symbols from the production library while keeping debug symbols in a separate `.debug` file via `objcopy`. [patch-loader/src/main/jni/CMakeLists.txt:38-48]()

Sources: [patch-loader/src/main/jni/CMakeLists.txt:1-49]()

---

# Page: Signature Bypass System

# Signature Bypass System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch-loader/src/main/java/top/nkbe/lspd/nativebridge/SigBypass.java](patch-loader/src/main/java/top/nkbe/lspd/nativebridge/SigBypass.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/CacheCleaner.java](patch-loader/src/main/java/top/nkbe/npatch/loader/CacheCleaner.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java](patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java)
- [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java](patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java)
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp](patch-loader/src/main/jni/src/jni/bypass_sig.cpp)
- [patch-loader/src/main/jni/src/patch_loader.cpp](patch-loader/src/main/jni/src/patch_loader.cpp)

</details>



## Purpose and Scope

The Signature Bypass System enables patched applications to circumvent Android's APK signature verification mechanisms. When NPatch modifies an APK, the signature changes, which would normally cause the application or system components to detect tampering. This system provides graduated levels of bypass sophistication, from basic Package Manager hooks to low-level syscall interception via seccomp and native library hiding.

This page covers the signature verification bypass mechanisms. For information about the patching process that creates the modified APK, see [4.1 Patching Engine](). For runtime initialization, see [4.2 Runtime Loading System]().

---

## Bypass Levels

NPatch implements a five-level signature bypass system, configurable at patch time. Each level provides increasing depth of circumvention:

| Level | Name | Mechanism | Use Case |
|-------|------|-----------|----------|
| 0 | NONE | No bypass | Testing or apps without signature checks |
| 1 | BASIC | Java-level hooks | Basic `PackageManager` signature spoofing |
| 2 | HIGH | `openat` Native Hook | Apps with native signature checks using `libc` |
| 3 | EXTREME | Seccomp (FunPatch) | Apps with anti-hook detection/SVC calls |
| 4 | SECCOMP | Seccomp V2 Redirect | Advanced redirection using a trusted thread |

**Sources**: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:54-63](), [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:168-191]()

---

## Architecture Overview

The system bridges Java-side coordination with native-side interception. The `SigBypass.java` coordinator determines the strategy, while `libnpatch.so` handles low-level redirections.

### Component Interaction Map

```mermaid
graph TB
    subgraph "Java Layer (top.nkbe.npatch.loader.SigBypass)"
        SigBypass["SigBypass Coordinator"]
        HookPM["Hook PackageManager<br/>(Signature Spoofing)"]
        HookIO["Hook java.io.File<br/>(Path Redirection)"]
        
        SigBypass --> HookPM
        SigBypass --> HookIO
    end
    
    subgraph "Native Layer (libnpatch.so)"
        BypassSig["lspd::RegisterBypass"]
        NativeOpenat["openat/openat64 Hook<br/>(Dobby/lsplant)"]
        FunPatchSeccomp["FunPatchSeccomp<br/>(SIGSYS Interception)"]
        LibHide["PrepareLibHideSnapshots"]
        
        SigBypass -- JNI --> BypassSig
        BypassSig --> NativeOpenat
        BypassSig --> FunPatchSeccomp
        BypassSig --> LibHide
    end

    subgraph "Redirection Logic"
        PatchedAPK["visibleApkPath<br/>(Patched APK)"]
        OriginAPK["redirectApkPath<br/>(Original APK)"]
        
        NativeOpenat --> |"Redirect match"| OriginAPK
        FunPatchSeccomp --> |"Redirect match"| OriginAPK
    end

    Sources["Sources: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:44-69], [patch-loader/src/main/jni/src/patch_loader.cpp:126-129], [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:6-15]"]
```

**Sources**: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:44-69](), [patch-loader/src/main/jni/src/patch_loader.cpp:126-129](), [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:6-15]()

---

## Java-Level Mechanisms (Level 1)

### Package Manager Spoofing
The `SigBypass` class coordinates Java-level interception. It hooks `PackageInfo` constructors and `PackageManager` methods to replace the patched signature with the original signature stored in the app's metadata.

- **`signatureCache`**: Stores `Signature[]` arrays indexed by package name to ensure consistency [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:49]().
- **Caller Context**: `checkCallerContext()` uses stack trace analysis to distinguish between the app's own signature checks (which should see the original signature) and NPatch/Xposed internal checks (which should see the real patched signature) [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:139-169]().
- **Metadata Extraction**: `resolveSigBypassLevel` retrieves the bypass level from the `AndroidManifest.xml` metadata key "npatch" [patch-loader/src/main/java/top/nkbe/npatch/loader/LSPApplication.java:168-191]().

### File System Interception
For `java.io` level checks, NPatch hooks `java.io.File` constructors. If an app tries to access its own APK path, NPatch redirects the call to the original APK path extracted by the loader.

**Sources**: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:102-114](), [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:139-169]()

---

## Native Interception (Level 2 & 3)

### Native Openat Hook (Level 2)
Level 2 installs native hooks on `openat`, `openat64`, and related file operations within `libc.so`.

- **Re-entry Guard**: Uses `thread_local bool g_openat_reentry` to prevent infinite recursion when the hook itself needs to open files (e.g., for logging or internal reads) [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:132]().
- **Comprehensive Interception**: Hooks include `open`, `access`, `readlink`, `realpath`, `stat`, and `fopen` [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:69-92]().
- **Path Swapping**: If a path matches `targetApkPath`, it is swapped with `redirectApkPath` [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:65-66]().

### Native Library Hiding
When `hideLibs` is enabled, the system attempts to mask the presence of NPatch-related libraries (`libnpatch.so`) and directories from the application.
- **`g_lib_snapshots`**: Maintains a list of sensitive libraries like `libart.so`, `libc.so`, and `libnpatch.so` to monitor or hide [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:153-160]().
- **`kSensitiveWords`**: Filters strings like "frida", "zygisk", "lsposed", and "npatch" from file system queries [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:162-176]().

**Sources**: [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:65-135](), [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:153-176]()

---

## Seccomp Redirection (Level 4)

Level 4 utilizes Linux Seccomp filters to intercept syscalls, bypassing userspace hook detection.

### Syscall Interception Flow

```mermaid
sequenceDiagram
    participant AppThread as "App Thread (Trapped)"
    participant Kernel as "Kernel (Seccomp BPF)"
    participant SigHandler as "SIGSYS Handler"
    participant TrustedThread as "Trusted Thread"

    AppThread->>Kernel: SVC (openat / faccessat)
    Kernel->>SigHandler: Trigger SIGSYS
    SigHandler->>SigHandler: Extract registers (ucontext_t)
    SigHandler->>TrustedThread: Write SeccompRequest to Pipe
    AppThread->>AppThread: futex_wait(req.state)
    
    TrustedThread->>TrustedThread: read() request from pipe
    TrustedThread->>TrustedThread: Resolve Path Redirection
    TrustedThread->>Kernel: Perform real syscall()
    TrustedThread->>AppThread: Update req.result & futex_wake
    
    AppThread->>AppThread: Resume execution
```

### Implementation Details
- **`SigBypass.java`**: Acts as the Java-side bridge to `org.lsposed.lspd.nativebridge.SigBypass`, which provides native methods like `enableOpenatHook` and `setModuleNativeLibraryRoots` [patch-loader/src/main/java/top/nkbe/lspd/nativebridge/SigBypass.java:4-7]().
- **Native Bridge**: The JNI layer in `libnpatch.so` maps these calls to the internal `lspd` namespace functions to initialize the Seccomp filter and the trusted thread loop.

**Sources**: [patch-loader/src/main/java/top/nkbe/lspd/nativebridge/SigBypass.java:1-8](), [patch-loader/src/main/jni/src/patch_loader.cpp:126-129]()

---

## Data Entities and Resolution

| Entity | Role | Source |
|--------|------|--------|
| `signatureCache` | Thread-safe map for original APK signatures | [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:49]() |
| `moduleCallerPrefixes` | Whitelist of packages allowed to see real signatures | [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:50]() |
| `targetApkPath` | Native string representing the patched APK path | [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:65]() |
| `redirectApkPath` | Native string representing the original APK path | [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:66]() |
| `g_openat_reentry` | Thread-local guard for native hooks | [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:132]() |

**Sources**: [patch-loader/src/main/java/top/nkbe/npatch/loader/SigBypass.java:49-50](), [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:65-132]()

---

# Page: APK Manipulation with apkzlib

# APK Manipulation with apkzlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jar/build.gradle.kts](jar/build.gradle.kts)

</details>



## Purpose and Scope

This document explains the `apkzlib` library, a comprehensive ZIP/APK manipulation system used by NPatch to modify Android application packages. The library provides low-level ZIP file operations including reading, writing, compression, alignment, and signing. It serves as the foundation for NPatch's patching operations, enabling precise control over APK structure.

For information about how apkzlib integrates into the overall patching workflow, see [Patching Engine](#4.1). For details on APK signing specifically, see the signing extension documentation within this page.

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:1-133](), [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java:1-25]()

---

## Core Architecture

### ZFile: The Central ZIP Manipulation Class

The `ZFile` class is the primary interface for interacting with ZIP/APK files. It maintains an in-memory representation of the ZIP structure and manages deferred writes, meaning all modifications are buffered in memory until explicitly flushed via `update()` or `close()`.

```mermaid
graph TB
    subgraph "ZFile Core Structure"
        ZFile["ZFile<br/>Main ZIP interface"]
        RAF["RandomAccessFile<br/>File I/O handle"]
        FileUseMap["FileUseMap<br/>Tracks free/used space"]
        
        ZFile --> RAF
        ZFile --> FileUseMap
    end
    
    subgraph "Entry Management"
        EntriesMap["entries: Map&lt;String, StoredEntry&gt;<br/>Committed entries"]
        UncompressedList["uncompressedEntries: List&lt;StoredEntry&gt;<br/>Pending compression"]
        LinkingList["linkingEntries: List&lt;StoredEntry&gt;<br/>Linked entries"]
        
        ZFile --> EntriesMap
        ZFile --> UncompressedList
        ZFile --> LinkingList
    end
    
    subgraph "ZIP Structures"
        EocdEntry["eocdEntry: FileUseMapEntry&lt;Eocd&gt;<br/>End of Central Directory"]
        DirectoryEntry["directoryEntry: FileUseMapEntry&lt;CentralDirectory&gt;<br/>Central Directory"]
        
        ZFile --> EocdEntry
        ZFile --> DirectoryEntry
    end
    
    subgraph "Configuration"
        AlignmentRule["alignmentRule: AlignmentRule<br/>File alignment policy"]
        Compressor["compressor: Compressor<br/>Compression strategy"]
        Extensions["extensions: List&lt;ZFileExtension&gt;<br/>Registered extensions"]
        
        ZFile --> AlignmentRule
        ZFile --> Compressor
        ZFile --> Extensions
    end
```

**Key State Variables**:

| Variable | Type | Purpose |
|----------|------|---------|
| `state` | `ZipFileState` | Current file state (CLOSED, OPEN_RO, OPEN_RW) |
| `dirty` | `boolean` | Whether uncommitted changes exist in memory |
| `entries` | `Map<String, FileUseMapEntry<StoredEntry>>` | Committed entries indexed by path |
| `uncompressedEntries` | `List<StoredEntry>` | Entries awaiting compression |
| `raf` | `RandomAccessFile` | File handle for disk I/O |
| `map` | `FileUseMap` | Tracks allocated/free space within the ZIP |

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:73-142]()

---

### File Lifecycle and State Management

`ZFile` operates in different modes depending on whether modifications are being made. It supports an in-memory manipulation model where files added to the zip are kept in memory until written to disk, which provides faster operation and better zip file allocation.

```mermaid
stateDiagram-v2
    [*] --> CLOSED: new ZFile(file)
    CLOSED --> OPEN_RO: openReadOnlyIfClosed()
    OPEN_RO --> CLOSED: close()
    OPEN_RO --> OPEN_RW: add()/delete()
    CLOSED --> OPEN_RW: add()/delete()
    OPEN_RW --> CLOSED: close()
    OPEN_RW --> OPEN_RW: update()
    
    note right of CLOSED
        File not open
        Can be modified if dirty=true
    end note
    
    note right of OPEN_RO
        Read-only mode
        RandomAccessFile in "r" mode
    end note
    
    note right of OPEN_RW
        Read-write mode
        RandomAccessFile in "rw" mode
    end note
```

**Key Methods**:

- `update()` - Writes all in-memory changes to disk [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:79-80]()
- `close()` - Writes changes (if any) and closes file handle [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:83-85]()
- `mergeFrom(ZFile, Predicate)` - Fast way to merge data from another zip file avoiding recompression and copying of equal files [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:101-104]()

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:73-109]()

---

## Entry Representation: StoredEntry and CDH

### StoredEntry Class
A `StoredEntry` represents a file in the zip. It may or may not be written to the zip file yet. Most of the metadata for an entry is contained within the `CentralDirectoryHeader`.

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:38-51]()

```mermaid
graph TB
    subgraph "StoredEntry Structure"
        StoredEntry["StoredEntry"]
        CDH["cdh: CentralDirectoryHeader"]
        LocalExtra["localExtra: ExtraField"]
        Source["source: ProcessedAndRawByteSources"]
        LinkedEntry["linkedEntry: StoredEntry"]
        
        StoredEntry --> CDH
        StoredEntry --> LocalExtra
        StoredEntry --> Source
        StoredEntry --> LinkedEntry
    end
```

**Entry Operations**:

| Method | Purpose |
|--------|---------|
| `delete()` | Marks the entry as deleted [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:41-42]() |
| `open()` | Opens the entry for reading [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:42-42]() |
| `realign()` | Realigns the entry according to alignment rules [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:42-42]() |
| `getCentralDirectoryHeader()` | Obtains the CDH with file information [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:48-50]() |

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java:38-164]()

### CentralDirectoryHeader (CDH)
The `CentralDirectoryHeader` contains information about files stored in the zip. It includes fields like CRC32, uncompressed size, and offsets.

| Field | Purpose |
|-------|---------|
| `name` | Name of the file [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:46-46]() |
| `crc32` | CRC32 of the data [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:49-49]() |
| `uncompressedSize` | Size of the file uncompressed [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:52-52]() |
| `offset` | Offset in the file where data is located [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:82-85]() |
| `extraField` | Extra data field contents [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:66-70]() |

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java:27-153]()

---

## Advanced Features

### Alignment Rules
Alignment ensures that file data (excluding local headers) starts at offsets that are multiples of a specific number. This is critical for `.so` (native libraries) and `.arsc` files to be memory-mapped by the Android system.

- **AlignmentRule**: Defined in `ZFileOptions` used to create the `ZFile` [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:116-117]().
- **In-memory Realignment**: Because realignment may cause files to move, it is done in-memory and flushed during `update()` or `close()` [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:127-129]().
- **Application**: Alignment only applies to files forced to be uncompressed (STORED) [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:131-133]().

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java:114-133]()

### ExtraField and Custom Segments
The `ExtraField` class manages the sequence of fields inside a ZIP entry's extra field. NPatch utilizes custom header IDs for alignment and linking.

| Header ID | Name | Purpose |
|-----------|------|---------|
| `0xd935` | `ALIGNMENT_ZIP_EXTRA_DATA_FIELD_HEADER_ID` | Used for zip alignment [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java:52-52]() |
| `0x2333` | `LINKING_ENTRY_EXTRA_DATA_FIELD_HEADER_ID` | Used for linking entries in NPatch [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java:55-55]() |

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java:28-56]()

---

## NPatch-Specific Extensions

### NestedZip: Original APK Embedding
The `NestedZip` class allows NPatch to embed the original APK within the patched APK while maintaining links to its internal files. This avoids duplicating large files that remain unchanged.

```mermaid
graph LR
    subgraph "NestedZip Operation"
        NestedZip["NestedZip"]
        TargetZFile["target: ZFile<br/>(Patched APK)"]
        SrcEntry["srcEntry: StoredEntry<br/>(Original File)"]
        
        NestedZip --> TargetZFile
        NestedZip --> SrcEntry
        
        TargetZFile -->|addNestedLink| Link["Linked Data"]
    end
```

**Key Functions**:
- `addFileLink(StoredEntry srcEntry, String dstName)`: Adds a link from the nested zip to the target zip. If the offset is within `MAX_LOCAL_EXTRA_FIELD_CONTENTS_SIZE`, it creates a nested link [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java:25-38]().

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java:9-51]()

---

## APK Signing

The `sign` package provides extensions for `ZFile` to handle manifest generation and APK signing.

### SigningOptions
Used to initialize a `SigningExtension`, this class holds the cryptographic material and configuration for the signing process.

| Field | Purpose |
|-------|---------|
| `getKey()` | `PrivateKey` used to sign the archive [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:65-65]() |
| `getCertificates()` | List of `X509Certificate`s to embed [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:71-71]() |
| `isV1SigningEnabled()` | Enables JAR Signature Scheme [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:74-74]() |
| `isV2SigningEnabled()` | Enables APK Signature Scheme v2 [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:77-77]() |
| `getMinSdkVersion()` | Minimum supported SDK version [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:80-80]() |

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/SigningOptions.java:29-103]()

### SigningExtension Mechanism
Extensions are observers registered with `ZFile`. They are notified at 4 critical moments:
1. When a file is added or removed [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java:42-43]().
2. When the zip is about to be flushed to disk [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java:43-44]().
3. When entries have been flushed but the central directory has not [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java:44-45]().

**Sources**: [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java:18-118]()

---

## Build and Dependencies

The `apkzlib` module is a Java library with several key dependencies for APK manipulation and signing.

| Dependency | Purpose |
|------------|---------|
| `apksig` | Core Android APK signing logic [apkzlib/build.gradle.kts:18-18]() |
| `bouncycastle` | Cryptographic providers (BCPKIX, BCPROV) [apkzlib/build.gradle.kts:15-16]() |
| `guava` | Google core libraries for Java [apkzlib/build.gradle.kts:17-17]() |

**Sources**: [apkzlib/build.gradle.kts:1-21](), [gradle/npatch.versions.toml:58-60]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jar/build.gradle.kts](jar/build.gradle.kts)
- [manager/build.gradle.kts](manager/build.gradle.kts)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)

</details>



This document provides a high-level overview of NPatch's two primary user interfaces: the command-line tool (`npatch.jar`) and the Android Manager application (`manager.apk`). These interfaces serve as the entry points for the patching engine, allowing users to configure and inject the Xposed framework into target applications.

For detailed technical specifications of each interface, refer to the child pages:
- [Command Line Interface](#5.1) — Detailed documentation of `npatch.jar` parameters and CLI workflow.
- [Manager Android Application](#5.2) — Internal architecture of the Android app, including IPC and services.
- [UI Screens and Navigation](#5.3) — Detailed breakdown of the Compose-based UI components and user flows.

## Interface Architecture Overview

NPatch provides two distinct user interfaces that share the same underlying patching logic, primarily centered around the `:patch` module. The CLI is a pure Java wrapper, while the Manager is a sophisticated Android application utilizing modern UI stacks.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["NPatch.java<br/>(CLI Entry)"]
        MANAGER["MainActivity<br/>(Android Entry)"]
    end
    
    subgraph "UI Frameworks"
        JCOM["JCommander<br/>(com.beust.jcommander)"]
        MIUIX["MiuiX / Compose<br/>(Jetpack Compose)"]
        NAV["Navigation3<br/>(androidx.navigation3)"]
    end
    
    subgraph "Shared Patching Logic"
        ENGINE["top.nkbe.npatch.patch.NPatch<br/>(Patching Engine)"]
        CONFIG["PatchConfig<br/>(Configuration Model)"]
    end
    
    CLI --> JCOM
    MANAGER --> MIUIX
    MIUIX --> NAV
    
    JCOM --> ENGINE
    NAV --> ENGINE
    ENGINE --> CONFIG
```

**Interface Comparison**

| Interface | Primary Use Case | Target Users | Implementation Language |
|-----------|------------------|--------------|-------------------------|
| **Command Line (`npatch.jar`)** | Automation, CI/CD, Desktop-based patching | Developers, Power Users | Java [jar/build.gradle.kts:10-13]() |
| **Android Manager (`manager.apk`)** | On-device management, dynamic scoping | General Users | Kotlin / Compose [manager/build.gradle.kts:28-29]() |

Sources: [jar/build.gradle.kts:22-24](), [manager/src/main/AndroidManifest.xml:37-45]()

## Command Line Interface (CLI)

The CLI tool is a standalone Java application packaged as `npatch.jar`. It leverages the **JCommander** library to map terminal arguments directly to the `NPatch` engine's fields. It is designed for environments where a graphical interface is unavailable or where batch processing is required.

### Key CLI Capabilities
- **Main Class Entry**: The jar is configured with `top.nkbe.npatch.patch.NPatch` as the `Main-Class`. [jar/build.gradle.kts:23-23]()
- **Asset Integration**: Bundles required loader binaries and native libraries from the build output into the jar's `assets/` directory. [jar/build.gradle.kts:30-33]()
- **Parameter Mapping**: Uses `@Parameter` annotations to handle complex flags for signature bypass, output directories, and module embedding. [manager/proguard-rules.pro:18-20]()

For a full list of parameters like `-o` (output), `-f` (force), and `-l` (sigbypass), see [Command Line Interface](#5.1).

Sources: [jar/build.gradle.kts:19-36](), [manager/proguard-rules.pro:15-20]()

## Manager Android Application

The Manager is a full-featured Android application (`top.nkbe.npatch`) built with **Jetpack Compose** and the **MiuiX** UI toolkit. It serves as both a patcher and a runtime controller for "Local Mode" applications.

### System Components
- **LSPApplication**: The core `android.app.Application` class initializing the NPatch environment. [manager/src/main/AndroidManifest.xml:21-21]()
- **ConfigProvider**: An exported `ContentProvider` (`top.nkbe.npatch.manager.provider.config`) that allows patched applications to query their module scope at runtime. [manager/src/main/AndroidManifest.xml:91-94]()
- **ModuleService**: An exported service managing Xposed module metadata and IPC communication. [manager/src/main/AndroidManifest.xml:66-69]()
- **Shizuku Integration**: Utilizes `rikka.shizuku` to provide privileged operations (force-stop, optimize) without root. [manager/src/main/AndroidManifest.xml:72-78](), [manager/src/main/res/values/strings.xml:11-12]()

For details on the database schema (Room) and IPC binders, see [Manager Android Application](#5.2).

## UI Screens and User Experience

The Manager UI is organized into several functional areas, navigated via the `Navigation3` engine. The interface supports extensive localization, including specialized "cat-themed" strings for certain locales. [manager/src/main/res/values-zh-rMO/strings.xml:1-16]()

```mermaid
graph LR
    subgraph "Screen Entities (UI Space)"
        HOME["Home Screen<br/>(System Status)"]
        MANAGE["Manage Screen<br/>(App/Module List)"]
        PATCH["New Patch Screen<br/>(Patching Workflow)"]
        REPO["Repo Screen<br/>(Module Discovery)"]
    end

    subgraph "Code Components (Entity Space)"
        LSPAPP["top.nkbe.npatch.LSPApplication"]
        MAINACT["top.nkbe.npatch.ui.activity.MainActivity"]
        NAV3["androidx.navigation3"]
    end

    MAINACT --> NAV3
    NAV3 --> HOME
    NAV3 --> MANAGE
    NAV3 --> PATCH
    NAV3 --> REPO
```

### Primary User Flows
1. **Patching Workflow**: Users select APKs via storage or app list, configure "Patch Mode" (Local vs. Integrated), and set signature bypass levels. [manager/src/main/res/values/strings.xml:93-100]()
2. **Management Workflow**: On the "Manage" screen, users can toggle modules, update the loader, or export diagnostic logs. [manager/src/main/res/values/strings.xml:59-78]()
3. **Status Monitoring**: The "Home" screen displays critical versioning info, including API version, NPatch version, and system ABI. [manager/src/main/res/values/strings.xml:21-26]()

For detailed descriptions of the MiuiX components and navigation routing, see [UI Screens and Navigation](#5.3).

Sources: [manager/src/main/res/values/strings.xml:13-14](), [manager/src/main/res/values/strings.xml:53-53](), [manager/src/main/res/values/strings.xml:89-89]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jar/.gitignore](jar/.gitignore)
- [jar/build.gradle.kts](jar/build.gradle.kts)
- [jar/src/main/assets/fpa_app.key](jar/src/main/assets/fpa_app.key)
- [jar/src/main/assets/keystore](jar/src/main/assets/keystore)
- [jar/src/main/assets/mtprovider.dex](jar/src/main/assets/mtprovider.dex)
- [jar/src/main/assets/npatch.key](jar/src/main/assets/npatch.key)
- [manager/src/main/assets/fpa_app.key](manager/src/main/assets/fpa_app.key)
- [manager/src/main/assets/mtprovider.dex](manager/src/main/assets/mtprovider.dex)
- [manager/src/main/assets/npatch.key](manager/src/main/assets/npatch.key)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



The Command Line Interface (CLI) provides a programmatic way to patch Android APK files using the `npatch.jar` tool. This interface enables batch processing, automation, and integration with build systems or scripts. For information about the graphical Android app interface, see [Manager Android Application](5.2).

## Overview

The NPatch command line tool is distributed as `npatch.jar`, a standalone Java executable that implements the core patching functionality. The tool processes one or more input APK files and generates patched versions that integrate the LSPosed framework without requiring root access.

**CLI Tool Architecture**
```mermaid
graph TD
    USER["User"] --> NPATCHJAR["npatch.jar"]
    NPATCHJAR --> JCOMMANDER["JCommander Argument Parser"]
    NPATCHJAR --> NPATCH["NPatch Main Class"]
    
    NPATCH --> PARSE["jCommander.parse()"]
    PARSE --> PATCH["patch()"]
    
    PATCH --> SRCAPKS["apkPaths (List<String>)"]
    PATCH --> ZFILE["ZFile Operations apkzlib"]
    PATCH --> SIGNER["SigningExtension APK Signing"]
    PATCH --> OUTPUTAPK["Patched APK Output File"]
    
    PATCH --> MANIFESTPARSER["ManifestParser.java"]
    PATCH --> MANIFESTEDITOR["ManifestEditor Modification"]
    PATCH --> CONFIGGEN["PatchConfig Generation"]
```

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:54-157](), [jar/build.gradle.kts:22-24]()

## Command Line Parameters

The CLI tool uses JCommander for argument parsing [patch/src/main/java/top/nkbe/patch/NPatch.java:16-17]() and supports the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `apkPaths` | List | Input APK files to patch (positional arguments) | Required |
| `-h, --help` | Flag | Display help message and exit | `false` |
| `-o, --output` | String | Output directory for patched APKs | `"."` |
| `-f, --force` | Flag | Force overwrite existing output files | `false` |
| `-p, --newpackage` | String | Patch with a new package name | `""` |
| `-d, --debuggable` | Flag | Mark patched app as debuggable | `false` |
| `-l, --sigbypasslv`| Integer | Signature bypass level (0: None, 1: Basic, 2: High, 3: Extreme) | `1` |
| `--provider` | Flag | Inject Provider to manager data files (`mtprovider.dex`) | `false` |
| `--installerSource`| String | Original app installer source | `""` |
| `--useMicroG` | Flag | Redirect GMS calls to community MicroG | `false` |
| `--outputLog` | Flag | Output Log to Media | `true` |
| `--hidelibs` | Flag | Exempt basic environment checks by sanitizing ART visibility | `false` |
| `-k, --keystore` | List | Custom keystore (4 args: path, pass, alias, alias pass) | `null` |
| `-npa, --npatch-keystore` | Flag | Use built-in NPatch keystore | `false` |
| `-fpa, --fpa-keystore` | Flag | Use built-in FPA keystore | `false` |
| `--manager` | Flag | Use manager mode (cannot combine with embedding) | `false` |
| `-r, --allowdown` | Flag | Allow downgrade by overriding versionCode | `false` |
| `--versioncode` | Integer | Custom versionCode used when `--allowdown` is enabled | `1` |
| `-v, --verbose` | Flag | Enable verbose logging output | `false` |
| `-m, --embed` | List | Embed specified module APKs into patched app | Empty list |

**Parameter Processing Flow**
```mermaid
graph TD
    ARGS["Command Arguments"] --> JCOM["JCommander.parse()"]
    JCOM --> VALIDATION["NPatch.NPatch() Constructor"]
    
    VALIDATION --> CHECKAPK["Check apkPaths.isEmpty()"]
    VALIDATION --> CHECKCOMPAT["Check modules.isEmpty() && useManager"]
    
    CHECKAPK -->|Empty| HELP["Show help and exit"]
    CHECKCOMPAT -->|Conflict| HELP
    VALIDATION -->|Valid| PROCESSING["loop through apkPaths"]
    
    PROCESSING --> LOGGER["Configure JavaLogger.java"]
    PROCESSING --> PATCHCALL["NPatch.patch(File apkFile)"]
```

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:72-130](), [patch/src/main/java/top/nkbe/patch/NPatch.java:160-185]()

## Jar Build Configuration

The `npatch.jar` is built using the `:jar` module. It bundles all necessary dependencies, including the `:patch` module, and specific assets required for the patching process.

*   **Main Class**: `top.nkbe.npatch.patch.NPatch` is defined as the entry point in the jar manifest [jar/build.gradle.kts:23]().
*   **Asset Bundling**: The jar task includes assets from `src/main/assets` and the `out/assets/$variant` directory (which contains the compiled `metaloader.dex` and `loader.bin`) [jar/build.gradle.kts:30-33]().
*   **Module Dependencies**: The `:jar` module depends on `:patch`, which in turn utilizes `apkzlib` for ZIP manipulation [jar/build.gradle.kts:16](), [apkzlib/build.gradle.kts:13-21]().
*   **Build Tasks**: Tasks `buildDebug` and `buildRelease` coordinate the copying of DEX assets from `:meta-loader` and `:patch-loader` before assembling the final JAR [jar/build.gradle.kts:38-48]().

Sources: [jar/build.gradle.kts:1-49](), [meta-loader/build.gradle.kts:32-45]()

## Patching Workflow

The patching process involves modifying the APK structure, manifest, and injecting runtime components.

**APK Processing Pipeline**
```mermaid
graph TD
    START["NPatch.patch(File)"] --> SIGNING["Setup SigningOptions & SigningExtension"]
    SIGNING --> OPEN_ZFILE["ZFile.openReadWrite(outputFile)"]
    OPEN_ZFILE --> PARSE_MANIFEST["ManifestParser.parseManifestFile()"]
    
    PARSE_MANIFEST --> CONFIG_GEN["Create PatchConfig Object"]
    CONFIG_GEN --> MANIFEST_EDIT["ManifestEditor ModificationProperty"]
    
    MANIFEST_EDIT --> ASSET_INJECT["Inject Assets into assets/npatch/"]
    ASSET_INJECT --> INJECT_LOADER["Inject loader.bin & libnpatch.so"]
    ASSET_INJECT --> INJECT_META["Inject metaloader.dex"]
    ASSET_INJECT --> INJECT_ORIGIN["Inject origin.apk via NestedZip"]
    
    INJECT_ORIGIN --> REALIGN["ZFile.realign()"]
    REALIGN --> CLOSE["ZFile.close()"]
```

### Key Implementation Details:
1.  **Manifest Modification**: Uses `ManifestEditor` to replace the original `appComponentFactory` with `top.nkbe.npatch.metaloader.LSPAppComponentFactoryStub` [patch/src/main/java/top/nkbe/patch/NPatch.java:7-8](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14]().
2.  **Asset Paths**: Constants define where components are placed, such as `assets/npatch/loader.bin` (the runtime loader) and `assets/npatch/origin.apk` (the original APK preserved for signature verification) [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10]().
3.  **Signature Bypass**: The tool uses `ApkSignatureHelper` to extract original signatures and stores them in the `PatchConfig` to facilitate runtime signature spoofing [patch/src/main/java/top/nkbe/patch/NPatch.java:29]().
4.  **Alignment Rules**: `ZFileOptions` are configured with specific alignment rules: 16KB for `.so` files, 4KB for the original APK, and 4B for `.arsc` files [patch/src/main/java/top/nkbe/patch/NPatch.java:149-155]().

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:134-155](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:1-24](), [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java:19-107]()

## Bundled Keystores and Assets

NPatch provides built-in keystores for signing patched APKs if a custom one is not provided. The passwords and aliases are obfuscated in the code using Base64 encoding.

*   **NPatch Keystore**: Used when `-npa` is specified.
    *   Password (Encoded): `a2hpbm9s` [patch/src/main/java/top/nkbe/patch/NPatch.java:56]()
    *   Alias (Encoded): `MT8jag==` [patch/src/main/java/top/nkbe/patch/NPatch.java:57]()
*   **FPA Keystore**: Used when `-fpa` is specified.
    *   Password (Encoded): `a2hpbm9sbWI=` [patch/src/main/java/top/nkbe/patch/NPatch.java:58]()
    *   Alias (Encoded): `Oyoq` [patch/src/main/java/top/nkbe/patch/NPatch.java:59]()
*   **Provider DEX**: The `mtprovider.dex` asset is bundled to support the `--provider` flag, allowing the patched app to access manager data [jar/src/main/assets/mtprovider.dex:1](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:8]().

Sources: [patch/src/main/java/top/nkbe/patch/NPatch.java:54-61](), [jar/src/main/assets/keystore:1]()

---

# Page: Manager Android Application

# Manager Android Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/src/main/java/nkbe/util/ModuleMetadataReader.kt](manager/src/main/java/nkbe/util/ModuleMetadataReader.kt)
- [manager/src/main/java/nkbe/util/NeoPackageManager.kt](manager/src/main/java/nkbe/util/NeoPackageManager.kt)
- [manager/src/main/java/nkbe/util/ShizukuApi.kt](manager/src/main/java/nkbe/util/ShizukuApi.kt)
- [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt](manager/src/main/java/top/nkbe/npatch/LSPApplication.kt)
- [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt](manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt)
- [manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt](manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt)
- [manager/src/main/java/top/nkbe/npatch/database/dao/ModuleDao.kt](manager/src/main/java/top/nkbe/npatch/database/dao/ModuleDao.kt)
- [manager/src/main/java/top/nkbe/npatch/database/dao/ScopeDao.kt](manager/src/main/java/top/nkbe/npatch/database/dao/ScopeDao.kt)
- [manager/src/main/java/top/nkbe/npatch/database/entity/Module.kt](manager/src/main/java/top/nkbe/npatch/database/entity/Module.kt)
- [manager/src/main/java/top/nkbe/npatch/database/entity/Scope.kt](manager/src/main/java/top/nkbe/npatch/database/entity/Scope.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/AppBroadcastReceiver.kt](manager/src/main/java/top/nkbe/npatch/manager/AppBroadcastReceiver.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt](manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/HotReloadRegistry.kt](manager/src/main/java/top/nkbe/npatch/manager/HotReloadRegistry.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt](manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt](manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt)

</details>



## Purpose and Scope

The Manager Android Application (`manager.apk`) is the primary user interface for NPatch, providing a Jetpack Compose-based GUI for patching applications, managing modules, and configuring runtime behavior. It acts as the central hub for the "Local Mode" patching architecture, where patched applications query the Manager for their active module configurations and IPC services.

This document covers the application's architecture, core services like `ConfigProvider` and `ModuleService`, IPC mechanisms, the Room database schema, and the Hot Reload system.

**Sources:** [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:24-31](), [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:19-24]()

---

## Application Architecture Overview

The Manager follows a modern Android architecture with a clear separation between the UI (Compose), business logic (ViewModels), and persistent data (Room).

### Component Entity Map

```mermaid
graph TB
    subgraph "Application Context"
        LSPApplication["LSPApplication"]
    end
    
    subgraph "IPC & Services"
        ConfigProvider["ConfigProvider<br/>(ContentProvider)"]
        ModuleService["ModuleService<br/>(Service)"]
        XposedServiceBinder["XposedServiceBinder<br/>(IXposedService.Stub)"]
        HotReloadRegistry["HotReloadRegistry<br/>(Object)"]
    end
    
    subgraph "Data Persistence"
        LSPDatabase["LSPDatabase<br/>(RoomDatabase)"]
        ModuleDao["ModuleDao"]
        ScopeDao["ScopeDao"]
        LoadedModule["LoadedModule Entity"]
        Scope["Scope Entity"]
    end
    
    subgraph "External Events"
        AppBroadcastReceiver["AppBroadcastReceiver"]
        ShizukuApi["ShizukuApi"]
    end

    LSPApplication --> AppBroadcastReceiver
    LSPApplication --> ShizukuApi
    ModuleService --> XposedServiceBinder
    ModuleService --> HotReloadRegistry
    XposedServiceBinder --> HotReloadRegistry
    
    ConfigProvider --> LSPDatabase
    ModuleDao --> LSPDatabase
    ScopeDao --> LSPDatabase
    LSPDatabase --> LoadedModule
    LSPDatabase --> Scope
```
**Sources:** [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:24-74](), [manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt:10-14](), [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:19-40](), [manager/src/main/java/top/nkbe/npatch/database/entity/Module.kt:6-10](), [manager/src/main/java/top/nkbe/npatch/database/entity/Scope.kt:8-16]()

---

## Core Application Components

### LSPApplication Initialization

`LSPApplication` serves as the entry point for the manager process. It initializes critical global states and registers system-level listeners.

**Key Initialization Steps:**
1. **Hidden API Bypass:** Uses `HiddenApiBypass` to exempt the manager from Android's hidden API restrictions [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:53-56]().
2. **Directory Setup:** Creates `tmpApkDir` in the cache directory for patching operations [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:60]().
3. **Service Initialization:** Initializes `ShizukuApi` for privileged package operations and sets up a listener to sync module scopes once Shizuku is ready [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:63-68]().
4. **Broadcast Registration:** Registers `AppBroadcastReceiver` to monitor package changes [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:69]().
5. **Package Refresh:** Triggers an asynchronous fetch of the installed app list via `NeoPackageManager` [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:70-72]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:43-74]()

### AppBroadcastReceiver

This receiver monitors system package events to ensure the manager's internal state remains synchronized with the device's installed applications.

- **Monitored Actions:** `ACTION_PACKAGE_ADDED`, `ACTION_PACKAGE_REMOVED`, `ACTION_PACKAGE_FULLY_REMOVED`, and `ACTION_PACKAGE_REPLACED` [manager/src/main/java/top/nkbe/npatch/manager/AppBroadcastReceiver.kt:17-22]().
- **State Refresh:** When a package change occurs, it calls `NeoPackageManager.fetchAppList()` to update the manager's view of installed modules and apps [manager/src/main/java/top/nkbe/npatch/manager/AppBroadcastReceiver.kt:34-39]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/manager/AppBroadcastReceiver.kt:12-41]()

---

## IPC and Configuration Services

NPatch Manager provides two primary IPC mechanisms for communication with patched applications: `ConfigProvider` and `ModuleService`.

### ConfigProvider

`ConfigProvider` is a `ContentProvider` used by patched applications to query their module scope.

- **Scope Resolution:** It uses `ConfigManager` to query the `LSPDatabase` and determine which modules are enabled for the calling application.
- **Data Flow:** Patched App -> `ContentResolver` -> `ConfigProvider` -> `ConfigManager` -> `ScopeDao`.

**Sources:** [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt:1-52]()

### ModuleService and Binder IPC

`ModuleService` implements the `IFrameworkService` interface, providing a rich IPC interface for patched applications to retrieve module metadata and assets.

- **Scoped Binding:** When an app binds, the service verifies the caller's package name and PID/UID association to ensure only authorized apps receive configurations [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:42-88]().
- **Module Retrieval:** Provides `getModules()` and `getLegacyModules()` which return a list of `LoadedModule` objects (containing DEX paths and entry points) filtered by the module pipeline type [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:115-125]().
- **Process Channel:** Patched apps attach an `IProcessChannel` via `attachProcessChannel()`, allowing the manager to communicate back to the target for hot reloading [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:149-158]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/manager/ModuleService.kt:19-160]()

### XposedServiceBinder

Implements `IXposedService.Stub` to support the modern `libxposed` service standard.

- **Scope Management:** Provides `requestScope()` and `removeScope()` to allow modules to dynamically manage their target applications within the NPatch database [manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt:53-83]().
- **Remote Preferences:** Facilitates access to module preferences stored in the manager via `NPatchRemoteStore` [manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt:99-112]().
- **File Access:** Allows modules to list and open remote files (e.g., assets or configuration files) through `ParcelFileDescriptor` [manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt:114-127]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/manager/XposedServiceBinder.kt:16-135]()

---

## Hot Reload System

The `HotReloadRegistry` manages the state of modules running in external processes and facilitates "Hot Reloading" (updating module code without restarting the target app).

### Hot Reload Data Flow

```mermaid
sequenceDiagram
    participant Manager as ConfigManager
    participant Registry as HotReloadRegistry
    participant TargetApp as Patched Target Process
    
    TargetApp->>Registry: register(uid, pid, name, IProcessChannel)
    Registry->>Registry: Store ProcessRecord & Binder
    
    Note over Manager, TargetApp: When Module APK is updated
    
    Manager->>Registry: autoHotReload(module)
    Registry->>Registry: Find targets using modulePackageName
    Registry->>TargetApp: IProcessChannel.onHotReload(data)
    TargetApp->>TargetApp: Reload DEX & Re-apply Hooks
```
**Sources:** [manager/src/main/java/top/nkbe/npatch/manager/HotReloadRegistry.kt:25-161](), [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:67-70]()

- **Target Tracking:** Maintains `ProcessRecord` (binder to the remote process) and `TargetRecord` (tracking the version of a specific module loaded in that process) [manager/src/main/java/top/nkbe/npatch/manager/HotReloadRegistry.kt:30-47]().
- **Auto-Trigger:** `ConfigManager.updateModules()` triggers `autoHotReload()` when it detects an APK path change for an installed module [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:67-70]().

---

## Data Persistence (Room Database)

The manager uses a Room database (`LSPDatabase`) to store module metadata and application scopes.

### Database Schema

| Entity | Table Name | Key Columns | Purpose |
| :--- | :--- | :--- | :--- |
| `LoadedModule` | `LoadedModule` | `pkgName` (PK) | Stores module package name and its current APK source path [manager/src/main/java/top/nkbe/npatch/database/entity/Module.kt:7-10]() |
| `Scope` | `scope` | `appPkgName`, `modulePkgName` | Mapping of which modules are enabled for which apps. Includes a foreign key to `LoadedModule` [manager/src/main/java/top/nkbe/npatch/database/entity/Scope.kt:8-16]() |

### Core DAO Operations

- **ModuleDao:** Handles basic CRUD for the `LoadedModule` table.
- **ScopeDao:**
    - `getModulesForApp(appPkgName)`: Performs an `INNER JOIN` between `LoadedModule` and `scope` to find all modules active for a specific target app [manager/src/main/java/top/nkbe/npatch/database/dao/ScopeDao.kt:16-17]().
    - `getAppsForModule(modulePkgName)`: Returns the list of target applications within a module's scope [manager/src/main/java/top/nkbe/npatch/database/dao/ScopeDao.kt:25-26]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt:10-14](), [manager/src/main/java/top/nkbe/npatch/database/dao/ScopeDao.kt:12-30](), [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:29-37]()

---

# Page: UI Screens and Navigation

# UI Screens and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/src/main/java/top/nkbe/npatch/ui/activity/MainActivity.kt](manager/src/main/java/top/nkbe/npatch/ui/activity/MainActivity.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/component/LoadingDialog.kt](manager/src/main/java/top/nkbe/npatch/ui/component/LoadingDialog.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/AboutScreen.kt](manager/src/main/java/top/nkbe/npatch/ui/page/AboutScreen.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt](manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt](manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/MainTab.kt](manager/src/main/java/top/nkbe/npatch/ui/page/MainTab.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt](manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/NewPatchScreen.kt](manager/src/main/java/top/nkbe/npatch/ui/page/NewPatchScreen.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/Route.kt](manager/src/main/java/top/nkbe/npatch/ui/page/Route.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt](manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt)
- [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt](manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt)

</details>



This document details the user interface screens and navigation architecture of the NPatch Manager Android application. The application utilizes the **MiuiX** UI toolkit built on **Jetpack Compose**, leveraging **Navigation3** for routing and **Room** for state persistence.

## Navigation Architecture

The navigation system is decoupled into a routing layer and a UI layer. `MainActivity` serves as the entry point, hosting the `NavDisplay` which resolves `Route` objects into specific `@Composable` screens [manager/src/main/java/top/nkbe/npatch/ui/activity/MainActivity.kt:32]().

### Routing and State Management
Navigation is driven by the `Route` sealed interface [manager/src/main/java/top/nkbe/npatch/ui/page/Route.kt:10-35](). The main application state is managed within `MainScreen`, which contains a `HorizontalPager` controlled by `MainTab` entries [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt:49-54]().

```mermaid
graph TD
    subgraph "Navigation Layer [Route.kt]"
        MainRoute["Route.Main"]
        NewPatchRoute["Route.NewPatch"]
        AboutRoute["Route.About"]
    end

    subgraph "UI Layer [MainActivity.kt]"
        NavDisplay["NavDisplay (Navigation3)"]
        Scaffold["NPatchScaffold"]
        BottomBar["FloatingGlassBottomBar / NavigationBar"]
    end

    subgraph "Main Tab Pager [MainScreen.kt]"
        HomeTab["HomeScreen"]
        ManageTab["ManageScreen"]
        SettingsTab["SettingsScreen"]
    end

    NavDisplay -- "resolves" --> MainRoute
    MainRoute -- "hosts" --> Scaffold
    Scaffold -- "contains" --> BottomBar
    Scaffold -- "content" --> HomeTab
    Scaffold -- "content" --> ManageTab
    Scaffold -- "content" --> SettingsTab
    
    ManageTab -- "navigates" --> NewPatchRoute
    NewPatchRoute -- "renders" --> NewPatchScreen
```

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/page/Route.kt:10-35](), [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt:144-170](), [manager/src/main/java/top/nkbe/npatch/ui/activity/MainActivity.kt:158-165]()

## Screen Details

### Home Screen
The `HomeScreen` acts as a status dashboard. It utilizes `ShizukuApi` to monitor system-level permissions and environment health [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:125-133]().

- **Status Card:** Displays the Shizuku authorization state using `Icons.Outlined.CheckCircle` or `Icons.Outlined.Warning` [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:185-186]().
- **Statistics:** Shows the count of patched apps and installed modules retrieved from `AppManageViewModel` and `ModuleManageViewModel` [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:149-152]().
- **Intent Handling:** Automatically triggers the `NewPatch` workflow if the activity is started with an APK `ACTION_VIEW` intent [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:67-80]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:58-116](), [manager/src/main/java/top/nkbe/npatch/ui/page/HomeScreen.kt:149-152]()

### Manage Screen
The `ManageScreen` provides a dual-pane interface for applications and modules using a `HorizontalPager` [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:144-159]().

- **App Management (`AppManageBody`):** Lists patched applications. It features an `AppManageFab` to initiate new patching sessions [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:114-122]().
- **Module Management (`ModuleManageBody`):** Lists Xposed modules. It interacts with `ModuleManageViewModel` to refresh scoped activation states and Shizuku-based module status [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:91-102]().
- **Search Integration:** Implements a `SearchStatus` coordinator that manages the transition between a `SearchBarFake` and an active `SearchBar` [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:126-143]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:49-162](), [manager/src/main/java/top/nkbe/npatch/ui/page/ManageScreen.kt:114-122]()

### New Patch Screen
This screen implements a multi-stage wizard managed by `NewPatchViewModel.PatchState` [manager/src/main/java/top/nkbe/npatch/ui/viewmodel/NewPatchViewModel.kt:28]().

#### 1. Configuration Phase (`PatchOptionsBody`)
Users configure the patching engine parameters:
- **Mode Selection:** Toggle between **Local Mode** (uses Manager) and **Integrated Mode** (embeds modules) [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt:136-168]().
- **Signature Bypass:** Selection of levels (NONE to SECCOMP) via `sigBypassLvTitle` [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt:72-80]().
- **Advanced Options:** Includes MicroG injection and MT Manager provider injection [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt:181-190]().

#### 2. Execution Phase (`DoPatchBody`)
Displays real-time logs and progress:
- **Log Terminal:** A `LazyColumn` rendering the `viewModel.logs` list [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt:172-180]().
- **State Feedback:** Uses `CircularProgressIndicator` during patching and success/error icons upon completion [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt:110-169]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/page/NewPatchScreen.kt:41-170](), [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/PatchOptionsBody.kt:94-200](), [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt:74-175]()

## Data and Event Flow

The UI components communicate with the core logic through a structured ViewModel dispatch system.

```mermaid
sequenceDiagram
    participant UI as "PatchOptionsBody (Compose)"
    participant VM as "NewPatchViewModel"
    participant PM as "NeoPackageManager"
    participant Engine as "NPatch Engine (:patch)"

    UI->>VM: dispatch(ViewAction.SubmitPatch)
    VM->>VM: setPatchState(PATCHING)
    VM->>PM: getAppInfoFromApks(uri)
    PM-->>VM: AppInfo
    VM->>Engine: NPatch.run(PatchOptions)
    loop Log Streaming
        Engine->>VM: addLog(message)
        VM-->>UI: Update LazyColumn
    end
    Engine-->>VM: Success/Failure
    VM->>VM: setPatchState(FINISHED)
```

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/viewmodel/NewPatchViewModel.kt:28-82](), [manager/src/main/java/top/nkbe/npatch/ui/page/newpatch/DoPatchBody.kt:80-84](), [manager/src/main/java/top/nkbe/npatch/ui/page/NewPatchScreen.kt:62-79]()

## Visual Components

The application uses specialized components to maintain a modern aesthetic:
- **NPatchScaffold:** A wrapper around `COUIScaffold` providing consistent TopBar and FAB placement [manager/src/main/java/top/nkbe/npatch/ui/component/NPatchScaffold.kt]().
- **FloatingGlassBottomBar:** A custom bottom navigation component supporting background blur via `layerBackdrop` when enabled in `ThemeConfig` [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt:62-69](), [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt:96-106]().
- **LoadingDialog:** A reusable overlay using `OverlayLoadingDialog` for blocking operations [manager/src/main/java/top/nkbe/npatch/ui/component/LoadingDialog.kt:10-19]().

**Sources:** [manager/src/main/java/top/nkbe/npatch/ui/page/MainScreen.kt:85-143](), [manager/src/main/java/top/nkbe/npatch/ui/activity/MainActivity.kt:125-132]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This guide provides essential information for developers working on the NPatch codebase, covering the build system architecture, development environment setup, and key workflows. This document focuses on the technical aspects of building and modifying NPatch itself.

For information about using NPatch to patch applications, see [Getting Started](#2). For details about NPatch's internal architecture, see [System Architecture](#3). For information about specific core components, see [Core Components](#4).

## Development Environment Setup

NPatch uses a Gradle-based build system with specific requirements for Android development and native compilation. The project requires Java 21 and supports both Windows and Unix-like development environments through Gradle wrapper scripts.

### Prerequisites

The build system is configured with the following requirements:
- **Java Version**: Java 21 [[build.gradle.kts:52-53]()]
- **Android Compile SDK**: API Level 37 [[build.gradle.kts:49]()]
- **Android Target SDK**: API Level 37 [[build.gradle.kts:48]()]
- **Android Min SDK**: API Level 28 [[build.gradle.kts:47]()]
- **NDK Version**: 29.0.13846066 [[build.gradle.kts:50]()]
- **CMake Version**: 3.29.8+ [[build.gradle.kts:90]()]

### Build Scripts

The project provides cross-platform build scripts:
- **Unix/Linux/macOS**: Use `gradlew` [[gradlew:1-200]()]
- **Windows**: Use `gradlew.bat` [[gradlew.bat:1-95]()]

The Gradle wrapper uses a pre-compiled JAR to bootstrap the build process [[gradle/wrapper/gradle-wrapper.jar:1]()] and project settings are managed in `settings.gradle.kts` [[settings.gradle.kts:1-50]()].

**Sources**: [build.gradle.kts:47-53](), [build.gradle.kts:90](), [gradlew:1-200](), [gradlew.bat:1-95](), [settings.gradle.kts:1-50]()

## Build System Architecture

The NPatch build system uses a multi-module Gradle configuration that integrates Android application building, native compilation via CMake, and version management.

### Build System Structure

```mermaid
graph TD
    ROOT["build.gradle.kts<br/>Root Configuration"] --> VERSION["Version Management<br/>commitCount, verCode, verName"]
    ROOT --> ANDROID["Android Configuration<br/>configureBaseExtension()"]
    ROOT --> TASKS["Build Tasks<br/>buildDebug, buildRelease"]
    
    VERSION --> GIT["Git Integration<br/>FileRepository, Git.log()"]
    VERSION --> CORE["Core Submodule<br/>coreCommitCount, coreVerCode"]
    
    ANDROID --> SDK["SDK Configuration<br/>compileSdkVersion, targetSdk"]
    ANDROID --> NDK["NDK Configuration<br/>CMake, JNI Flags"]
    
    TASKS --> JAR["jar module<br/>npatch.jar"]
    TASKS --> MANAGER["manager module<br/>NPatch APK"]
    TASKS --> REMOTE["remote-api module<br/>Remote API AAR"]
    
    NDK --> CMAKE["CMake Arguments<br/>VECTOR_ROOT, CORE_ROOT"]
    NDK --> FLAGS["Compiler Flags<br/>-std=c++20, -flto=thin"]
```

For a deep dive into the build orchestration and CI/CD, see [Build System](#6.1).

**Sources**: [build.gradle.kts:26-181](), [build.gradle.kts:59-81]()

### Key Configuration Variables

The build system centralizes critical configuration through shared variables:

```mermaid
graph LR
    CONFIG["Build Configuration"] --> PKG["defaultManagerPackageName<br/>top.nkbe.npatch"]
    CONFIG --> API["apiCode: 102"]
    CONFIG --> VER["verName: 1.0.7<br/>coreVerName: v2.2-core"]
    CONFIG --> SDK_CONFIG["SDK Versions<br/>min:28, target:37, compile:37"]
    CONFIG --> NDK_CONFIG["NDK Version<br/>29.0.13846066"]
    CONFIG --> JAVA_CONFIG["Java Compatibility<br/>VERSION_21"]
```

These variables are defined in [build.gradle.kts:41-54]() and used throughout the build process via the `extra` property system.

**Sources**: [build.gradle.kts:41-54]()

## Module Structure

The project is organized into several subprojects, each handling a specific part of the patching or runtime ecosystem.

| Module | Description |
|---|---|
| `:patch` | The primary patching engine for APK modification. |
| `:patch-loader` | Native loader component (`libnpatch.so`). |
| `:meta-loader` | Bootstrap stub for initial entry. |
| `:jar` | CLI wrapper for the patching engine. |
| `:manager` | The Android management application. |
| `:share:java` | Shared Java constants and configurations. |
| `:share:android` | Shared Android-specific utilities and loaders. |
| `:apkzlib` | Low-level ZIP/APK manipulation library. |
| `:remote-api` | Remote API for third-party integration. |

For details on how these modules interact, see [Module Structure](#6.2).

**Sources**: [settings.gradle.kts:28-38]()

## Dependency Management

NPatch manages dependencies through Gradle version catalogs and Git submodules.

- **Submodules**: The project includes `apksigner`, `core` (Vector), and `remote-api` as submodules [[.gitmodules:1-13]()].
- **Version Catalogs**: Dependencies are centralized in `core/gradle/libs.versions.toml` and `gradle/npatch.versions.toml` [[settings.gradle.kts:17-24]()].
- **Dependency Substitution**: The `core` build is included and its modules are substituted with local projects (e.g., `vector:core` is substituted by `:xposed`) [[settings.gradle.kts:40-49]()].

For a complete list and documentation of external libraries, see [Dependencies and Libraries](#6.3).

**Sources**: [.gitmodules:1-13](), [settings.gradle.kts:17-49]()

## Asset Generation Pipeline

The build process involves a complex chain where components from one module are compiled and embedded as assets into another.

1. **Meta-loader**: Compiled into a DEX and provided to the patching engine.
2. **Patch-loader**: Compiled into `libnpatch.so` and `loader.dex`. The `copyDex` and `copySo` tasks move these artifacts to the `out/assets` directory [[patch-loader/build.gradle.kts:57-88]()].
3. **Manager Merge**: These artifacts are eventually merged into the Manager's assets folder for use during the patching process.

For details on the task chain and asset locations, see [Asset Generation Pipeline](#6.4).

**Sources**: [patch-loader/build.gradle.kts:57-88]()

## Version Management System

NPatch implements a version management system that calculates version codes based on git commit history for both the main project and the `Vector` core submodule.

### Version Calculation Logic

The build system calculates version information using git repository data:

```mermaid
graph TD
    REPO["Git Repository"] --> MAIN["refs/remotes/origin/miuix<br/>commitCount calculation"]
    REPO --> CORE["Core Submodule<br/>core/.git"]
    
    MAIN --> VER_CODE["verCode<br/>commitCount"]
    CORE --> CORE_COUNT["coreCommitCount<br/>Git log count"]
    
    VER_CODE --> MANIFEST["AndroidManifest.xml<br/>versionCode"]
    CORE_COUNT --> BUILD_ARGS["CMAKE arguments<br/>VERSION_CODE"]
```

The version calculation occurs in [build.gradle.kts:26-40](), where the main project commit count is calculated from the `miuix` branch, and the core submodule version is extracted from the `core` directory.

**Sources**: [build.gradle.kts:26-40]()

## Build Tasks and Workflows

### Standard Build Tasks

The root build script defines high-level build tasks:

| Task Name | Description | Dependencies |
|-----------|-------------|--------------|
| `buildDebug` | Build debug variant | `:jar:buildDebug`, `:manager:buildDebug`, `buildRemoteApiDebug` |
| `buildRelease` | Build release variant | `:jar:buildRelease`, `:manager:buildRelease`, `buildRemoteApiRelease` |
| `buildAll` | Build all variants | `buildDebug`, `buildRelease` |
| `clean` | Clean build artifacts | Deletes `layout.buildDirectory` |

These tasks are defined in [build.gradle.kts:55-81]().

**Sources**: [build.gradle.kts:55-81]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/clean.yml](.github/workflows/clean.yml)
- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jar/build.gradle.kts](jar/build.gradle.kts)

</details>



This document covers NPatch's Gradle-based build system, including root configuration, version management, build tasks, native CMake integration, and CI/CD pipelines.

## Overview

NPatch uses a sophisticated Gradle build system that manages a multi-module Android project with both Java/Kotlin and native C++ components. The build system handles version calculation from Git history, manages dependencies through version catalogs, and provides custom build tasks for different variants.

## Root Build Configuration

The root build script [build.gradle.kts:1-181]() serves as the central configuration hub for the entire project. It defines project-wide settings, configures Android build parameters, and establishes build tasks.

```mermaid
graph TD
    ROOT["build.gradle.kts<br/>Root Build Script"]
    PLUGINS["Plugin Configuration<br/>AGP, Kotlin, Compose"]
    BUILDSCRIPT["Buildscript Dependencies<br/>JGit for Git Operations"]
    VERSION_CALC["Version Calculation<br/>Git Commit Count"]
    GLOBAL_VARS["Global Variables<br/>SDK Versions, Package Names"]
    BASE_CONFIG["configureBaseExtension()<br/>Android Base Configuration"]
    CUSTOM_TASKS["Custom Build Tasks<br/>buildDebug, buildRelease"]
    
    ROOT --> PLUGINS
    ROOT --> BUILDSCRIPT
    ROOT --> VERSION_CALC
    ROOT --> GLOBAL_VARS
    ROOT --> BASE_CONFIG
    ROOT --> CUSTOM_TASKS
    
    BASE_CONFIG --> ANDROID_CONFIG["Android SDK Configuration<br/>Target/Min SDK, Build Tools"]
    BASE_CONFIG --> NATIVE_CONFIG["Native Build Configuration<br/>CMake, NDK Settings"]
```

**Version Calculation System**

The build system implements version calculation using Git history via JGit [build.gradle.kts:22-30](). It calculates `verCode` based on main branch commits and retrieves core metadata from the `core` submodule [build.gradle.kts:32-39]().

```mermaid
graph LR
    GIT_REPO[".git Repository"]
    CORE_SUBMODULE["core/.git<br/>Vector Core Submodule"]
    VERSION_CALC["Version Calculation Logic<br/>lines 26-46"]
    
    GIT_REPO --> VERSION_CALC
    CORE_SUBMODULE --> VERSION_CALC
    
    VERSION_CALC --> COMMIT_COUNT["commitCount<br/>Main Branch Commits"]
    VERSION_CALC --> CORE_COUNT["coreCommitCount<br/>Core Submodule Commits"]
    
    COMMIT_COUNT --> VER_CODE["verCode"]
    CORE_COUNT --> CORE_VER_CODE["coreVerCode"]
```

Sources: [build.gradle.kts:22-54]()

## Version Management System

NPatch uses Gradle's version catalog feature for centralized dependency management.

| Catalog | Source File | Purpose |
|----------|----------|---------|
| `npatch` | `gradle/npatch.versions.toml` | NPatch-specific library and plugin versions including Kotlin, Room, and Compose |

Sources: [gradle/npatch.versions.toml:1-66]()

## Build Tasks and Variants

The root build script defines custom build tasks that orchestrate multi-module builds for the CLI tool (`:jar`) and the Android application (`:manager`).

```mermaid
graph TD
    BUILD_ALL["buildAll Task<br/>Complete Build"]
    BUILD_DEBUG["buildDebug Task<br/>Debug Variant"]
    BUILD_RELEASE["buildRelease Task<br/>Release Variant"]
    
    BUILD_ALL --> BUILD_DEBUG
    BUILD_ALL --> BUILD_RELEASE
    
    BUILD_DEBUG --> JAR_DEBUG["projects.jar<br/>buildDebug"]
    BUILD_DEBUG --> MANAGER_DEBUG["projects.manager<br/>buildDebug"]
    
    BUILD_RELEASE --> JAR_RELEASE["projects.jar<br/>buildRelease"]
    BUILD_RELEASE --> MANAGER_RELEASE["projects.manager<br/>buildRelease"]
```

**Global Build Variables**

The build system establishes key configuration variables used across all modules:

| Variable | Value | Purpose |
|----------|--------|---------|
| `defaultManagerPackageName` | `"top.nkbe.npatch"` | Base package identifier |
| `apiCode` | `102` | API level code |
| `androidMinSdkVersion` | `28` | Minimum Android version |
| `androidTargetSdkVersion` | `37` | Target Android version |
| `androidCompileNdkVersion` | `"29.0.13846066"` | NDK version pinning |
| `androidBuildToolsVersion` | `"37.0.0"` | Build tools version |

Sources: [build.gradle.kts:41-54]()

## Android Build Configuration

The `configureBaseExtension()` function [build.gradle.kts:83-181]() provides standardized Android configuration across all modules.

**Native Build Integration**

NPatch includes native C++ components built through CMake. The configuration pins CMake to version `3.29.8+` [build.gradle.kts:90]() and passes critical path definitions to the native layer.

```mermaid
graph LR
    CMAKE_CONFIG["configureBaseExtension.cmake<br/>lines 98-126"]
    
    CMAKE_CONFIG --> VECTOR_ROOT["-DVECTOR_ROOT<br/>core"]
    CMAKE_CONFIG --> EXTERNAL_ROOT["-DEXTERNAL_ROOT<br/>core/external"]
    CMAKE_CONFIG --> CORE_ROOT["-DCORE_ROOT<br/>core/native"]
    
    CMAKE_CONFIG --> COMPILER_FLAGS["Compiler Flags"]
    COMPILER_FLAGS --> CPP_FLAGS["C++ Flags<br/>-std=c++20, -fno-rtti"]
    COMPILER_FLAGS --> C_FLAGS["C Flags<br/>-std=c18, -fvisibility=hidden"]
    
    CMAKE_CONFIG --> ABI_TARGETS["ABI Targets<br/>arm64-v8a, x86_64"]
```

Sources: [build.gradle.kts:83-126]()

## Build Optimization

The build system includes advanced optimization features for release builds [build.gradle.kts:147-179]().

- **Thin LTO**: Enabled via `-flto=thin` with a 300MB cache [build.gradle.kts:157-159]().
- **Symbol Stripping**: Release builds exclude library symbols via `-Wl,--exclude-libs,ALL` [build.gradle.kts:151]().
- **Code Optimization**: Uses `-Oz` for aggressive size optimization and `-DNDEBUG` to disable assertions [build.gradle.kts:164-165]().

Sources: [build.gradle.kts:147-179]()

## CI/CD Pipeline

NPatch uses GitHub Actions for automated builds and maintenance.

### Workflows

1.  **Main Build (`build.yml`)**: 
    - Handles JDK 21 and Android SDK setup [build.yml:46-57]().
    - Configures `ccache` for native build acceleration [build.yml:27-34]().
    - Signs release artifacts if `KEY_STORE` secrets are present by writing them to `gradle.properties` [build.yml:35-44]().
    - Executes `./gradlew buildAll` to build all variants [build.yml:79]().
    - Uploads artifacts, ProGuard mappings, and native symbols [build.yml:81-108]().

2.  **Cache Maintenance (`clean.yml`)**:
    - Manually triggered workflow to purge GitHub Actions artifacts and local Gradle/Maven/ccache caches to resolve environment corruption [clean.yml:13-43]().

Sources: [.github/workflows/build.yml:1-108](), [.github/workflows/clean.yml:1-43]()

## Gradle Wrapper

The project uses Gradle Wrapper `9.6.1` to ensure build consistency across environments [gradle/wrapper/gradle-wrapper.properties:3]().

Sources: [gradle/wrapper/gradle-wrapper.properties:1-8]()

---

# Page: Module Structure

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle.properties](gradle.properties)
- [manager/build.gradle.kts](manager/build.gradle.kts)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [patch/build.gradle.kts](patch/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [settings.gradle.kts](settings.gradle.kts)
- [share/android/build.gradle.kts](share/android/build.gradle.kts)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This document details NPatch's multi-module architecture, explaining how the codebase is organized into separate Gradle modules, their dependencies, and build configurations. This covers the structural organization of modules within the project, while build system mechanics are covered in **6.1 Build System** and external dependencies are detailed in **6.3 Dependencies and Libraries**.

## Module Architecture Overview

NPatch uses a multi-module Gradle project structure organized into logical groups. The project consists of both NPatch-specific modules and modules inherited from the Vector (core) submodule via `includeBuild`.

Title: NPatch Module Hierarchy
```mermaid
graph TB
    subgraph "Root Project (NPatch)"
        ROOT["NPatch"]
    end
    
    subgraph "Primary Modules"
        MANAGER[":manager<br/>Android App"]
        PATCH[":patch<br/>Java Library"]
        PATCHLOADER[":patch-loader<br/>Android App"]
        METALOAD[":meta-loader<br/>Android App"]
        JAR[":jar<br/>Java Library CLI"]
    end
    
    subgraph "Shared Modules" 
        SHARE_ANDROID[":share:android<br/>Android Library"]
        SHARE_JAVA[":share:java<br/>Java Library"]
    end
    
    subgraph "Utility Modules"
        APKZLIB[":apkzlib<br/>ZIP Manipulation"]
    end
    
    subgraph "Vector Core Subproject (includeBuild)"
        CORE["vector:core<br/>Xposed Core"]
        DAEMON_SERVICE["vector:daemon-service<br/>Service Layer"]
        BRIDGE["vector:bridge<br/>Hidden API Bridge"]
        STUBS["vector:stubs<br/>Hidden API Stubs"]
        AXML["vector:axml<br/>Binary XML"]
    end
    
    ROOT --> MANAGER
    ROOT --> PATCH
    ROOT --> PATCHLOADER
    ROOT --> METALOAD
    ROOT --> JAR
    ROOT --> SHARE_ANDROID
    ROOT --> SHARE_JAVA
    ROOT --> APKZLIB
    
    MANAGER -.-> CORE
    PATCHLOADER -.-> CORE
```
Sources: [settings.gradle.kts:27-49](), [manager/build.gradle.kts:130-135](), [patch-loader/build.gradle.kts:90-97]()

## Module Types and Build Configuration

NPatch modules are categorized by their build configuration and target platform. Each type has specific Gradle plugin configurations and build behaviors.

Title: Plugin-to-Module Mapping
```mermaid
graph TB
    subgraph "Android Application Modules"
        APP_MANAGER["manager"]
        APP_PATCHLOADER["patch-loader"] 
        APP_METALOAD["meta-loader"]
    end
    
    subgraph "Android Library Modules"
        LIB_SHARE_ANDROID["share:android"]
    end
    
    subgraph "Java Library Modules"
        JAVA_PATCH["patch"]
        JAVA_JAR["jar"] 
        JAVA_APKZLIB["apkzlib"]
        JAVA_SHARE["share:java"]
    end
    
    subgraph "Build Plugins"
        PLUGIN_AGP_APP["com.android.application"]
        PLUGIN_AGP_LIB["com.android.library"] 
        PLUGIN_JAVA["java-library"]
    end
    
    PLUGIN_AGP_APP --> APP_MANAGER
    PLUGIN_AGP_APP --> APP_PATCHLOADER
    PLUGIN_AGP_APP --> APP_METALOAD
    
    PLUGIN_AGP_LIB --> LIB_SHARE_ANDROID
    
    PLUGIN_JAVA --> JAVA_PATCH
    PLUGIN_JAVA --> JAVA_JAR
    PLUGIN_JAVA --> JAVA_APKZLIB
    PLUGIN_JAVA --> JAVA_SHARE
```
Sources: [manager/build.gradle.kts:26-33](), [patch-loader/build.gradle.kts:3-5](), [patch/build.gradle.kts:4-6](), [share/android/build.gradle.kts:1-3](), [share/java/build.gradle.kts:9-11]()

## Core Module Details

The primary functional modules implement NPatch's core capabilities:

| Module | Type | Purpose | Key Outputs |
|--------|------|---------|-------------|
| `:manager` | Android App | Main UI, module management, and ConfigProvider | `NPatch-v{version}.apk` |
| `:patch` | Java Library | The patching engine core logic (Manifest editing, asset injection) | Shared by CLI and Manager |
| `:patch-loader` | Android App | Runtime injection (DEX + Native) | `loader.bin`, `libnpatch.so` |
| `:meta-loader` | Android App | Minimal bootstrap stub for `AppComponentFactory` | `metaloader.dex` |
| `:jar` | Java Library | CLI wrapper for the patching engine | `npatch.jar` |
| `:share:java` | Java Library | Constants, `PatchConfig`, and `LSPConfig` definitions | Shared POJOs |
| `:share:android` | Android Library | Android-specific runtime utilities (RemoteStore) | Shared Android logic |
| `:apkzlib` | Java Library | ZIP/APK manipulation and signing | ZIP I/O operations |

### Manager Module Configuration

The `manager` module is the main Android application using Jetpack Compose and Room. It orchestrates the packaging of runtime assets from other modules via `copyAssets` tasks.

Title: Manager Module Integration
```mermaid
graph LR
    MANAGER["manager"]
    
    subgraph "Build Features"
        COMPOSE["Compose UI"]
        KSP["Room/KSP"]
        REFINER["Rikka Refine"]
    end
    
    subgraph "Runtime Assets"
        LOADER_DEX["loader.bin (from patch-loader)"]
        META_DEX["metaloader.dex (from meta-loader)"]
        NATIVE_LIBS["libnpatch.so (from patch-loader)"]
    end
    
    MANAGER --> COMPOSE
    MANAGER --> KSP
    MANAGER --> REFINER
    
    LOADER_DEX -- "copyAssets" --> MANAGER
    META_DEX -- "copyAssets" --> MANAGER
    NATIVE_LIBS -- "copyAssets" --> MANAGER
```
Sources: [manager/build.gradle.kts:87-91](), [manager/build.gradle.kts:102-113](), [manager/build.gradle.kts:130-163]()

### Patch-Loader Module Configuration 

The `patch-loader` module builds the native hooking engine (`libnpatch.so`) via CMake and the secondary DEX loader (`loader.bin`).

Title: Patch-Loader Build Pipeline
```mermaid
graph TB
    PATCHLOADER["patch-loader"]
    
    subgraph "Build Configuration"
        CMAKE["CMake (Native Hooking)"]
        DEX_BUILD["DEX Compilation"]
        MULTIDEX_DISABLED["multiDexEnabled = false"]
    end
    
    subgraph "Native Build Settings"
        CMAKE_PATH["jni/CMakeLists.txt"]
        NDK_VERSION["ndkVersion = 29.0.13846066"]
    end
    
    subgraph "Build Outputs"
        CLASSES_DEX["classes.dex → loader.bin"]
        NATIVE_SO["libnpatch.so (stripped)"]
        ASSET_LOCATION["out/assets/{variant}/npatch/"]
    end
    
    PATCHLOADER --> CMAKE
    PATCHLOADER --> DEX_BUILD
    PATCHLOADER --> MULTIDEX_DISABLED
    
    CMAKE --> CMAKE_PATH
    CMAKE --> NDK_VERSION
    
    DEX_BUILD --> CLASSES_DEX
    CMAKE --> NATIVE_SO
    
    CLASSES_DEX --> ASSET_LOCATION
    NATIVE_SO --> ASSET_LOCATION
```
Sources: [patch-loader/build.gradle.kts:8-19](), [patch-loader/build.gradle.kts:33-38](), [patch-loader/build.gradle.kts:57-78]()

## Module Dependencies

The dependency relationships between modules create a layered architecture, with `:share` modules at the bottom and UI/CLI modules at the top.

Title: NPatch Dependency Graph
```mermaid
graph TD
    subgraph "Application Layer"
        MANAGER[":manager"]
        JAR[":jar"]
    end
    
    subgraph "Engine Layer"
        PATCH[":patch"]
        PATCHLOADER[":patch-loader"]
        METALOAD[":meta-loader"]
    end
    
    subgraph "Shared Layer"
        SHARE_ANDROID[":share:android"]
        SHARE_JAVA[":share:java"]
    end
    
    subgraph "Utility Layer"
        APKZLIB[":apkzlib"]
        VECTOR_AXML["vector:axml"]
    end
    
    subgraph "Vector Core Submodules"
        V_CORE["vector:core"]
        V_DAEMON["vector:daemon-service"]
    end
    
    MANAGER --> PATCH
    MANAGER --> SHARE_ANDROID
    MANAGER --> SHARE_JAVA
    MANAGER --> V_DAEMON
    
    JAR --> PATCH
    
    PATCH --> APKZLIB
    PATCH --> SHARE_JAVA
    PATCH --> VECTOR_AXML
    
    PATCHLOADER --> V_CORE
    PATCHLOADER --> V_DAEMON
    PATCHLOADER --> SHARE_ANDROID
    PATCHLOADER --> SHARE_JAVA
    
    METALOAD --> SHARE_JAVA
    
    SHARE_ANDROID --> V_DAEMON
```
Sources: [manager/build.gradle.kts:130-135](), [patch/build.gradle.kts:19-27](), [patch-loader/build.gradle.kts:90-97](), [meta-loader/build.gradle.kts:47-51]()

## Vector Core Module Integration

NPatch integrates the Vector framework (an LSPosed core fork) via Gradle's `includeBuild` feature in `settings.gradle.kts`. This allows NPatch to substitute external module coordinates with local projects from the `core/` directory.

| Substituted Module | Project Path | Purpose |
|--------------------|--------------|---------|
| `vector:axml` | `:external:axml` | Binary XML manipulation for `AndroidManifest.xml` editing |
| `vector:bridge` | `:hiddenapi:bridge` | Runtime hidden API access bridge |
| `vector:legacy` | `:legacy` | Support for legacy Xposed API calls |
| `vector:core` | `:xposed` | Main ART hooking engine and Xposed framework logic |
| `vector:daemon-service` | `:services:daemon-service` | IPC services for module and configuration management |
| `vector:stubs` | `:hiddenapi:stubs` | Compile-time Android internal API stubs |

Sources: [settings.gradle.kts:40-49]()

## Build Asset Flow

The build system orchestrates asset generation and distribution between modules, ensuring that the runtime components are correctly bundled.

Title: Asset Pipeline
```mermaid
graph TB
    subgraph "Compilation"
        PL_BUILD["patch-loader build"]
        ML_BUILD["meta-loader build"]
    end
    
    subgraph "Asset Staging"
        OUT_ASSETS["out/assets/{variant}/npatch/"]
        LOADER_BIN["loader.bin"]
        META_DEX["metaloader.dex"]
        SO_LIBS["so/libnpatch.so"]
    end
    
    subgraph "Distribution"
        MANAGER_BUILD["manager:mergeAssets"]
        PATCH_ENGINE["patch:NPatch Engine"]
    end
    
    PL_BUILD -- "copyDex" --> LOADER_BIN
    PL_BUILD -- "copySo" --> SO_LIBS
    ML_BUILD -- "copyDex" --> META_DEX
    
    LOADER_BIN --> OUT_ASSETS
    META_DEX --> OUT_ASSETS
    SO_LIBS --> OUT_ASSETS
    
    OUT_ASSETS -- "copyAssetsTask" --> MANAGER_BUILD
    OUT_ASSETS -- "Constants Path" --> PATCH_ENGINE
```
Sources: [manager/build.gradle.kts:102-113](), [patch-loader/build.gradle.kts:57-78](), [meta-loader/build.gradle.kts:32-37](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10]()

---

# Page: Dependencies and Libraries

# Dependencies and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [apkzlib/build.gradle.kts](apkzlib/build.gradle.kts)
- [gradle/npatch.versions.toml](gradle/npatch.versions.toml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jar/build.gradle.kts](jar/build.gradle.kts)
- [manager/build.gradle.kts](manager/build.gradle.kts)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)

</details>



This page documents the external dependencies, third-party libraries, and internal module dependencies that NPatch relies on to provide its APK patching and runtime injection functionality. The framework leverages a sophisticated stack of native hooking libraries, UI toolkits, and system integration tools managed through modern Gradle practices.

## Dependency Management System

NPatch utilizes Gradle version catalogs to centralize dependency management. The configuration is primarily defined in `gradle/npatch.versions.toml`.

### Version Catalog Structure

The project uses the `npatch` version catalog to manage versions for AndroidX, Rikka, and other third-party libraries. This catalog is referenced in module-level `build.gradle.kts` files using the `npatch` prefix.

```mermaid
graph TD
    subgraph "Dependency Definition"
        TOML["gradle/npatch.versions.toml"]
    end
    
    subgraph "Module Implementation"
        MANAGER["manager/build.gradle.kts"]
        PATCH_LOADER["patch-loader/build.gradle.kts"]
        META_LOADER["meta-loader/build.gradle.kts"]
        JAR_CLI["jar/build.gradle.kts"]
    end
    
    TOML -- "alias(npatch.plugins...)" --> MANAGER
    TOML -- "implementation(npatch.androidx...)" --> MANAGER
    TOML -- "implementation(npatch.rikka...)" --> MANAGER
    TOML -- "implementation(projects.patch)" --> JAR_CLI
```

**Sources:** [gradle/npatch.versions.toml:1-66](), [manager/build.gradle.kts:26-31](), [manager/build.gradle.kts:130-182]()

## Git Submodules

NPatch incorporates critical low-level components as git submodules to ensure tight integration with upstream sources.

| Submodule | Path | Purpose |
|-----------|------|---------|
| `apksigner` | `apksigner/` | Google's `apksig` library for v2/v3 APK signing during the patching process. [ .gitmodules:1-4 ]() |
| `core` | `core/` | The **Vector** core framework (based on LSPosed), providing the runtime Xposed implementation. [ .gitmodules:5-8 ]() |
| `remote-api`| `remote-api/`| Interfaces for NPatch Remote API communication. [ .gitmodules:9-12 ]() |

**Sources:** [.gitmodules:1-13]()

## Native Hooking and System Libraries

NPatch relies on several specialized libraries to perform ART (Android Runtime) hooking and bypass system restrictions.

### Native Hooking Engines
- **lsplant**: Used within the native layer for ART-specific hooks, such as disabling background verification and inlining.
- **Dobby**: An inline hooking library used for low-level function redirection in `libnpatch.so`.
- **HiddenApiBypass**: A Java library used to bypass Android's hidden API restrictions (Light Grey/Dark Grey lists). [ manager/build.gradle.kts:162 ](), [ gradle/npatch.versions.toml:65 ]()

### System Integration
- **Shizuku**: Provides the `rikka.shizuku.api` and `rikka.shizuku.provider` to allow the Manager to perform privileged actions (like installing APKs) without root. [ manager/build.gradle.kts:157-158 ]()
- **libxposed**: NPatch builds against the `libxposed` API and service interfaces, utilizing `rikka.hidden.stub` for compilation against hidden Android APIs. [ manager/build.gradle.kts:175 ]()

**Sources:** [manager/build.gradle.kts:157-162](), [manager/build.gradle.kts:175](), [gradle/npatch.versions.toml:52-55]()

## Manager Application UI Stack

The Manager application (`manager.apk`) uses a modern UI stack centered around Jetpack Compose and the COUI (MiuiX) toolkit.

### UI and Toolkit Libraries
- **COUI (MiuiX)**: The primary UI toolkit providing components like `coui-ui`, `coui-preference`, and `coui-icons`. [ manager/build.gradle.kts:168-170 ]()
- **Jetpack Compose**: Used for the entire reactive UI layer, including `material3` and `activity-compose`. [ manager/build.gradle.kts:136-141 ]()
- **Haze & Backdrop**: Used for advanced visual effects like GPU-accelerated blurs and backdrop filters. [ manager/build.gradle.kts:165-167 ]()
- **Coil**: Used for image loading, specifically `coil-compose`. [ manager/build.gradle.kts:145 ]()

### Data and Networking
- **Room**: The persistence layer for storing module configurations and app scopes. [ manager/build.gradle.kts:151-152 ]()
- **OkHttp**: Used for network requests, including DNS-over-HTTPS support. [ manager/build.gradle.kts:153-154 ]()
- **DataStore**: Used for simple preference storage via `androidx.datastore.preferences`. [ manager/build.gradle.kts:144 ]()

```mermaid
graph LR
    subgraph "UI Layer"
        COUI["io.github.suqi8.coui.kmp:coui-ui"]
        COMPOSE["androidx.compose.material3"]
        HAZE["dev.chrisbanes.haze:haze"]
    end
    
    subgraph "Data Layer"
        ROOM["androidx.room:room-runtime"]
        OKHTTP["com.squareup.okhttp3:okhttp"]
        GSON["com.google.code.gson:gson"]
    end
    
    subgraph "Manager Entities"
        DB["LSPDatabase"]
        VM["MainViewModel"]
    end
    
    COUI --> VM
    COMPOSE --> VM
    ROOM --> DB
    OKHTTP --> VM
    GSON --> DB
```

**Sources:** [manager/build.gradle.kts:130-171](), [gradle/npatch.versions.toml:12-18]()

## Patching and CLI Dependencies

The patching engine (`:patch`) and CLI wrapper (`:jar`) require libraries for command-line parsing and APK manipulation.

- **JCommander**: Used in the CLI to parse parameters. ProGuard rules ensure the `@Parameter` fields are preserved. [ manager/proguard-rules.pro:15-20 ](), [ gradle/npatch.versions.toml:59 ]()
- **Gson**: Used for serializing and deserializing the `config.json` embedded within patched APKs. [ manager/build.gradle.kts:146 ]()
- **apkzlib**: An internal module used for ZIP/APK manipulation, which depends on `apksig` and `bouncycastle`. [ apkzlib/build.gradle.kts:13-21 ]()

```mermaid
graph TD
    subgraph "CLI Entry Point"
        NPATCH_MAIN["top.nkbe.npatch.patch.NPatch"]
    end
    
    subgraph "Parameter Parsing"
        JCOMM["com.beust.jcommander.JCommander"]
        PARAMS["@Parameter fields"]
    end
    
    subgraph "Modification Engine"
        PATCH_ENG["projects.patch"]
        APKZ["projects.apkzlib"]
    end
    
    NPATCH_MAIN --> JCOMM
    JCOMM --> PARAMS
    NPATCH_MAIN --> PATCH_ENG
    PATCH_ENG --> APKZ
```

**Sources:** [jar/build.gradle.kts:23](), [manager/proguard-rules.pro:15-20](), [apkzlib/build.gradle.kts:13-21](), [gradle/npatch.versions.toml:59]()

## Internal Build and CI Dependencies

The build system relies on specific versions of the Gradle Wrapper and Java.

- **Gradle Wrapper**: Version `9.6.1`. [ gradle/wrapper/gradle-wrapper.properties:3 ]()
- **Java**: The project is configured for compatibility with specific Java versions. [ jar/build.gradle.kts:10-13 ](), [ apkzlib/build.gradle.kts:8-11 ]()
- **Guava**: Used within the APK manipulation library. [ apkzlib/build.gradle.kts:17 ]()

**Sources:** [gradle/wrapper/gradle-wrapper.properties:3](), [jar/build.gradle.kts:1-13](), [apkzlib/build.gradle.kts:17]()

---

# Page: Asset Generation Pipeline

# Asset Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle.properties](gradle.properties)
- [manager/build.gradle.kts](manager/build.gradle.kts)
- [manager/proguard-rules-debug.pro](manager/proguard-rules-debug.pro)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)
- [meta-loader/proguard-rules.pro](meta-loader/proguard-rules.pro)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [patch-loader/proguard-rules.pro](patch-loader/proguard-rules.pro)
- [settings.gradle.kts](settings.gradle.kts)

</details>



## Purpose and Scope

The Asset Generation Pipeline is the build system component responsible for compiling, transforming, and staging the runtime components that NPatch injects into patched applications. This pipeline produces three critical assets: `metaloader.dex` (the initial entry point), `loader.dex` (the `LSPApplication` implementation, stored as `loader.bin`), and `libnpatch.so` (the native JNI library). These assets are compiled from their respective source modules, copied to a shared staging directory, and then packaged into both the Manager APK and CLI JAR for distribution.

---

## Asset Generation Overview

The asset generation pipeline follows a multi-stage process where source code is compiled into intermediate artifacts, transformed into deployment-ready assets, staged in a shared directory, and finally packaged into distribution artifacts.

### Overall Asset Flow

```mermaid
graph TB
    subgraph "Source Modules"
        MetaLoaderSrc["meta-loader/<br/>Java Source"]
        PatchLoaderSrc["patch-loader/<br/>Java & C++ Source"]
        CMakeLists["patch-loader/src/main/jni/CMakeLists.txt"]
    end
    
    subgraph "Compilation Phase"
        AGP["Android Gradle Plugin<br/>Java/Kotlin Compilation"]
        CMake["CMake 3.31.6<br/>Native Compilation"]
        R8ProGuard["R8/ProGuard<br/>Code Optimization"]
        
        MetaLoaderSrc --> AGP
        PatchLoaderSrc --> AGP
        CMakeLists --> CMake
    end
    
    subgraph "Intermediate Artifacts"
        MetaLoaderDex["build/intermediates/dex/.../classes.dex"]
        LoaderDex["build/intermediates/dex/.../classes.dex"]
        NativeLibs["build/intermediates/stripped_native_libs/.../libnpatch.so"]
        
        AGP --> MetaLoaderDex
        AGP --> LoaderDex
        CMake --> NativeLibs
    end
    
    subgraph "Asset Transformation"
        RenameMeta["Rename Task<br/>classes.dex → metaloader.dex"]
        RenameLoader["Rename Task<br/>classes.dex → loader.bin"]
        StripSymbols["stripDebugSymbols<br/>Remove Debug Info"]
        
        MetaLoaderDex --> RenameMeta
        LoaderDex --> RenameLoader
        NativeLibs --> StripSymbols
    end
    
    subgraph "Staging Directory"
        StagingDir["out/assets/{Debug|Release}/npatch/<br/>Shared Asset Directory"]
        MetaLoaderAsset["metaloader.dex"]
        LoaderAsset["loader.bin"]
        SoAssets["so/{abi}/libnpatch.so"]
        
        RenameMeta --> MetaLoaderAsset
        RenameLoader --> LoaderAsset
        StripSymbols --> SoAssets
        
        MetaLoaderAsset --> StagingDir
        LoaderAsset --> StagingDir
        SoAssets --> StagingDir
    end
    
    subgraph "Distribution Artifacts"
        ManagerAPK["manager.apk<br/>assets/npatch/*"]
        
        StagingDir --> ManagerAPK
    end
    
    subgraph "Build Variants"
        DebugVariant["Debug Build"]
        ReleaseVariant["Release Build<br/>- R8 optimization"]
    end
    
    R8ProGuard -.-> ReleaseVariant
    AGP --> R8ProGuard
```

**Sources**: [patch-loader/build.gradle.kts:33-38](), [patch-loader/build.gradle.kts:48-88](), [manager/build.gradle.kts:72-85](), [manager/build.gradle.kts:97-127]()

---

## Patch-loader Asset Generation

The `patch-loader` module produces the core runtime logic. The main DEX artifact is renamed to `loader.bin` for asset storage to prevent potential conflicts during the patching process.

### DEX and Native Library Pipeline

The module utilizes `androidComponents.onVariants` to register variant-specific copy tasks that synchronize compiled artifacts to the root `out` directory.

[patch-loader/build.gradle.kts:48-88]()

```mermaid
graph LR
    subgraph "patch-loader Task Pipeline"
        Assemble["assembleVariant"]
        Strip["stripVariantDebugSymbols"]
        
        CopyDex["copyDexVariant"]
        CopySo["copySoVariant"]
        
        Assemble --> CopyDex
        Assemble --> Strip
        Strip --> CopySo
        
        CopyDex --> OutputDex["out/assets/variant/npatch/loader.bin"]
        CopySo --> OutputSo["out/assets/variant/npatch/so/libnpatch.so"]
    end
```

1. **DEX Handling**: The task `copyDex$variantCapped` identifies the R8 or mergeDex output directory, renames `classes.dex` to `loader.bin`, and moves it to the staging area [patch-loader/build.gradle.kts:57-66]().
2. **Native Handling**: The task `copySo$variantCapped` depends on `strip${variantCapped}DebugSymbols` and copies `libnpatch.so` for every built ABI into `out/assets/${variant.name}/npatch/so` [patch-loader/build.gradle.kts:68-78]().

### Native Compilation Configuration
The native library `libnpatch.so` is built using CMake 3.31.6. It links against the Vector core and external dependencies via specified paths.

[patch-loader/build.gradle.kts:12-20]()
```kotlin
cmake {
    arguments += "-DCORE_ROOT=${File(rootDir.absolutePath, "core/native") }"
    arguments += "-DEXTERNAL_ROOT=${File(rootDir.absolutePath, "core/external") }"
    arguments += "-DVERSION_CODE=${rootProject.extra["verCode"]}"
    arguments += "-DVERSION_NAME=${rootProject.extra["verName"]}"
}
```

**Sources**: [patch-loader/build.gradle.kts:8-20](), [patch-loader/build.gradle.kts:33-38](), [patch-loader/build.gradle.kts:51-82]()

---

## Manager Asset Integration

The `manager` module acts as the final aggregator. It consumes assets generated by `meta-loader` and `patch-loader` by merging them into its own asset directory before APK assembly.

### Task Chain: copyAssets

The `copy${variantCapped}Assets` task is the primary bridge. It depends on the copy tasks of the loader modules and places the results into the `mergeAssets` intermediate directory of the Android Gradle Plugin.

[manager/build.gradle.kts:97-127]()

1. **Dependency**: Depends on `:meta-loader:copy$Variant` and `:patch-loader:copy$Variant` [manager/build.gradle.kts:103-104]().
2. **Staging**: Assets are sourced from the root `${rootProject.projectDir}/out/assets/${variant.name}` [manager/build.gradle.kts:112]().
3. **Cleanup**: It explicitly deletes existing `npatch/loader.dex` to ensure the runtime only uses the newer `loader.bin` format [manager/build.gradle.kts:107-109]().
4. **Trigger**: The task is hooked into the standard AGP `merge${variantCapped}Assets` task [manager/build.gradle.kts:115-119]().

**Sources**: [manager/build.gradle.kts:97-127]()

---

## ProGuard and Minification

Minification is critical for keeping the injected assets small and obfuscating the internal logic.

### Manager ProGuard Rules
The manager uses R8 (`isMinifyEnabled = true`) with specific rules to preserve JNI entry points, database entities, and JCommander annotations.

[manager/build.gradle.kts:72-81]()
[manager/proguard-rules.pro:15-30]()

- **JCommander**: Preserves `@Parameter` fields for CLI functionality [manager/proguard-rules.pro:15-20]().
- **Database**: Keeps DAO and Entity classes in `top.nkbe.npatch.database.**` [manager/proguard-rules.pro:22-23]().
- **Native Bridge**: Preserves `org.lsposed.lspd.nativebridge.**` and `top.nkbe.npatch.loader.SigBypass` for JNI compatibility [manager/proguard-rules.pro:28-30]().

### Meta-loader ProGuard Rules
The meta-loader must preserve the `LSPAppComponentFactoryStub` as it is the entry point defined in the patched app's manifest.

[meta-loader/proguard-rules.pro:1-5]()
```pro
-keep class top.nkbe.npatch.metaloader.LSPAppComponentFactoryStub {
    public static byte[] dex;
    public static boolean hideLibs;
    <init>();
}
```

### Patch-loader ProGuard Rules
The patch-loader preserves the `LSPApplication` entry point and various Xposed/libxposed APIs to maintain compatibility with modules.

[patch-loader/proguard-rules.pro:9-11]()
[patch-loader/proguard-rules.pro:22-30]()

**Sources**: [manager/build.gradle.kts:72-81](), [manager/proguard-rules.pro:1-37](), [meta-loader/proguard-rules.pro:1-16](), [patch-loader/proguard-rules.pro:1-54]()

---

## Build System Properties

Performance and behavior are tuned via `gradle.properties` and root project configurations.

[gradle.properties:1-11]()

| Property | Value | Purpose |
| :--- | :--- | :--- |
| `android.enableR8.fullMode` | `true` | Enables aggressive R8 optimizations for all modules. |
| `org.gradle.jvmargs` | `-Xmx8g ...` | High memory allocation for parallel compilation and R8 tasks. |
| `android.native.buildOutput` | `verbose` | Ensures native compilation logs are visible for debugging. |
| `android.experimental.enableNewResourceShrinker.preciseShrinking` | `true` | Optimizes resource removal in the manager APK. |

**Sources**: [gradle.properties:1-11](), [settings.gradle.kts:1-50]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt](manager/src/main/java/top/nkbe/npatch/LSPApplication.kt)
- [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt](manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt](manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This document provides a technical deep dive into the configuration and settings system of NPatch. It covers the structure of the `PatchConfig` object embedded in patched applications, the global application settings managed by the Manager app, and the database-driven module configuration.

## PatchConfig Structure

The `PatchConfig` class is the primary data structure that defines the behavior of a patched APK at runtime. It is serialized to JSON and embedded as an asset in the patched APK at the path defined by `Constants.CONFIG_ASSET_PATH` (`assets/npatch/config.json`).

### Data Fields

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `useManager` | `boolean` | If true, the app fetches module configurations from the NPatch Manager. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:5-5]() |
| `debuggable` | `boolean` | Forces the `android:debuggable` flag in the manifest. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:6-6]() |
| `sigBypassLevel` | `int` | Level of signature verification bypass (0-3). | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:11-11]() |
| `originalSignature` | `String` | Base64 encoded original signature of the APK. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:12-12]() |
| `appComponentFactory` | `String` | The original `AppComponentFactory` class name to delegate to. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:13-13]() |
| `useMicroG` | `boolean` | Enables GMS core redirection for MicroG support. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:17-17]() |
| `newPackage` | `String` | The package name after patching (if changed). | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:16-16]() |

### Signature Bypass Levels
The `sigBypassLevel` field maps to constants defined in the `Constants` class:
*   `SIGBYPASS_NONE` (0): No bypass.
*   `SIGBYPASS_BASIC` (1): Java-level `PackageManager` hooks.
*   `SIGBYPASS_HIGH` (2): Native `openat` hooks.
*   `SIGBYPASS_EXTREME` (3): Advanced native interception using Seccomp or advanced ART hooks.

Sources: [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:19-47](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:19-22]()

## Asset Path Constants

The `Constants` class defines standardized paths for all assets injected during the patching process. These are used by both the `patch` engine and the `patch-loader` runtime.

| Constant | Value | Description |
|----------|-------|-------------|
| `CONFIG_ASSET_PATH` | `assets/npatch/config.json` | The JSON configuration file. |
| `LOADER_DEX_ASSET_PATH` | `assets/npatch/loader.bin` | The primary `loader.dex`. |
| `META_LOADER_DEX_ASSET_PATH` | `assets/npatch/metaloader.dex` | The bootstrap meta-loader. |
| `ORIGINAL_APK_ASSET_PATH` | `assets/npatch/origin.apk` | The original APK (Integrated mode). |
| `EMBEDDED_MODULES_ASSET_PATH` | `assets/npatch/modules/` | Directory for embedded Xposed modules. |
| `PROVIDER_DEX_ASSET_PATH` | `assets/npatch/mtprovider.dex` | DEX for the injected Content Provider. |

Sources: [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10]()

## Manager Application Settings (`Configs.kt`)

The NPatch Manager uses `SharedPreferences` to persist global user settings. These are managed via the `Configs` singleton object, which utilizes delegated properties for reactive UI updates.

### Key Configuration Properties
*   **Keystore Settings**: Used for signing patched APKs. Includes `keyStorePassword`, `keyStoreAlias`, and `keyStoreAliasPassword`. Default values are set to `"123456"` and `"key0"`.
*   **Storage**: `storageDirectory` stores the URI/Path where patched APKs are saved.
*   **Logging**: `detailPatchLogs` and `outputFullLog` control the verbosity of the patching engine output.
*   **Localization**: `language` stores the user-selected locale code.

Sources: [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:11-70](), [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:61-61]()

## Module Configuration Database (`ConfigManager.kt`)

While `PatchConfig` handles per-app static settings, the `ConfigManager` handles dynamic module assignments using a Room database named `modules_config.db`.

### Database Architecture and Flow

```mermaid
flowchart TD
    subgraph "Data_Storage"
        [LSPDatabase] --> [Module_Entity]
        [LSPDatabase] --> [Scope_Entity]
    end

    subgraph "ConfigManager_Logic"
        [ConfigManager.getModulesForApp] --> [ScopeDao]
        [ConfigManager.updateModules] --> [ModuleDao]
        [ConfigManager.getModuleFilesForApp] --> [ScopeDao]
    end

    subgraph "Runtime_Cache"
        [loadedModules_ConcurrentHashMap]
    end

    [ConfigManager.getModuleFilesForApp] --> [loadedModules_ConcurrentHashMap]
    [loadedModules_ConcurrentHashMap] -->|Cache_Miss| [ModuleLoader.loadModule]
```

### Key Functions
*   `getModulesForApp(pkgName)`: Queries the `ScopeDao` to find all modules enabled for a specific target application. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:85-88]()
*   `updateModules(newModules)`: Synchronizes the database with the currently installed APKs on the system, removing entries for uninstalled apps. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:43-70]()
*   `getModuleFilesForApp(pkgName)`: A high-performance query that returns `LoadedModule` objects. It checks if the module APK still exists, updates paths if moved, and utilizes an in-memory `loadedModules` cache to avoid redundant DEX loading. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:105-113]()

Sources: [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:21-41](), [manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt:1-20]()

## Runtime Configuration Flow

When a patched application starts, the configuration is resolved through the following sequence:

```mermaid
sequenceDiagram
    participant App as "Patched App Process"
    participant Loader as "patch-loader (loader.dex)"
    participant Provider as "ConfigProvider (top.nkbe.npatch)"
    participant CM as "ConfigManager.kt"

    App->>Loader: Initialize via LSPAppComponentFactoryStub
    Loader->>Loader: Read assets/npatch/config.json
    Note right of Loader: Loads PatchConfig object

    alt useManager == true
        Loader->>Provider: query(uri?package=targetPkg)
        Provider->>CM: getModulesForApp(targetPkg)
        CM-->>Provider: List of module package names
        Provider-->>Loader: MatrixCursor with packageNames
    else useManager == false
        Loader->>Loader: Scan assets/npatch/modules/
    end

    Loader->>Loader: Load Xposed Modules via ModuleLoader.java
```

Sources: [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:5-17](), [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt:21-45](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14-14]()

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [crowdin.yml](crowdin.yml)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/res/values-ar/strings.xml](manager/src/main/res/values-ar/strings.xml)
- [manager/src/main/res/values-bn/strings.xml](manager/src/main/res/values-bn/strings.xml)
- [manager/src/main/res/values-de/strings.xml](manager/src/main/res/values-de/strings.xml)
- [manager/src/main/res/values-fa/strings.xml](manager/src/main/res/values-fa/strings.xml)
- [manager/src/main/res/values-fr/strings.xml](manager/src/main/res/values-fr/strings.xml)
- [manager/src/main/res/values-in/strings.xml](manager/src/main/res/values-in/strings.xml)
- [manager/src/main/res/values-lt/strings.xml](manager/src/main/res/values-lt/strings.xml)
- [manager/src/main/res/values-ru/strings.xml](manager/src/main/res/values-ru/strings.xml)
- [manager/src/main/res/values-ur/strings.xml](manager/src/main/res/values-ur/strings.xml)
- [manager/src/main/res/values-zh-rHK/strings.xml](manager/src/main/res/values-zh-rHK/strings.xml)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)
- [manager/src/main/res/values/strings_untranslatable.xml](manager/src/main/res/values/strings_untranslatable.xml)

</details>



This document describes the localization and internationalization (i18n) system used in the NPatch Manager application. It covers the organization of string resources, integration with the Crowdin translation platform, automated synchronization workflows, and the extensive list of supported locales.

## Overview

NPatch utilizes Android's standard resource qualification system for internationalization. The source language is English, and translations are community-contributed through the Crowdin platform. Automated synchronization between the GitHub repository and Crowdin is handled via GitHub Actions, ensuring that new strings are uploaded for translation and completed translations are pulled back into the codebase.

**Sources**: [manager/src/main/res/values/strings.xml:1-2]()

## String Resource Organization

### Directory Structure

Localized string resources are organized in language-specific directories under `manager/src/main/res/`. The base strings are stored in `values/strings.xml`, while translated versions reside in directories qualified by ISO 639-1 language codes and optional region codes.

**Natural Language to Code Entity Space Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserLocale["User Device Locale<br/>(e.g., zh-rTW, ru, ar)"]
    end

    subgraph "Code Entity Space (Resources)"
        ValuesBase["manager/src/main/res/values/<br/>strings.xml<br/>(Default/English)"]
        ValuesTW["manager/src/main/res/values-zh-rTW/<br/>strings.xml<br/>(Traditional Chinese)"]
        ValuesRU["manager/src/main/res/values-ru/<br/>strings.xml<br/>(Russian)"]
        ValuesAR["manager/src/main/res/values-ar/<br/>strings.xml<br/>(Arabic)"]
        ValuesUntrans["manager/src/main/res/values/<br/>strings_untranslatable.xml"]
    end

    UserLocale -->|"Android Resource Loading"| ValuesBase
    UserLocale -->|"Qualifier Match"| ValuesTW
    UserLocale -->|"Qualifier Match"| ValuesRU
    UserLocale -->|"Qualifier Match"| ValuesAR
    
    ValuesBase ---|"Fallback"| ValuesUntrans
```

**Sources**: [manager/src/main/res/values/strings.xml:1-310](), [manager/src/main/res/values-zh-rTW/strings.xml:1-120](), [manager/src/main/res/values-ru/strings.xml:1-93]()

### Strings and Untranslatable Resources

NPatch distinguishes between translatable UI text and technical strings that must remain constant across all locales (e.g., package names, technical identifiers).

1.  **Translatable Strings**: Located in `strings.xml`. These are categorized by UI screen (Home, Manage, New Patch, Settings).
2.  **Untranslatable Strings**: Defined with `translatable="false"` or placed in `strings_untranslatable.xml`. These include technical terms like "Modern" or "Legacy" pipelines [manager/src/main/res/values/strings.xml:80-81]().

**Key String Categories**:
- **Home Screen**: `home_*` keys (e.g., `home_npatch_version` [manager/src/main/res/values/strings.xml:22]()).
- **Patching Engine**: `patch_*` keys (e.g., `patch_sigbypass` [manager/src/main/res/values/strings.xml:101]()).
- **Management**: `manage_*` keys (e.g., `manage_module_scope` [manager/src/main/res/values/strings.xml:62]()).
- **Settings**: `settings_*` keys (e.g., `settings_keystore` [manager/src/main/res/values/strings.xml:141]()).

**Sources**: [manager/src/main/res/values/strings.xml:80-83](), [manager/src/main/res/values/strings.xml:101-113]()

## Crowdin Integration and Automation

### Crowdin Configuration (`crowdin.yml`)

The `crowdin.yml` file in the project root defines the synchronization logic between the source files and the translation platform.

| Parameter | Configuration |
| :--- | :--- |
| **Source File** | `/manager/src/main/res/values/strings.xml` |
| **Translation Pattern** | `/manager/src/main/res/values-%android_code%/%original_file_name%` |
| **Project ID Env** | `CROWDIN_PROJECT_ID` |
| **API Token Env** | `CROWDIN_API_TOKEN` |
| **Untranslated Logic** | `skip_untranslated_strings: true` |

**Sources**: [crowdin.yml:1-25]()

### GitHub Actions Workflow

The automated sync is managed by the `.github/workflows/crowdin.yml` workflow. It triggers on pushes to the `master` branch that modify the source strings.

**Translation Data Flow**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GHA as "GitHub Actions (.github/workflows/crowdin.yml)"
    participant CRD as "Crowdin Platform"

    Dev->>GHA: Push to master (strings.xml)
    GHA->>GHA: Checkout Code
    GHA->>CRD: upload_sources (manager/src/main/res/values/strings.xml)
    CRD->>CRD: Process Strings for Translators
    Note over CRD: Translators provide zh, ru, ar, etc.
    CRD-->>GHA: (Manual Dispatch) Download Translations
    GHA->>Dev: Pull Request with Updated strings.xml
```

**Sources**: [.github/workflows/crowdin.yml:1-28]()

## Supported Locales

NPatch supports a wide range of locales. The system uses the `%android_code%` mapping in Crowdin to generate the correct directory names.

### Primary Locales
- **Chinese (Simplified)**: `zh` [manager/src/main/res/values-zh/strings.xml:1]().
- **Chinese (Traditional - Taiwan)**: `zh-rTW` [manager/src/main/res/values-zh-rTW/strings.xml:1]().
- **Chinese (Traditional - Hong Kong)**: `zh-rHK` [manager/src/main/res/values-zh-rHK/strings.xml:1]().
- **Chinese (Traditional - Macau)**: `zh-rMO` [manager/src/main/res/values-zh-rMO/strings.xml:1]().
- **Russian**: `ru` [manager/src/main/res/values-ru/strings.xml:1]().
- **Arabic**: `ar` [manager/src/main/res/values-ar/strings.xml:1]().

### Extended Locales
The system is configured to support many others including:
- **South/Southeast Asian**: `in` (Indonesian) [manager/src/main/res/values-in/strings.xml:1](), `bn` (Bengali), `hi` (Hindi), `th` (Thai), `ur` (Urdu) [manager/src/main/res/values-ur/strings.xml:1]().
- **Middle Eastern**: `fa` (Persian) [manager/src/main/res/values-fa/strings.xml:1](), `iw` (Hebrew), `ku` (Kurdish).
- **European**: `fr` (French) [manager/src/main/res/values-fr/strings.xml:1](), `de` (German), `lt` (Lithuanian), `bg` (Bulgarian), `et` (Estonian), `hr` (Croatian), `sk` (Slovak).
- **Others**: `si` (Sinhala).

**Sources**: [manager/src/main/res/values-in/strings.xml:1](), [manager/src/main/res/values-fa/strings.xml:1](), [manager/src/main/res/values-ur/strings.xml:1](), [manager/src/main/res/values-fr/strings.xml:1]()

## Implementation Details

### Resource Mapping and Placeholders

Strings often contain placeholders for dynamic data injected at runtime, such as version numbers or app names.

| Key | Example (English) | Placeholder Meaning |
| :--- | :--- | :--- |
| `about_view_source_code` | `View source code at %1$s` | Repository URL [manager/src/main/res/values/strings.xml:33]() |
| `manage_module_api_version` | `API %1$d` | Xposed API Level [manager/src/main/res/values/strings.xml:83]() |
| `time_minutes_ago` | `%d minutes ago` | Relative time [manager/src/main/res/values/strings.xml:160]() |

### Signature Bypass Levels (I18n)
The UI provides localized descriptions for the complex signature bypass levels defined in the core.

| Level | Localized Key | Description (English) |
| :--- | :--- | :--- |
| **LV0** | `patch_sigbypasslv0` | None - No processing [manager/src/main/res/values/strings.xml:102-103]() |
| **LV1** | `patch_sigbypasslv1` | Basic - Java IO & Native openat redirection [manager/src/main/res/values/strings.xml:104-105]() |
| **LV2** | `patch_sigbypasslv2` | High - Restore original AppComponentFactory + PM hooks [manager/src/main/res/values/strings.xml:106-107]() |
| **LV3** | `patch_sigbypasslv3` | Extreme - Binder deserialization hooks [manager/src/main/res/values/strings.xml:108-109]() |

**Sources**: [manager/src/main/res/values/strings.xml:102-109](), [manager/src/main/res/values-zh-rTW/strings.xml:102-109]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/clean.yml](.github/workflows/clean.yml)

</details>



This document provides technical guidance for contributing to the NPatch project, covering issue reporting, the development workflow, build infrastructure, and coding standards.

---

## Overview

NPatch is an open-source project that welcomes community contributions. The project follows a structured workflow for bug reports, feature requests, and code submissions to maintain stability across its multi-component architecture.

| Contribution Type | Primary Channel | Documentation |
|------------------|-----------------|---------------|
| Bug Reports | GitHub Issues | [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.yml:1-85)() |
| Feature Requests | GitHub Issues | [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.yml:1-25)() |
| Questions | GitHub Discussions | [Issue Config](.github/ISSUE_TEMPLATE/config.yml:1-9)() |
| Code Changes | Pull Requests | [Code Contribution Section](#submitting-a-pull-request) |

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-9](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]()

---

## Issue Reporting

### Bug Reports

Bug reports are handled via a structured YAML template to ensure developers receive actionable data.

**Required Information:**
- **Steps to reproduce**: Clear sequence of actions leading to the failure [[.github/ISSUE_TEMPLATE/bug_report.yml:18-24]()]
- **NPatch version**: Must be the 4-digit version string (e.g., `1.0.6.733`), not "latest" [[.github/ISSUE_TEMPLATE/bug_report.yml:45-48]()]
- **Environment**: Android version and Shizuku version (if applicable) [[.github/ISSUE_TEMPLATE/bug_report.yml:51-59]()]
- **Logs**: A log zip from the Manager or an Android `bugreport` for activation issues [[.github/ISSUE_TEMPLATE/bug_report.yml:74-84]()]

### Feature Requests

Feature requests should describe the problem being solved and the proposed solution [[.github/ISSUE_TEMPLATE/feature_request.yml:7-20]()]. Maintainers use these to evaluate the roadmap for the patching engine and Manager UI.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-85](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-25]()

---

## Development Workflow

### Branching and Versioning
NPatch utilizes specific branching and file attributes to maintain a consistent environment:
- **`master`**: The primary development branch.
- **`miuix`**: A dedicated branch for UI and versioning logic.
- **Line Endings**: The project enforces `LF` line endings for all text files via `.gitattributes`, while specifically allowing `CRLF` for `.cmd` and `.bat` files [[.gitattributes:1-6]()].
- **Binary Files**: `.so`, `.dex`, and `.jar` files are explicitly marked as binary to prevent corruption during git operations [[.gitattributes:8-12]()].

### Code Style and Standards
The project spans multiple languages and standards:
- **Java**: Java 21 (Zulu distribution preferred) [[.github/workflows/build.yml:46-50]()].
- **Kotlin**: Used for the `:manager` module and Gradle scripts.
- **C++**: Native components utilize modern C++ standards and CMake.
- **CMake**: Version `4.1.1` is used for native builds [[.github/workflows/build.yml:63-67]()].

**Sources:** [.gitattributes:1-12](), [.github/workflows/build.yml:46-67]()

---

## Build System and CI

### CI Pipeline (`build.yml`)
The GitHub Actions workflow automates the validation of Pull Requests and pushes to `master`.

**System to Code Mapping: CI Execution Flow**

```mermaid
graph TD
    subgraph "CI_Environment_Setup"
        [Actions_Runner] --> [Checkout_Code]
        [Checkout_Code] --> [Recursive_Submodules]
        [Actions_Runner] --> [Java_21_Zulu]
        [Actions_Runner] --> [CMake_4.1.1]
    end

    subgraph "Signing_Logic"
        [Secret_KEY_STORE] -->|base64_decode| [key_jks]
        [key_jks] --> [gradle_properties]
    end

    subgraph "Build_Process"
        [gradlew_buildAll] --> [Release_Artifacts]
        [gradlew_buildAll] --> [Debug_Artifacts]
        [gradlew_buildAll] --> [Mapping_Files]
    end

    subgraph "Storage"
        [Release_Artifacts] -->|upload| [out_release]
        [Debug_Artifacts] -->|upload| [out_debug]
        [Mapping_Files] -->|upload| [patch_loader_mapping]
    end
```

**Key Steps in CI:**
1. **Setup**: Configures Java 21 (Zulu), CMake 4.1.1, and Ninja 1.12.1 [[.github/workflows/build.yml:46-67]()].
2. **Submodule Initialization**: CI fetches submodules recursively to ensure `core` and `apksigner` are available [[.github/workflows/build.yml:24-25]()].
3. **Signing**: If secrets are present (on `master` branch), the CI writes `key.jks` and populates `gradle.properties` with signing credentials [[.github/workflows/build.yml:35-44]()].
4. **Build Execution**: Runs `./gradlew buildAll` [[.github/workflows/build.yml:79]()].
5. **Artifact Retention**: 
    - Release artifacts: 14 days [[.github/workflows/build.yml:86]()].
    - Debug artifacts: 7 days [[.github/workflows/build.yml:93]()].
    - Mappings and Symbols: Retained for debugging native crashes [[.github/workflows/build.yml:95-108]()].

### Cache Maintenance (`clean.yml`)
A manual workflow exists to purge CI caches and artifacts if the environment becomes corrupted.
- **Artifacts**: Deletes all GitHub Actions artifacts for the repo [[.github/workflows/clean.yml:13-33]()].
- **Local Caches**: Purges `.gradle/caches`, `.m2/repository`, and `.ccache` [[.github/workflows/clean.yml:35-42]()].

**Sources:** [.github/workflows/build.yml:1-108](), [.github/workflows/clean.yml:1-43]()

---

## Submitting a Pull Request

### PR Checklist
1. **Fork and Clone**: Ensure submodules are initialized (`git submodule update --init --recursive`).
2. **Implement**: Follow existing patterns in the relevant module (`:patch`, `:manager`, `:patch-loader`).
3. **Test Locally**: Run `./gradlew buildAll` to ensure all modules compile.
4. **Issue Link**: Reference the relevant `[Bug]` or `[Feature Request]` issue in the PR description.

### Technical Entity Association

```mermaid
classDiagram
    class IssueTemplates {
        <<directory: .github/ISSUE_TEMPLATE>>
        +bug_report.yml
        +feature_request.yml
    }
    class Workflows {
        <<directory: .github/workflows>>
        +build.yml
        +clean.yml
    }
    class GitConfig {
        <<file: .gitattributes>>
        +binary_so
        +binary_dex
    }
    
    Workflows ..> IssueTemplates : references in PRs
    GitConfig ..> Workflows : ensures correct line endings for scripts
```

**Sources:** [.github/workflows/build.yml:1-10](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.gitattributes:1-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/sign/package-info.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/CentralDirectoryHeader.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ExtraField.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/StoredEntry.java)
- [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java](apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/ZFile.java)
- [build.gradle.kts](build.gradle.kts)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch-loader/src/main/jni/src/jni/bypass_sig.cpp](patch-loader/src/main/jni/src/jni/bypass_sig.cpp)
- [patch-loader/src/main/jni/src/patch_loader.cpp](patch-loader/src/main/jni/src/patch_loader.cpp)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and architectural concepts used within the NPatch framework. NPatch is a rootless implementation of the LSPosed/LSPatch-style framework that injects DEX and native libraries into target APKs to provide Xposed API support [README.md:9-10]().

## Core Components

### NPatch
The overall framework providing rootless Xposed functionality by injecting code into a target application's process [README.md:9-10](). It is built upon the **Vector** core [README.md:49-50]().

### Vector Core
The foundational framework architecture that NPatch iterates upon. It provides the underlying injection logic and framework abstractions [manager/src/main/res/values/strings.xml:45-45]().
*   **Sources:** [build.gradle.kts:100-102](), [README.md:49-50]()

### LSPosed / LSPatch / Xposed
*   **Xposed:** The original modular ecosystem for Android [manager/src/main/res/values/strings.xml:43-43]().
*   **LSPosed:** A modern Xposed implementation providing the core framework and low-level injection techniques used by NPatch [manager/src/main/res/values/strings.xml:44-44]().
*   **LSPatch:** A pioneer in rootless patching that influenced the manager-side dynamic loading design [manager/src/main/res/values/strings.xml:46-46]().

### AppComponentFactory
A standard Android class used by NPatch as an injection entry point. During patching, the `AndroidManifest.xml` is modified to replace the original `appComponentFactory` with `LSPAppComponentFactoryStub` [patch-loader/src/main/jni/src/patch_loader.cpp:153-155]().

### meta-loader
The initial bootstrap component. It contains `LSPAppComponentFactoryStub` which triggers the loading of the primary patch-loader [meta-loader/build.gradle.kts:18-18](), [patch-loader/src/main/jni/src/patch_loader.cpp:153-155]().

### patch-loader
The runtime loading system responsible for initializing the Xposed environment. It includes both Java (`loader.dex`) and native (`libnpatch.so`) components.
*   **loader.dex:** The Java-side loader logic, entry point at `top.nkbe.npatch.loader.LSPApplication` [patch-loader/src/main/jni/src/patch_loader.cpp:132-133]().
*   **libnpatch.so:** The native library containing ART hooks and signature bypass logic [build.gradle.kts:100-118]().

## Injection Data Flow

The following diagram maps the natural language bootstrap sequence to specific code entities.

**Bootstrap and Injection Sequence**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Start"] --> B["Bootstrap"]
        B --> C["Native Initialization"]
        C --> D["Framework Load"]
    end

    subgraph "Code Entity Space"
        B1["LSPAppComponentFactoryStub"] -- "extracts" --> C1["libnpatch.so"]
        C1 -- "PatchLoader::Load" --> C2["InMemoryDexClassLoader"]
        C2 -- "instantiates" --> D1["top.nkbe.npatch.loader.LSPApplication"]
    end

    B -.-> B1
    C -.-> C1
    D -.-> D1
```
*   **Sources:** [patch-loader/src/main/jni/src/patch_loader.cpp:140-186](), [patch-loader/src/main/jni/src/patch_loader.cpp:104-115]()

## Signature Bypass (SigBypass)

Mechanisms used to trick the application into seeing its original signature despite being modified.

| Level | Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **NONE** | Level 0 | No processing performed. | [manager/src/main/res/values/strings.xml:102-103]() |
| **BASIC** | Level 1 | Java IO and Native `openat` redirection to original APK. | [manager/src/main/res/values/strings.xml:104-105]() |
| **HIGH** | Level 2 | Restores original `AppComponentFactory` and hooks `getPackageArchiveInfo`. | [manager/src/main/res/values/strings.xml:106-107]() |
| **EXTREME** | Level 3 | Hooks `PackageInfo` constructor to override Binder deserialization. | [manager/src/main/res/values/strings.xml:108-109]() |

### Key Native Hooking Terms
*   **openat / openat64:** Native syscalls hooked in `libnpatch.so` to redirect file access from the patched APK to the original APK [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:44-44](), [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:93-94]().
*   **GOT/PLT Redirection:** Used in Level 4 (Stealth/Seccomp) to redirect calls by modifying the Global Offset Table rather than patching function code.
*   **FunPatch / FunPatchSeccomp:** Implementation strategies for stealth redirection and seccomp-based interception.
*   **Sources:** [patch-loader/src/main/jni/src/jni/bypass_sig.cpp:69-128]()

## Operational Modes

### Local Mode
Patches the app without embedding modules. The Xposed scope is managed dynamically via the NPatch Manager. Requires the Manager to be installed on the device [manager/src/main/res/values/strings.xml:97-98]().

### Integrated Mode
Embeds modules directly into the patched APK. The app can run independently of the Manager but cannot change configurations dynamically [manager/src/main/res/values/strings.xml:99-100]().

## Manager Architecture

The NPatch Manager (`manager.apk`) handles module lifecycle and configuration.

*   **ModuleService:** An IPC service that provides module lists and status to patched apps [manager/src/main/AndroidManifest.xml:66-69]().
*   **ConfigProvider:** A ContentProvider for querying module scopes and configuration data [manager/src/main/AndroidManifest.xml:91-94]().
*   **HotReloadRegistry:** Logic for managing live-reloading of modules without requiring a full target app restart.
*   **Sources:** [manager/src/main/AndroidManifest.xml:21-102]()

**Manager-App Component Interaction**
```mermaid
graph LR
    subgraph "Patched App Process"
        L["LSPApplication"] -- "queries" --> CP
    end

    subgraph "NPatch Manager Process"
        CP["ConfigProvider"] -- "reads" --> DB["LSPDatabase"]
        MS["ModuleService"] -- "manages" --> ML["Module List"]
        RAP["RemoteApiProvider"] -- "exposes" --> API["Remote API"]
    end
```
*   **Sources:** [manager/src/main/AndroidManifest.xml:91-100](), [manager/src/main/res/values/strings.xml:62-63]()

## Technical Jargon

*   **ABI:** Application Binary Interface (e.g., `arm64-v8a`, `x86_64`) [build.gradle.kts:103-103]().
*   **aapt2 optimize:** Resource optimization performed during the build process to reduce APK size.
*   **BKS Keystore:** BouncyCastle keystore format used for signing.
*   **lsplant:** The ART hooking library used for method interception [patch-loader/src/main/jni/src/patch_loader.cpp:40-40]().
*   **Dobby:** An inline hooking library used for native function interception.
*   **memfd:** A Linux mechanism (`memfd_create`) used to load DEX files directly from memory without writing to disk [patch-loader/src/main/jni/src/patch_loader.cpp:57-82]().
*   **Modern vs Legacy Pipeline:** Refers to the version of Xposed API used by a module; Modern uses `libxposed`, Legacy uses the original Xposed API [manager/src/main/res/values/strings.xml:80-81]().
*   **NestedZip:** A technique used by the patching engine to store the original APK inside the patched APK for signature verification bypass [apkzlib/src/main/java/com/android/tools/build/apkzlib/zip/NestedZip.java:1-1]().
*   **ThinLTO:** Link Time Optimization used during native compilation to reduce binary size and improve performance [build.gradle.kts:157-160]().
*   **verCode / coreVerCode:** `verCode` refers to the NPatch commit count, while `coreVerCode` tracks the commit count of the Vector core [build.gradle.kts:43-45]().
*   **mtprovider:** A file provider injection that allows managing `/data/` files without root [manager/src/main/res/values/strings.xml:115-116]().
*   **Shizuku:** A system service that allows apps to use system APIs with adb/root privileges [manager/src/main/res/values/strings.xml:11-12]().
*   **HiddenApiBypass:** A library used to bypass Android's hidden API restrictions [meta-loader/build.gradle.kts:50-50]().