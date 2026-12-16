<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 2 Getting Started · fetched 2026-11-16 -->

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

