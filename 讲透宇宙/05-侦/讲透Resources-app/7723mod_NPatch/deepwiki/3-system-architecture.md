<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 3 System Architecture · fetched 2026-11-16 -->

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

