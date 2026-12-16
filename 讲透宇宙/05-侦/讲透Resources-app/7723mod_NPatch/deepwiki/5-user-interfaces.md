<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 5 User Interfaces · fetched 2026-11-16 -->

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

