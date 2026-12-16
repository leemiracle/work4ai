# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [hiddenapi/stubs/src/main/java/android/os/IClientCallback.java](hiddenapi/stubs/src/main/java/android/os/IClientCallback.java)
- [hiddenapi/stubs/src/main/java/android/os/IServiceManager.java](hiddenapi/stubs/src/main/java/android/os/IServiceManager.java)
- [hiddenapi/stubs/src/main/java/android/os/ServiceManager.java](hiddenapi/stubs/src/main/java/android/os/ServiceManager.java)
- [zygisk/README.md](zygisk/README.md)
- [zygisk/changelog.md](zygisk/changelog.md)
- [zygisk/module/module.prop](zygisk/module/module.prop)
- [zygisk/module/sepolicy.rule](zygisk/module/sepolicy.rule)
- [zygisk/module/service.sh](zygisk/module/service.sh)
- [zygisk/update.json](zygisk/update.json)

</details>



This page covers the end-to-end setup of the Vector framework, including repository cloning with submodules, building the project using Gradle and the Android NDK, packaging configuration files, flashing the Zygisk distribution zip, and installing the manager application.

Sources: `README.md:1-122`(), `zygisk/README.md:1-57`()

## Repository Cloning and Submodules

Vector relies on multiple native and Java submodules managed via Git submodules (`.gitmodules`). A standard `git clone` is insufficient; submodules must be initialized and updated recursively.

The repository dependencies are declared in `.gitmodules`:
- ART hooking engine: `external/lsplant`
- Inline hooking: `external/dobby`
- Formatting library: `external/fmt`
- Decompression utilities: `external/xz-embedded`
- PLT hooking: `external/lsplt`
- `libxposed` service and API: `services/libxposed` and `xposed/libxposed`
- Apache Commons Lang and Manifest Editor: `external/apache/commons-lang` and `external/axml/manifest-editor`

To clone the repository with all submodules:
```bash
git clone --recursive https://github.com/JingMatrix/Vector.git
# Or if already cloned:
git submodule update --init --recursive
```

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GitRepositoryClone"] --> B["SubmoduleInitialization"]
    end
    subgraph "CodeEntitySpace"
        B --> C[".gitmodules"]
        C --> D["external/lsplant"]
        C --> E["external/dobby"]
        C --> F["services/libxposed"]
        C --> G["xposed/libxposed"]
    end
```
*Figure 1: Repository Cloning and Submodule Mapping to Code Entities*

Sources: `.gitmodules:1-28`(), `README.md:88-91`()

## Building with Gradle and NDK

Vector uses a dual build system combining Gradle (for Java/Kotlin modules, Android packaging, and task orchestration) and CMake/NDK (for native C++ targets).

### Prerequisites
- Android Studio or standalone Android SDK with **NDK** (Side-by-side) and **CMake** installed.
- JDK 17 or higher.
- A configured `local.properties` pointing to your Android SDK path (`sdk.dir=/path/to/sdk`).

### Compilation Tasks
The root project contains multi-module Gradle configurations (`settings.gradle.kts`). To build the release distribution zip (including native binaries compiled via CMake, daemon executable, and Zygisk module payload):

```bash
./gradlew zipAll
```

This task compiles:
- The native static libraries and shared objects (`native/`, `daemon/`, `zygisk/`, `dex2oat/`).
- The root daemon binary (`daemon/`).
- The manager application (`manager/`).
- Assembles everything into a Flashable Magisk/KernelSU ZIP package via custom Gradle tasks.

Sources: `README.md:7-7`(), `zygisk/README.md:1-10`()

## Packaging and Module Configuration

The Zygisk module package layout relies on specific metadata files located under the `zygisk/module/` and `zygisk/` directories.

### `module.prop`
The module configuration file defines module identification, name, version templating placeholders, and update metadata check endpoints.
- Path: `zygisk/module/module.prop`
- Defines `id=zygisk_vector`, `name=Vector`, and points `updateJson` to the repository update manifest.

```properties
id=zygisk_vector
name=Vector
version=${versionName} (${versionCode}-${versionHash})
versionCode=${versionCode}
author=JingMatrix
description=A modern, Xposed-compatible framework for Android application hooking. (Android 8.1 ~ 17)
updateJson=https://raw.githubusercontent.com/JingMatrix/Vector/master/zygisk/update.json
```

Sources: `zygisk/module/module.prop:1-7`()

### `service.sh`
Executed by the root manager post-boot. It sets up an isolated mount namespace via toybox's `unshare` utility to prevent the daemon's `dex2oat` bind-mounts from leaking into the global mount namespace, then launches the root daemon (`daemon`).
- Path: `zygisk/module/service.sh`

```sh
MODDIR="${0%/*}"
cd "$MODDIR" || exit 1

unshare -m /system/bin/sh -c '
    mount -o rslave none / || echo "vector: this mount namespace stays shared" >&2
    exec "$0" "$@"
' "$MODDIR/daemon" "$@" &
```

Sources: `zygisk/module/service.sh:1-14`()

### SELinux Rules (`sepolicy.rule`)
The module defines specific SELinux policy exceptions and type attributes for the daemon, `dex2oat` wrapper, and framework files under `xposed_file` and `xposed_data`.
- Path: `zygisk/module/sepolicy.rule`

Sources: `zygisk/module/sepolicy.rule:1-18`()

### `update.json` and `changelog.md`
Used by the manager application and Zygisk update checks to poll for upstream releases, version codes, direct download URLs, and structured release notes.
- Paths: `zygisk/update.json`, `zygisk/changelog.md`

```json
{
	"version": "v2.2",
	"versionCode": 3080,
	"zipUrl": "https://github.com/JingMatrix/Vector/releases/download/v2.2/Vector-v2.2-3080-Release.zip",
	"changelog": "https://raw.githubusercontent.com/JingMatrix/Vector/master/zygisk/changelog.md"
}
```

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U["UpdateCheckAndChangelog"] --> V["ModulePackaging"]
    end
    subgraph "CodeEntitySpace"
        V --> W["zygisk/update.json"]
        V --> X["zygisk/changelog.md"]
        V --> Y["zygisk/module/module.prop"]
        V --> Z["zygisk/module/service.sh"]
    end
```
*Figure 2: Update Metadata and Packaging Configuration Mapping*

Sources: `zygisk/update.json:1-6`(), `zygisk/changelog.md:1-22`()

## Flashing and Manager Installation

1. **Prerequisites**: Ensure the device is running a root manager (Magisk or KernelSU) with Zygisk enabled (e.g., NeoZygisk).
2. **Flash Package**: Transfer the generated distribution ZIP (`Vector-<version>-Release.zip`) to the device and flash it through the root manager recovery or app interface.
3. **Reboot**: Perform a system reboot to allow Zygisk to inject the native library into the Zygote process.
4. **Manager Setup**: Access management settings via the system notification generated upon boot, or install the manager app interface. If updating from older versions (e.g., v2.1 to v2.2), uninstall previous standalone manager APKs if conflicts occur, as modern versions rely on parasitic manager capabilities or updated IPC bindings.

Sources: `README.md:33-40`(), `zygisk/changelog.md:1-5`()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [crowdin.yml](crowdin.yml)

</details>



This page documents the repository-level configuration files that govern version control behavior, issue management, automated updates, translation synchronization, and licensing for the Vector project. These files sit at the root of the repository and affect all contributors and distributors.

---

## `.gitignore`

The `.gitignore` file contains exclusion rules that prevent build artifacts, IDE metadata, and tooling caches from being tracked by Git.

| Pattern | What it excludes |
|---|---|
| `.gradle` | Gradle's project-local cache directory, created during any Gradle invocation [/.gitignore:5-5]() |
| `build` | Gradle build output directories, present in every Gradle subproject after compilation [/.gitignore:9-9]() |
| `bin/` | Compiled binary outputs, including those from native components [/.gitignore:11-11]() |
| `.idea`, `*.iml` | JetBrains IntelliJ/Android Studio project metadata [/.gitignore:4-7]() |
| `.cache` | Local compilation caches for native tools [/.gitignore:3-3]() |

The `bin/` pattern is particularly relevant to the native build: CMake often places compiled outputs for dependencies such as Dobby and xz-embedded into subdirectories named `bin`. Without this rule, compiled `.a` and `.so` artifacts would appear as untracked files after every native build.

**Diagram: Ignored paths relative to repository root**

```mermaid
graph TD
    root["repository root"]
    root --> gradle[".gradle/\n(Gradle cache — ignored)"]
    root --> build["build/\n(Gradle output — ignored)"]
    root --> idea[".idea/\n(IDE config — ignored)"]
    root --> external["external/"]
    external --> dep1["dobby/"]
    external --> dep2["xz-embedded/"]
    dep1 --> bin1["bin/\n(compiled binaries — ignored)"]
    dep2 --> bin2["bin/\n(compiled binaries — ignored)"]
```

Sources: [.gitignore:1-12]()

---

## `.gitattributes`

The `.gitattributes` file enforces consistent line endings and binary file handling across different developer environments (Linux, macOS, Windows).

| Pattern | Attribute | Effect |
|---|---|---|
| `*` | `text=auto eol=lf` | Sets the default behavior to LF line endings for text files [/.gitattributes:2-2]() |
| `*.bat`, `*.cmd` | `text eol=crlf` | Forces CRLF line endings on checkout for Windows batch scripts [/.gitattributes:5-6]() |
| `*.so`, `*.dex`, `*.jar`, `*.png` | `binary` | Marks these extensions as binary; prevents Git from attempting line ending conversion or diff generation [/.gitattributes:9-12]() |

The `eol=lf` setting is critical for the `gradlew` shell script to execute on POSIX systems [/.gitattributes:2-2](). Conversely, Windows scripts like `gradlew.bat` require CRLF to function correctly in the CMD environment [/.gitattributes:6-6](). Marking `*.jar` as binary protects the `gradle/wrapper/gradle-wrapper.jar` from corruption during checkout [/.gitattributes:11-11]().

**Diagram: `.gitattributes` rules mapped to Code Entities**

```mermaid
graph LR
    gitattributes[".gitattributes"]

    gitattributes -->|"eol=lf"| gradlew["gradlew\n(POSIX shell script)"]
    gitattributes -->|"eol=crlf"| bat["gradlew.bat\n(Windows batch script)"]
    gitattributes -->|"binary"| jar["gradle-wrapper.jar\n(Java Archive)"]
    gitattributes -->|"binary"| so["*.so\n(Shared Object)"]
```

Sources: [.gitattributes:1-12](), [gradlew:1-1]()

---

## GitHub Issue Templates

The repository uses YAML-based issue templates to standardize bug reports and feature requests.

### Bug Report (`bug_report.yml`)
Standardizes the information required to diagnose issues, including:
*   **Steps to reproduce**: Mandatory numbered list [/.github/ISSUE_TEMPLATE/bug_report.yml:17-23]().
*   **Environment Details**: Root implementation (Magisk/KSU/APatch), LSPosed version, and Android version [/.github/ISSUE_TEMPLATE/bug_report.yml:42-66]().
*   **Logs**: Requires a log zip from the manager or a system `bugreport` [/.github/ISSUE_TEMPLATE/bug_report.yml:74-80]().

### Feature Request (`feature_request.yml`)
Captures the problem description, proposed solution, and additional context for new ideas [/.github/ISSUE_TEMPLATE/feature_request.yml:6-23]().

### Contact Config (`config.yml`)
Disables blank issues and redirects general questions to GitHub Discussions [/.github/ISSUE_TEMPLATE/config.yml:1-5]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-80](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-23](), [.github/ISSUE_TEMPLATE/config.yml:1-5]()

---

## Crowdin Translation Sync (`crowdin.yml`)

The repository integrates with Crowdin to manage localization strings for the manager app (`manager`), shared manager UI components (`manager-ui`), and the daemon (`daemon`) [crowdin.yml:24-73]().

### Configuration (`crowdin.yml`)
The `crowdin.yml` file configures the project identifier environment variable, base path (`.`), and individual source resource files mapped to their target translation directories [crowdin.yml:1-73](). It uses `%two_letters_code%` to match Android resource folder naming conventions, with explicit language mappings for superseded or region-specific ISO codes:
*   `id` $\rightarrow$ `in` [crowdin.yml:29-29]()
*   `he` $\rightarrow$ `iw` [crowdin.yml:30-30]()
*   `pt-BR` $\rightarrow$ `pt-rBR` [crowdin.yml:31-31]()
*   `zh-CN` $\rightarrow$ `zh-rCN` [crowdin.yml:32-32]()
*   `zh-HK` $\rightarrow$ `zh-rHK` [crowdin.yml:33-33]()
*   `zh-TW` $\rightarrow$ `zh-rTW` [crowdin.yml:34-34]()

### Workflow (`.github/workflows/crowdin.yml`)
The GitHub Actions workflow `.github/workflows/crowdin.yml` automates synchronization:
*   **Triggers**: Fires on manual `workflow_dispatch` or pushes to `master` modifying tracked `strings.xml` or `strings_*.xml` resource files [.github/workflows/crowdin.yml:3-19]().
*   **Action Execution**: Executes `crowdin/github-action@v2` with `upload_sources: true` and `upload_translations: true` utilizing `CROWDIN_PROJECT_ID` and `CROWDIN_API_TOKEN` secrets [.github/workflows/crowdin.yml:28-38]().

**Diagram: Crowdin Translation Synchronization Flow**

```mermaid
graph TD
    subgraph "Repository Files"
        res1["manager/src/main/res/values/strings.xml"]
        res2["manager-ui/src/main/res/values/strings_*.xml"]
        res3["daemon/src/main/res/values/strings.xml"]
    end

    subgraph "Workflow Pipeline"
        wf[".github/workflows/crowdin.yml\n(push to master / workflow_dispatch)"]
        action["crowdin/github-action@v2"]
    end

    subgraph "Crowdin Platform"
        crowdin["Crowdin Project\n(API & Translation memory)"]
    end

    res1 --> wf
    res2 --> wf
    res3 --> wf
    wf --> action
    action -->|"upload_sources: true"| crowdin
    action -->|"upload_translations: true"| crowdin
```

Sources: [.github/workflows/crowdin.yml:1-38](), [crowdin.yml:1-73]()

---

## Dependabot Configuration

Dependabot is configured to provide automated dependency updates across three ecosystems:
1.  **GitHub Actions**: Checked monthly [/.github/dependabot.yml:3-10]().
2.  **Git Submodules**: Checked monthly; critical for keeping native dependencies like LSPlant and Dobby up to date [/.github/dependabot.yml:11-18]().
3.  **Gradle**: Checked daily for Maven dependencies [/.github/dependabot.yml:19-26]().

Sources: [.github/dependabot.yml:1-26]()

---

## License (GPLv3)

Vector is licensed under the **GNU General Public License, Version 3** (GPLv3).

### Summary of Terms
The GPLv3 is a strong copyleft license that requires:
*   **Source Disclosure**: If you distribute a binary version of Vector, you must provide the "Corresponding Source" code.
*   **License Manifestation**: Any modified versions must be licensed under the GPLv3 and carry prominent notices stating that you changed the files.
*   **Patent Grant**: Contributors grant users a patent license for any patents they hold that are infringed by their contribution.
*   **Anti-Tivoization**: If the software is part of a consumer device, the user must be able to install modified versions of the software on that device.

### Warranty Disclaimer
The software is provided "as is" without warranty of any kind. The entire risk as to the quality and performance of the program is with the user.

Sources: [gradlew:4-18](), [gradlew.bat:2-16]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



This page describes the high-level multi-layer architecture of the Vector framework. Vector is designed as a modular system bridging low-level native hooking, Zygisk process instrumentation, a root daemon coordinator, developer-facing Xposed APIs, and a Compose-based manager application.

---

## High-Level System Layers

Vector is composed of four primary layers that interact to provide a stable ART instrumentation environment:

| Layer | Component | Language | Role |
|---|---|---|---|
| **Injection** | Zygisk Module (`zygisk/`) | C++ / Kotlin | Entry point for every Android process; bootstraps the framework via Zygisk. |
| **Coordination** | Daemon (`daemon/`) | Kotlin / C++ | Root-privileged out-of-process coordinator managing module state, IPC services, and logging. |
| **API / Hooking** | Xposed / Legacy (`xposed/`, `legacy/`) | Kotlin / Java | Exposes `libxposed` and legacy Xposed APIs to module developers over an ART hooking stack. |
| **UI** | Manager App (`manager/`) | Kotlin | Jetpack Compose user interface for managing modules, scopes, logs, and system settings. |

Sources: [README.md:16-21](), [zygisk/src/main/cpp/module.cpp:76-82](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:1-20]()

---

## Overall Architecture & Data Flow

**Diagram: System Boundaries and Code Entities**

```mermaid
graph TD
    subgraph AndroidSystem["Android System"]
        Zygote["Zygote / Zygisk"]
        SysServer["system_server"]
        AppProc["Application Process"]
    end

    subgraph ZygiskLayer["Zygisk Module zygisk/"]
        VM["VectorModule C++"]
        IB["IPCBridge C++"]
        MK["Main.kt Kotlin"]
    end

    subgraph DaemonLayer["Daemon daemon/"]
        VD["VectorDaemon Kotlin"]
        VS["VectorService AIDL"]
        LM["logcat.cpp Native"]
    end

    subgraph APILayer["API Layer xposed/ & legacy/"]
        VB["VectorBootstrap"]
        VC["VectorChain"]
        LB["VectorHookBuilder"]
    end

    subgraph ManagerLayer["Manager App manager/"]
        MA["MainActivity"]
        CM["ManagerService"]
    end

    Zygote -->|"loads"| VM
    VM -->|"uses"| IB
    IB -->|"finds service"| VS
    VS -->|"managed by"| VD
    VM -->|"calls"| MK
    MK -->|"initializes"| VB
    VB -->|"configures"| LB
    AppProc -->|"executes"| VC
    CM -->|"IPC"| VS
    MA -->|"uses"| CM
```

Sources: [zygisk/src/main/cpp/module.cpp:76-136](), [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-60](), [daemon/src/main/jni/logcat.cpp:61-89](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:20-27]()

---

## Inversion of Control & JNI Boundaries

Vector relies heavily on an **Inversion of Control (IoC)** pattern. The native hooking engine (`libnative.a`) does not decide how or when to load frameworks; instead, consumers implement the `vector::native::Context` contract [native/include/core/context.h:34-76]().

In `VectorModule`, `Context` concrete implementations provide:
- `LoadDex`: Loads the framework DEX into memory using `InMemoryDexClassLoader` [zygisk/src/main/cpp/module.cpp:92-92]().
- `SetupEntryClass`: Resolves the obfuscated Java entry point (`Main.kt`) within the created class loader [zygisk/src/main/cpp/module.cpp:94-102]().

The JNI boundary facilitates cross-language method invocation between native ART hooks and the Kotlin-based `VectorChain` interceptor pipeline.

Sources: [zygisk/src/main/cpp/module.cpp:76-102](), [native/include/core/context.h:34-76](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:54-71]()

---

## Subsystem Overviews and Child Pages

### Hooking Stack
Layered native hooking architecture encompassing Dobby inline hooks, LSPlt PLT hooking, and LSPlant for managing ART-managed Java methods.
For details, see [Hooking Stack](#2.1).
Sources: [README.md:18-18](), [zygisk/src/main/cpp/module.cpp:118-131]()

### IPC Architecture
Multi-layered IPC strategy including daemon binder bootstrapping through `system_server`, app rendezvous via activity service proxying, module binder push, and UNIX/abstract sockets for CLI and `dex2oat`.
For details, see [IPC Architecture](#2.2).
Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:81-95](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:114-144](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:97-124]()

### AIDL Service Contracts
Defines daemon and manager AIDL interfaces including `IVectorDaemon`, `IFrameworkService`, `IModuleService`, `IProcessChannel`, `IRemotePreferenceCallback`, `IManagerService`, and shared parcelables (`LoadedModule`, `ScopeEntry`, `DeviceUser`, `ModuleLoadFailure`, `HotReloadOutcome`).
For details, see [AIDL Service Contracts](#2.3).
Sources: [daemon/proguard-rules.pro:12-14](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:1-30]()

---

# Page: Hooking Stack

# Hooking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)

</details>



Layered native hooking architecture for intercepting managed (Java/Kotlin) and native (C/C++) code at runtime, combining Dobby, LSPlt, and LSPlant subsystems.

Sources: [README.md:18-20](), [.gitmodules:1-15]()

---

## Overview

Vector's hooking framework is structured into three layers of native interception libraries. Each layer targets a distinct abstraction level within the Android runtime environment:

| Library | Hook Target | Mechanism | Code Entity / Subsystem |
|---------|-------------|-----------|-------------------------|
| **Dobby** | Native binary functions | Inline trampolines (code patching) | `external/dobby`, used by `core::native_api` |
| **LSPlt** | Shared library calls via PLT/GOT | GOT slot replacement | `external/lsplt`, consumed by LSPlant |
| **LSPlant** | ART-managed Java/Kotlin methods | ART internal structure manipulation | `lsplant_static`, `Context::InitArtHooker` |

Sources: [README.md:99-102](), [.gitmodules:1-15](), [native/src/core/context.cpp:36-40]()

---

## Layer 1 — Dobby: Inline Binary Hooking

Dobby is a lightweight, multi-platform inline hooking framework [README.md:102] integrated via git submodules [.gitmodules:4-6]. It operates at the binary instruction level by overwriting the prologue of target native functions with redirection trampolines.

Within Vector, Dobby backs native function interception, specifically targeting dynamic linker APIs such as `do_dlopen` to intercept native shared library loading.

Sources: [.gitmodules:4-6](), [external/CMakeLists.txt:23](), [README.md:102]()

---

## Layer 2 — LSPlt: PLT/GOT Hooking

LSPlt provides Procedure Linkage Table (PLT) and Global Offset Table (GOT) hooking [.gitmodules:13-15]. Rather than patching instruction opcodes inline, LSPlt intercepts shared library imports by replacing GOT entries.

LSPlt is compiled as a foundational dependency within the LSPlant build target to intercept internal calls between ART shared components (e.g., `libart.so` and `libopenjdk.so`) without altering protected code segments.

Sources: [.gitmodules:13-15](), [external/CMakeLists.txt:1-28]()

---

## Layer 3 — LSPlant: ART Method Hooking

LSPlant is the primary ART method hooking engine [README.md:100], managed via submodule `external/lsplant` [.gitmodules:1-3]. It hooks any managed Java or Kotlin method by rewriting `ArtMethod` structures and dispatch tables.

LSPlant internally composes both Dobby and LSPlt:
- **Dobby** inline-patches internal ART functions to bypass security restrictions.
- **LSPlt** redirects cross-library PLT stubs inside runtime binaries.

Initialization of LSPlant is invoked through `Context::InitArtHooker` within the native context lifecycle [native/src/core/context.cpp:36-40].

Sources: [README.md:100](), [native/src/core/context.cpp:36-40](), [.gitmodules:1-3]()

---

## Hook Composition and Initialization Flow

The native hooking environment initializes via `Context::InitHooks`, which traverses the `DexPathList` of the injected class loader, extracts native `mCookie` handles, and invokes `lsplant::MakeDexFileTrusted` to elevate DEX privileges and bypass Hidden API restrictions [native/src/core/context.cpp:42-105].

Title: "Hook Composition and Initialization Flow"

```mermaid
graph TD
    subgraph JavaSpace["\"Managed Java Layer\""]
        InjectClassLoader["\"Context::GetCurrentClassLoader()\""]
        PathList["\"dalvik.system.DexPathList\""]
        DexElements["\"dexElements\""]
        DexFile["\"dalvik.system.DexFile\""]
    end

    subgraph NativeSpace["\"Native C++ Layer\""]
        InitHooks["\"vector::native::Context::InitHooks\""]
        MakeTrusted["\"lsplant::MakeDexFileTrusted\""]
        RegisterHooks["\"vector::native::jni::RegisterHookBridge\""]
    end

    InjectClassLoader -->|"retrieves pathList via JNI"| PathList
    PathList -->|"iterates over"| DexElements
    DexElements -->|"extracts"| DexFile
    DexFile -->|"extracts mCookie"| InitHooks
    InitHooks -->|"calls"| MakeTrusted
    InitHooks -->|"registers JNI bridges"| RegisterHooks
```

Sources: [native/src/core/context.cpp:42-105]()

---

## Hook Mechanism Comparison

Title: "Hook Mechanisms and Code Entity Mapping"

```mermaid
graph LR
    subgraph NativeBinary["\"Native Binary Layer\""]
        DobbyHook["\"Dobby inline hooking\n(external/dobby)\""]
        PltHook["\"LSPlt GOT redirection\n(external/lsplt)\""]
    end

    subgraph ArtManaged["\"ART Managed Layer\""]
        LsplantEngine["\"LSPlant Hook Engine\n(lsplant_static)\""]
    end

    subgraph Targets["\"Runtime Targets\""]
        NativeTarget["\"Native functions\n(do_dlopen)\""]
        PltTarget["\"Shared library imports\n(libart.so)\""]
        JavaTarget["\"Managed ArtMethod\n(Java/Kotlin)\""]
    end

    DobbyHook --> NativeTarget
    PltHook --> PltTarget
    LsplantEngine --> JavaTarget
    LsplantEngine -->|"uses internally"| DobbyHook
    LsplantEngine -->|"uses internally"| PltHook
```

Sources: [README.md:18-20](), [external/CMakeLists.txt:23-26](), [.gitmodules:1-15]()

---

## Build Integration Summary

Native hooking components are defined as Git submodules under `external/` and configured via CMake [external/CMakeLists.txt:1-31].

| Library | Submodule Path | CMake Target | Configuration Notes |
|---------|----------------|--------------|---------------------|
| **Dobby** | `external/dobby` | `dobby` | Integrated via `add_subdirectory` [external/CMakeLists.txt:23]() |
| **LSPlt** | `external/lsplt` | _(Internal)_ | Dependency bundled via LSPlant |
| **LSPlant** | `external/lsplant` | `lsplant_static` | Compiled with `-Wno-gnu-anonymous-struct` [external/CMakeLists.txt:25-30]() |

Sources: [.gitmodules:1-15](), [external/CMakeLists.txt:1-31]()

---

# Page: IPC Architecture

# IPC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/system/SystemExtensions.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/system/SystemExtensions.kt)
- [hiddenapi/stubs/src/main/java/android/app/IBinderSession.java](hiddenapi/stubs/src/main/java/android/app/IBinderSession.java)
- [hiddenapi/stubs/src/main/java/android/app/IServiceConnection.java](hiddenapi/stubs/src/main/java/android/app/IServiceConnection.java)
- [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt](manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt)
- [services/daemon-service/src/main/AndroidManifest.xml](services/daemon-service/src/main/AndroidManifest.xml)
- [services/manager-service/src/main/AndroidManifest.xml](services/manager-service/src/main/AndroidManifest.xml)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



The Vector framework employs a multi-layered Inter-Process Communication (IPC) architecture designed to bridge the gap between a root-privileged daemon and target processes (`system_server` and third-party applications) while navigating Android security models and SELinux constraints. The design relies on Binder transactions for structured service communication, AIDL contracts in `services/daemon-service` and `services/manager-service`, and UNIX/abstract domain sockets for low-level system interactions (CLI, `dex2oat`).

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](), [zygisk/src/main/cpp/module.cpp]()

## 1. Daemon Bootstrap and System Server Interception

The `VectorDaemon` is a root-privileged out-of-process coordinator launched via `app_process`. To become discoverable by target processes and `system_server`, it bootstraps its communication channel by squatting on system service names.

*   **Startup Detection**: `VectorDaemon.main` checks whether `system_server` was already running prior to daemon launch by querying `ServiceManager.checkService("activity")` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:83-90](). Depending on this check, it selects a proxy service name (`serial` or `serial_vector`) [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:66-68]().
*   **Proxy Registration**: `SystemServerService` registers itself as a Binder service under the proxy name using `ServiceManager.addService` [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:107-124]().
*   **Service Notification Watcher**: On Android R and above, `ServiceRegistrationWatcher` utilizes `IServiceCallback` to listen for the registration of real Android system services, allowing the daemon to adopt and forward transactions to the origin service once ready [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:29-55]().
*   **Bridge Transaction**: The daemon calls `sendToBridge` to deliver its `VectorService` binder to the `activity` service using `BRIDGE_TRANSACTION_CODE` [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:29-35](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:143-144]().

### Diagram: Daemon Bootstrap and System Server Interception

```mermaid
sequenceDiagram
    participant VD as "VectorDaemon.main()"
    participant SSS as "SystemServerService"
    participant SM as "ServiceManager"
    participant SS as "system_server"

    VD->>SSS: "registerProxyService(proxyServiceName)"
    SSS->>SM: "addService(proxyServiceName, this)"
    VD->>SM: "checkService(bridgeServiceName)"
    SM-->>VD: "IBinder (Bridge)"
    VD->>SS: "transact(BRIDGE_TRANSACTION_CODE, VectorService)"
```

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:83-145](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:98-124]()

## 2. App Rendezvous and Activity Service Proxy

Applications interact with the framework through specialized IPC channels established during Zygisk process specialization.

*   **IPCBridge**: Implemented in native C++ (`zygisk/src/main/cpp/ipc_bridge.cpp`), `IPCBridge` manages low-level JNI Binder transactions [zygisk/src/main/cpp/ipc_bridge.cpp:133-141]().
*   **BinderCaller**: Resolves private symbols (`selfOrNull`, `getCallingPid`, `getCallingUid`) in `libbinder.so` to authenticate transaction callers [zygisk/src/main/cpp/ipc_bridge.cpp:28-80]().
*   **Transaction Protocol**: Uses dedicated transaction codes (`kBridgeTransactionCode`, `kDexTransactionCode`, `kObfuscationMapTransactionCode`) to fetch framework DEX bytes and obfuscation data [zygisk/src/main/cpp/ipc_bridge.cpp:88-92]().
*   **Manager Service & Guard**: `ManagerService` handles manager app registration and lifecycle tracking via `ManagerGuard`, which uses `linkToDeath` to clean up resources if the manager process crashes [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-114]().

### Diagram: Zygisk IPC Bridge and App Rendezvous

```mermaid
graph TD
    subgraph NativeCode ["C++ Zygisk & IPC Bridge"]
        VM["VectorModule (module.cpp)"]
        IPCB["IPCBridge (ipc_bridge.cpp)"]
        BC["BinderCaller (ipc_bridge.cpp)"]
    end

    subgraph DaemonCode ["Kotlin Daemon Subsystem"]
        MS["ManagerService (ManagerService.kt)"]
        SSS["SystemServerService (SystemServerService.kt)"]
    end

    subgraph ManagerCode ["Manager App"]
        DC["DaemonClient (DaemonClient.kt)"]
    end

    VM -->|Requests Binder| IPCB
    IPCB -->|Resolves Caller| BC
    IPCB -->|Binder Transact| SSS
    DC -->|runIpc Coroutine| MS
```

Sources: [zygisk/src/main/cpp/module.cpp:76-136](), [zygisk/src/main/cpp/ipc_bridge.cpp:23-95](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-137](), [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:21-53]()

## 3. AIDL Contracts in daemon-service and manager-service

Structured IPC communication is formally defined via AIDL interfaces and parcelables located across `services/daemon-service` and `services/manager-service`:

*   **`IVectorDaemon` & `IManagerService`**: Core service interfaces exposing system status, module management, and configuration methods to the manager and CLI tools.
*   **Shared Parcelables**: Data structures such as `LoadedModule`, `ScopeEntry`, `DeviceUser`, `ModuleLoadFailure`, and `HotReloadOutcome` are serialized across process boundaries.
*   **DaemonClient**: The manager-side client (`manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt`) wraps `IManagerService` transactions inside coroutine-based `runIpc` execution blocks to safely handle remote exceptions and dead binders [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:21-53]().

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:21-53](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-54]()

## 4. UNIX and Abstract Sockets

In addition to Binder IPC, the framework uses low-level sockets for specialized out-of-process subsystems:

*   **CLI Socket Server**: `CliSocketServer` provides a filesystem-based UNIX socket enabling command-line utilities and external tools to query daemon state and execute maintenance commands [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:119-119]().
*   **Dex2Oat Server**: `Dex2OatServer` operates an abstract UNIX domain socket to intercept AOT compilation requests, passing file descriptors securely via `SCM_RIGHTS` to the `dex2oat` wrapper binary [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:118-118]().

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt:118-119]()

---

# Page: AIDL Service Contracts

# AIDL Service Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex2oat/build.gradle.kts](dex2oat/build.gradle.kts)
- [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt](manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt)
- [services/daemon-service/build.gradle.kts](services/daemon-service/build.gradle.kts)
- [services/daemon-service/src/main/AndroidManifest.xml](services/daemon-service/src/main/AndroidManifest.xml)
- [services/manager-service/build.gradle.kts](services/manager-service/build.gradle.kts)
- [services/manager-service/src/main/AndroidManifest.xml](services/manager-service/src/main/AndroidManifest.xml)

</details>



## Purpose and Scope

The `services/daemon-service` and `services/manager-service` modules define the inter-process communication (IPC) boundaries between the privileged root daemon, the Zygisk-injected application processes, and the manager application. These contracts are defined using Android Interface Definition Language (AIDL) and custom `Parcelable` data structures. 

The daemon service contracts allow isolated app processes and the manager UI to query system states, coordinate module loading, execute hot-reloads, and exchange remote preference updates through Binder transactions.

Sources: `[services/daemon-service/build.gradle.kts:1-17]()`, `[services/manager-service/build.gradle.kts:1-11]()`

---

## AIDL Service Interfaces

The IPC architecture relies on several core AIDL interfaces partitioned between the daemon service and the manager service libraries:

* **`IVectorDaemon`**: The primary root daemon control channel, exposing low-level management operations and service registration handles to authorized clients.
* **`IManagerService`**: Exposed by the daemon for the manager application. It provides operations such as retrieving enabled modules, querying intent activities across users, managing preferences, and orchestrating installations. See `[manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:21-53]()` for how the manager app wraps these calls in coroutines and handles failure states.
* **`IFrameworkService`**: Handles framework-level operations inside injected processes, bridging ART hooks back to the daemon's runtime state.
* **`IModuleService`**: Coordinates module initialization, lifecycle events, and inter-module communication.
* **`IProcessChannel`**: Represents an active bidirectional channel between the daemon and a specific sandboxed application process containing injected modules.
* **`IRemotePreferenceCallback`**: A callback interface used to propagate dynamic configuration or preference modifications down to running modules without requiring process restarts.

```mermaid
graph TD
    ManagerApp["Manager App"] -->|Uses IManagerService| DaemonClient["DaemonClient.kt"]
    DaemonClient -->|Binder IPC| IManagerService["IManagerService (Manager-Service)"]
    IManagerService -->|Implemented by| VectorDaemon["VectorDaemon / VectorService"]
    
    InjectedApp["Injected App Process"] -->|Uses IFrameworkService| IFrameworkService["IFrameworkService (Daemon-Service)"]
    InjectedApp -->|Establishes| IProcessChannel["IProcessChannel"]
    IProcessChannel -->|Callbacks| IRemotePreferenceCallback["IRemotePreferenceCallback"]
    
    subgraph "services/daemon-service"
        IFrameworkService
        IModuleService
        IProcessChannel
        IRemotePreferenceCallback
    end
    
    subgraph "services/manager-service"
        IManagerService
    end
```
Sources: `[services/daemon-service/build.gradle.kts:10-11](), [manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:21-53]()`

---

## Parcelable Data Contracts

To safely transfer complex state across Binder boundaries, the AIDL contracts rely on structured `Parcelable` objects. These data classes encapsulate module metadata, scoping rules, user contexts, and failure states:

* **`LoadedModule`**: Represents an active Xposed or Vector module loaded into memory, including its package name, version, file paths, and execution status. Declared as a packaged list element (`[services/daemon-service/build.gradle.kts:15-15]()`).
* **`ScopeEntry`**: Defines process scoping rules, determining which applications or user IDs are targeted by specific hook configurations.
* **`DeviceUser`**: Encapsulates multi-user profile information (`userId`, handle, state) to ensure modules and UI components correctly handle work profiles and secondary users.
* **`ModuleLoadFailure`**: Captures diagnostic details when a module fails initialization or encounters an ART hooking exception during bootstrap.
* **`HotReloadOutcome`**: Reports the success or failure metrics of reloading modules dynamically without performing a full device soft reboot.

```mermaid
classDiagram
    class LoadedModule {
        +String packageName
        +String path
        +String versionCode
        +boolean isEnabled
    }
    class ScopeEntry {
        +String packageName
        +int userId
        +boolean includeSubpackages
    }
    class DeviceUser {
        +int userId
        +String name
        +boolean isRunning
    }
    class ModuleLoadFailure {
        +String packageName
        +String errorMessage
        +Throwable cause
    }
    class HotReloadOutcome {
        +boolean success
        +List~String~ reloadedModules
        +String errorDetails
    }
    LoadedModule --> ScopeEntry : "scoped to"
    ModuleLoadFailure --> LoadedModule : "affects"
```
Sources: `[services/daemon-service/build.gradle.kts:15-15]()`

---

## Shared Utilities (`Log` and `Utils`)

Both `services/daemon-service` and `services/manager-service` incorporate lightweight utility classes to maintain consistent formatting, parcel read/write helpers, and logging semantics across the IPC boundary.

* **`Log`**: Standardized logging wrappers that tag transactions with component identifiers (`[manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:12-13]()`), ensuring proper logcat filtering for daemon-to-client operations.
* **`Utils`**: Provides helper functions for safe unparcelting, bundle serialization, and validation checks on incoming IPC transaction data.

Sources: `[manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt:12-53]()`

---

# Page: Zygisk Module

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

# Page: Zygisk C++ IPC Bridge

# Zygisk C++ IPC Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [zygisk/src/main/cpp/include/ipc_bridge.h](zygisk/src/main/cpp/include/ipc_bridge.h)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)
- [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt](zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt)

</details>



The Zygisk C++ IPC bridge is the native component of the Vector framework responsible for bootstrapping the framework into target processes and establishing a secure communication channel with the root-privileged daemon. It implements the Zygisk module lifecycle and utilizes Binder-level interception to acquire necessary framework resources.

## VectorModule Lifecycle

The `VectorModule` class is the primary entry point for Zygisk, inheriting from `zygisk::ModuleBase` and `vector::native::Context` [zygisk/src/main/cpp/module.cpp:76-76](). It orchestrates the injection process across four key lifecycle stages.

### Application Specialization
During `preAppSpecialize`, the module evaluates the process UID to determine if injection is appropriate [zygisk/src/main/cpp/module.cpp:218-218](). It specifically avoids:
*   **Isolated Processes:** UIDs between 99000 and 99999 [zygisk/src/main/cpp/module.cpp:22-23]().
*   **App Zygote Isolated UIDs:** UIDs between 90000 and 98999 [zygisk/src/main/cpp/module.cpp:26-27]().
*   **Shared RELRO UIDs:** UID 1037 [zygisk/src/main/cpp/module.cpp:30-30]().

If the process is a valid target, `postAppSpecialize` is called. The module then uses `IPCBridge` to request an application-specific Binder from the daemon [zygisk/src/main/cpp/module.cpp:278-278]().

### System Server Specialization
In `preServerSpecialize`, the module enables the `IPCBridge` hook [zygisk/src/main/cpp/module.cpp:322-322](). This is critical because the `system_server` acts as the rendezvous point for finding the daemon's manager service.

### Framework Loading
Once a Binder connection to the daemon is established, the module fetches the framework DEX file and the obfuscation map [zygisk/src/main/cpp/module.cpp:284-288]().
*   **LoadDex:** Uses `dalvik.system.InMemoryDexClassLoader` to load the framework DEX directly from memory without writing to the disk [zygisk/src/main/cpp/module.cpp:142-182]().
*   **SetupEntryClass:** Resolves the framework's entry point (typically `org.matrix.vector.core.Main`) using the obfuscation map provided by the daemon [zygisk/src/main/cpp/module.cpp:102-102]().

### Process Specialization Data Flow
Title: "Zygisk Module Specialization Flow"
```mermaid
sequenceDiagram
    participant Z as "zygisk::Api"
    participant M as "VectorModule"
    participant I as "IPCBridge"
    participant D as "VectorDaemon"
    participant J as "Main"

    Z->>M: "preAppSpecialize(args)"
    M->>M: "Check UID (Filter Isolated/Zygote)"
    Z->>M: "postAppSpecialize(args)"
    M->>I: "RequestAppBinder(env, nice_name)"
    I->>D: "Binder Transaction (kActionGetBinder)"
    D-->>I: "Return Application Binder"
    M->>I: "FetchFrameworkDex(env, binder)"
    I-->>M: "FD & Size"
    M->>M: "LoadDex(env, dex)"
    M->>J: "Main.forkCommon()"
```
Sources: [zygisk/src/main/cpp/module.cpp:76-136](), [zygisk/src/main/cpp/ipc_bridge.cpp:138-186](), [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:26-32]()

---

## IPC Bridge and Binder Interception

The `IPCBridge` singleton [zygisk/src/main/cpp/ipc_bridge.cpp:133-136]() manages the low-level Binder protocol. It uses the `activity` service as a rendezvous point to find the daemon [zygisk/src/main/cpp/ipc_bridge.cpp:86-86]().

### The "Secret Handshake"
Communication with the daemon uses specific transaction codes defined as four-character constants:
*   `kBridgeTransactionCode`: `_VEC` (0x5F564543) [zygisk/src/main/cpp/ipc_bridge.cpp:89-89]()
*   `kDexTransactionCode`: `_DEX` (0x5F444558) [zygisk/src/main/cpp/ipc_bridge.cpp:90-90]()
*   `kObfuscationMapTransactionCode`: `_OBF` (0x5F4F4246) [zygisk/src/main/cpp/ipc_bridge.cpp:91-91]()

### JNI Function Table Hooking
To intercept Binder transactions in the `system_server`, `IPCBridge::HookBridge` replaces the `CallBooleanMethodV` function pointer in the JNI environment [zygisk/src/main/cpp/include/ipc_bridge.h:161-171]().

When `android.os.Binder.execTransact` is called, the hook `CallBooleanMethodV_Hook` intercepts it [zygisk/src/main/cpp/ipc_bridge.cpp:520-520](). If the transaction code matches `kBridgeTransactionCode`, the call is redirected to `ExecTransact_Replace`, which invokes the Java-side `BridgeService` to handle the request [zygisk/src/main/cpp/ipc_bridge.cpp:484-518]().

### Symbol Resolution for Caller Identification
The bridge uses `ElfSymbolCache` to locate private symbols in `libbinder.so` [zygisk/src/main/cpp/ipc_bridge.cpp:36-36](). This allows the module to identify the UID and PID of the Binder caller via `IPCThreadState`:
*   `_ZN7android14IPCThreadState10selfOrNullEv` [zygisk/src/main/cpp/ipc_bridge.cpp:42-43]()
*   `_ZNK7android14IPCThreadState13getCallingPidEv` [zygisk/src/main/cpp/ipc_bridge.cpp:44-45]()
*   `_ZNK7android14IPCThreadState13getCallingUidEv` [zygisk/src/main/cpp/ipc_bridge.cpp:46-47]()

### Code Entity Mapping
Title: "Native to Code Entity Mapping"
| System Component | Code Entity (C++) | Code Entity (Java/Kotlin) |
| :--- | :--- | :--- |
| **Module Entry** | `VectorModule` [zygisk/src/main/cpp/module.cpp:76]() | `Main.forkCommon` [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:26]() |
| **IPC Manager** | `IPCBridge` [zygisk/src/main/cpp/ipc_bridge.cpp:130]() | `VectorServiceClient` [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:13]() |
| **Interception** | `CallBooleanMethodV_Hook` [zygisk/src/main/cpp/ipc_bridge.cpp:520]() | `ServiceRegistrationWatcher` [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt:29]() |
| **DEX Loader** | `LoadDex` [zygisk/src/main/cpp/module.cpp:142]() | `InMemoryDexClassLoader` [zygisk/src/main/cpp/module.cpp:174]() |

Sources: [zygisk/src/main/cpp/module.cpp:76-182](), [zygisk/src/main/cpp/ipc_bridge.cpp:30-80](), [zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt:14-60]()

---

## Memory and Resource Management

### RAII Parcels
To prevent memory leaks during frequent IPC transactions, the bridge implements `ParcelWrapper`, an RAII helper [zygisk/src/main/cpp/ipc_bridge.cpp:105-127](). It obtains `android.os.Parcel` objects from the Java pool using `obtain()` and ensures `recycle()` is called in the destructor, even if a JNI exception occurs.

### In-Memory DEX Loading
The framework DEX is never written to the filesystem. The bridge:
1.  Receives a file descriptor (FD) from the daemon via `read_file_descriptor_method_` [zygisk/src/main/cpp/include/ipc_bridge.h:148-148]().
2.  Maps the FD into memory.
3.  Wraps the memory in a `java.nio.ByteBuffer` [zygisk/src/main/cpp/module.cpp:161-171]().
4.  Passes the buffer to `InMemoryDexClassLoader` [zygisk/src/main/cpp/module.cpp:174-182]().

### UID Filtering Logic
| UID Range / Constant | Name | Action |
| :--- | :--- | :--- |
| `99000` - `99999` | `FIRST_ISOLATED_UID` to `LAST_ISOLATED_UID` | **Skip** [zygisk/src/main/cpp/module.cpp:22-23]() |
| `90000` - `98999` | `FIRST_APP_ZYGOTE_ISOLATED_UID` to `LAST_APP_ZYGOTE_ISOLATED_UID` | **Skip** [zygisk/src/main/cpp/module.cpp:26-27]() |
| `1037` | `SHARED_RELRO_UID` | **Skip** [zygisk/src/main/cpp/module.cpp:30-30]() |
| `INJECTED_PACKAGE_UID` | `kHostPackageUid` | **Inject** (Manager) [zygisk/src/main/cpp/module.cpp:36-36]() |

Sources: [zygisk/src/main/cpp/module.cpp:15-40](), [zygisk/src/main/cpp/ipc_bridge.cpp:98-127](), [zygisk/src/main/cpp/include/ipc_bridge.h:97-117]()

---

# Page: Parasitic Manager and Device Hookers

# Parasitic Manager and Device Hookers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/logging.h](daemon/src/main/jni/logging.h)
- [hiddenapi/stubs/src/main/java/android/os/IClientCallback.java](hiddenapi/stubs/src/main/java/android/os/IClientCallback.java)
- [hiddenapi/stubs/src/main/java/android/os/IServiceManager.java](hiddenapi/stubs/src/main/java/android/os/IServiceManager.java)
- [hiddenapi/stubs/src/main/java/android/os/ServiceManager.java](hiddenapi/stubs/src/main/java/android/os/ServiceManager.java)
- [native/include/common/logging.h](native/include/common/logging.h)
- [zygisk/README.md](zygisk/README.md)
- [zygisk/module/sepolicy.rule](zygisk/module/sepolicy.rule)
- [zygisk/module/service.sh](zygisk/module/service.sh)
- [zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt](zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt)
- [zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt](zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt)
- [zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt](zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt)

</details>



This section details the Kotlin-side hookers responsible for realizing the Vector framework's "parasitic" manager execution model (`ParasiticManagerHooker`, `ParasiticManagerSystemHooker`), bypassing GrapheneOS exploit protections (`GrapheneDclHooker`), and configuring the underlying SELinux policies (`sepolicy.rule`) and root daemon bootstrap (`service.sh`).

---

## System Server Activity Redirection (`ParasiticManagerSystemHooker`)

Because the Vector Manager application is not installed as a standard standalone package in the system's package database, the Android `system_server` is initially unaware of its existence as a valid activity target. `ParasiticManagerSystemHooker` resolves this by intercepting activity resolution within `system_server` `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:13-19]()`.

### Cascading Supervisor Hooking

To locate the internal activity supervisor across multiple Android versions (Android 8.1 through 14+), the hooker performs a cascading search for `ActivityTaskSupervisor` (Android 12–14+), `ActivityStackSupervisor` (Android 10–11), or the legacy `com.android.server.am.ActivityStackSupervisor` (Android 8.1–9) `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:39-66]()`. It intercepts the `resolveActivity` method to inspect incoming intents `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:69-75]()`.

When an intent matching the manager category (`BuildConfig.ManagerPackageName + ".LAUNCH_MANAGER"`) is intercepted, the supervisor redirects the resolution to the host package (`BuildConfig.InjectedPackageName`, typically `com.android.shell`), sets the process name to `BuildConfig.ManagerPackageName`, applies a standard settings theme, and triggers `BridgeService.getService()?.preStartManager()` `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:79-116]()`.

Additionally, on Android 12+, `ParasiticManagerSystemHooker` hooks `StartingSurfaceController.createSplashScreenStartingSurface` to suppress splash screens for parasitic launches `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:125-150]`.

```mermaid
graph TD
    subgraph "System_Server_Space"
        A["ActivityTaskSupervisor.resolveActivity"] -->|Intercepts| B["ParasiticManagerSystemHooker.onSystemServerLoaded"]
        B -->|Inspects Intent Category| C["BuildConfig.ManagerPackageName + .LAUNCH_MANAGER"]
    end
    subgraph "Redirection_Target"
        C -->|Rewrites ActivityInfo| D["processName = BuildConfig.ManagerPackageName"]
        C -->|Notifies Daemon Bridge| E["BridgeService.getService().preStartManager()"]
    end
```
Sources: `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt:13-150]()`

---

## In-Process Manager Injection (`ParasiticManagerHooker`)

Once the host process (such as `com.android.shell`) is launched for the manager, `ParasiticManagerHooker` constructs a hybrid `PackageInfo` combining the manager APK's code with the host's environment `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:30-59]()`.

### File Descriptors and Identity Transplantation

1. **APK Access**: The manager APK is accessed via file descriptor `/proc/self/fd/$managerFd`. On Android 9 (SDK <= 28) and earlier, where FD paths cannot be reliably parsed across all contexts, the APK is copied to the host's cache (`${appInfo.dataDir}/cache/vector-manager.apk`) `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:61-86]()`.
2. **Identity Transplant**: `PackageManager.getPackageArchiveInfo` parses the APK `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:88-93]()`. The application info is then mutated to swap the code source (`sourceDir`, `publicSourceDir`) while retaining the host's `packageName`, `uid`, data directories, and setting `ApplicationInfo.FLAG_HAS_CODE` `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:95-107]()`.
3. **Binder Handshake**: The IPC binder is transmitted to the manager's internal `Constants` class via reflection (`setBinder`) so the UI can communicate with the Vector system service `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:134-151]`.

```mermaid
graph TD
    subgraph "Host_Process_Space"
        A["ParasiticManagerHooker"] -->|Reads APK Descriptor| B["/proc/self/fd/$managerFd"]
        B -->|Parses Archive Info| C["PackageManager.getPackageArchiveInfo"]
        C -->|Transplants Identity| D["managerPkgInfo.applicationInfo"]
        D -->|Injects IPC Binder| E["BuildConfig.ManagerPackageName + .Constants.setBinder"]
    end
```
Sources: `[zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerHooker.kt:30-151]()`

---

## GrapheneOS Dynamic Code Loading Exemption (`GrapheneDclHooker`)

GrapheneOS implements strict exploit protections regarding Dynamic Code Loading (DCL), split into memory, storage, and WebView settings `[zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt:9-13]()`. These are enforced through two channels:
1. **ART DexFile Checks**: `DynCodeLoading.getAppBindFlags` arms `DexFile.enableDynCodeLoadingChecks`, which rejects the transplanted `/proc/self/fd/N` DEX file with a `SecurityException` `[zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt:14-18]()`.
2. **Kernel `grapheneos_flags`**: Task flags such as `DENY_EXECMEM` written to `/proc/self/attr/grapheneos_flags` prevent LSPlant/Dobby from allocating executable memory `[zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt:19-24]()`.

`GrapheneDclHooker` bypasses this for the manager host (`BuildConfig.InjectedPackageName`) by hooking `getImmutableValue` across the three `AswRestrict*DynCodeLoading` classes, forcing them to return `false` specifically for the injection target `[zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt:35-74]()`.

Sources: `[zygisk/src/main/kotlin/org/matrix/vector/GrapheneDclHooker.kt:1-75]()`

---

## SELinux Rules and Service Bootstrap (`sepolicy.rule` and `service.sh`)

### SELinux Policy Rules (`sepolicy.rule`)

Vector defines custom SELinux contexts and rules in `zygisk/module/sepolicy.rule` to permit inter-process communication, dex2oat wrapper access, and framework storage operations:
* `xposed_file` and `xposed_data` are declared as file types with the `mlstrustedobject` attribute `[zygisk/module/sepolicy.rule:6-7, 13-14]()`.
* All processes (`*`) are granted file and directory access to `xposed_data` `[zygisk/module/sepolicy.rule:15]()`.
* `dex2oat`, `installd`, `isolated_app`, and `shell` are granted access to `xposed_file` `[zygisk/module/sepolicy.rule:8]()`.
* `system_server` is permitted to find `default_android_service` (used for the `serial_vector` rendezvous) `[zygisk/module/sepolicy.rule:17-18]()`.

### Namespace Isolation (`service.sh`)

The module bootstrap script `zygisk/module/service.sh` isolates the daemon's mount namespace using `unshare -m` with an `rslave` propagation mark (`mount -o rslave none /`) `[zygisk/module/service.sh:7-11]()`. This ensures that dex2oat bind-mounts and modifications performed by the root daemon remain isolated from the global mount namespace before launching `$MODDIR/daemon` `[zygisk/module/service.sh:8-13]()`.

Sources: `[zygisk/module/sepolicy.rule:1-19]`, `[zygisk/module/service.sh:1-13]()`

---

# Page: Daemon Subsystem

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

# Page: Daemon IPC Services

# Daemon IPC Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/README.md](daemon/README.md)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/system/SystemExtensions.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/system/SystemExtensions.kt)
- [hiddenapi/stubs/src/main/java/android/app/ActivityThread.java](hiddenapi/stubs/src/main/java/android/app/ActivityThread.java)
- [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java](hiddenapi/stubs/src/main/java/android/app/IActivityManager.java)
- [hiddenapi/stubs/src/main/java/android/app/IBinderSession.java](hiddenapi/stubs/src/main/java/android/app/IBinderSession.java)
- [hiddenapi/stubs/src/main/java/android/app/IServiceConnection.java](hiddenapi/stubs/src/main/java/android/app/IServiceConnection.java)
- [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java](hiddenapi/stubs/src/main/java/android/app/IUidObserver.java)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt)

</details>



The daemon Inter-Process Communication (IPC) subsystem coordinates root-privileged service requests across injected modules, the manager application, and core OS processes (`system_server`). Implemented using custom AIDL interfaces and Binder transactions hosted inside `VectorDaemon`, the IPC layer bypasses standard `ServiceManager` lookup restrictions by intercepting native binder transactions and pushing binder references directly to target execution contexts.

## IPC Service Topology and Architecture

The daemon provides several specialized IPC endpoints, each mapped to specific security boundaries and client roles.

**IPC Service Entity Mapping**
```mermaid
graph TD
    subgraph "Daemon Process (root)"
        VS["VectorService (IVectorDaemon)"]
        MS["ManagerService (IManagerService)"]
        MAS["ModuleAppService (IXposedService)"]
        IAS["InjectedModuleService"]
        SSS["SystemServerService"]
    end

    subgraph "System Server (uid 1000)"
        SS_Proxy["ActivityService Proxy"]
    end

    subgraph "Target Application (App UID)"
        Framework["Vector Framework Runtime"]
    end

    subgraph "Manager App"
        ManagerUI["Manager UI / ServiceLocator"]
    end

    subgraph "Module App"
        ModuleUI["Module Application Process"]
    end

    Framework -- "attachProcess(uid, pid, name)" --> VS
    SS_Proxy -- "Forward Transactions" --> SSS
    ManagerUI -- "enableModule / getModuleScope" --> MS
    ModuleUI -- "requestRemotePreferences" --> MAS
    Framework -- "openRemoteFile" --> IAS
```
Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-90](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-137]()

---

## Core Service Implementations

### VectorService (IVectorDaemon)
`VectorService` serves as the primary entry point for applications to rendezvous with the daemon `[daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-]()`.
*   **Purpose**: Manages process attachment, system context dispatch, and package/configuration event listeners `[daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:52-90]()`.
*   **Process Attachment (`attachProcess`)**: Validates calling UIDs (`uid == 1000`), verifies process scopes against `ConfigCache`, and registers heartbeats to monitor process lifecycles `[daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:68-90]()`.
*   **Broadcast Receivers**: Registers secure broadcast receivers for package changes, configuration updates, and secret code dials (`*#*#832867#*#*`) via `IIntentReceiver` `[daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:94-177]()`.

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-177]()

### ManagerService (IManagerService)
`ManagerService` provides administrative capabilities for the Vector Manager user interface `[daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-]()`.
*   **Capabilities**: Handles module activation (`enableModule`), scope manipulation (`setModuleScope`), preference reads/writes, log streaming, and package uninstallation `[daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-185]()`.
*   **Process Registration (`tryRegisterManagerProcess`)**: Tracks the manager app lifecycle and manages parasitic manager states via `ManagerGuard` `[daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:79-137]`.

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-185]()

### ModuleAppService and InjectedModuleService
These services handle communication with libxposed modules depending on whether they act as an application or an injected hook target `[daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:38-49]()`.
*   **ModuleAppService**: Implements `IXposedService.Stub()` to allow module APKs to register hot-reload callbacks, access preference stores, and manage remote file descriptors `[daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:49-]()`.
*   **InjectedModuleService**: Serves processes where modules are actively injected, providing restricted read-only configuration and preference access `[daemon/README.md:43-47]()`.

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:38-113](), [daemon/README.md:43-47]()

### SystemServerService and SystemBinders
`SystemServerService` manages interactions with the Android `system_server` process, handling early binder bootstrap transactions and service stub resolutions `[daemon/README.md:47-56]()`.
*   **SystemBinders**: Helpers in `daemon/src/main/kotlin/org/matrix/vector/daemon/system/` provide cached reflective or direct accessors to core system services (e.g., `IActivityManager`, `IPackageManager`, `INotificationManager`, `IUserManager`) `[hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:15-105]()`.

Sources: [daemon/README.md:47-56](), [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:15-105]()

---

## Transaction Sequence and Data Flow

**IPC Transaction Sequence**
```mermaid
sequenceDiagram
    participant App as Target Application
    participant SS as System Server
    participant D as Vector Daemon
    
    Note over App, D: Bootstrap Phase
    D->>SS: dispatchSystemServerContext(appThread, token)
    
    Note over App, D: Target Rendezvous
    App->>SS: Request Activity Manager / System Service
    SS-->>App: Intercepted Proxy (VectorService handle)
    App->>D: attachProcess(uid, pid, processName, heartBeat)
    D-->>App: Returns IFrameworkService handle
    
    Note over App, D: Module Operations
    ManagerUI->>D: ManagerService.enableModule()
    D->>ConfigCache: requestCacheUpdate()
    ConfigCache-->>D: Atomically swap DaemonState
```
Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:52-90](), [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ManagerService.kt:51-137](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:141-160]()

---

## System Helpers and Utilities

### NotificationManager
`NotificationManager` manages system-level notifications for the daemon, including the persistent runner notification and interactive module scope authorization prompts `[daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:59-141]()`.
*   **Channels**: Initializes notification channels (`vector_status`, `vector_module_updated`, `vector_module_scope`) with specific importances `[daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:71-95]()`.
*   **Pending Intents**: Dispatches broadcast intents with `openManagerAction` and `moduleScopeAction` to handle user interactions directly from the notification shade `[daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:120-141]()`.

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:59-141]()

### ProcessFreezer and CliHandler
*   **ProcessFreezer**: Interacts with the kernel cgroup process freezer to suspend or resume target applications during intensive hook operations or debugging sessions.
*   **CliHandler**: Implements command-line interface handlers within `daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt` allowing root shell execution of database queries, cache rebuilds, and module inspections.

Sources: [daemon/README.md:12-23]()

---

# Page: Native Environment Subsystems

# Native Environment Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/CMakeLists.txt](daemon/src/main/jni/CMakeLists.txt)
- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/logging.h](daemon/src/main/jni/logging.h)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt)
- [native/include/common/logging.h](native/include/common/logging.h)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)
- [zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt](zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt)

</details>



The daemon process operates with root privileges and manages several critical native C++ subsystems that handle low-level system monitoring, binary interception, and security-related obfuscation. These subsystems are implemented in C++23 and exposed to the Kotlin daemon layer via JNI.

## Native Log Monitor (logcat.cpp)

The native log monitor provides a high-performance, zero-copy mechanism for filtering and rotating system logs. It interacts directly with the Android logging system to separate framework-specific logs from general system noise.

### Implementation Details
The `Logcat` class [daemon/src/main/jni/logcat.cpp:65-93]() implements the core monitoring loop. It uses `android_log_processLogBuffer` [daemon/src/main/jni/logcat.cpp:173-175]() to parse raw log messages into `AndroidLogEntry` structures.

*   **Zero-Copy Filtering**: Tags are extracted as `std::string_view` [daemon/src/main/jni/logcat.cpp:177-178]() and matched against predefined lists using `std::binary_search` for $O(\log N)$ performance [daemon/src/main/jni/logcat.cpp:180-183]().
*   **Scatter-Gather I/O**: The `FastWrite` function uses `writev` [daemon/src/main/jni/logcat.cpp:96-121]() to atomize the writing of log metadata and message content, reducing syscall overhead.
*   **Log Rotation**: When a log part exceeds `kMaxLogSize` (4MB) [daemon/src/main/jni/logcat.cpp:21-22](), the subsystem handshakes with the Kotlin layer via `RefreshFd` [daemon/src/main/jni/logcat.cpp:128-152]() to obtain a new file descriptor.
*   **Logd Crash Handling**: The `OnCrash` function [daemon/src/main/jni/logcat.cpp:154-171]() monitors for logd daemon resets or crashes, issuing manual property restarts via `__system_property_set` [daemon/src/main/jni/logcat.cpp:159-160]() if crashes repeat.

### Data Flow: Log Routing
| Stream | Filter Logic | Target Tags |
| :--- | :--- | :--- |
| **Modules** | Exact match only | `VectorContext`, `VectorLegacyBridge`, `VectorModuleManager`, `XSharedPreferences` |
| **Verbose** | Exact + Prefix + Crash | `Vector*`, `LSPosed*`, `dex2oat`, `zygisk`, `APatchD`, `Dobby`, `KernelSU`, `LSPlant`, `LSPlt`, `Magisk`, `SELinux`, `TEESimulator` |

Sources: [daemon/src/main/jni/logcat.cpp:21-49](), [daemon/src/main/jni/logcat.cpp:65-194]()

## Dex2Oat Wrapper Mount Mechanism and Server (`dex2oat.cpp`, `Dex2OatServer.kt`)

To prevent method inlining that would break Java hooks, Vector replaces the system `dex2oat` binaries with a wrapper. This is achieved through mount namespace manipulation and SELinux context labeling.

### Implementation Details
The `doMountNative` function [daemon/src/main/jni/dex2oat.cpp:23-85]() performs the following sequence:
1.  **Namespace Entry**: It forks and uses `setns` to enter the `init` process's mount namespace (`/proc/1/ns/mnt`) [daemon/src/main/jni/dex2oat.cpp:48-51]().
2.  **Bind Mounting**: It bind-mounts the Vector wrapper binaries (found via `realpath` for `bin/dex2oat32` and `bin/dex2oat64`) over the system paths in `/apex` [daemon/src/main/jni/dex2oat.cpp:25-31](), [daemon/src/main/jni/dex2oat.cpp:53-70]().
3.  **Read-Only Remount**: After the bind-mount, it remounts the targets as `MS_RDONLY` to maintain system integrity [daemon/src/main/jni/dex2oat.cpp:57-57]().
4.  **Property Reset**: It executes `resetprop` to clear or set `dalvik.vm.dex2oat-flags`, ensuring the wrapper's logic dictates the compilation behavior [daemon/src/main/jni/dex2oat.cpp:71-79]().

### SELinux Socket Labeling
The `setsockcreatecon_raw` function [daemon/src/main/jni/dex2oat.cpp:87-103]() allows the daemon to set the SELinux security context for newly created sockets. It writes the desired context directly to `/proc/self/task/[tid]/attr/sockcreate` [daemon/src/main/jni/dex2oat.cpp:88-89](). This is exposed to Kotlin via `setSockCreateContext` [daemon/src/main/jni/dex2oat.cpp:105-118]() and managed by `Dex2OatServer` [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-122]().

### Code Entity Bridge: dex2oat Interception
The following diagram illustrates how native functions facilitate the mount-based interception and SELinux socket creation context.

```mermaid
graph TD
    subgraph "Kotlin: Dex2OatServer"
        A["doMountNative()"]
        B["setSockCreateContext()"]
        C["onSelinuxEvent()"]
    end

    subgraph "C++: dex2oat.cpp"
        D["Java_org_matrix_vector_daemon_env_Dex2OatServer_doMountNative"]
        E["setsockcreatecon_raw"]
        F["setns(init_ns)"]
        G["mount(MS_BIND)"]
    end

    subgraph "System: /proc & SELinux"
        H["/proc/1/ns/mnt"]
        I["/proc/self/task/tid/attr/sockcreate"]
    end

    A --> D
    B --> E
    D --> F
    F -.-> H
    D --> G
    E -.-> I
    C --> A
```
Sources: [daemon/src/main/jni/dex2oat.cpp:23-118](), [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-122]()

## Obfuscation JNI Bridge (obfuscation.cpp)

The `ObfuscationManager` provides a JNI bridge utilizing the `slicer` library for in-memory DEX string mutation. This is used to obfuscate Vector's internal class names and package prefixes to evade detection.

### Key Components
*   **Signature Map**: A predefined map of internal signatures (e.g., `Lde/robv/android/xposed/`, `Lorg/matrix/vector/core/`) that are targeted for replacement [daemon/src/main/jni/obfuscation.cpp:25-30]().
*   **Initialization**: `ensureInitialized` uses `std::call_once` to locate standard classes (`java/io/FileDescriptor`, `android/os/SharedMemory`) and generate randomized signature obfuscation mappings [daemon/src/main/jni/obfuscation.cpp:49-120]().
*   **JNI Map Translation**: `stringMapToJavaHashMap` [daemon/src/main/jni/obfuscation.cpp:127-146]() and `Java_org_matrix_vector_daemon_utils_ObfuscationManager_getSignatures` [daemon/src/main/jni/obfuscation.cpp:148-166]() expose the obfuscated map to the Java/Kotlin runtime.
*   **In-Place Mutation**: The `obfuscateDexBuffer` function parses raw DEX buffers using `dex::Reader` [daemon/src/main/jni/obfuscation.cpp:168-171]() and iterates through the DEX IR string table to perform in-place substring replacements [daemon/src/main/jni/obfuscation.cpp:173-178]().

### Data Flow: DEX Obfuscation
The process ensures that modified DEX structures are safely handled through JNI and slicer IR.

```mermaid
sequenceDiagram
    participant J as Java: ObfuscationManager
    participant C as C++: obfuscation.cpp
    participant S as slicer::Reader

    J->>C: getSignatures()
    C->>C: ensureInitialized() [Once]
    C->>J: Return HashMap of Obfuscated Signatures
    Note over C,S: DEX Buffer Mutation
    C->>S: dex::Reader(dex_data, size)
    S->>C: CreateFullIr()
    C->>C: Mutate strings in-place (ir->strings)
```
Sources: [daemon/src/main/jni/obfuscation.cpp:21-178]()

## Daemon Native Build Configuration (CMakeLists.txt)

The daemon's native components are compiled into a shared library named `libdaemon.so` [daemon/src/main/jni/CMakeLists.txt:14-14]().

*   **Standard**: C++23 [daemon/src/main/jni/CMakeLists.txt:4-4]().
*   **Subdirectories**: Includes external libraries from `${VECTOR_ROOT}/external` [daemon/src/main/jni/CMakeLists.txt:6-6]().
*   **Dependencies**: Links against `lsplant_static`, `dex_builder_static` (slicer), `android`, and `log` [daemon/src/main/jni/CMakeLists.txt:18-18]().
*   **Debug Symbols**: Custom post-build commands handle stripping binaries and creating separate `.debug` symbols under `DEBUG_SYMBOLS_PATH` using `objcopy` and `strip` [daemon/src/main/jni/CMakeLists.txt:20-29]().

Sources: [daemon/src/main/jni/CMakeLists.txt:1-29]()

---

# Page: Daemon Data and State Management

# Daemon Data and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/README.md](daemon/README.md)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/CliHandler.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/CliHandler.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/InjectedModuleService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/InjectedModuleService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/utils/PackageOptimizer.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/utils/PackageOptimizer.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/utils/Workarounds.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/utils/Workarounds.kt)
- [legacy/src/main/java/de/robv/android/xposed/XposedInit.java](legacy/src/main/java/de/robv/android/xposed/XposedInit.java)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorModuleManager.kt](xposed/src/main/kotlin/org/matrix/vector/impl/core/VectorModuleManager.kt)

</details>



The daemon subsystem manages the persistent configuration, in-memory state snapshots, file system assets, and database schemas for the Vector framework. This section details the `ConfigCache` realization pipeline, `DaemonState` and `ProcessScope` immutable structures, `ModuleDatabase` and `Database` SQLite mappings, file system interactions, and utility layers like workarounds and `PackageOptimizer`.

Sources: `daemon/README.md:1-23()`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-66()`

---

## State Management and Immutable Snapshots (`DaemonState` & `ProcessScope`)

To handle concurrent IPC requests without starving Android Binder threads, the daemon separates background configuration parsing from state reads.

*   `ProcessScope`: A data class representing an injection target via its process name and UID `data class ProcessScope(val processName: String, val uid: Int)` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:7-7]().
*   `DaemonState`: An immutable snapshot containing the manager's UID, enabled modules, `miscPath`, loadable states, and the mapping of `ProcessScope` lists to authorized `LoadedModule` sets [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:13-33]().
*   **Immutable Swaps**: Any configuration change triggers the generation of a completely new `DaemonState` instance, which is atomically swapped in `ConfigCache` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:145-146]().

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:1-33()`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:145-146()`

---

## ConfigCache Realization Pipeline

`ConfigCache` coordinates between database configurations and active process injection parameters.

*   **Conflated Channel**: It employs a Kotlin coroutine conflated channel (`cacheUpdateChannel = Channel<Unit>(Channel.CONFLATED)`) to aggregate rapid update requests [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:45-45](). This ensures multiple configuration events coalesce into a single rebuild pass.
*   **Rebuild Pipeline**: `performCacheUpdate()` queries the SQLite configuration layer, resolves module APK paths, verifies signatures, and constructs a fresh `DaemonState` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:146-201]().
*   **Manager Verification**: `updateManager(uninstalled: Boolean)` checks the manager APK signature using `InstallerVerifier` before assigning its UID to the state container [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:85-111]().

Title: Config Cache Realization Pipeline
```mermaid
graph TD
    subgraph "Event Sources"
        DB["ModuleDatabase.kt"]
        Receiver["VectorService.kt"]
    end

    subgraph "ConfigCache Pipeline"
        Channel["cacheUpdateChannel (Channel.CONFLATED)"]
        Rebuild["performCacheUpdate()"]
        State["DaemonState (Atomic Swap)"]
    end

    DB -->|requestCacheUpdate| Channel
    Receiver -->|requestCacheUpdate| Channel
    Channel --> Rebuild
    Rebuild -->|Enabled Rows| SQLite[(Database.kt)]
    Rebuild -->|Verify Signatures| Verifier[InstallerVerifier]
    Rebuild -->|Construct & Swap| State
```
Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-156()`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt:13-33()`

---

## Persistent Storage Architecture (`ModuleDatabase` and `Database`)

Persistent state is stored in a SQLite database backed by `SQLiteOpenHelper`.

*   `Database`: Initializes the schema under `FileSystem.dbPath` with write-ahead logging (WAL), foreign key enforcement, and `PRAGMA synchronous=NORMAL` [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:13-22]().
*   `ModuleDatabase`: Acts as the transactional configuration tier. It exposes high-level queries for module scope (`getModuleScope`), auto-inclusion rules (`getIncludeNewApps`, `modulesIncludingNewApps`), and enabled module sets without coupling callers directly to raw SQL cursors [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt:37-154]().

### SQLite Schema Structure
The schema manages four primary tables:
1.  `modules`: Stores module package names, file paths, enabled flags, and legacy auto-include attributes [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:27-38]().
2.  `scope`: Links modules (`mid`) to target package names and user IDs (`PRIMARY KEY (mid, app_pkg_name, user_id)`) with cascade deletion on module removal [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:44-66]().
3.  `auto_include`: Tracks user-specific auto-inclusion policies per module (`PRIMARY KEY (mid, user_id)`) [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:72-83]().
4.  `configs`: Persists serialized module preference key-value pairs (`PRIMARY KEY (module_pkg_name, user_id, group, key)`) [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:87-97]().

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt:1-106()`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt:37-169()`

---

## FileSystem and Preloaded DEX Handling

The `FileSystem` object handles base directory structures, file locking, SELinux labeling, and shared memory assets.

*   **Directory Initialization**: Establishes paths under `/data/adb/lspd` with strict `700` POSIX permissions [daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt:76-98]().
*   **SELinux Contexts**: Applies `u:object_r:system_file:s0` to module trees and ensures the manager APK remains correctly labeled so that untrusted domains can transfer file descriptors safely via binder IPC [daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt:42-134]().
*   **Preloaded DEX**: Manages shared memory buffers (`SharedMemory`) for optimized framework and module DEX delivery [daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt:87-87]().

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/data/FileSystem.kt:76-134()`

---

## Daemon Utilities (`Workarounds` & `PackageOptimizer`)

The daemon integrates robust environment workarounds and package compilation management utilities.

*   `Workarounds.kt`: Encapsulates OEM-specific logic such as Lenovo app cloning user extraction (`getRealUsers`), notification feature flag bypasses (`applyNotificationWorkaround`), Xiaomi XSpace binding (`applyXspaceWorkaround`), and SQLite global configuration fixes (`applySqliteHelperWorkaround`) [daemon/src/main/kotlin/org/matrix/vector/daemon/utils/Workarounds.kt:19-147]().
*   `PackageOptimizer.kt`: Implements the manager's re-optimization pipeline. It abstracts DEX re-compilation and profile clearing across Android versions by switching between shell-based ART Service commands (`ShellBackend`) and legacy hidden `IPackageManager` binder calls (`BinderBackend`) through a unified fallback pattern (`FallbackBackend`) [daemon/src/main/kotlin/org/matrix/vector/daemon/utils/PackageOptimizer.kt:21-106]().

Title: Package Optimizer Execution Path
```mermaid
graph TD
    subgraph "PackageOptimizer.kt"
        API["optimize(packageName)"]
        BackendSelect{Build.VERSION.SDK_INT >= 34}
        Shell["ShellBackend (cmd package art / compile)"]
        Binder["BinderBackend (IPackageManager binder)"]
        Fallback["FallbackBackend"]
    end

    API --> BackendSelect
    BackendSelect -->|Android 14+| Fallback
    BackendSelect -->|Older Android| Binder
    Fallback --> Shell
    Fallback --> Binder
```
Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/utils/Workarounds.kt:19-147()`, `daemon/src/main/kotlin/org/matrix/vector/daemon/utils/PackageOptimizer.kt:21-106()`

---

# Page: Daemon Resources and Localization

# Daemon Resources and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [crowdin.yml](crowdin.yml)
- [daemon/src/main/res/values-ar/strings.xml](daemon/src/main/res/values-ar/strings.xml)
- [daemon/src/main/res/values-da/strings.xml](daemon/src/main/res/values-da/strings.xml)
- [daemon/src/main/res/values-de/strings.xml](daemon/src/main/res/values-de/strings.xml)
- [daemon/src/main/res/values-es/strings.xml](daemon/src/main/res/values-es/strings.xml)
- [daemon/src/main/res/values-fa/strings.xml](daemon/src/main/res/values-fa/strings.xml)
- [daemon/src/main/res/values-fi/strings.xml](daemon/src/main/res/values-fi/strings.xml)
- [daemon/src/main/res/values-hu/strings.xml](daemon/src/main/res/values-hu/strings.xml)
- [daemon/src/main/res/values-in/strings.xml](daemon/src/main/res/values-in/strings.xml)
- [daemon/src/main/res/values-iw/strings.xml](daemon/src/main/res/values-iw/strings.xml)
- [daemon/src/main/res/values-ja/strings.xml](daemon/src/main/res/values-ja/strings.xml)
- [daemon/src/main/res/values-no/strings.xml](daemon/src/main/res/values-no/strings.xml)
- [daemon/src/main/res/values-ro/strings.xml](daemon/src/main/res/values-ro/strings.xml)
- [daemon/src/main/res/values-si/strings.xml](daemon/src/main/res/values-si/strings.xml)
- [daemon/src/main/res/values-sv/strings.xml](daemon/src/main/res/values-sv/strings.xml)
- [daemon/src/main/res/values-th/strings.xml](daemon/src/main/res/values-th/strings.xml)
- [daemon/src/main/res/values-zh-rCN/strings.xml](daemon/src/main/res/values-zh-rCN/strings.xml)
- [daemon/src/main/res/values-zh-rHK/strings.xml](daemon/src/main/res/values-zh-rHK/strings.xml)
- [daemon/src/main/res/values/strings.xml](daemon/src/main/res/values/strings.xml)

</details>



This page covers the daemon's internal string resources utilized for system notifications, status updates, and user prompts, alongside the translation infrastructure that maintains over 40 language directories via Crowdin integration.

---

## 1. Daemon String Resources and Notification Architecture

The root daemon operates out-of-process via `app_process` and occasionally interacts with users through Android system notifications (e.g., framework startup status, module update notifications, and dynamic scope requests). These strings are defined in the daemon's resource set rather than hardcoded in Kotlin logic, allowing proper localization across different locales.

The base English resource file defines notification titles, content bodies, and channel display names:

```xml
<resources>
    <!-- Notification -->
    <string name="module_is_not_activated_yet">Module is not activated yet</string>
    <string name="module_is_not_activated_yet_main_user_detailed">%1$s has been installed, but is not activated yet</string>
    <string name="module_is_not_activated_yet_multi_user_detailed">%1$s has been installed to user %2$s, but is not activated yet</string>
    <string name="xposed_module_updated_notification_title">Module updated</string>
    <string name="xposed_module_updated_notification_content">%s has been updated, please force stop and restart apps in its scope</string>
    <string name="xposed_module_updated_notification_title_system">Module updated, system reboot required</string>
    <string name="xposed_module_updated_notification_content_system">%s has been updated, since the scope contains System Framework, required reboot to apply changes</string>
    <string name="module_updated_channel_name">Module update complete</string>
    <string name="status_channel_name">Vector status</string>
    <string name="vector_running_notification_title">Vector loaded</string>
    <string name="vector_running_notification_content">Tap the notification to open manager</string>
    <string name="xposed_module_request_scope_title">Scope Request</string>
    <string name="xposed_module_request_scope_content">%1$s on user %2$s requests to add %3$s to its scope.</string>
    <string name="scope_channel_name">Scope request</string>
    <string name="scope_approve">Approve</string>
    <string name="scope_deny">Deny</string>
    <string name="never_ask_again">Never Ask</string>
</resources>
```
*Sources: [daemon/src/main/res/values/strings.xml:1-20]()*

### Notification Channel Mapping
The daemon instantiates notification channels using resource identifiers for channel names:
- `status_channel_name` (`Vector status`) [daemon/src/main/res/values/strings.xml:11]()
- `module_updated_channel_name` (`Module update complete`) [daemon/src/main/res/values/strings.xml:10]()
- `scope_channel_name` (`Scope request`) [daemon/src/main/res/values/strings.xml:16]()

---

## 2. Localization and 40+ Translation Directories

Vector supports over 40 localized variants in `daemon/src/main/res/values-*/` and corresponding paths in `manager/` and `manager-ui/`. Each translation directory contains localized equivalents of notification templates, preserving positional format arguments like `%1$s` and `%2$s`.

For instance, the Japanese localization (`values-ja`) maps notification keys as follows:

```xml
<resources>
    <!-- Notification -->
    <string name="module_is_not_activated_yet">モジュールが有効化されていません</string>
    <string name="module_is_not_activated_yet_main_user_detailed">%1$s はインストールされましたが､ 有効化されていません</string>
    <string name="module_is_not_activated_yet_multi_user_detailed">%1$s はユーザー %2$s にインストールされましたが､ 有効化されていません</string>
    <string name="xposed_module_updated_notification_title">モジュールが更新されました</string>
    <string name="xposed_module_updated_notification_content">%s が更新されました。適用範囲内のアプリを強制停止してから再起動してください</string>
    <string name="xposed_module_updated_notification_title_system">モジュールが更新されました。システムの再起動が必要です</string>
    <string name="xposed_module_updated_notification_content_system">%s が更新されました。適用範囲内にシステムフレームワークが含まれているため、変更を適用するには再起動が必要です</string>
    <string name="module_updated_channel_name">モジュールの更新完了通知</string>
    <string name="status_channel_name">Vector のステータス通知</string>
    <string name="vector_running_notification_title">Vector の読み込み完了通知</string>
    <string name="vector_running_notification_content">通知をタップしてマネージャーを開きます</string>
    <string name="xposed_module_request_scope_title">適用範囲のリクエスト</string>
    <string name="xposed_module_request_scope_content">ユーザー %2$s の %1$s が %3$s をその適用範囲に追加するようリクエストしています。</string>
    <string name="scope_channel_name">適用範囲のリクエスト</string>
    <string name="scope_approve">許可</string>
    <string name="scope_deny">拒否</string>
    <string name="never_ask_again">再度表示しない</string>
</resources>
```
*Sources: [daemon/src/main/res/values-ja/strings.xml:1-21]()*

Similarly, Persian (`values-fa`), Indonesian (`values-in`), Spanish (`values-es`), German (`values-de`), Simplified Chinese (`values-zh-rCN`), Arabic (`values-ar`), Romanian (`values-ro`), and Hebrew (`values-iw`) provide complete coverage for system notifications.
*Sources: [daemon/src/main/res/values-fa/strings.xml:1-21](), [daemon/src/main/res/values-in/strings.xml:1-21](), [daemon/src/main/res/values-es/strings.xml:1-21](), [daemon/src/main/res/values-de/strings.xml:1-21](), [daemon/src/main/res/values-zh-rCN/strings.xml:1-21](), [daemon/src/main/res/values-ar/strings.xml:1-21](), [daemon/src/main/res/values-ro/strings.xml:1-21](), [daemon/src/main/res/values-iw/strings.xml:1-21]()*

---

## 3. Crowdin Integration and Synchronization Pipeline

To keep the 40+ language folders synchronized, Vector relies on Crowdin as the translation management platform.

### Crowdin Configuration (`crowdin.yml`)
The project root contains `crowdin.yml`, which declares source resource files, export target patterns, and language mappings for Android resource directory naming conventions (such as handling superseded ISO codes or region-qualified variants):

```yaml
project_id_env: CROWDIN_PROJECT_ID
api_token_env: CROWDIN_API_TOKEN
base_path: .
base_url: 'https://api.crowdin.com'
pull_request_title: '[translation] Update translation from Crowdin'
preserve_hierarchy: 1

files:
  - source: /manager/src/main/res/values/strings.xml
    translation: /manager/src/main/res/values-%two_letters_code%/%original_file_name%
    type: android
    languages_mapping: &resource_folders
      two_letters_code:
        'id': 'in'          # Android kept the superseded ISO code
        'he': 'iw'          # likewise
        'pt-BR': 'pt-rBR'   # the unqualified code denotes the European variant
        'zh-CN': 'zh-rCN'
        'zh-HK': 'zh-rHK'
        'zh-TW': 'zh-rTW'
  - source: /daemon/src/main/res/values/strings.xml
    translation: /daemon/src/main/res/values-%two_letters_code%/%original_file_name%
    type: android
    languages_mapping: *resource_folders
```
*Sources: [crowdin.yml:1-73]()*

### GitHub Actions Workflow
Localization synchronization is automated via `.github/workflows/crowdin.yml`. The workflow triggers on pushes to the `master` branch when any source `strings.xml` file is modified, uploading the new source strings to Crowdin:

```yaml
name: Crowdin Action

on:
  workflow_dispatch:
  push:
    branches: [ master ]
    paths:
      - manager/src/main/res/values/strings.xml
      - manager-ui/src/main/res/values/strings_appearance.xml
      - manager-ui/src/main/res/values/strings_language.xml
      - manager-ui/src/main/res/values/strings_logs.xml
      - manager-ui/src/main/res/values/strings_modules.xml
      - manager-ui/src/main/res/values/strings_nav.xml
      - manager-ui/src/main/res/values/strings_store.xml
      - manager-ui/src/main/res/values/strings_trace.xml
      - daemon/src/main/res/values/strings.xml

jobs:
  synchronize-with-crowdin:
    runs-on: ubuntu-latest
    steps:
    - name: "Checkout"
      uses: actions/checkout@v7
    - name: "crowdin action"
      uses: crowdin/github-action@v2
      with:
        upload_translations: true
        download_translations: false
        upload_sources: true
        config: "crowdin.yml"
        crowdin_branch_name: master
      env:
        CROWDIN_PROJECT_ID: ${{ secrets.CROWDIN_PROJECT_ID }}
        CROWDIN_API_TOKEN: ${{ secrets.CROWDIN_API_TOKEN }}
```
*Sources: [.github/workflows/crowdin.yml:1-38]()*

---

## 4. Resource Mapping Diagrams

### Natural Language Space to Code Entity Space: Notification Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EN["daemon/src/main/res/values/strings.xml"]
        JA["daemon/src/main/res/values-ja/strings.xml"]
        FA["daemon/src/main/res/values-fa/strings.xml"]
    end

    subgraph TranslationManagement["Crowdin Pipeline"]
        CY["crowdin.yml"]
        GA[".github/workflows/crowdin.yml"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        NM["NotificationManager"]
        SCS["status_channel_name"]
        MCS["module_updated_channel_name"]
        SRE["xposed_module_request_scope_title"]
    end

    EN --> CY
    JA --> CY
    FA --> CY
    GA --> CY
    CY --> NM
    NM --> SCS
    NM --> MCS
    NM --> SRE
```
*Sources: [crowdin.yml:1-73](), [.github/workflows/crowdin.yml:1-38](), [daemon/src/main/res/values/strings.xml:1-20]()*

### Translation Mapping and Directory Architecture

```mermaid
graph TD
    subgraph SourceFiles["Source XML"]
        DS["daemon/src/main/res/values/strings.xml"]
        MS["manager/src/main/res/values/strings.xml"]
    end

    subgraph SyncPlatform["Crowdin API Engine"]
        CF["crowdin.yml"]
        LH["languages_mapping"]
    end

    subgraph TargetDirectories["Localized Resource Directories"]
        VJA["daemon/src/main/res/values-ja/strings.xml"]
        VFA["daemon/src/main/res/values-fa/strings.xml"]
        VIN["daemon/src/main/res/values-in/strings.xml"]
        VES["daemon/src/main/res/values-es/strings.xml"]
        VDE["daemon/src/main/res/values-de/strings.xml"]
        VZH["daemon/src/main/res/values-zh-rCN/strings.xml"]
    end

    DS --> CF
    MS --> CF
    CF --> LH
    LH --> VJA
    LH --> VFA
    LH --> VIN
    LH --> VES
    LH --> VDE
    LH --> VZH
```
*Sources: [crowdin.yml:1-73](), [daemon/src/main/res/values/strings.xml:1-20](), [daemon/src/main/res/values-ja/strings.xml:1-21]()*

---

# Page: Xposed API Layer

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

# Page: Modern libxposed Implementation

# Modern libxposed Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native/src/jni/hook_bridge.cpp](native/src/jni/hook_bridge.cpp)
- [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt](xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt](xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt)
- [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt](xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt)
- [xposed/src/main/kotlin/org/matrix/vector/nativebridge/ResourcesHook.kt](xposed/src/main/kotlin/org/matrix/vector/nativebridge/ResourcesHook.kt)

</details>



The `xposed/` module provides the implementation of the modern **libxposed** API. It acts as the bridge between high-level Kotlin/Java hook requests and the low-level native hooking engine (`LSPlant` / `HookBridge`). This module manages the hook lifecycle, maintains the interception chain state machine, provides secure in-memory classloading via `VectorModuleClassLoader`, and coordinates invocation and remote preferences.

Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:1-142](), [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:1-174]()

---

## 1. Hook Building and Native Interception (`VectorHookBuilder`, `VectorNativeHooker`, `HookBridge`)

Module developers use `VectorHookBuilder` (implemented in `VectorNativeHooker.kt`) to configure and register hooks on specific `Executable` instances [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt:22-41]().

### Hook Registration Lifecycle
1. **Validation**: `VectorHookBuilder.intercept` checks that the target method is not abstract, does not belong to Vector itself, and guards against recursive hooking traps such as `Method.invoke`, `Constructor.newInstance`, and `Object.getClass` [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt:43-79]().
2. **Record Creation**: A `VectorHookRecord` is created holding the `Hooker`, priority, `ExceptionMode`, and optional unique identifier [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt:81-84]().
3. **Native Interception**: `HookBridge.hookMethod` interacts with the native layer to bind the method to `VectorNativeHooker` [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:11-17](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt:117-125]().

Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorNativeHooker.kt:22-135](), [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:9-25]()

---

## 2. Interception Chain State Machine (`VectorChain`)

`VectorChain` implements `XposedInterface.Chain` and manages recursive hook execution [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:32-62]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Recursion** | Each call to `proceed()` increments the `hookIndex`, instantiating a new `VectorChain` frame [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:55-76](). |
| **Terminal State** | When `hookIndex >= hooks.size`, the chain invokes the terminal block (executing original methods and legacy hooks) [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:68-70](). |
| **State Caching** | Uses `downstreamResult` and `downstreamThrowable` to cache results/exceptions across frames [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:44-46](). |

### Exception Mode Enforcement
`VectorChain` handles interceptor exceptions based on the configured `ExceptionMode` [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:112-141]():
* **`PROTECTIVE`**: If a hooker crashes before `proceed()`, the framework skips the crashing hooker and proceeds [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:131-134](). If it crashes after `proceed()`, the exception is suppressed and cached downstream results are returned [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:135-140]().
* **`PASSTHROUGH`**: Exceptions are propagated directly without recovery [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:126-128]().

### VectorChain Execution Flow
Title: "VectorChain Interception Lifecycle"
```mermaid
sequenceDiagram
    participant App as "TargetApplication"
    participant VC1 as "VectorChain(hookIndex=0)"
    participant VC2 as "VectorChain(hookIndex=1)"
    participant Native as "HookBridge.invokeOriginal"

    App->>VC1: "proceed()"
    VC1->>VC1: "internalProceed()"
    VC1->>VC2: "hooker.intercept(nextChain)"
    VC2->>VC2: "internalProceed()"
    VC2->>Native: "terminal(thisObj, args)"
    Note right of Native: "Executes original method body"
    Native-->>VC2: "downstreamResult"
    VC2-->>VC1: "return result"
    VC1-->>App: "return result"
```
Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:32-142]()

---

## 3. Invoker System (`BaseInvoker`, `InvokerEntry`, `VectorInvocation`)

The framework provides an invoker subsystem (`BaseInvoker` and concrete method/constructor invokers) allowing modules to invoke original methods or partial chains [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:21-34]().

- **`Invoker.Type.Origin`**: Bypasses all hooks and executes the raw underlying method via `HookBridge.invokeOriginal` [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:78-79]().
- **`Invoker.Type.Chain`**: Evaluates active hook snapshots and constructs a scoped `VectorChain` up to a specified `maxPriority` [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:80-127]().

Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:1-147]()

---

## 4. In-Memory Classloading and Module Management (`VectorModuleClassLoader`)

`VectorModuleClassLoader` extends `ByteBufferDexClassLoader` to load module DEX bytes directly from memory without extracting APKs to disk [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:27-40]().

- **Ashmem / SharedMemory**: Maps shared memory regions provided by the daemon as read-only `ByteBuffer` instances [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:33-40]().
- **API 102 Enforcement**: Intercepts `loadClass` and enforces that modules targeting Xposed API 102 or higher cannot load legacy `de.robv.android.xposed` classes [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:65-74]().
- **Resource Resolution**: Overrides `findResource` using `VectorURLStreamHandler` to serve assets and resources directly from the module APK archive [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:127-134]().

Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt:1-174]()

---

## 5. Native Bridges (`HookBridge`, `ResourcesHook`)

The native bridge objects expose high-performance JNI methods implemented in `native/` [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:9-151](), [xposed/src/main/kotlin/org/matrix/vector/nativebridge/ResourcesHook.kt:5-22]().

- **`HookBridge`**: Manages method hooking (`hookMethod`, `unhookMethod`), replacement of callbacks (`replaceCallback`), deoptimization (`deoptimizeMethod`), and fast execution of original executables (`invokeOriginal`) [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:11-96]().
- **`ResourcesHook`**: Provides low-level routines for initializing resource hooks (`initXResourcesNative`), making classes inheritable (`makeInheritable`), building dummy class loaders, and rewriting binary XML references (`rewriteXmlReferencesNative`) [xposed/src/main/kotlin/org/matrix/vector/nativebridge/ResourcesHook.kt:5-22]().

Sources: [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:9-151](), [xposed/src/main/kotlin/org/matrix/vector/nativebridge/ResourcesHook.kt:5-22]()

---

## 6. Bootstrap and Legacy Integration (`VectorBootstrap`)

Vector decouples modern libxposed execution from legacy Xposed compatibility using the `VectorBootstrap` delegation contract [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt:24-67]().

- **`AppAttachHooker`**: Intercepts `ApplicationThread.attach()` to trigger module loading via the legacy delegate [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt:10-23]().
- **`LegacyFrameworkDelegate`**: Defines callbacks for package loading, system server initialization, and legacy hook processing [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt:24-50]().

### Modern-to-Legacy Bootstrap Flow
Title: "ModernBootstrapFlow"
```mermaid
graph TD
    A["AppAttachHooker.intercept"] --> B["VectorBootstrap.withLegacy"]
    B --> C["LegacyFrameworkDelegate.loadModules"]
    C --> D["XC_LoadPackage Callbacks"]
    D --> E["VectorNativeHooker"]
    E --> F["HookBridge.hookMethod"]
```
Sources: [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt:24-67](), [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt:10-23]()

---

# Page: Legacy Xposed Compatibility Layer

# Legacy Xposed Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/README.md](legacy/README.md)
- [legacy/src/main/java/android/content/res/XResources.java](legacy/src/main/java/android/content/res/XResources.java)
- [legacy/src/main/java/de/robv/android/xposed/XSharedPreferences.java](legacy/src/main/java/de/robv/android/xposed/XSharedPreferences.java)
- [legacy/src/main/java/de/robv/android/xposed/XposedBridge.java](legacy/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java](legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java)
- [native/include/framework/android_types.h](native/include/framework/android_types.h)
- [xposed/src/main/java/org/matrix/vector/impl/hooks/InvokerEntry.java](xposed/src/main/java/org/matrix/vector/impl/hooks/InvokerEntry.java)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorInvocation.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorInvocation.kt)

</details>



The `legacy` module provides a backward-compatibility layer that implements the classic `de.robv.android.xposed` API namespace (`XposedBridge`, `XposedHelpers`, `XC_MethodHook`, etc.). It acts as a translation surface that routes legacy module execution to the modern native ART hooking engine and the Vector framework's isolated classloading system [legacy/README.md:1-12]().

## Architecture and Lifecycle Translation

The compatibility layer bridges the modern `libxposed` architecture with the legacy interface. During process startup, `Startup.initXposed` in the `zygisk` module instantiates `LegacyDelegateImpl` and injects it into the core framework via `VectorBootstrap` [legacy/README.md:14-17]().

### LegacyDelegateImpl and Framework Delegates
`LegacyDelegateImpl` implements the `LegacyFrameworkDelegate` interface and serves as the central dispatcher for runtime lifecycle events [legacy/README.md:18-24]():
*   **Package Loading**: Translates `LegacyPackageInfo` into `XC_LoadPackage.LoadPackageParam`. Construction populates `packageName`, `processName`, `classLoader`, `appInfo`, and `isFirstApplication` before invoking `XC_LoadPackage.callAll` [legacy/README.md:41-44]().
*   **System Server**: Manages the unique lifecycle of the `system_server` process by manually registering the `android` package and triggering appropriate callbacks [legacy/README.md:45-47]().
*   **Hook Routing**: Implements `processLegacyHook` to translate native execution states (`OriginalInvoker`) into `XC_MethodHook` callback chains [legacy/README.md:65-68]().

### Module Initialization Flow
Legacy modules are identified by the daemon and loaded using `VectorModuleClassLoader` to prevent detection via `ClassLoader` parent chain-walking [legacy/README.md:27-29](). The framework parses two key assets inside module APKs:
1.  `assets/xposed_init`: Defines Java entry points inspected for `IXposedMod` implementations (`IXposedHookZygoteInit`, `IXposedHookLoadPackage`, `IXposedHookInitPackageResources`) [legacy/README.md:31-36]().
2.  `assets/native_init`: Defines native library filenames registered via `NativeAPI::recordNativeEntrypoint` for dynamic linker interception [legacy/README.md:38]().

Title: "Lifecycle Translation Mapping to Code Entities"
```mermaid
sequenceDiagram
    participant F as "ModernFramework"
    participant D as "LegacyDelegateImpl"
    participant B as "XposedBridge"
    participant M as "LegacyModule"

    F->>D: "onPackageLoaded(LegacyPackageInfo)"
    activate D
    D->>D: "Construct XC_LoadPackage.LoadPackageParam"
    D->>B: "sLoadedPackageCallbacks.callAll(param)"
    activate B
    B->>M: "handleLoadPackage(param)"
    deactivate B
    deactivate D
```
Sources: [legacy/README.md:41-47]()

## Method Hooking, Invocation and Structural Reflection Caching

The legacy layer relies heavily on `XposedHelpers` for reflective lookups and method invocations. To avoid performance degradation from dynamic string parsing, Vector implements a structural reflection caching mechanism [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:43-57]().

### Structural Caching
Queries are encapsulated in `MemberCacheKey` subclasses (`Method`, `Constructor`, `Field`) nested within `XposedHelpers` [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:58-163](). These keys compute hashes based on:
*   Declaring class references (`clazz`) [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:74]().
*   Parameter array contents (`parameters`) [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:75]().
*   Structural exactness flags (`isExact`) [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:76]().

These keys are stored in thread-safe `ConcurrentHashMap` instances (`fieldCache`, `methodCache`, `constructorCache`), delivering zero-allocation cache hits for repeated reflective queries [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:43-45]().

### Execution Loop
When a hooked method is triggered, `LegacyDelegateImpl` executes the execution callback loop [legacy/README.md:67-72]():
1.  Iterates forward through `XC_MethodHook` instances, invoking `beforeHookedMethod`.
2.  Inspects result states (`setResult()` or `setThrowable()`) to determine whether to short-circuit the execution.
3.  Invokes the original method via `OriginalInvoker` if not bypassed.
4.  Iterates backward through callbacks, invoking `afterHookedMethod`.

Sources: [legacy/README.md:50-72](), [legacy/src/main/java/de/robv.android.xposed/XposedHelpers.java:43-163]()

## Resource Hooking Subsystem

The resource hooking subsystem (`XResources`) enables replacing individual application or system resources via overridden methods and callbacks [legacy/src/main/java/android/content/res/XResources.java:53-61]().

### Dynamic Class Generation and Inheritance
`XposedBridge.initXResources()` initializes resource hooking by obtaining system resources, locating `TypedArray` classes (handling device-specific exceptions on ZUI or custom ROM frameworks), and invoking `ResourcesHook.makeInheritable()` on `Resources` and `TypedArray` classes [legacy/src/main/java/de/robv/android/xposed/XposedBridge.java:65-110](). It builds a dummy class loader (`dummyClassLoader`) loaded with `xposed.dummy.XResourcesSuperClass` and `xposed.dummy.XTypedArraySuperClass` [legacy/src/main/java/de/robv/android/xposed/XposedBridge.java:101-106]().

### Binary XML Mutation and ResXMLParser
To intercept binary XML layouts during resource parsing, the native layer hooks internal `libandroidfw.so` symbols such as `ResXMLParser` and `ResStringPool` [native/include/framework/android_types.h:89-148](). 

Title: "Resource Hooking Code Entity Interactions"
```mermaid
graph TD
    XR["XResources"] -->|obtainTypedArray| AB["ActivityThread"]
    XR -->|makeInheritable| RH["ResourcesHook"]
    RH -->|buildDummyClassLoader| DCL["dummyClassLoader"]
    RP["ResXMLParser"] -->|stringAt| RSP["ResStringPool"]
    RSP -->|setup| HH["lsplant::HookHandler"]
```
Sources: [legacy/src/main/java/android/content/res/XResources.java:61-117](), [legacy/src/main/java/de/robv/android/xposed/XposedBridge.java:65-110](), [native/include/framework/android_types.h:89-148]()

## XSharedPreferences and Live Update Watcher

`XSharedPreferences` provides a read-only implementation of `SharedPreferences` that remains compatible with strict SELinux policies by communicating with the Vector daemon [legacy/src/main/java/de/robv/android/xposed/XSharedPreferences.java:37-42]().

### SELinux Proxy Access
Because isolated modules cannot directly read app-private data directories due to SELinux enforcement, `XSharedPreferences` leverages `SELinuxHelper.getAppDataFileService()` to query preference files through the root daemon proxy.

### Live Update Watcher Daemon
`XSharedPreferences` embeds an `inotify`-based file watcher daemon (`XSharedPreferences-Daemon`) using `java.nio.file.WatchService` [legacy/src/main/java/de/robv.android.xposed/XSharedPreferences.java:72-125]():
*   **Race Condition Mitigation**: The watcher monitors both `.xml` and `.bak` files to handle atomic write patterns utilized by AOSP's `SharedPreferencesImpl` [legacy/src/main/java/de/robv.android.xposed/XSharedPreferences.java:98-105]().
*   **Listener Dispatch**: Upon file modification events, it iterates through registered `OnSharedPreferenceChangeListener` instances to notify listening modules [legacy/src/main/java/de/robv.android.xposed/XSharedPreferences.java:107-116]().

Sources: [legacy/src/main/java/de/robv.android.xposed/XSharedPreferences.java:37-125]()

## Native Hook Registry

The bridge between Java-side hook requests and the native engine is managed in `hook_bridge.cpp`.

### HookItem Management
Each hooked method maps to a `HookItem` struct maintaining [native/src/jni/hook_bridge.cpp:23-27]():
*   `legacy_callbacks`: A `std::multimap` of legacy `XC_MethodHook` instances sorted by priority.
*   `modern_callbacks`: A `std::multimap` of modern `libxposed` callbacks.
*   `backup`: An atomic `jobject` reference pointing to the original un-hooked method [native/src/jni/hook_bridge.cpp:36]().

### Thread-Safe Registry State
The registry relies on a `SharedHashMap` (backed by `phmap::parallel_flat_hash_map`) protected by a `std::shared_mutex` to allow concurrent lookups [native/src/jni/hook_bridge.cpp:74-83](). On initial method interception, `lsplant::Hook` installs the JNI trampoline and updates the backup handle [native/src/jni/hook_bridge.cpp:138-151]().

Sources: [native/src/jni/hook_bridge.cpp:23-151]()

---

# Page: dex2oat Wrapper

# dex2oat Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt)
- [dex2oat/README.md](dex2oat/README.md)
- [dex2oat/src/main/cpp/CMakeLists.txt](dex2oat/src/main/cpp/CMakeLists.txt)
- [dex2oat/src/main/cpp/dex2oat.cpp](dex2oat/src/main/cpp/dex2oat.cpp)
- [dex2oat/src/main/cpp/include/logging.h](dex2oat/src/main/cpp/include/logging.h)
- [dex2oat/src/main/cpp/include/oat.h](dex2oat/src/main/cpp/include/oat.h)
- [dex2oat/src/main/cpp/oat_hook.cpp](dex2oat/src/main/cpp/oat_hook.cpp)

</details>



The `dex2oat/` Gradle module provides a specialized instrumentation suite for the Android `dex2oat` (Ahead-of-Time compiler) binary [dex2oat/README.md:1-3](). Its primary purpose is to intercept the ART compilation process to force specific compiler behaviors—specifically suppressing method inlining—and transparently spoof the resulting OAT metadata to hide the presence of the wrapper from the system [dex2oat/README.md:3]().

This page serves as a high-level overview of the dex2oat interception architecture. For detailed technical implementation, refer to the child pages:
- For hook implementation and OAT structure manipulation, see [oat_hook and OAT Internals](#6.1).
- For daemon binding, socket protocols, and wrapper packaging, see [Wrapper Deployment and Socket Protocol](#6.2).

## Architecture Overview

The wrapper architecture splits functionality across a daemon coordinator, an intercepted executable wrapper, and a preloaded hook library.

```mermaid
graph TD
    subgraph "Daemon Subsystem"
        A["org.matrix.vector.daemon.env.Dex2OatServer"]
    end
    subgraph "Interception Layer"
        B["dex2oat/src/main/cpp/dex2oat.cpp"]
        C["dex2oat/src/main/cpp/oat_hook.cpp"]
    end
    A -- "SCM_RIGHTS FD Passing via Abstract Socket" --> B
    B -- "LD_PRELOAD" --> C
    B -- "execve via linker" --> D["Original dex2oat Binary"]
```
Sources: [dex2oat/src/main/cpp/dex2oat.cpp:111-222](), [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-155](), [dex2oat/README.md:9-12]()

## Sub-Topics and Child Pages

### OAT Internals and Metadata Spoofing

The compilation wrapper appends `--inline-max-code-units=0` to force methods to remain discrete, avoiding inlining optimizations that would prevent runtime hooking [dex2oat/README.md:13-17](). Because this flag and wrapper execution paths alter the generated binary's `dex2oat-cmdline` key-value store, `liboat_hook.so` intercepts ART header methods (`art::OatHeader::GetKeyValueStore` or checksum computation) via **LSPlt** to sanitize the OAT metadata in-place [dex2oat/src/main/cpp/oat_hook.cpp:22-193](), [dex2oat/README.md:31-37]().

For detailed analysis of PLT hooking, header structures in `include/oat.h`, and version-specific hooking logic, see [oat_hook and OAT Internals](#6.1).

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:22-193](), [dex2oat/src/main/cpp/include/oat.h:32-108](), [dex2oat/README.md:31-37]()

### Wrapper Deployment and Socket Protocol

The root daemon (`VectorDaemon`) mounts the custom wrapper binaries over the system `/apex` `dex2oat` paths using loop mounts or bind mounts [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:124-190](). When invoked, `dex2oat.cpp` connects to an abstract Unix domain socket handled by `Dex2OatServer`, requesting file descriptors for both the stock binary and the hook library via `SCM_RIGHTS` [dex2oat/src/main/cpp/dex2oat.cpp:111-148]().

For detailed coverage of SELinux context labeling (`setSockCreateContext`), file descriptor passing protocols, and Gradle packaging (`dex2oat/build.gradle.kts`), see [Wrapper Deployment and Socket Protocol](#6.2).

Sources: [dex2oat/src/main/cpp/dex2oat.cpp:111-148](), [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-155]()

---

# Page: oat_hook and OAT Internals

# oat_hook and OAT Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex2oat/README.md](dex2oat/README.md)
- [dex2oat/src/main/cpp/CMakeLists.txt](dex2oat/src/main/cpp/CMakeLists.txt)
- [dex2oat/src/main/cpp/dex2oat.cpp](dex2oat/src/main/cpp/dex2oat.cpp)
- [dex2oat/src/main/cpp/include/base_macros.h](dex2oat/src/main/cpp/include/base_macros.h)
- [dex2oat/src/main/cpp/include/logging.h](dex2oat/src/main/cpp/include/logging.h)
- [dex2oat/src/main/cpp/include/macros.h](dex2oat/src/main/cpp/include/macros.h)
- [dex2oat/src/main/cpp/include/oat.h](dex2oat/src/main/cpp/include/oat.h)
- [dex2oat/src/main/cpp/oat_hook.cpp](dex2oat/src/main/cpp/oat_hook.cpp)

</details>



## Purpose and Scope
This page details the implementation of `liboat_hook.so` (`oat_hook.cpp`) and the supporting runtime structures defined in `include/oat.h`, `macros.h`, `base_macros.h`, and `logging.h`. It explains how the ART compiler (`dex2oat`) header functions are intercepted using PLT (Procedure Linkage Table) hooking via LSPlt, how non-deterministic command-line arguments (such as wrapper-injected flags) are sanitized from OAT metadata, and how method inlining is suppressed to ensure methods remain instrumentable by downstream hooking engines.

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:1-242](), [dex2oat/src/main/cpp/include/oat.h:1-110]()

---

## 1. OAT Header Structure and Metadata (`include/oat.h`)

The ART Ahead-of-Time (AOT) compilation output embeds an `OatHeader` structure at the beginning of the generated OAT file. This header contains critical validation data, checksums, architecture details, and a serialized key-value store (`key_value_store_`) capturing compiler flags and environment descriptors.

The `art::OatHeader` class is marked with `PACKED(4)` alignment and disallows copying/assignment via `DISALLOW_COPY_AND_ASSIGN` [dex2oat/src/main/cpp/include/oat.h:32-107]().

```
+-------------------------------------------------------+
| magic_ (4 bytes: 'o', 'a', 't', '\n')                 |
+-------------------------------------------------------+
| version_ (4 bytes: '2', '5', '9', '\0')               |
+-------------------------------------------------------+
| oat_checksum_ (32-bit uint)                           |
+-------------------------------------------------------+
| instruction_set_, features_bitmap_, dex_file_count_   |
+-------------------------------------------------------+
| offsets (oat_dex_files_offset_, base_oat_offset_, etc)|
+-------------------------------------------------------+
| key_value_store_size_ (32-bit uint)                   |
+-------------------------------------------------------+
| key_value_store_[] (Variable-length null-terminated)  |
  - "dex2oat-cmdline"                                   |
  - "compiler-filter"                                   |
  - "debuggable"                                        |
+-------------------------------------------------------+
```

### Deterministic vs. Non-Deterministic Fields
To support cloud compilation and reproducible builds, ART categorizes key-value store entries into deterministic fields and non-deterministic fields [dex2oat/src/main/cpp/include/oat.h:50-70](). 
- `kDeterministicFields`: Contains stable compilation flags like `compiler-filter`, `debuggable`, and `bootclasspath` [dex2oat/src/main/cpp/include/oat.h:60-64]().
- `kNonDeterministicFieldsAndLengths`: Contains volatile fields such as `apex-versions` and `dex2oat-cmdline`, which are bound to specific host paths or wrapper arguments [dex2oat/src/main/cpp/include/oat.h:66-70](). Non-deterministic fields are padded to fixed length limits (e.g., 2048 bytes for `dex2oat-cmdline`) to allow in-place modification without shifting subsequent binary offsets.

Sources: [dex2oat/src/main/cpp/include/oat.h:32-110]()

---

## 2. Command Line Sanitization and Inlining Suppression

When the Vector daemon invokes the wrapped `dex2oat` executable, it appends `--inline-max-code-units=0` to suppress method inlining [dex2oat/src/main/cpp/dex2oat.cpp:196](). Method inlining collapses distinct Java methods into single machine code blocks, preventing inline hooks and method trace interception.

However, recording `--inline-max-code-units=0` and the wrapper path in the compiled OAT file's `dex2oat-cmdline` key would expose the wrapper's presence. `oat_hook.cpp` resolves this by intercepting metadata generation and sanitizing the command line on-the-fly [dex2oat/src/main/cpp/oat_hook.cpp:15-20]().

### Command Processing Logic
The `process_cmd()` function tokenizes the stored command line string, replaces `argv[0]` with the original binary path obtained from `DEX2OAT_CMD`, and strips out the injected `--inline-max-code-units=0` parameter [dex2oat/src/main/cpp/oat_hook.cpp:24-64]().

```
+---------------------------------------+
| Natural Language:                     |
| "Sanitize Compiler Command String"    |
+---------------------------------------+
                    |
                    v
+---------------------------------------------------------------+
| Code Entity: process_cmd(std::string_view sv,                 |
|                          std::string_view new_cmd_path)       |
+---------------------------------------------------------------+
                    |
      +-------------+-------------+
      |                           |
      v                           v
+-----------------------+   +-----------------------+
| Tokenize by space &   |   | art::OatHeader        |
| replace tokens[0]     |   | kParamToRemove        |
| with g_binary_path    |   | "--inline-..." = ""   |
+-----------------------+   +-----------------------+
      |                           |
      +-------------+-------------+
                    |
                    v
+---------------------------------------------------------------+
| Re-joined Cleaned Command String                              |
+---------------------------------------------------------------+
```

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:22-65](), [dex2oat/src/main/cpp/dex2oat.cpp:24-211]()

---

## 3. Key-Value Store Parsing and In-Place Spoofing

The hook intercepts `art::OatHeader::GetKeyValueStore` to inspect and modify key-value pairs before the OAT file finishes writing or loading [dex2oat/src/main/cpp/oat_hook.cpp:99-172]().

### Spoofing Execution Flow
1. `SpoofKeyValueStore(uint8_t* store)` reads `store_size` from the 4 bytes preceding the store pointer [dex2oat/src/main/cpp/oat_hook.cpp:102-103]().
2. It iterates through null-terminated key-value pairs [dex2oat/src/main/cpp/oat_hook.cpp:112]().
3. When it encounters `art::OatHeader::kDex2OatCmdLineKey` containing `kParamToRemove`, it invokes `process_cmd()` [dex2oat/src/main/cpp/oat_hook.cpp:129-131]().
4. If padding is detected via `IsNonDeterministic()`, it performs an in-place zero-fill and memory copy within the reserved buffer length, avoiding size reallocation [dex2oat/src/main/cpp/oat_hook.cpp:126-146](). Otherwise, it rebuilds the map using `WriteKeyValueStore()` [dex2oat/src/main/cpp/oat_hook.cpp:70-85, 150-168]().

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:70-172]()

---

## 4. PLT Hooking Implementation (`LSPlt`)

To intercept `art::OatHeader::GetKeyValueStore` without modifying ART binaries on disk, `liboat_hook.so` leverages the `lsplt` static library [dex2oat/src/main/cpp/CMakeLists.txt:5,13]().

The hook macro `DCL_HOOK_FUNC` defines the trampoline and replacement function [dex2oat/src/main/cpp/oat_hook.cpp:174-176]().

```
+---------------------------------------+
| Natural Language:                     |
| "PLT Hooking Architecture via LSPlt"  |
+---------------------------------------+
                    |
                    v
+---------------------------------------------------------------+
| Code Entity: dex2oat_binary (ELF Process Address Space)       |
+---------------------------------------------------------------+
                    |
                    v (Loads via LD_PRELOAD)
+---------------------------------------------------------------+
| Code Entity: liboat_hook.so (Shared Library)                  |
+---------------------------------------------------------------+
                    |
      +-------------+-------------+
      |                           |
      v                           v
+-----------------------+   +-----------------------+
| lsplt_static          |   | _ZNK3art9OatHeader    |
| Symbol Resolution     |   | 16GetKeyValueStoreEv  |
+-----------------------+   +-----------------------+
      |                           |
      +-------------+-------------+
                    |
                    v
+---------------------------------------------------------------+
| Intercepted call executes new__ZNK3art9OatHeader16Get...()    |
| and passes pointer to SpoofKeyValueStore()                    |
+---------------------------------------------------------------+
```

The mangled symbol `_ZNK3art9OatHeader16GetKeyValueStoreEv` corresponds to `const uint8_t* art::OatHeader::getKeyValueStore() const` [dex2oat/src/main/cpp/oat_hook.cpp:179]().

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:1-186](), [dex2oat/src/main/cpp/CMakeLists.txt:1-14]()

---

## 5. Build-Time Macros and Logging Utilities

`oat_hook.cpp` and header files rely on shared compiler directive macros and logging frameworks:

- **Macros (`macros.h`, `base_macros.h`):** Provide alignment annotations (`PACKED(4)`), copy restrictions (`DISALLOW_COPY_AND_ASSIGN`), and compiler optimization barriers (`ALWAYS_INLINE`, `UNREACHABLE`) [dex2oat/src/main/cpp/include/macros.h:32-107](), [dex2oat/src/main/cpp/include/base_macros.h:35-48]().
- **Logging (`logging.h`):** Wraps Android log facilities (`__android_log_print`) under the log tag `VectorDex2Oat`. In non-debug builds (`NDEBUG`), debug logging (`LOGD`, `LOGV`) compiles away to zero overhead, while `LOGI`, `LOGW`, `LOGE`, and `PLOGE` remain active for critical error and failure tracing (`errno` inspection via `strerror`) [dex2oat/src/main/cpp/include/logging.h:1-33]().

Sources: [dex2oat/src/main/cpp/include/macros.h:1-141](), [dex2oat/src/main/cpp/include/base_macros.h:1-147](), [dex2oat/src/main/cpp/include/logging.h:1-33]()

---

# Page: Wrapper Deployment and Socket Protocol

# Wrapper Deployment and Socket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt)
- [dex2oat/build.gradle.kts](dex2oat/build.gradle.kts)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)
- [services/daemon-service/build.gradle.kts](services/daemon-service/build.gradle.kts)
- [services/manager-service/build.gradle.kts](services/manager-service/build.gradle.kts)

</details>



## Purpose and Scope
This page documents the leaf subsystem **6.2 Wrapper Deployment and Socket Protocol** within the Vector framework. It covers how the root daemon intercepts ART's Ahead-Of-Time (AOT) compiler (`dex2oat`) by bind-mounting wrapper binaries over system APEX paths, establishing an abstract socket communication channel, configuring SELinux `sockcreate` contexts, and packaging the component via Gradle and CMake.

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-53()`, `daemon/src/main/jni/dex2oat.cpp:23-85()`

---

## 1. Dex2Oat Wrapper Deployment Architecture

The Vector daemon coordinates ART compiler interception through `Dex2OatServer` [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-41()] and native JNI routines in `dex2oat.cpp` [daemon/src/main/jni/dex2oat.cpp:23-85()]. During initialization, the server scans the device for ART runtime binaries inside `/apex/com.android.art/bin/` (or `/apex/com.android.runtime/bin/` on Android 10 Q) and associates them with local wrapper binaries and hook libraries (`liboat_hook32.so`, `liboat_hook64.so`) [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:124-140()].

When activation is triggered, the daemon forks a child process, switches to the mount namespace of PID 1 (`/proc/1/ns/mnt`), and executes `mount` system calls with `MS_BIND` and `MS_RDONLY` flags to replace system `dex2oat` binaries with Vector's custom wrapper [daemon/src/main/jni/dex2oat.cpp:48-70()].

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Daemon Initialization"] --> B["Namespace Target Switch"]
      B --> C["Bind Mount Wrapper"]
      C --> D["Reset Property Flags"]
    end
    subgraph "Code Entity Space"
      E["Dex2OatServer.kt"] --> F["doMountNative(...)"]
      F --> G["dex2oat.cpp: setns()"]
      G --> H["dex2oat.cpp: mount()"]
      H --> I["dex2oat.cpp: execlp(resetprop)"]
    end
    A ==> E
    B ==> G
    C ==> H
    D ==> I
```
*Figure 1: Bridging Natural Language Operations to Code Entities in Dex2Oat Mounting.*

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:124-140()`, `daemon/src/main/jni/dex2oat.cpp:23-85()`

---

## 2. Abstract Socket Protocol and File Descriptor Passing

Communication between the hooking wrappers and the daemon relies on an abstract UNIX domain socket. The socket path identifier is retrieved dynamically via JNI [daemon/src/main/jni/dex2oat.cpp:120-123()]:

```cpp
extern "C" JNIEXPORT jstring JNICALL
Java_org_matrix_vector_daemon_env_Dex2OatServer_getSockPath(JNIEnv *env, jobject) {
    return env->NewStringUTF("5291374ceda0aef7c5d86cd2a4f6a3ac\0");
}
```
*[daemon/src/main/jni/dex2oat.cpp:120-123()]*

The wrapper uses this abstract socket identifier to rendezvous with the daemon, transmitting configuration parameters and receiving control file descriptors via ancillary data transmission (`SCM_RIGHTS`).

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:52()`, `daemon/src/main/jni/dex2oat.cpp:120-123()`

---

## 3. SELinux Sockcreate Labeling

To ensure proper security context labeling during socket creation and process transitions, the daemon configures the SELinux `sockcreate` attribute for specific thread tasks [daemon/src/main/jni/dex2oat.cpp:87-118()]. 

The low-level function `setsockcreatecon_raw` opens `/proc/self/task/<tid>/attr/sockcreate` and writes the target SELinux security context string [daemon/src/main/jni/dex2oat.cpp:87-103()]:

```cpp
static int setsockcreatecon_raw(const char *context) {
    std::string path = "/proc/self/task/" + std::to_string(gettid()) + "/attr/sockcreate";
    UniqueFd fd(open(path.c_str(), O_RDWR | O_CLOEXEC));
    if (fd < 0) return -1;

    int ret;
    if (context) {
        do {
            ret = write(fd, context, strlen(context) + 1);
        } while (ret < 0 && errno == EINTR);
    } else {
        do {
            ret = write(fd, nullptr, 0);  // clear
        } while (ret < 0 && errno == EINTR);
    }
    return ret < 0 ? -1 : 0;
}
```
*[daemon/src/main/jni/dex2oat.cpp:87-103()]*

This mechanism is exposed to Kotlin through `Dex2OatServer.setSockCreateContext(String?)` [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:50()]:

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Java Layer Request"] --> B["Set SELinux Context"]
      B --> C["Open Task Attr Path"]
      C --> D["Write Security Context"]
    end
    subgraph "Code Entity Space"
      E["Dex2OatServer.kt"] --> F["setSockCreateContext()"]
      F --> G["dex2oat.cpp: setsockcreatecon_raw()"]
      G --> H["open(/proc/self/task/tid/attr/sockcreate)"]
      H --> I["write(fd, context)"]
    end
    A ==> E
    B ==> F
    C ==> G
    D ==> I
```
*Figure 2: SELinux Sockcreate Context Flow and Code Mapping.*

Sources: `daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:50()`, `daemon/src/main/jni/dex2oat.cpp:87-118()`

---

## 4. Gradle and CMake Packaging Configuration

The `dex2oat` module is defined as a lightweight library project managed via Gradle [dex2oat/build.gradle.kts:1-10()]. It disables Android resource processing (`enable = false`) and delegates native compilation entirely to CMake:

```kotlin
plugins { alias(libs.plugins.agp.lib) }

android {
    namespace = "org.matrix.vector.dex2oat"

    androidResources { enable = false }

    externalNativeBuild { cmake { path("src/main/cpp/CMakeLists.txt") } }
}
```
*[dex2oat/build.gradle.kts:1-10()]*

Sources: `dex2oat/build.gradle.kts:1-10()`

---

# Page: Native Library

# Native Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [native/CMakeLists.txt](native/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)

</details>



This page covers the structure, modules, and build configuration of the native C++ static library (`libnative.a`) located in the `native/` directory. It is the low-level core engine that a Zygisk consumer links against to gain hooking and injection capabilities.

For the high-level multi-layer architecture and how this library fits into the overall framework, see [Architecture](#2). For details on the external C++ libraries this library depends on, see [Native Dependencies](#10.1). For build system specifics, see [CMake Build](#11.2).

---

## Role and Design Philosophy

`libnative.a` is a **static library** — it is not a standalone executable or loadable `.so`. It is compiled once and linked into a consumer's shared object (e.g., a Zygisk module `.so`) at build time, with no runtime dependency on a separate file being present on the device.

The library's design follows **Inversion of Control**: the library defines the injection lifecycle and provides the tools, but the consumer decides *when* and *where* injection occurs. This is enforced through the `core::Context` abstract base class (`[native/include/core/context.h:34-76]()`), which the consumer must implement. 

Sources: [native/CMakeLists.txt:10-10](), [native/include/core/context.h:34-76]()

---

## Module Structure

The library is organized into modules under `native/src/`, each with a distinct responsibility:

- **Core Module**: Managed via `core::Context` (`[native/include/core/context.h:34-76]()`), `ConfigBridge`, and native API hooks. Handles framework initialization, memory mapping via `PreloadedDex`, and `DexPathList` privilege elevation (`[native/src/core/context.cpp:36-105]()`).
- **JNI Bridges**: Exposes native performance and ART hooking primitives to Java through `HookBridge`, `ResourcesHook`, and JNI registration macros (`[native/include/jni/jni_bridge.h:93-122]()`).
- **ELF Symbol Resolution**: Implements `ElfImage` for parsing ELF headers, symbol tables, and `.gnu_debugdata` sections using `xz-embedded`.
- **Common & Framework**: Provides type-safe formatted logging macros (`common/logging.h`), config constants, and Android internal structure definitions (`framework/android_types.h`).

```mermaid
graph TD
    Consumer["ZygiskModule\n(implements Context)"]

    subgraph libnative["libnative.a"]
        subgraph core_mod["core/"]
            Context["Context\n(abstract base class)"]
            ConfigBridge["ConfigBridge\n(singleton config cache)"]
            NativeAPI["native_api\n(hooks do_dlopen)"]
        end

        subgraph jni_mod["jni/"]
            HookBridge["HookBridge\n(ART method hooking)"]
            ResourcesHook["ResourcesHook\n(binary XML intercept)"]
        end

        subgraph elf_mod["elf/"]
            ElfImage["ElfImage\n(in-memory ELF parser)"]
        end

        subgraph support["common/ + framework/"]
            Common["Logging & config constants"]
            Framework["Android internal structures"]
        end
    end

    Consumer -->|"implements"| Context
    Context -->|"drives lifecycle of"| jni_mod
    jni_mod -->|"resolves symbols via"| ElfImage
    NativeAPI -->|"registers via"| jni_mod
    jni_mod -->|"uses"| Common
    ResourcesHook -->|"uses struct defs from"| Framework
```

Sources: [native/CMakeLists.txt:9-10](), [native/include/core/context.h:34-76](), [native/src/core/context.cpp:36-105]()

---

## Build Configuration and Dependencies

The library is defined in `[native/CMakeLists.txt:1-49]()` and uses **C++23** as the language standard.

### Include Directories and Flags
- **`PUBLIC` include path**: `native/include/` is propagated to all targets linking against `libnative.a` (`[native/CMakeLists.txt:25-25]()`).
- **`PRIVATE` include paths**: `native/src/` and `external/xz-embedded/linux/include` (`[native/CMakeLists.txt:29-29]`).
- **Compiler Warnings**: Enables `-Wpedantic` while suppressing specific C++/GNU extension warnings (`[native/CMakeLists.txt:12-20]()`).

### Link Dependencies
- **Public Dependencies**: `dobby_static`, `lsplant_static`, `xz_static`, `log`, and `fmt-header-only` are propagated to consumers (`[native/CMakeLists.txt:39-45]()`).
- **Private Dependencies**: `dex_builder_static` is used strictly internally (`[native/CMakeLists.txt:47-49]()`).

```mermaid
graph LR
    ZygiskSO["zygisk_module.so\n(consumer)"]

    subgraph libnative_a["libnative.a"]
        NativeLib["native\n(static library)"]
    end

    subgraph public_deps["PUBLIC dependencies"]
        dobby["dobby_static"]
        lsplant["lsplant_static"]
        xz["xz_static"]
        log["log"]
        fmt["fmt-header-only"]
    end

    ZygiskSO -->|"links"| NativeLib
    NativeLib -->|"PUBLIC"| dobby
    NativeLib -->|"PUBLIC"| lsplant
    NativeLib -->|"PUBLIC"| xz
    NativeLib -->|"PUBLIC"| log
    NativeLib -->|"PUBLIC"| fmt
```

Sources: [native/CMakeLists.txt:1-49]()

---

## Subsystem Child Pages

Detailed technical specifications for each subsystem are covered in the following child pages:

- [Core Module](#7.1) — `core::Context` abstract class and lifecycle methods (`LoadDex`, `SetupEntryClass`), `PreloadedDex` RAII wrapper, `DexPathList` traversal and `MakeDexFileTrusted`, `ConfigBridge` obfuscation map, and `native_api` `do_dlopen` hooking.
- [JNI Bridges](#7.2) — `native/src/jni`: `HookBridge` (thread-safe ART method hook map, backups, exception handling), `ResourcesHook` (binary XML rewriting via `libandroidfw` internals), and the `VECTOR_NATIVE_METHOD` registration macros in `jni_bridge.h` (`[native/include/jni/jni_bridge.h:93-122]()`).
- [ELF Symbol Resolution and Common Utilities](#7.3) — `elf/ElfImage` symbol resolution (GNU hash, ELF hash, linear scan, `.gnu_debugdata` via `xz-embedded`), plus `common/logging.h` `fmt`-based macros, config constants, and `framework/android_types.h`.

Sources: [native/include/core/context.h:34-145](), [native/include/jni/jni_bridge.h:1-124]()

---

# Page: Core Module

# Core Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/dex2oat.cpp](daemon/src/main/jni/dex2oat.cpp)
- [daemon/src/main/jni/logcat.cpp](daemon/src/main/jni/logcat.cpp)
- [daemon/src/main/jni/obfuscation.cpp](daemon/src/main/jni/obfuscation.cpp)
- [native/CMakeLists.txt](native/CMakeLists.txt)
- [native/include/core/context.h](native/include/core/context.h)
- [native/include/jni/jni_bridge.h](native/include/jni/jni_bridge.h)
- [native/src/core/context.cpp](native/src/core/context.cpp)

</details>



The `core` module is the primary engine of the native static library (`libnative.a`) `[native/CMakeLists.txt:1-10]()`. It defines the framework's injection lifecycle, memory-mapped DEX management, hidden API trust elevation via `DexPathList` traversal, obfuscation mapping via `ConfigBridge`, and native dynamic linker interception through `native_api`. Written in C++23, it serves as the foundational abstraction layer for Zygisk consumers and native module integration `[native/CMakeLists.txt:5-10]()`.

Sources: `[native/CMakeLists.txt:1-10]()`

---

## `core::Context` Abstract Class and Lifecycle

`core::Context` is an abstract base class responsible for managing global native state, class loader references, and initialization sequences `[native/include/core/context.h:34-76]()`. It follows a singleton pattern, exposing static accessors `GetInstance()` and `ReleaseInstance()` `[native/include/core/context.h:43-53]()`, `[native/src/core/context.cpp:12-14]()`.

### Lifecycle Methods

The class defines pure virtual lifecycle hooks and runtime managers implemented by concrete consumer classes (such as `VectorModule` in the Zygisk layer):

| Method | Role & Description |
|---|---|
| `LoadDex` | Pure virtual method responsible for loading the framework's DEX file into target process memory. |
| `SetupEntryClass` | Pure virtual method responsible for locating and invoking the framework's Java-side entry point. |
| `InitArtHooker` | Initializes the LSPlant hooking framework using the provided `lsplant::InitInfo` `[native/src/core/context.cpp:36-40]()`. |
| `InitHooks` | Executes DEX privilege elevation (`MakeDexFileTrusted`) and registers core JNI bridges `[native/src/core/context.cpp:42-105]()`. |

**Code-to-Architecture Bridge: Context Lifecycle Flow**

```mermaid
sequenceDiagram
    participant "VectorModule" as VectorModule
    participant "core::Context" as Context
    participant "lsplant" as lsplant

    VectorModule->>Context: "inherits and overrides LoadDex()"
    VectorModule->>Context: "inherits and overrides SetupEntryClass()"
    Note over Context: "Injection sequence execution"
    Context->>VectorModule: "LoadDex()"
    Context->>VectorModule: "SetupEntryClass()"
    Context->>lsplant: "InitArtHooker(env, initInfo)"
    Context->>Context: "InitHooks(env)"
```

Sources: `[native/include/core/context.h:34-76]()`, `[native/src/core/context.cpp:1-40]()`

---

## `PreloadedDex` RAII Wrapper

The `PreloadedDex` nested class inside `core::Context` manages memory-mapped DEX files safely using RAII semantics `[native/include/core/context.h:81-145]()`, `[native/src/core/context.cpp:16-34]()`.

### Implementation Details

- **File Descriptor Mapping**: Supports constructing from a file descriptor (`int fd`, `size_t size`), mapping it via `mmap` with `PROT_READ` and `MAP_SHARED` `[native/include/core/context.h:97]()`, `[native/src/core/context.cpp:16-18]()`.
- **In-Memory Buffers**: Supports wrapping pre-resident DEX buffers (`void* data`, `size_t size`) without taking ownership (`owned_ = false`), avoiding redundant allocations `[native/include/core/context.h:107-144]()`.
- **RAII Cleanup**: The destructor automatically invokes `munmap` if `owned_` is true and `addr_` is valid `[native/include/core/context.h:131]()`, `[native/src/core/context.cpp:30-34]()`. Move semantics are fully implemented to transfer ownership safely `[native/include/core/context.h:109-129]()`.

Sources: `[native/include/core/context.h:81-145]()`, `[native/src/core/context.cpp:16-34]()`

---

## `DexPathList` Traversal and `MakeDexFileTrusted`

During `InitHooks(JNIEnv *env)`, the framework traverses the class loader's DEX path list to elevate trust privileges and bypass Android hidden API restrictions `[native/src/core/context.cpp:42-98]()`.

### Traversal and Trust Elevation Flow

1. **PathList Retrieval**: Accesses the `pathList` field (`dalvik/system/DexPathList`) from the injected class loader `[native/src/core/context.cpp:51-56]()`.
2. **Element Extraction**: Iterates over the `dexElements` array (`[dalvik/system/DexPathList$Element;`) `[native/src/core/context.cpp:59-67]()`.
3. **Cookie Extraction**: For each element with a valid `DexFile`, extracts the internal `mCookie` field (`Ljava/lang/Object;`), which holds the native pointer to ART's `DexFile` structure `[native/src/core/context.cpp:71-87]()`.
4. **Trust Whitelisting**: Invokes `lsplant::MakeDexFileTrusted(env, cookie.get())` to whitelist the DEX file, treating it as part of the BootClassPath and bypassing restrictions `[native/src/core/context.cpp:92-96]()`.

**Code Entity Space: DexPathList Processing**

```mermaid
flowchart TD
    ClassLoader["inject_class_loader_"] -->|getField| PathList["pathList (DexPathList)"]
    PathList -->|getField| Elements["dexElements (Element[])"]
    Elements -->|iterate| Element["DexPathList$Element"]
    Element -->|getField| DexFile["dexFile (DexFile)"]
    DexFile -->|getField| Cookie["mCookie (Object)"]
    Cookie -->|lsplant::MakeDexFileTrusted| Trusted["Trusted BootClassPath Status"]

    style ClassLoader fill:#f9f,stroke:#333,stroke-width:2px
    style Cookie fill:#f9f,stroke:#333,stroke-width:2px
    style Trusted fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[native/src/core/context.cpp:42-98]()`

---

## `ConfigBridge` Obfuscation Map Management

`core::ConfigBridge` is a singleton component responsible for caching the obfuscation mapping supplied by the daemon or Zygisk layer `[native/include/core/context.h:24]()`, `[native/src/core/context.cpp:10]()`.

### Role and Mechanics

- **Map Storage**: Maintains an internal dictionary (`obfuscation_map()`) mapping original class/member signatures to obfuscated counterparts `[native/include/jni/jni_bridge.h:42-54]()`.
- **JNI Integration**: Helpers like `GetNativeBridgeSignature()` query `ConfigBridge` to locate obfuscated package prefixes (e.g., `org.matrix.vector.nativebridge.`) dynamically before registering native methods via `RegisterNativeMethodsInternal` `[native/include/jni/jni_bridge.h:42-77]()`.

Sources: `[native/include/core/context.h:24]()`, `[native/include/jni/jni_bridge.h:42-77]()`, `[native/src/core/context.cpp:10]()`

---

## `native_api` and `do_dlopen` Hooking

The `core::native_api` subsystem enables third-party native libraries to participate in framework hooking by intercepting the dynamic linker `[native/README.md:21-22]()`.

### Interception Pipeline

1. **Inline Hook**: Utilizes `Dobby` to hook `do_dlopen` or internal linker loading routines `[native/CMakeLists.txt:39-40]()`.
2. **Module Registration**: Native modules are registered via JNI or C++ APIs `[native/include/jni/jni_bridge.h:100-123]()`.
3. **Dynamic Loading Inspection**: When a shared library is loaded, the interceptor checks the library name against registered targets.
4. **Initialization Callback**: Upon a successful match, it resolves the `native_init` symbol via `dlsym` and invokes it, passing a stable `VectorNativeAPI` ABI structure for hook registration without requiring direct linkage to `libnative.a` `[native/CMakeLists.txt:39-45]()`.

Sources: `[native/CMakeLists.txt:39-45]()`

---

# Page: JNI Bridges

# JNI Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/src/main/java/android/content/res/XResources.java](legacy/src/main/java/android/content/res/XResources.java)
- [legacy/src/main/java/de/robv/android/xposed/XposedBridge.java](legacy/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [native/include/framework/android_types.h](native/include/framework/android_types.h)
- [native/include/jni/resources_hook.h](native/include/jni/resources_hook.h)
- [native/src/jni/hook_bridge.cpp](native/src/jni/hook_bridge.cpp)
- [native/src/jni/resources_hook.cpp](native/src/jni/resources_hook.cpp)
- [xposed/src/main/java/org/matrix/vector/impl/hooks/InvokerEntry.java](xposed/src/main/java/org/matrix/vector/impl/hooks/InvokerEntry.java)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorInvocation.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorInvocation.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt](xposed/src/main/kotlin/org/matrix/vector/impl/utils/VectorModuleClassLoader.kt)
- [xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt](xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt)

</details>



The `native/src/jni` module acts as the primary service layer of the native static library (`libnative.a`), exposing core native capabilities—such as thread-safe ART method hooking, binary XML resource rewriting, and runtime class/method resolution—to the injected Java framework via JNI.

This page provides a detailed technical breakdown of `HookBridge`, `ResourcesHook`, and the JNI registration macros defined in `jni_bridge.h`.

---

## JNI Registration Macros and Infrastructure

The `jni_bridge.h` header provides core macros and helper functions to reduce JNI boilerplate, handle runtime method registration, and manage class name obfuscation mapping through `ConfigBridge`.

| Macro / Function | Purpose | Code Reference |
|---|---|---|
| `VECTOR_NATIVE_METHOD` | Declares a single `JNINativeMethod` entry binding Java signatures to C++ functions. | `[native/include/jni/jni_bridge.h:91-93]()` |
| `VECTOR_DEF_NATIVE_METHOD` | Defines the C++ native function signature using standard JNI convention (`JNIEnv*`, `jobject`). | `[native/include/jni/jni_bridge.h:108-110]()` |
| `REGISTER_VECTOR_NATIVE_METHODS` | Invokes internal registration logic to bind native method tables to resolved framework classes. | `[native/include/jni/jni_bridge.h:118-120]()` |
| `GetNativeBridgeSignature()` | Queries the obfuscation map from `ConfigBridge` to resolve class names dynamically at runtime. | `[native/include/jni/jni_bridge.h:42-54]()` |

Sources: `[native/include/jni/jni_bridge.h:42-120]()`

---

## HookBridge Implementation

`HookBridge` bridges the Java-side Xposed hook API (`org.matrix.vector.nativebridge.HookBridge`) with the native ART method hooking stack (`lsplant`). It manages active hooks, prioritized callback maps, atomic backup trampolines, and exception-safe dispatch.

### Core Data Structures

- **`HookItem`**: Encapsulates state for a single hooked method, including legacy and modern callback multimaps sorted by priority (`std::greater<>`), and an atomic backup method handle (`std::atomic<jobject>`) `[native/src/jni/hook_bridge.cpp:31-80]()`.
- **`SharedHashMap`**: A thread-safe parallel hash map (`phmap::parallel_flat_hash_map`) keyed by `jmethodID` that maps hooked methods to their corresponding `HookItem` structures using a `std::shared_mutex` for concurrent reads and exclusive writes `[native/src/jni/hook_bridge.cpp:82-91]()`.

### Backup Management and Thread Safety

During method hooking, `HookBridge` ensures thread safety via C++20 atomic waiting mechanisms on the backup object:
1. `GetBackup()` blocks waiting threads via `backup.wait(nullptr, std::memory_order_acquire)` until the hook initialization completes `[native/src/jni/hook_bridge.cpp:55-63]()`.
2. `SetBackup()` uses `compare_exchange_strong` to establish the backup or a sentinel `FAILED` value, subsequently notifying all waiting threads via `backup.notify_all()` `[native/src/jni/hook_bridge.cpp:70-79]()`.

**HookBridge: Hook Registration and Atomic Backup Flow**

```mermaid
sequenceDiagram
    participant J as "VectorNativeHooker"
    participant HB as "hook_bridge.cpp: hookMethod"
    participant SHM as "SharedHashMap<jmethodID, unique_ptr<HookItem>>"
    participant HI as "HookItem"
    participant LSP as "lsplant::Hook"

    J->>HB: "hookMethod(useModernApi, hookMethod, hooker, priority, callback)"
    HB->>SHM: "lazy_emplace_l(jmethodID)"
    alt "New Hook Item"
        HB->>LSP: "lsplant::Hook(env, target, hooker, ...)"
        LSP-->>HI: "SetBackup(originalMethodHandle)"
    end
    HI->>HI: "backup.compare_exchange_strong(...) & notify_all()"
    HB->>HI: "modern_callbacks.emplace(priority, callback)"
    HB-->>J: "return JNI_TRUE"
```

Sources: `[native/src/jni/hook_bridge.cpp:23-80]()`, `[xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:9-25]()`

### Invocation and Invoker Integration

The Java side utilizes `BaseInvoker` and `HookBridge.invokeOriginal()` to dispatch calls either through the hook chain or directly to the original method body `[xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:63-128]()`. `VectorInvocation` handles receiver type checking and shorty computation (`shortyOf`) to match ART reflection expectations `[xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorInvocation.kt:34-61]()`.

Sources: `[native/src/jni/hook_bridge.cpp:23-91]()`, `[xposed/src/main/kotlin/org/matrix/vector/nativebridge/HookBridge.kt:1-151]`, `[xposed/src/main/kotlin/org/matrix/vector/impl/hooks/BaseInvoker.kt:1-130]()`

---

## ResourcesHook and libandroidfw Internals

`ResourcesHook` (`native/src/jni/resources_hook.cpp`) intercepts binary XML resource parsing and manipulates Android resource structures directly using private C++ internals of `libandroidfw.so`.

### Symbol Resolution and ElfImage

Because Android framework internal classes and functions lack public stable headers across releases, `ResourcesHook` uses `ElfImage` to load `libandroidfw.so` in memory and resolve mangled C++ symbols at runtime `[native/src/jni/resources_hook.cpp:80-124]()`.

- **`ResXMLParser` functions**: Resolves symbols such as `android::ResXMLParser::next()`, `android::ResXMLParser::restart()`, `android::ResXMLParser::getAttributeNameID()`, and `android::ResXMLParser::getAttributeNameResID()` `[native/src/jni/resources_hook.cpp:90-115]()`.
- **`ResStringPool` setup**: Registers string pool accessors (`stringAt` / `stringAtS_`) across different Android platform revisions using `lsplant::HookHandler` `[native/src/jni/resources_hook.cpp:117-124]`, `[native/include/framework/android_types.h:114-148]()`.

**ResourcesHook: Symbol Resolution Pipeline**

```mermaid
graph TD
    RH["resources_hook.cpp: initXResourcesNative"]
    CFG["ConfigBridge::GetInstance()->obfuscation_map()"]
    ELF["ElfImage(kFrameworkLibraryName)"]
    SYM1["ResXMLParser::next\n(_ZN7android12ResXMLParser4nextEv)"]
    SYM2["ResXMLParser::getAttributeNameID"]
    POOL["ResStringPool::setup"]

    RH -->|"lookup XResources class"| CFG
    RH -->|"open framework library"| ELF
    ELF -->|"getSymbAddress"| SYM1
    ELF -->|"getSymbAddress"| SYM2
    ELF -->|"setup string pool"| POOL
```

Sources: `[native/src/jni/resources_hook.cpp:49-124]`, `[native/include/framework/android_types.h:89-148]()`

### Dummy ClassLoader and XResources

To support legacy and modern resource hooking (`android.content.res.XResources`), `ResourcesHook` constructs dummy superclasses (`XResourcesSuperClass`, `XTypedArraySuperClass`) via an in-memory class loader (`InMemoryDexClassLoader`) `[native/include/jni/resources_hook.h:8-20]()`. This prevents ART from marking classes as erroneous when loading XResources into pre-initialized application runtimes.

Sources: `[native/src/jni/resources_hook.cpp:1-160]`, `[native/include/jni/resources_hook.h:1-21]`, `[legacy/src/main/java/android/content/res/XResources.java:1-118]()`

---

# Page: ELF Symbol Resolution and Common Utilities

# ELF Symbol Resolution and Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/jni/logging.h](daemon/src/main/jni/logging.h)
- [native/include/common/logging.h](native/include/common/logging.h)
- [native/include/elf/elf_image.h](native/include/elf/elf_image.h)
- [native/src/elf/elf_image.cpp](native/src/elf/elf_image.cpp)
- [zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt](zygisk/src/main/kotlin/org/matrix/vector/ParasiticManagerSystemHooker.kt)

</details>



The purpose and scope of this section cover the native `elf` module (`ElfImage`) for runtime symbol resolution of loaded shared libraries (handling GNU hash, ELF hash, linear scans, and `.gnu_debugdata` decompression via `xz-embedded`), along with the native common logging framework (`common/logging.h`) and associated utility structures.

---

## ElfImage and Symbol Resolution

`ElfImage` parses ELF files already mapped in process memory or loaded by the dynamic linker (`native/include/elf/elf_image.h`). It avoids reading directly from disk when possible by querying the linker via `dl_iterate_phdr` or falling back to `/proc/self/maps` (`native/src/elf/elf_image.cpp`).

When a symbol lookup is requested via `getSymbAddress`, `ElfImage` employs a cascading lookup strategy to maximize performance across stripped and unstripped binaries.

### Symbol Resolution Cascade

```mermaid
flowchart TD
    A["ElfImage::getSymbAddress"] --> B{"GnuHash present?"}
    B -->|"Yes"| C["ElfImage::gnuLookup"]
    C --> D{"Match found?"}
    D -->|"Yes"| Z["Return absolute address"]
    D -->|"No"| E{"ElfHash present?"}
    B -->|"No"| E
    E -->|"Yes"| F["ElfImage::elfLookup"]
    F --> G{"Match found?"}
    G -->|"Yes"| Z
    G -->|"No"| H["ElfImage::linearLookup"]
    E -->|"No"| H
    H --> I{"Match found?"}
    I -->|"Yes"| Z
    I -->|"No"| J{"decompressGnuDebugData success?"}
    J -->|"Yes"| K["ElfImage::parseHeaders (Debugdata)"]
    K --> L["ElfImage::linearLookup (Symtab)"]
    L --> Z
    J -->|"No"| M["Return nullptr"]
```
Sources: `native/include/elf/elf_image.h:32-69` [native/include/elf/elf_image.h](), `native/src/elf/elf_image.cpp:27-81` [native/src/elf/elf_image.cpp]()

### Lookup Strategies

| Strategy | ELF Section | Implementation Method |
|---|---|---|
| **GNU Hash** | `.gnu.hash` | Bloom filter check followed by bucket and chain traversal (`native/src/elf/elf_image.cpp`) |
| **ELF Hash** | `.hash` | Standard System V hash bucket and chain traversal (`native/src/elf/elf_image.cpp`) |
| **Linear Scan** | `.dynsym` or `.symtab` | Sequential iteration over symbol entries (`native/src/elf/elf_image.cpp`) |

Sources: `native/include/elf/elf_image.h:119-128` [native/include/elf/elf_image.h](), `native/src/elf/elf_image.cpp:138-160` [native/src/elf/elf_image.cpp]()

---

## .gnu_debugdata Decompression

For stripped binaries that embed a minimal symbol table inside the `.gnu_debugdata` section, `ElfImage` extracts and decompresses the payload using `xz-embedded` (`liblzma` equivalent configured statically) (`native/src/elf/elf_image.cpp`).

1. The `.gnu_debugdata` section offset and size are retrieved from section headers (`native/src/elf/elf_image.cpp`).
2. The compressed payload is decompressed into a temporary buffer via `xz_static`.
3. A nested ELF header parser evaluates the decompressed mini-ELF to populate `.symtab` and `.strtab` references.

Sources: `native/include/elf/elf_image.h:170-174` [native/include/elf/elf_image.h](), `native/src/elf/elf_image.cpp:165-179` [native/src/elf/elf_image.cpp]()

---

## Common Logging Framework (`common/logging.h`)

The native logging header `common/logging.h` provides a lightweight logging mechanism built on top of `fmt` and Android's `liblog` (`native/include/common/logging.h`). It formats strings safely using stack-allocated buffers and routes them to `__android_log_write`.

### Logging Macros and Implementation

- `LogToAndroid`: Template helper function located in `vector::native::detail` that formats strings using `fmt::format_to_n` into a fixed 1024-byte stack buffer (`native/include/common/logging.h`).
- `LOGD` / `LOGV`: Debug and verbose macros that include file name, line number, and function signature (`__PRETTY_FUNCTION__`) in non-release builds (`native/include/common/logging.h`).
- `LOGI`, `LOGW`, `LOGE`, `LOGF`: Standard severity levels for info, warning, error, and fatal logs (`native/include/common/logging.h`).
- `PLOGE`: Error logging macro that automatically appends `errno` description via `strerror(errno)` (`native/include/common/logging.h`).

Sources: `native/include/common/logging.h:1-106` [native/include/common/logging.h]()

---

## Native Code Entity Mapping

The following diagram illustrates the relationship between `ElfImage`, the logging framework, and external decompression dependencies.

```mermaid
graph TD
    subgraph "vector_native_elf [native/src/elf/]"
        ElfImage["ElfImage"]
    end

    subgraph "vector_native_common [native/include/common/]"
        LoggingHeader["logging.h"]
        LogToAndroid["vector::native::detail::LogToAndroid"]
    end

    subgraph "external_dependencies [external/]"
        XzEmbedded["xz_static"]
    end

    ElfImage -->|"logs via"| LogToAndroid
    LoggingHeader -->|"implements"| LogToAndroid
    ElfImage -->|"decompresses via"| XzEmbedded
```
Sources: `native/include/elf/elf_image.h:32-69` [native/include/elf/elf_image.h](), `native/include/common/logging.h:67-77` [native/include/common/logging.h]()

---

# Page: Hidden API Stubs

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

# Page: Framework Service Stubs

# Framework Service Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt)
- [hiddenapi/stubs/src/main/java/android/app/ActivityThread.java](hiddenapi/stubs/src/main/java/android/app/ActivityThread.java)
- [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java](hiddenapi/stubs/src/main/java/android/app/IActivityManager.java)
- [hiddenapi/stubs/src/main/java/android/app/INotificationManager.java](hiddenapi/stubs/src/main/java/android/app/INotificationManager.java)
- [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java](hiddenapi/stubs/src/main/java/android/app/IUidObserver.java)
- [hiddenapi/stubs/src/main/java/android/content/IContentProvider.java](hiddenapi/stubs/src/main/java/android/content/IContentProvider.java)
- [hiddenapi/stubs/src/main/java/android/os/SELinux.java](hiddenapi/stubs/src/main/java/android/os/SELinux.java)

</details>



## Purpose and Scope

The `hiddenapi/stubs` module provides compile-time type definitions, method signatures, and Binder interfaces for restricted Android framework services (`android.app.*`, `android.os.*`, `android.content.*`). Because Vector's daemon and Zygisk components operate outside the standard SDK boundaries—running with root privileges or injected into arbitrary system and application processes—they require direct access to hidden system service interfaces. These stubs enable compile-time safety and reflection-free code generation when invoking low-level Android framework services like `IActivityManager`, `INotificationManager`, and `IUidObserver`.

Sources: 
- `hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:1-105`
- `hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:1-27`

---

## Core Stub Interfaces

### IActivityManager
`IActivityManager` defines the Binder interface for interacting with the Android Activity Manager Service (AMS). It encompasses operations across multiple API levels (API 29 through 34), including:
- Broadcasting intents with feature and permission filters via `broadcastIntentWithFeature` [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:17-41]
- Starting activities as specific users via `startActivityAsUser` and `startActivityAsUserWithFeature` [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:43-52]
- Force-stopping packages via `forceStopPackage(String packageName, int userId)` [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:54-54]
- Registering and unregistering broadcast receivers and service connections [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:56-82]
- Acquiring external content provider references via `getContentProviderExternal` [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:89-91]
- Registering UID observers via `registerUidObserver(IUidObserver observer, int which, int cutpoint, String callingPackage)` [hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:98-98]

Sources:
- `hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:15-105`

### IUidObserver
`IUidObserver` is the unified Binder callback interface used to monitor UID lifecycle and state transitions across API levels 27 to 37 [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:24-52]. To prevent fatal `AbstractMethodError` crashes in `JavaBBinder::onTransact`, the interface aggregates methods introduced across different platform versions:
- `onUidGone(int uid, boolean disabled)` [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:27-27]
- `onUidActive(int uid)` [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:30-30]
- `onUidIdle(int uid, boolean disabled)` [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:33-33]
- Version-specific `onUidStateChanged` and `onUidProcAdjChanged` overloads for API 27 through 37 [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:36-46]
- `onUidCachedChanged(int uid, boolean cached)` [hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:48-48]

Sources:
- `hiddenapi/stubs/src/main/java/android/app/IUidObserver.java:1-53`

### INotificationManager
`INotificationManager` provides access to the notification subsystem, allowing the daemon to post ongoing status notifications and module scope prompt channels [daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:59-95]. Key functions include:
- `enqueueNotificationWithTag` [hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:12-13]
- `cancelNotificationWithTag` [hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:15-18]
- `createNotificationChannelsForPackage` [hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:20-20]

Sources:
- `hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:1-27`
- `daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:59-95`

### IContentProvider and ActivityThread
- **`IContentProvider`**: Exposes inter-process `call` methods accepting varying parameter signatures (including `AttributionSource` and attribution tags) across API levels 29 to 31 [hiddenapi/stubs/src/main/java/android/content/IContentProvider.java:10-24].
- **`ActivityThread`**: Provides static accessors like `currentActivityThread()`, `currentApplication()`, `currentPackageName()`, `currentProcessName()`, and `systemMain()` to inspect the runtime environment of the current process [hiddenapi/stubs/src/main/java/android/app/ActivityThread.java:9-41].

Sources:
- `hiddenapi/stubs/src/main/java/android/content/IContentProvider.java:1-25`
- `hiddenapi/stubs/src/main/java/android/app/ActivityThread.java:1-55`

### SELinux
The `SELinux` stub class exposes native security context operations to the Java layer, such as access verification (`checkSELinuxAccess`), file context queries and modifications (`getFileContext`, `setFileContext`), and filesystem create context setting (`setFSCreateContext`) [hiddenapi/os/SELinux.java:4-18].

Sources:
- `hiddenapi/os/SELinux.java:1-20`

---

## Daemon and Zygisk Call Sites

The daemon and Zygisk modules consume these hidden stubs through system service helpers and IPC coordinators.

### Diagram: System Service Stub Binding and IPC Flow
```mermaid
graph TD
    VectorDaemon["VectorDaemon.kt"] --> SystemService["SystemService (Helper)"]
    SystemService -->|AsInterface| IActivityManager["IActivityManager.Stub"]
    SystemService -->|AsInterface| INotificationManager["INotificationManager.Stub"]
    
    NotificationManager["NotificationManager.kt"] -->|enqueueNotificationWithTag| INotificationManager
    NotificationManager -->|createNotificationChannelsForPackage| INotificationManager
    
    ModuleAppService["ModuleAppService.kt"] -->|activityManager helper| IActivityManager
    IActivityManager -->|registerUidObserver| IUidObserver["IUidObserver.Stub"]

    subCodeSpace["Code Entity Mapping"]
    subCodeSpace -.->|Implements Binder| IActivityManager
    subCodeSpace -.->|Wraps API| NotificationManager
```
Sources:
- `daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:31-35`
- `daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:65-67`
- `hiddenapi/stubs/src/main/java/android/app/IActivityManager.java:98-104`
- `hiddenapi/stubs/src/main/java/android/app/INotificationManager.java:12-26`

### Usage in Daemon Subsystems
1. **Notification Management**: `NotificationManager.kt` initializes an `android.app.INotificationManager` client using `SystemService` and `INotificationManager.Stub.asInterface`, enabling channel creation and ongoing status notification enqueuing [daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:65-95].
2. **UID Observation**: The daemon registers UID state observers through `IActivityManager.registerUidObserver` to track process lifecycles, handle dead targets, and clean up IPC delivery states [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:77-111].

Sources:
- `daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/ModuleAppService.kt:77-111`
- `daemon/src/main/kotlin/org/matrix/vector/daemon/system/NotificationManager.kt:65-95`

---

# Page: Hidden API Bridge

# Hidden API Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hiddenapi/stubs/build.gradle.kts](hiddenapi/stubs/build.gradle.kts)
- [hiddenapi/stubs/src/main/java/android/os/SELinux.java](hiddenapi/stubs/src/main/java/android/os/SELinux.java)

</details>



The `hiddenapi` subsystem in Vector provides compile-time access to restricted, non-SDK Android framework interfaces and handles runtime resolution via optimized accessors. Section 8.2 specifically covers the `hiddenapi/bridge` design philosophy, focusing on how runtime accessors avoid the performance penalties of per-call-site reflection and how build wiring via `compileOnly` dependencies ensures stubs are stripped from final runtime artifacts.

Sources: `hiddenapi/stubs/build.gradle.kts:1-5` []()

## Build Wiring and `compileOnly` Consumption

To compile code against restricted Android framework APIs without violating strict compiler checks or bundling unwanted classes into runtime dex files, Vector uses `hiddenapi/stubs` as a `compileOnly` dependency. 

The build configuration in `hiddenapi/stubs/build.gradle.kts` registers a lightweight Java library plugin that exposes stubbed system classes (such as `android.os.SELinux`) to the rest of the project during compilation:

```kotlin
plugins { `java-library` }
```

Because these stubs contain only method signatures throwing `UnsupportedOperationException` or returning default values (as seen in `android.os.SELinux`), they serve strictly as compilation targets. At runtime, the actual framework classes provided by the Android runtime (ART) and system server are accessed directly via native mechanisms or cached handles, ensuring that stub classes are never packaged into production APKs or module dex files.

Sources: `hiddenapi/stubs/build.gradle.kts:1-5` [], `hiddenapi/stubs/src/main/java/android/os/SELinux.java:1-19` []

### Diagram: Build-Time vs Runtime Resolution Flow

The following diagram illustrates how natural language concepts ("Compile-Time Stubs" and "Runtime Native Accessors") map to actual code entities across build and execution phases.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CompileStubs["Compile-Time Stubbing"]
        RuntimeBridge["Runtime Fast-Path Accessor"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StubsGradle["hiddenapi/stubs/build.gradle.kts"]
        StubClass["android.os.SELinux.java"]
        BridgeImpl["HiddenApiBridge"]
        ArtRuntime["ART System Framework"]
    end

    CompileStubs --> StubsGradle
    CompileStubs --> StubClass
    RuntimeBridge --> BridgeImpl
    BridgeImpl --> ArtRuntime
```

Sources: `hiddenapi/stubs/build.gradle.kts:1-5` [], `hiddenapi/stubs/src/main/java/android/os/SELinux.java:1-19` []

## Runtime Accessors and Reflection Avoidance

 Invoking hidden APIs traditionally requires calling `Class.getDeclaredMethod()` and `Method.invoke()` at every call site. This introduces severe garbage collection pressure and CPU overhead, which is unacceptable for high-frequency operations executed inside the Zygisk injection pipeline or daemon IPC handlers.

The `HiddenApiBridge` pattern solves this by:
1. **Caching Resolved Handles**: Method and field lookups are performed exactly once during initialization. The resulting handles or direct method pointers are cached in static final fields.
2. **Bypassing Reflection Checks**: Once initialized, subsequent calls invoke the target methods directly through cached references, avoiding iterative string hashing and permission checks.
3. **Stub Isolation**: Stub classes like `android.os.SELinux` provide standard method signatures (e.g., `checkSELinuxAccess`, `setFileContext`, `getFileContext`, `setFSCreateContext`) allowing IDE autocomplete and type safety without linking against restricted platform jars.

Sources: `hiddenapi/stubs/src/main/java/android/os/SELinux.java:4-18` []

### Diagram: Accessor Invocation Architecture

This diagram maps the conceptual request flow from high-level system operations down to the concrete code entities handling hidden API execution.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Caller["System Operation Caller"]
        ReflectionBypass["Reflection-Free Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SelinuxStub["android.os.SELinux"]
        BridgeAccessor["HiddenApiBridge"]
        NativeLayer["ART / Binder / System Server"]
    end

    Caller --> SelinuxStub
    SelinuxStub --> BridgeAccessor
    BridgeAccessor --> NativeLayer
```

Sources: `hiddenapi/stubs/src/main/java/android/os/SELinux.java:1-19` []

---

# Page: Manager Application

# Manager Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ContextClick.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ContextClick.kt)
- [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt](manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt)
- [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt](manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt](manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt)

</details>



The **Manager Application** (`org.matrix.vector.manager`) serves as the Compose-based user interface for the Vector framework. It provides module management, scope configuration, framework updates, and diagnostic logging. The application is structured around a single-activity architecture (`MainActivity`), a hand-rolled dependency injection system (`ServiceLocator`), Jetpack Navigation 3 routing (`VectorApp`), and a shared component library (`manager-ui/`) [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:28-90](), [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:47-62](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:63-77]().

### Core Architecture and Initialization

Unlike traditional Android applications that rely on `androidx.startup` or Content Providers for initialization, the manager often operates *parasitically* (`ParasiticManagerHooker` injects `manager.apk` into `com.android.shell`). Consequently, its manifest components may not be pre-initialized by the platform, requiring explicit, lazy, and order-independent instantiation via `ServiceLocator` [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:47-61]().

*   **`MainActivity`**: The sole activity host. It initializes edge-to-edge rendering, binds the application context to `ServiceLocator`, tracks deep links via `DeepLink`, and configures secondary pointer button event handling for context menus [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:28-76]().
*   **`ServiceLocator`**: A static object providing thread-safe, lazy instantiation of repositories, network clients (`HttpClientFactory`, `OkHttpClient`, `VectorDns`), and daemon binders (`DaemonClient`) without using a heavy DI framework [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-115]().
*   **`VectorApp`**: The root Compose shell. It leverages `NavigationSuiteScaffold` to adaptively switch between a bottom bar or navigation rail depending on window dimensions, integrating Navigation 3 decorators and view model store entries [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:63-117]().

**Manager Initialization and Service Location**
```mermaid
graph TD
    subgraph "Manager Process"
        MA["MainActivity.onCreate\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:30-90]"] --> SL["ServiceLocator.attach\n[manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-101]"]
        SL --> DC["DaemonClient\n[manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt]"]
        SL --> REPO["ModuleRepository / RepoRepository\n[manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:117-133]"]
    end
    subgraph "Daemon Process"
        IMS["IManagerService Stub\n[org.matrix.vector.ipc.IManagerService]"]
    end
    DC -.->|Binder Transaction| IMS
```
Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:30-90](), [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-133]()

### Navigation and UI Shell Structure

Navigation within the manager uses Navigation 3 combined with custom panel stores. `VectorApp` manages the top-level route definitions (`TOP_LEVEL_DESTINATIONS`), deep link resolution (`DeepLink`), and floating panel configurations (`VectorFloatingNavSettings`) [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]().

**App Shell and Navigation Routing**
```mermaid
graph LR
    VA["VectorApp\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]"] --> NSS["NavigationSuiteScaffold"]
    NSS --> Nav["rememberNavigator\n[manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt]"]
    Nav --> Disp["NavDisplay\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:23]"]
    Disp --> Screens["Destination Screens\n(HomeScreen, ModulesScreen, etc.)"]
```
Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]()

### Debug Demo Build

The manager includes a dedicated debug source set (`src/debug`) featuring `DemoActivity` and `FakeManagerService`. This allows developers and reviewers to test UI behavior across various unhealthy or edge-case device states (e.g., missing sepolicy, broken dex2oat inlining, daemon disconnects) without modifying actual system state or requiring a rooted device [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt:38-55](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt:16-43]().

---

### Subsystems and Child Pages

For detailed technical documentation on specific manager subsystems, refer to the child pages below:

*   **[Screens and Navigation](#9.1)** — `manager/ui/screens` and `navigation/Route.kt`: HomeScreen, SystemStatusScreen, CrashTraceScreen, TroubleshootScreen, CanaryScreen, TOP_LEVEL_DESTINATIONS, and `manager-ui` navigation wrappers.
*   **[Module Management and Scopes](#9.2)** — ModulesScreen/ModulesViewModel, ModuleRow and PackageRow components, PackageActionMenu, ScopeScreen, ScopeViewModel, AppRepository, and ModuleInstaller.
*   **[Module Store and Repository](#9.3)** — `manager-ui/store/`: RepoScreen, RepoDetailsScreen/ViewModel, RepoModels, StoreDataSource, release markdown rendering, and GitHub repositories.
*   **[Logs and Diagnostics](#9.4)** — Log pipeline (`VectorLogSource`), `manager-ui/logs/` (LogsScreen, LogsViewModel, LogModel, LogFacetCounter, WriterLabeler), bug-report archives, and crash trace recording.
*   **[Framework Update and Canary Channel](#9.5)** — FrameworkUpdateScreen/ViewModel, FrameworkUpdateRepository, FlashStep pipeline, BuildStamp, CanaryLayout, VersionHistory, ManagerInstaller, and LaunchShortcut.
*   **[Theming, Ambience and Shared UI Components](#9.6)** — `manager-ui/theme/` and `appearance/` packages, ambience renderers (Snow, Maze, Circuit, Matrix), HomeAppearanceSheet, ColorWheel, StatusHeader, TabbedListPanel, and shared composables.
*   **[Settings, Networking and Localization](#9.7)** — SettingsRepository, DohSettingSection with VectorDns and HttpClientFactory, LocaleController, LanguageSheet, and Crowdin-managed translations.

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:1-317](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:1-134](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:1-278](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt:1-161](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt:1-330]()

---

# Page: Screens and Navigation

# Screens and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/Clipboard.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/Clipboard.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LocaleController.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LocaleController.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanelStore.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanelStore.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/LaunchShortcut.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/LaunchShortcut.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeViewModel.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/SystemStatusScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/SystemStatusScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt)

</details>



The Vector manager application (`org.matrix.vector.manager`) is built entirely with Jetpack Compose and **Navigation 3**, moving away from legacy XML fragments and monolithic activities. Navigation 3 models the back stack as a flat, observable list of strongly typed `NavKey` instances (`Route` objects), allowing parameters to be passed directly as constructor arguments without URL parsing or string extraction.

## Navigation 3 Routes and Top-Level Destinations

All navigation targets implement the `Route` serializable interface [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:21](). Top-level destinations are defined as `TopLevelRoute` objects [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:37-45](), exposed via `TOP_LEVEL_DESTINATIONS` [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:88-111]().

### Key Routes
*   **`TopLevelRoute.Home`**: The front page of the project, displaying framework status and the commit timeline [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:38]().
*   **`TopLevelRoute.Modules`**: Installed modules management [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:40]().
*   **`TopLevelRoute.Store`**: Online module repository ("cloud download") [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:42]() [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:97-104]().
*   **`TopLevelRoute.Logs`**: System log viewer and streaming [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:44]().
*   **`Scope(packageName, userId)`**: Configures which applications a specific module may hook [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:47]().
*   **`SystemStatus`**: Device, framework health, and diagnostic details [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:51]().
*   **`CrashTrace`**: Views the newest recorded crash frame-by-frame [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:60]().
*   **`Canary`**: Lists CI prereleases and recent commit spans for testing [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:72]().
*   **`Troubleshoot`**: Troubleshooting guidelines, bug report log exports (`writeBugReportTo`), and GitHub issue tracker access [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:75]().
*   **`FrameworkUpdate(versionCode)`**: View release notes and flash framework updates live [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:83]().
*   **`Web(url)`**: Embedded GitHub and documentation viewer [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:86]().

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:1-111]()

---

## HomeScreen and Commit Timeline

`HomeScreen` functions as the dashboard of the project, addressing framework health and recent project activity [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt:124-134]().

*   **Status Header**: Displays framework health state (`FrameworkStatus`), checking for issues like `SepolicyNotLoaded`, `SystemServerNotInjected`, or `Dex2oatWrapperBroken` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeViewModel.kt:33-46]().
*   **Commit Timeline (`CommitRow`)**: A vertical rail showing repository activity over a configurable span (defaulting to six months). Node fills denote authorship: community contributions are highlighted with filled nodes [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt:53-64](). Inline chips present short SHAs and pull request numbers (`#$it`) without layout fragmentation [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt:91-112]().

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt:124-140](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeViewModel.kt:33-75](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt:53-112]()

---

## System Status, Troubleshoot and Diagnostics

### SystemStatusScreen
`SystemStatusScreen` consolidates all diagnostic metrics required for a bug report. It queries `HomeViewModel` for framework status, presence (`ManagerPresence`), and detects whether shortcut pinning or parasitic installation states are active [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/SystemStatusScreen.kt:88-110](). It provides an English translation view for exporting status dumps via the clipboard for maintainer triage [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/SystemStatusScreen.kt:116-125]().

### CrashTraceScreen
Reads the newest recorded crash from `CrashRecorder.newest(context)`, rendering stack traces frame-by-frame via `stackTraceItems` and allowing individual frame copying or full log dumping [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt:39-125]().

### TroubleshootScreen
Provides pre-bug-report checklists and export utilities. Users can invoke `ServiceLocator.daemon.writeBugReportTo(fd)` via system document pickers to generate and save a complete debug archive zip file [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt:60-116]().

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/SystemStatusScreen.kt:88-125](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt:39-125](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt:60-116]()

---

## Canary and Framework Update Screens

### CanaryScreen
Lists CI prerelease builds (`CanaryItem.Build`) associated with rolling `canary-<versionCode>` releases. Rather than downloading artifacts anonymously (which fails GitHub's authentication requirements for Actions artifacts), canary builds leverage public prerelease assets [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt:64-84](). Each row calculates fix counts between builds using git commit ranges to provide actionable metrics for testers.

### FrameworkUpdateScreen
Combines release notes and live flashing status into a unified screen to prevent navigation away during installation progress [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt:82-91](). It coordinates update states, variant pickers (`VariantPicker`), history sheets (`VersionHistorySheet`), and terminal output panes.

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt:64-84](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt:82-91]()

---

## Manager-UI Navigation Package

The shared `manager-ui` component library provides underlying navigation primitives:
*   **`Navigator`**: Manages stack transitions and back press handling.
*   **`NavPanels` & `NavPanelStore`**: Persists tab visibility, order, and configuration in `SettingsRepository`.
*   **`FloatingPanelNav`**: Manages floating and overlay navigational panels.

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:1-111]()

---

## UI Architecture Diagram

**Diagram: Navigation and Screen Entity Mapping**
```mermaid
graph TD
    subgraph "Navigation3Layer"
        SK["Route"]
        TLR["TopLevelRoute"]
        TOP["TOP_LEVEL_DESTINATIONS"]
    end

    subgraph "PrimaryScreens"
        HS["HomeScreen"]
        SS["SystemStatusScreen"]
        CS["CrashTraceScreen"]
        TS["TroubleshootScreen"]
        CANS["CanaryScreen"]
        FUS["FrameworkUpdateScreen"]
        SCO["ScopeScreen"]
    end

    subgraph "ViewModelsAndRepositories"
        HVM["HomeViewModel"]
        FVM["FrameworkUpdateViewModel"]
        SVM["ScopeViewModel"]
    end

    SK --> TLR
    TLR --> TOP
    TOP --> HS
    SK --> SS
    SK --> CS
    SK --> TS
    SK --> CANS
    SK --> FUS
    SK --> SCO

    HS --> HVM
    FUS --> FVM
    SCO --> SVM
```
Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt:1-111](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeViewModel.kt:1-75](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt:94-111]()

---

# Page: Module Management and Scopes

# Module Management and Scopes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/res/drawable/ic_statue_monochrome.xml](daemon/src/main/res/drawable/ic_statue_monochrome.xml)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/update/VersionHistory.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/update/VersionHistory.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/model/ManagerCopy.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/model/ManagerCopy.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ModuleInstaller.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ModuleInstaller.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ipc/InstallResult.kt](manager/src/main/kotlin/org/matrix/vector/manager/ipc/InstallResult.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesViewModel.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt)

</details>



The Module Management subsystem coordinates the entire lifecycle of Xposed modules within the Vector framework. This encompasses module discovery, multi-user scoping, application target filtering, interactive package action sheets, and ahead-of-time (AOT) re-optimization tasks like `dex2oat` manipulation.

## ModulesScreen and ModulesViewModel

The `ModulesScreen` serves as the primary interface for inspecting and configuring installed modules [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt:140](). It relies on `ModulesViewModel` to interface with the background daemon and repository layers [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesViewModel.kt]().

`ModulesViewModel` maintains state flows for installed modules, filtering states, and sorting preferences across multi-user profiles. Enabled modules automatically sort to the top of the list, while disabled entries appear dimmed and update their text styling to indicate their inactive or incompatible states [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt:144]().

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt:1-1280` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesScreen.kt:1-1279]()
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesViewModel.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ModulesViewModel.kt]()

## ModuleRow and PackageRow Components

`ModuleRow` is a shared Compose component defined in `manager-ui` that standardizes module presentation across both Vector and external tool integrations like LSPatch [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:52]().

Key layout aspects of `ModuleRow`:
- **State Coloring**: The module's own name carries its running state via `nameColor` (accent color when running, error color when framework requirements fail) [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:55]().
- **Reach Display**: The bottom-right `IconCluster` visualizes the module's scope (the target apps it hooks) or an app's reach (the modules hooking it) [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:66]().
- **Flexible Collapsing**: Optional parameters such as `note`, `reachIcons`, `reachLeading`, and `reachStart` collapse gracefully when unused [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:60]().

Sources:
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:1-277` [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:1-276]()

## PackageActionMenu and PackageActionSheet

Long-pressing a module or a target package opens `PackageActionSheet`, which provides administrative actions over the target application [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt:139](). 

Supported actions include:
- **Open / App Info**: Launching the package or opening system settings.
- **Soft Reboot**: Restarting the runtime environment to apply framework changes.
- **Force Stop**: Terminating running background processes of the package.
- **Re-optimize**: Clearing ART profile data and triggering `dex2oat` re-compilation. This is essential for undoing method inlining, which otherwise prevents hooks from firing [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt:133]().
- **Uninstall / Multi-user Install**: Managing package presence across profiles.

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt:1-936` [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/PackageActionMenu.kt:1-935]()

## ScopeScreen and the Draft/ApplyBar Flow

`ScopeScreen` configures the set of applications a module is permitted to hook [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:135](). Because the daemon rewrites and validates the entire scope configuration file on disk wholesale during commits rather than handling incremental writes, user edits are staged locally as a **draft** [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:136]().

An `ApplyBar` displays delta counters (e.g., *3 to add, 1 to remove*) before committing changes via `ScopeViewModel` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:139]().

Title: "Scope Draft and Commit Data Flow"
```mermaid
graph TD
    User["User Interactions"] -->|"Toggle App Checkbox"| ScopeScreen["ScopeScreen.kt"]
    ScopeScreen -->|"Update Local Draft"| ScopeViewModel["ScopeViewModel.kt"]
    ScopeViewModel -->|"Compute Deltas"| ApplyBar["ApplyBar UI Component"]
    ApplyBar -->|"Click Apply"| ScopeViewModel
    ScopeViewModel -->|"Batch Write Scope"| DaemonClient["DaemonClient (IPC)"]
    DaemonClient -->|"Rebuild Config & Re-optimize"| VectorDaemon["VectorDaemon (Root Process)"]
```
Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:1-1092` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:1-1091]()

## ScopeOrigin Semantics

`ScopeOrigin` categorizes target applications within scopes to help users distinguish between regular applications, system framework targets (`android`), recommended module targets, and other installed Xposed modules [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](). Virtualizing the system package (`android`, UID 1000) allows modules to inject hooks into core system server processes.

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:1-1092` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt:1-1091]()

## AppRepository

`AppRepository` fetches, caches, and synchronizes the list of installed applications across all device users via the daemon client [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt:21]().

To mitigate performance issues during heavy UI rendering (such as concurrent scope searches or package enumerations), `AppRepository` implements:
- **Shared In-Flight Coroutines**: Concurrent callers join a single active `Deferred` enumeration task rather than spawning duplicate binder transactions [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt:46]().
- **Generation Tracking**: An atomic generation counter invalidates stale cache writes when package addition, replacement, or removal broadcasts arrive [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt:32]().

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt:1-253` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/AppRepository.kt:1-252]()

## ModuleInstaller and InstallResult

`ModuleInstaller` handles the parsing and deployment of downloaded module archives (`.zip` files). It verifies module metadata (`module.prop`, modern descriptor lists like `META-INF/xposed/java_init.list`, or legacy manifests) and pushes payloads to the daemon for installation [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ModuleInstaller.kt]().

`InstallResult` encapsulates the outcome of the installation process, returning status codes representing success, signature verification failures, unsupported API requirements, or I/O errors during extraction [manager/src/main/kotlin/org/matrix/vector/manager/ipc/InstallResult.kt]().

Title: "Module Discovery and Caching Flow"
```mermaid
graph TD
    ModulesScreen["ModulesScreen.kt"] -->|"Request List"| ModulesViewModel["ModulesViewModel.kt"]
    ModulesViewModel -->|"Query Apps"| AppRepository["AppRepository.kt"]
    AppRepository -->|"Check Cache & Mutex"| CacheCheck{"Cache Valid?"}
    CacheCheck -- "No" | "In-Flight Job" --> DaemonFetch["DaemonClient.getInstalledPackagesFromAllUsers"]
    DaemonFetch -->|"Package Metadata"| AppRepository
    CacheCheck -- "Yes" --> ReturnApps["Return Cached AppInfo List"]
    AppRepository --> ReturnApps
    ReturnApps --> ModulesViewModel
    ModulesViewModel --> ModulesScreen
```
Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ModuleInstaller.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ModuleInstaller.kt]()
- `manager/src/main/kotlin/org/matrix/vector/manager/ipc/InstallResult.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ipc/InstallResult.kt]()

---

# Page: Module Store and Repository

# Module Store and Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/res/drawable/ic_statue_monochrome.xml](daemon/src/main/res/drawable/ic_statue_monochrome.xml)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubRepository.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubRepository.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/model/ManagerCopy.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/model/ManagerCopy.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ipc/PackageBroadcasts.kt](manager/src/main/kotlin/org/matrix/vector/manager/ipc/PackageBroadcasts.kt)

</details>



The Module Store and Repository subsystem provides an integrated online marketplace for discovering, viewing, and downloading Vector modules. It implements backend-agnostic data sources (`StoreDataSource`), robust network fetching with disk caching via `OkHttpClient`, offline-first GitHub activity tracking (`GitHubRepository`), and Jetpack Compose-based UI screens (`RepoScreen`, `RepoDetailsScreen`) with Markdown and HTML rendering.

---

## 1. Repository Data Sources and Core Models

The store's data layer separates remote catalogue synchronization from local device state. `RepoRepository` implements the `StoreDataSource` interface, coordinating network requests across mirrors and local cache policies.

### RepoRepository Implementation
`RepoRepository` maintains state flows for the online catalogue (`StoreCatalog`), refresh status (`isRefreshing`), and installed module versions (`installedVersions`) [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt:56-71](). 
- **Mirror Lists**: Catalogue lists use defined mirror endpoints (`LIST_MIRRORS`) to bypass restricted endpoints while falling back gracefully.
- **Caching**: Requests use explicit `CacheControl` directives, leveraging OkHttp's disk cache. Pull-to-refresh (`refresh(force = true)`) bypasses cache constraints `[manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt:93-106]()`. If all mirrors fail, requests fall back to `CacheControl.FORCE_CACHE` to serve offline data `[manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt:116-124]()`.

### GitHubRepository
`GitHubRepository` handles community feeds, commit archives, and repository metadata (`github_feed.json`, `github_history.ndjson`, `github_repo.json`) [manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubRepository.kt:30-46](). It operates offline-first, falling back to cached disk state when network connectivity fails [manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubRepository.kt:19-22]().

```mermaid
graph TD
    subgraph "org.matrix.vector.manager.data.repository"
        RR["RepoRepository : StoreDataSource"]
        SF["_catalog : MutableStateFlow"]
        IR["_installed : StateFlow"]
    end

    subgraph "okhttp3"
        HTTP["OkHttpClient"]
        CACHE["Disk Cache"]
    end

    subgraph "org.matrix.vector.manager.data.github"
        GHR["GitHubRepository"]
        ARC["CommitArchive"]
    end

    RR -- "fetch catalog" --> HTTP
    HTTP -- "read/write" --> CACHE
    RR -- "updates" --> SF
    RR -- "monitors daemon service" --> IR
    GHR -- "loads feed & commits" --> ARC
```
**Sources:** [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/RepoRepository.kt:49-145](), [manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubRepository.kt:23-61]()

---

## 2. Store UI Screens and ViewModels

The store UI is built entirely with Jetpack Compose, dividing browsing into a catalogue list and a detailed inspect-and-install screen.

### RepoScreen and RepoViewModel
`RepoScreen` provides the primary browsing interface [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt:89](). It observes `RepoViewModel` to manage search queries, sorting preferences, update badges, and pull-to-refresh events via `PullToRefreshBox` [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt:95-127](). Empty states and loading indicators are handled reactively based on catalogue availability [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt:120-142]().

### RepoDetailsScreen and RepoDetailsViewModel
`RepoDetailsScreen` renders full metadata for a selected module, including description tabs, README HTML/Markdown views, release history, and installation flows [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt:113](). Installs run on an independent supervisor scope (`backgroundScope`) to survive back-navigation and configuration changes [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt:123-126]().

```mermaid
graph TD
    subgraph "org.matrix.vector.ui.store"
        RS["RepoScreen"]
        RVM["RepoViewModel"]
        RDS["RepoDetailsScreen"]
        RDVM["RepoDetailsViewModel"]
    end

    subgraph "Data Layer"
        SDS["StoreDataSource"]
        HOS["StoreInstallHost"]
    end

    RS -- "observes" --> RVM
    RVM -- "queries" --> SDS
    RS -- "onModuleClick" --> RDS
    RDS -- "observes" --> RDVM
    RDVM -- "fetches details" --> SDS
    RDVM -- "executes install" --> HOS
```
**Sources:** [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoScreen.kt:89-151](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/store/RepoDetailsScreen.kt:113-140]()

---

## 3. Shared Store UI Components and Typography

Store screens share standard Vector UI components to maintain consistency across the manager application.

### ModuleRow
`ModuleRow` renders individual module entries with iconography, name color states, description/note slots, and reach indicator clusters [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:75-114](). It utilizes `IntrinsicSize.Min` to align badge layouts and bottom reach bands correctly [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:124-127]().

### ScrollingLabel and UpdatableVersion
- **`ScrollingLabel`**: Implements single-line marquee scrolling with a pre-configured pause delay (`PAUSE_MS = 2000`) and pass count (`PASSES = 1`) to handle long module names and version strings without breaking layout boundaries [manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt:43-56]().
- **`UpdatableVersion`**: Combines version text with an animated breathing update icon (`ArrowCircleUp`) when a newer release is detected [manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt:48-81]().

```mermaid
graph LR
    subgraph "org.matrix.vector.ui"
        MR["ModuleRow"]
        SL["ScrollingLabel"]
        UV["UpdatableVersion"]
    end

    subgraph "Usage"
        RS["RepoScreen / ModulesScreen"]
        RDS["RepoDetailsScreen"]
    end

    RS -- "renders items via" --> MR
    MR -- "displays titles with" --> SL
    RS -- "displays versions with" --> UV
    RDS -- "displays details with" --> SL
```
**Sources:** [manager-ui/src/main/kotlin/org/matrix/vector/ui/ModuleRow.kt:75-128](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/ScrollingLabel.kt:43-57](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/UpdatableVersion.kt:48-95]()

---

# Page: Logs and Diagnostics

# Logs and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogFacetCounter.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogFacetCounter.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogModel.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogModel.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogSource.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogSource.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsScreen.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsScreen.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsViewModel.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsViewModel.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/WriterLabeler.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/WriterLabeler.kt)
- [manager-ui/src/main/res/values/strings_logs.xml](manager-ui/src/main/res/values/strings_logs.xml)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/VectorLogSource.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/VectorLogSource.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/components/CommitTimeline.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/navigation/Route.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateScreen.kt)

</details>



## Purpose and Scope

This page documents the logging and diagnostic pipeline in the Vector framework manager. The subsystem handles random-access log reading, UI rendering via state machines, log facet counting, uid resolution, bug-report archive generation (`su`/`tar`), and crash trace recording.

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsScreen.kt`

---

## 1. Random-Access Log Indexing (`LogFile`)

The daemon rotates log files at 4 MB per part. To prevent memory exhaustion within the `com.android.shell` process, `LogFile` implements a random-access window over log descriptors without loading entire files into `String` heaps.

- `LogFile.index()` scans file bytes for newline characters (`'\n'`) and records absolute line offsets into a `LongArray` [manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt:59-88]().
- `LogFile.readRows()` translates sparse line selections into `LogRow` structures using 256 KB buffered blocks [manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt:98-106]().
- File descriptors are managed via `ParcelFileDescriptor.AutoCloseInputStream` to prevent duplicate-close faults [manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt:45]().

```mermaid
graph TD
    UserRequest["User Opens Logs Tab"] --> LogFileIndex["LogFile.index() scans bytes for '\\n'"]
    LogFileIndex --> OffsetTable["LongArray stores absolute line start offsets"]
    OffsetTable --> ReadRows["LogFile.readRows() materializes window via FileChannel"]
    ReadRows --> LogRowOutput["Returns List<LogRow> to LogsViewModel"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Log Indexing and Windowing Pipeline (Natural Language to Code Entity)*

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/data/log/LogFile.kt`

---

## 2. Log Source Integration (`VectorLogSource`)

The manager abstracts log providers through the `LogSource` interface, implemented in `VectorLogSource`. It manages two distinct log streams: module events (`LogTab.MODULES`) and full daemon verbose output (`LogTab.VERBOSE`) [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogSource.kt:30-34]().

- `VectorLogSource` communicates with the root daemon to list rotated parts, query verbose configuration preferences, trigger log rotation or clearing, and export bug-report archives via parcel file descriptors [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogSource.kt:70-99]().

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/VectorLogSource.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogSource.kt`

---

## 3. UI Logs Subsystem (`logs/` Package)

The shared UI logging subsystem consists of `LogsScreen`, `LogsViewModel`, and supporting model classes located in the `manager-ui` module.

- `LogsViewModel` maintains a separate state machine (`Pane`) for each log tab, ensuring that scrolling, filtering, and window paging operate concurrently off the main thread [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsViewModel.kt:129-152]().
- `LogQuery` and `LogFacetCounter` evaluate filtering criteria and count intersecting log levels, tags, and UIDs in a single scanning pass over the file [manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogFacetCounter.kt:17-36]().
- `WriterLabeler` resolves numerical process UIDs into human-readable package or process names.

```mermaid
graph TD
    LogsScreen["LogsScreen.kt (Composables)"] --> LogsVM["LogsViewModel.kt (Pane State Machine)"]
    LogsVM --> LogSourceInterface["LogSource.kt / VectorLogSource"]
    LogSourceInterface --> LogFileEngine["LogFile.kt (Random-Access Window)"]
    LogFileEngine --> FacetCounter["LogFacetCounter.kt (Single-Pass Filtering)"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: UI Log Subsystem Architecture*

Sources:
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsScreen.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogsViewModel.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogModel.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/LogFacetCounter.kt`
- `manager-ui/src/main/kotlin/org/matrix/vector/ui/logs/WriterLabeler.kt`

---

## 4. Bug-Report Archive Export (`TroubleshootScreen`)

Diagnostics and troubleshooting utilities are exposed via `TroubleshootScreen`, which allows users to export complete system log archives.

- When the daemon is active, `TroubleshootScreen` prompts the user for a document destination and invokes `ServiceLocator.daemon.writeBugReportTo(fd)` through a content resolver file descriptor [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt:90-116]().
- If the daemon is unreachable, users can fall back to direct file extraction using `su`/`tar` routines against internal framework log directories.

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/report/TroubleshootScreen.kt`

---

## 5. Crash Trace Recording (`CrashTraceScreen`)

The framework records fatal application and daemon crashes to persistent storage.

- `CrashTraceScreen` reads the newest recorded crash trace from disk, parsing stack frames frame-by-frame.
- Because the route carries no state arguments, it survives process termination caused by fatal exceptions, allowing users to inspect stack traces immediately upon manager restart.

Sources:
- `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/CrashTraceScreen.kt`

---

# Page: Framework Update and Canary Channel

# Framework Update and Canary Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/README.md](manager/README.md)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubModels.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/github/GitHubModels.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/model/BuildStamp.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/model/BuildStamp.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/CanaryLayout.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/CanaryLayout.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryViewModel.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt)

</details>



## Purpose and Scope

This page documents the framework update pipeline, release channel classification, Canary channel data flow, and self-installation mechanics within the Vector manager application. It details how the manager resolves available updates, handles channel divergence (canaries vs. stable releases), parses build stamps, coordinates the flashing pipeline, and provisions Vector's own manager package through system bindings.

Sources: `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt:1-133](), `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt:1-244](), `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt:1-385]()

---

## 1. Framework Update Core Logic and Repository

The update framework is driven by `FrameworkUpdateRepository`, which avoids persistent user channel preferences. Instead, the channel is dynamically derived from the device's installed build version code and the remote GitHub release catalog.

### Channel Derivation and Freshness

A build is classified as a canary if either condition holds:
1. A release with tag `canary-<versionCode>` exists for the exact installed version code.
2. The installed version code is strictly greater than the newest stable release (capturing aged-out canaries and local development builds).

`FrameworkUpdateRepository` exposes a `StateFlow<FrameworkUpdateState>` containing the installation status, available updates, full catalog, and channel flags.

```mermaid
graph TD
    A["GitHubRepository.frameworkReleases"] -->|Fetch catalog| B[FrameworkUpdateRepository]
    B -->|Determine newestStable| C{Installed on Canary?}
    C -->|Yes| D["Offer newest release (Stable or Canary)"]
    C -->|No| E["Offer newest Stable release only"]
    D --> F[FrameworkUpdateState]
    E --> F
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `FrameworkUpdateRepository` release processing.*

### Build Stamp Parsing

Because version codes (`git rev-list --count`) collide across distinct branches or forks sharing the same commit depth, version comparisons use `BuildStamp`. `buildStamp(reported: String)` parses suffixes to isolate commit hashes from local modifications or repository origins.

*   `93d66473` — Local build of a clean tree.
*   `93d66473-JingMatrix-Vector` — CI build from `JingMatrix/Vector`.
*   `93d66473+thinkpad` — Local build with uncommitted changes.

`BuildStamp.isCommit(other: String?)` validates prefix matches between abbreviated local stamps and full GitHub release SHAs without comparing repository strings, preventing false divergence warnings on forks.

Sources: `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/FrameworkUpdateRepository.kt:1-133](), `manager/src/main/kotlin/org/matrix/vector/manager/data/model/BuildStamp.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/model/BuildStamp.kt:1-74]()

---

## 2. Update Screen and View Model

`FrameworkUpdateViewModel` coordinates between `FrameworkUpdateRepository`, `ManagerInstaller`, and `ServiceLocator.settings` to expose UI state flows for release selection, variant tracking, and root capabilities.

### Root State Validation

`RootState` evaluates the daemon's reported root implementation code (`IManagerService.ROOT_MAGISK`, `ROOT_KERNELSU`, `ROOT_APATCH`) to determine whether automatic flashing is supported.

| Root Code Constant | Meaning | Flashing Supported | UI Action / Label |
| :--- | :--- | :--- | :--- |
| `ROOT_MAGISK` | Magisk environment active | Yes | Direct flash pipeline |
| `ROOT_KERNELSU` | KernelSU active | Yes | Direct flash pipeline |
| `ROOT_APATCH` | APatch active | Yes | Direct flash pipeline |
| `ROOT_NONE` | No root manager found | No | Prompt user to install root |
| `ROOT_MULTIPLE` | Multiple root managers detected | No | Prompt user to resolve root conflict |
| `ROOT_UNKNOWN` | Daemon unavailable or unrecognized | No | Report status unknown |

Sources: `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/update/FrameworkUpdateViewModel.kt:1-244]()

---

## 3. Canary Channel Layout and ViewModel

`CanaryScreen` and `CanaryViewModel` combine GitHub release preresult data with closed issue telemetry and commit histories.

### Canary Data Pipeline

`CanaryLayout.build()` constructs a `CanaryBoard` containing an overview and a list of `CanaryItem` entries. It calculates commits ahead by subtracting the installed version code from the newest canary version code and correlates closed issues via timestamps (`since = state.builtAt(feed)`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        CVM["CanaryViewModel"] -->|collects| FEED["CommunityFeed (Disk/Network)"]
        CVM -->|collects| FUS["FrameworkUpdateState"]
        CVM -->|collects| ISS["List<ClosedIssue>"]
        CVM -->|invokes| CL["CanaryLayout.build()"]
        CL -->|produces| CB["CanaryBoard"]
        CB -->|renders| CS["CanaryScreen"]
    end
    
    style CVM fill:#fff,stroke:#000,stroke-width:1px
    style FEED fill:#fff,stroke:#000,stroke-width:1px
    style FUS fill:#fff,stroke:#000,stroke-width:1px
    style ISS fill:#fff,stroke:#000,stroke-width:1px
    style CL fill:#fff,stroke:#000,stroke-width:1px
    style CB fill:#fff,stroke:#000,stroke-width:1px
    style CS fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 2: Canary view model data composition pipeline.*

Sources: `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryScreen.kt:1-139](), `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryViewModel.kt` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/canary/CanaryViewModel.kt:1-91](), `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/CanaryLayout.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/CanaryLayout.kt:1-150]()

---

## 4. Manager Installer and Self-Provisioning

`ManagerInstaller` handles installing Vector's manager APK as an ordinary user application alongside its parasitic injection mode.

### Parasitic vs. Installed Modes

While Vector's manager runs injected inside `com.android.shell` by default, installing it as a standalone app provides:
* A persistent launcher icon and app list presence.
* Per-app notification permissions surviving reboots.
* Support for system shortcuts (`LaunchShortcut`).

### Signature Conflict Resolution

When a reader attempts to install an APK signed with a different key (such as installing a CI build over a locally compiled debug build), Android rejects the transaction with a signature mismatch. `ManagerInstaller` detects this and exposes `signatureConflict = true` in `ManagerInstallStep.Failed`.

`removeConflicting()` calls `daemon.uninstallPackage(BuildConfig.MANAGER_PACKAGE_NAME, IManagerService.ALL_USERS)` across all device profiles to clear stale installations before retrying.

Sources: `manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt` [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/ManagerInstaller.kt:1-385]()

---

# Page: Theming, Ambience and Shared UI Components

# Theming, Ambience and Shared UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager-ui/build.gradle.kts](manager-ui/build.gradle.kts)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/Clipboard.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/Clipboard.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LocaleController.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LocaleController.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanelStore.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanelStore.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt)

</details>



This page documents the `manager-ui` shared module and the manager application's appearance subsystem. The `manager-ui/` package provides a backend-agnostic Compose component library consumed by both Vector's manager app and LSPatch's manager via composite builds [manager-ui/build.gradle.kts:1-5](). It encompasses theme configurations, ambient background renderers, navigation infrastructure, and shared UI primitives such as snackbars, app icon caches, clipboards, and language selection sheets.

---

## 1. `manager-ui` Build Configuration and Proguard Rules

The `manager-ui` module is structured as an Android library plugin utilizing Compose compiler extensions with opt-ins for Material 3 and Expressive APIs [manager-ui/build.gradle.kts:6-24](). It exports Navigation 3 runtimes (`api(libs.androidx.navigation3.runtime)`) because navigation keys and backstacks appear in its public signatures [manager-ui/build.gradle.kts:38-40]().

To protect reflective entry points and serialization layers across release builds, the manager app defines specific R8 Proguard rules in `manager/proguard-rules.pro`:
*   **Constants & Binder Handshake**: Preserves `org.matrix.vector.manager.Constants` and its `setBinder(IBinder)` method, which is invoked reflectively by the zygisk hooker across the process boundary [manager/proguard-rules.pro:1-8]().
*   **Activity Entry**: Retains `org.matrix.vector.manager.ui.MainActivity` constructors for intent redirection by `ParasiticManagerHooker` [manager/proguard-rules.pro:10-11]().
*   **AIDL & Serialization**: Keeps all classes under `org.matrix.vector.ipc.**`, `rikka.parcelablelist.**`, kotlinx.serialization serializers, Gson data models, enum `values()`/`valueOf()` methods, and `Parcelable` `CREATOR` fields to prevent runtime `BadParcelableException` during process death state restoration [manager/proguard-rules.pro:13-48]().

**Build and Protection Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ReleaseBuild["Release Build with R8 Shrinking"]
    end

    subgraph "Code Entity Space"
        Gradle["manager-ui/build.gradle.kts"]
        ProGuard["manager/proguard-rules.pro"]
        Constants["org.matrix.vector.manager.Constants"]
        MainActivity["org.matrix.vector.ui.MainActivity"]
        Parcelables["android.os.Parcelable CREATOR"]

        ReleaseBuild -->|Applies Rules| ProGuard
        ProGuard -->|Keeps| Constants
        ProGuard -->|Keeps| MainActivity
        ProGuard -->|Keeps| Parcelables
        Gradle -->|Configures Compose & Nav3| manager-ui
    end
```
*Sources: [manager-ui/build.gradle.kts:1-43](), [manager/proguard-rules.pro:1-48]*

---

## 2. Theming and Appearance Architecture

The appearance architecture allows users to configure the application's visual presentation immediately via `HomeAppearanceSheet` without restarting or losing scroll state [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:103]().

### `HomeAppearanceSheet` Controls
`HomeAppearanceSheet` exposes state flows from `ServiceLocator.settings` to govern:
*   **Theme Mode**: Resolved via `ThemeMode` (`System`, `Light`, `Dark`) combined with `isSystemInDarkTheme()` [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:110-123]().
*   **Dynamic Color & Amoled Black**: Toggles for Monet dynamic color schemes and pure black (`#000000`) surfaces for OLED efficiency [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:112-114]().
*   **Seed Color & Ambience**: Color seed selection (`seedColor`) and header/background ambience configuration (`headerAmbience`) [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:114-115]().
*   **Floating Navigation**: Toggles between standard navigation bars and floating ball navigation [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:116]().

*Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:103-125]*

---

## 3. Ambience Renderers

Vector features dynamic ambient background renderers mapped by `AmbienceKind`. These renderers provide subtle, animated visual background effects across headers and surfaces.
*   **Snow**: Renders falling particulate layers simulating drifting snow.
*   **Maze**: Generates procedural grid-based maze patterns.
*   **Circuit**: Draws animated PCB-like traces and signal nodes.
*   **Matrix**: Simulates cascading character columns reminiscent of digital rain.

*Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/home/HomeAppearanceSheet.kt:75]*

---

## 4. Shared UI Components and Navigation Primitives

The `manager-ui` library provides reusable composables designed for consistency and performance across manager interfaces.

### Snackbar Architecture
The snackbar subsystem uses `TonedSnackbarVisuals` to attach a `SnackbarTone` (`Neutral`, `Success`, `Working`, `Failure`) to standard `SnackbarHostState` messages [manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt:49-69]().
*   **`SharedSnackbarHost`**: Renders notifications on the app's raised surface with elevation instead of color inversion, leading with an identifying icon [manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt:78-136]().
*   **Working State Animation**: For `SnackbarTone.Working`, an infinite rotation transition animates a bolt icon to indicate active, ongoing operations [manager-ui/src/main/kotlin/org/matrix/vector/ui/Snackbar.kt:148-164]().

### Clipboard and App Icon Caching
*   **`copyToClipboard`**: Safely writes text to the system clipboard with fallback handling for restricted environments such as `com.android.shell` [manager-ui/src/main/kotlin/org/matrix/vector/ui/Clipboard.kt:1-22]().
*   **`AppIconCache` & `AppIcon`**: Implements a 12 megabyte bounded `LruCache` keyed by package name, UID, and pixel size (`sizePx`) [manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt:36-56](). It offloads drawable rasterization to `Dispatchers.IO` to ensure smooth scrolling in dense module and scope lists [manager-ui/src/main/kotlin/org/matrix/vector/ui/AppIcon.kt:25-91]().

### Navigation Panel Model and Floating Navigation (`FloatingPanelNav`)
*   **`NavPanels`**: Manages top-level destination ordering, visibility, and hiding constraints (`canHide`, `withHidden`, `withMoved`) [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt:19-72]().
*   **Serialization**: `encodeNavPanels` and `decodeNavPanels` serialize the panel arrangement into a delimited string (e.g., `"logs,home,!store,manage"`) for persistent storage [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt:75-119]().
*   **`FloatingPanelNav`**: Implements a draggable floating navigation ball that expands into a radial arc (`FAN_RADIUS`, `FAN_STEP`, `FAN_CONE`, `FAN_DEAD_ZONE`) upon touch hold or tap [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt:74-144](). It operates entirely within the app window bounds without requiring `SYSTEM_ALERT_WINDOW` permissions [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt:120-128]().

### Language Selection and Localization (`LanguageSheet`)
*   **`LanguageSheet`**: Displays available locales rendered in their native scripts [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt:55-68]().
*   **`RETIRED_CODES`**: Maps deprecated language codes (`in`, `iw`, `ji`) to modern BCP-47 tags (`id`, `he`, `yi`) to reconcile discrepancies between Java `Locale` and Android resource folder naming [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt:17-34]().
*   **`Translators`**: Matches translation contributors to their respective locales for attribution display [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/Translators.kt:5-34]().

**Shared UI and Navigation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User rearranges panels or selects language"]
    end

    subgraph "Code Entity Space"
        NavPanels["NavPanels.kt"]
        Store["NavPanelStore / Settings"]
        FloatingNav["FloatingPanelNav.kt"]
        LanguageSheet["LanguageSheet.kt"]
        LocaleCtrl["LocaleController"]
        
        UserAction -->|Drags / Taps| FloatingNav
        FloatingNav -->|Updates Order| NavPanels
        NavPanels -->|Encodes String| Store
        UserAction -->|Selects Locale| LanguageSheet
        LanguageSheet -->|Calls| LocaleCtrl
    end
```
*Sources: [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/NavPanels.kt:19-119](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/FloatingPanelNav.kt:74-144](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/locale/LanguageSheet.kt:61-138]*

---

# Page: Settings, Networking and Localization

# Settings, Networking and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [crowdin.yml](crowdin.yml)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/net/DohSettingSection.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/net/DohSettingSection.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/net/HttpClientFactory.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/net/HttpClientFactory.kt)
- [manager-ui/src/main/kotlin/org/matrix/vector/ui/net/VectorDns.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/net/VectorDns.kt)
- [manager-ui/src/main/res/values-ar/strings_network.xml](manager-ui/src/main/res/values-ar/strings_network.xml)
- [manager-ui/src/main/res/values-de/strings_network.xml](manager-ui/src/main/res/values-de/strings_network.xml)
- [manager-ui/src/main/res/values-es/strings_network.xml](manager-ui/src/main/res/values-es/strings_network.xml)
- [manager-ui/src/main/res/values-fa/strings_network.xml](manager-ui/src/main/res/values-fa/strings_network.xml)
- [manager-ui/src/main/res/values-fr/strings_network.xml](manager-ui/src/main/res/values-fr/strings_network.xml)
- [manager-ui/src/main/res/values-in/strings_network.xml](manager-ui/src/main/res/values-in/strings_network.xml)
- [manager/src/main/kotlin/org/matrix/vector/manager/data/repository/SettingsRepository.kt](manager/src/main/kotlin/org/matrix/vector/manager/data/repository/SettingsRepository.kt)
- [manager/src/main/res/values-ar/strings.xml](manager/src/main/res/values-ar/strings.xml)
- [manager/src/main/res/values-de/strings.xml](manager/src/main/res/values-de/strings.xml)
- [manager/src/main/res/values-es/strings.xml](manager/src/main/res/values-es/strings.xml)
- [manager/src/main/res/values-fa/strings.xml](manager/src/main/res/values-fa/strings.xml)
- [manager/src/main/res/values-it/strings.xml](manager/src/main/res/values-it/strings.xml)
- [manager/src/main/res/values-iw/strings.xml](manager/src/main/res/values-iw/strings.xml)
- [manager/src/main/res/values-ja/strings.xml](manager/src/main/res/values-ja/strings.xml)
- [manager/src/main/res/values-ko/strings.xml](manager/src/main/res/values-ko/strings.xml)
- [manager/src/main/res/values-pl/strings.xml](manager/src/main/res/values-pl/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)

</details>



## Purpose and Scope
This page details the implementation of user preferences persistence, secure networking infrastructure (including DNS-over-HTTPS support), runtime localization control, and the Crowdin-driven translation pipeline across the Vector manager application and the `manager-ui` shared component library.

---

## 1. Settings Persistence and Preferences
User preferences and application states within the Vector manager are centralized through repository patterns that abstract underlying persistent storage layers such as `SharedPreferences` or DataStore.

*   `SettingsRepository`: Coordinates the reading and writing of user configuration options, exposing reactive streams or state flows for UI components.
    *   Sources: `[manager/src/main/kotlin/org/matrix/vector/manager/data/repository/SettingsRepository.kt]()`

```mermaid
graph TD
    UI["UI Composables"] -->| "Collects State" | SR["SettingsRepository"]
    SR -->| "Reads/Writes" | Prefs["Encrypted SharedPreferences / DataStore"]
    SR -->| "Notifies" | Net["HttpClientFactory & DohSettingSection"]

    sub5["Sources: manager/src/main/kotlin/org/matrix/vector/manager/data/repository/SettingsRepository.kt"]
    style sub5 fill:none,stroke:none
```
Sources: `[manager/src/main/kotlin/org/matrix/vector/manager/data/repository/SettingsRepository.kt]()`

---

## 2. Secure Networking and DNS-over-HTTPS (DoH)
To ensure privacy and bypass network-level interference when fetching update metadata, community activity feeds, or module repositories, Vector implements a custom DNS-over-HTTPS (DoH) resolution layer alongside robust HTTP client configurations.

*   `HttpClientFactory`: Constructs configured `OkHttpClient` instances tailored with custom interceptors and DNS resolvers.
    *   Sources: `[manager-ui/src/main/kotlin/org/matrix/vector/ui/net/HttpClientFactory.kt]()`
*   `VectorDns`: Implements OkHttp's `Dns` interface to route domain name resolution queries through secure HTTPS endpoints.
    *   Sources: `[manager-ui/src/main/kotlin/org/matrix/vector/ui/net/VectorDns.kt]()`
*   `DohSettingSection`: Provides the user-facing Compose settings interface for toggling and configuring DNS-over-HTTPS options.
    *   Sources: `[manager-ui/src/main/kotlin/org/matrix/vector/ui/net/DohSettingSection.kt]()`

```mermaid
graph TD
    Client["OkHttpClient"] -->| "Queries Domain" | VD["VectorDns (org.matrix.vector.ui.net.VectorDns)"]
    VD -->| "HTTPS DoH Request" | DoHServer["Secure DoH Upstream Provider"]
    UI_Net["DohSettingSection"] -->| "Updates Preference" | Settings["SettingsRepository"]
    Settings -->| "Rebuilds Client" | HCF["HttpClientFactory (org.matrix.vector.ui.net.HttpClientFactory)"]

    sub6["Sources: manager-ui/src/main/kotlin/org/matrix/vector/ui/net/VectorDns.kt(), manager-ui/src/main/kotlin/org/matrix/vector/ui/net/HttpClientFactory.kt(), manager-ui/src/main/kotlin/org/matrix/vector/ui/net/DohSettingSection.kt()"]
    style sub6 fill:none,stroke:none
```
Sources: `[manager-ui/src/main/kotlin/org/matrix/vector/ui/net/VectorDns.kt](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/net/HttpClientFactory.kt](), [manager-ui/src/main/kotlin/org/matrix/vector/ui/net/DohSettingSection.kt]()`

---

## 3. Localization and Runtime Language Switching
Vector supports multi-language capabilities decoupled from system-level locale configurations, enabling users to switch languages directly within the manager interface.

*   `LocaleController`: Manages application-level locale overrides and applies context wrappers for runtime language changes.
*   `LanguageSheet`: A bottom sheet composable allowing users to select their preferred language from a list of available translations.
*   `Translators`: Utility components and UI elements acknowledging community contributors and translation maintainers.

```mermaid
graph TD
    LS["LanguageSheet"] -->| "Selects Language" | LC["LocaleController"]
    LC -->| "Applies Override" | AppCtx["Context Wrapper / Configuration Update"]
    AppCtx -->| "Recreates" | UI["Manager UI Composition"]

    sub7["Sources: manager-ui/src/main/res/values/strings_language.xml()"]
    style sub7 fill:none,stroke:none
```
Sources: `[manager-ui/src/main/res/values/strings_language.xml]()`

---

## 4. Translation Pipeline and Crowdin Integration
Localization strings across both the `manager` module and the shared `manager-ui` library are synchronised and maintained externally via Crowdin.

*   `crowdin.yml`: Defines project identifiers, base paths, file translation mappings, and Android-to-ISO language code mappings (`two_letters_code` overrides for regional codes such as `he` to `iw`, `id` to `in`, and `pt-BR` to `pt-rBR`).
    *   Sources: `[crowdin.yml:1-73]()`
*   `.github/workflows/crowdin.yml`: Automates source string uploads and translation downloads via GitHub Actions on push to the `master` branch or manual workflow dispatches, tracking specific resource files across modules.
    *   Sources: `[.github/workflows/crowdin.yml:1-38]()`

```mermaid
graph TD
    GH["GitHub Repository (master branch)"] -->| "Triggers on strings update" | Action["GitHub Actions Workflow (.github/workflows/crowdin.yml)"]
    Action -->| "Reads Configuration" | CYML["crowdin.yml"]
    CYML -->| "Uploads/Downloads Sources" | Crowdin["Crowdin Translation Platform"]
    Crowdin -->| "Exports values-{lang}/strings*.xml" | GH

    sub8["Sources: crowdin.yml:1-74(), .github/workflows/crowdin.yml:1-39()"]
    style sub8 fill:none,stroke:none
```
Sources: `[crowdin.yml:1-73](), [.github/workflows/crowdin.yml:1-38]()`

Resource sets are structured across multiple XML files to modularize keys:
*   `manager/src/main/res/values/strings.xml`: Core manager app strings (`[manager/src/main/res/values/strings.xml:1-116]()`, translations under `[manager/src/main/res/values-pl/strings.xml:1-108]()`, `[manager/src/main/res/values-ja/strings.xml]()`, etc.).
*   `manager-ui/src/main/res/values/strings_appearance.xml`, `strings_language.xml`, `strings_logs.xml`, `strings_modules.xml`, `strings_nav.xml`, `strings_network.xml`, `strings_store.xml`, `strings_trace.xml`: Modular UI string bundles mapped in `[crowdin.yml:38-69]()`.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)

</details>



This page provides an overview of all external dependencies used by Vector, how they are managed as Git submodules, and how they are categorized into native C++ and Java/Kotlin integrations.

For detailed information on native libraries and their build configurations, see [Native Dependencies](#10.1). For details on Java-side utilities and manifest parsing, see [Java Dependencies: Commons Lang and AXML](#10.2).

---

## Submodule Strategy

All external dependencies are tracked as **Git submodules** declared in [.gitmodules:1-27](). This ensures that the framework is pinned to specific, verified commits of its dependencies, providing reproducible builds. 

The submodule roots are:

| Submodule Path | Remote URL |
|---|---|
| `external/lsplant` | `https://github.com/JingMatrix/LSPlant.git` [.gitmodules:1-3]() |
| `external/dobby` | `https://github.com/JingMatrix/Dobby.git` [.gitmodules:4-6]() |
| `external/fmt` | `https://github.com/fmtlib/fmt.git` [.gitmodules:7-9]() |
| `external/xz-embedded` | `https://github.com/tukaani-project/xz-embedded.git` [.gitmodules:10-12]() |
| `external/lsplt` | `https://github.com/JingMatrix/LSPlt` [.gitmodules:13-15]() |
| `services/libxposed` | `https://github.com/JingMatrix/libxposed-service.git` [.gitmodules:16-18]() |
| `xposed/libxposed` | `https://github.com/JingMatrix/libxposed-api.git` [.gitmodules:19-21]() |
| `external/apache/commons-lang` | `https://github.com/apache/commons-lang.git` [.gitmodules:22-24]() |
| `external/axml/manifest-editor` | `https://github.com/JingMatrix/ManifestEditor.git` [.gitmodules:25-27]() |

Vector often uses forks under the `JingMatrix` organization to maintain specific patches or compatibility fixes required for the ART hooking environment.

Sources: [.gitmodules:1-27]()

---

## Dependency Categories

Dependencies are broadly categorized by the build system that consumes them: CMake for native C++ components and Gradle for Java/Kotlin components.

**Dependency Integration Architecture**

```mermaid
graph TD
    subgraph "external/ (Git Submodules)"
        subgraph "Native C++ (CMake)"
            dobby["external/dobby\n(Inline Hooking)"]
            fmt["external/fmt\n(Logging)"]
            lsplant["external/lsplant\n(ART Hooking)"]
            lsplt["external/lsplt\n(PLT Hooking)"]
            xz["external/xz-embedded\n(ELF Decompression)"]
        end
        subgraph "Java / Android (Gradle)"
            apache["external/apache/commons-lang\n(Reflection Utils)"]
            axml["external/axml/manifest-editor\n(AXML Parser)"]
            libx_api["xposed/libxposed\n(Modern API)"]
            libx_svc["services/libxposed\n(Service API)"]
        end
    end

    libnative["native/libnative.a\n(C++ Core)"]
    javaLayer["Xposed / Legacy Layer\n(Java/Kotlin)"]

    dobby --> libnative
    fmt --> libnative
    lsplant --> libnative
    xz --> libnative
    
    apache --> javaLayer
    axml --> javaLayer
    libx_api --> javaLayer
    libx_svc --> javaLayer
```

Sources: [.gitmodules:1-27](), [external/CMakeLists.txt:23-25]()

---

## Native C++ Dependencies

The native dependencies are integrated via `external/CMakeLists.txt`. These libraries provide the low-level primitives for method interception, binary parsing, and diagnostic logging.

*   **LSPlant** (`external/lsplant`): The primary ART hooking engine for Java methods [.gitmodules:1-3](), [external/CMakeLists.txt:25-25]().
*   **Dobby** (`external/dobby`): Backend for inline hooking used for native function redirection [.gitmodules:4-6](), [external/CMakeLists.txt:23-23]().
*   **fmt** (`external/fmt`): Type-safe logging. Configured with `FMT_USE_LOCALE=0` and float support disabled for performance [.gitmodules:7-9](), [external/CMakeLists.txt:31-31]().
*   **xz-embedded** (`external/xz-embedded`): Compiled as `xz_static` with `CRC64` enabled to decompress `.gnu_debugdata` in the ELF parser [.gitmodules:10-12](), [external/CMakeLists.txt:15-16]().
*   **LSPlt** (`external/lsplt`): Used for PLT (Procedure Linkage Table) hooking, primarily in the `dex2oat` wrapper [.gitmodules:13-15]().

For details on configuration and build targets, see [Native Dependencies](#10.1).

**Native Code Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        HookBridge["jni::HookBridge"]
        ElfImage["elf::ElfImage"]
        LogMacros["LOGV / LOGD / LOGI"]
    end

    subgraph "Dependency Space"
        LSPlant["lsplant_static"]
        Dobby["dobby"]
        Fmt["fmt-header-only"]
        XZ["xz_static"]
    end

    HookBridge --> LSPlant
    HookBridge --> Dobby
    ElfImage --> XZ
    LogMacros --> Fmt
```

Sources: [external/CMakeLists.txt:7-31](), [.gitmodules:1-15]()

---

## Java and Android Dependencies

The Java-side dependencies are wrapped in Gradle modules to provide the necessary utilities for the Xposed API implementation.

*   **Apache Commons Lang Integration**: Located in `external/apache`, this module wraps the `commons-lang` submodule [.gitmodules:22-24](). It uses build-time code generation to produce "X" versions of utility classes (e.g., `ClassUtilsX`, `SerializationUtilsX`, `MemberUtilsX`) backing `XposedHelpers`. For details, see [Java Dependencies: Commons Lang and AXML](#10.2).
*   **AXML Manifest Editor**: Located in `external/axml`, this module wraps the `manifest-editor` submodule [.gitmodules:25-27](). It allows Vector to parse and modify binary `AndroidManifest.xml` files from modules. For details, see [Java Dependencies: Commons Lang and AXML](#10.2).
*   **libxposed**: Integrated via `xposed/libxposed` and `services/libxposed`, these provide the modern API definitions and service interfaces for the framework [.gitmodules:16-21]().

Sources: [.gitmodules:16-27](), [README.md:87-92]()

---

# Page: Native Dependencies

# Native Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [native/CMakeLists.txt](native/CMakeLists.txt)

</details>



This page documents the native C++ external dependencies used by the Vector framework. Each dependency is included as a Git submodule under the `external/` directory and is configured in [external/CMakeLists.txt](). For the Java external dependencies (Apache Commons Lang and AXML), see [Java Dependencies: Commons Lang and AXML](#10.2) and [AXML Manifest Editor](#10.3).

---

## Summary

| Dependency | Submodule Path | CMake Target | Role |
|---|---|---|---|
| **Dobby** | `external/dobby` | `dobby` | Inline native function hooking |
| **LSPlant** | `external/lsplant` | `lsplant_static` | ART Java method hooking framework |
| **LSPlt** | `external/lsplt` | *(not compiled)* | PLT hooking (submodule only) |
| **fmt** | `external/fmt` | `fmt-header-only` | Type-safe logging and string formatting |
| **xz-embedded** | `external/xz-embedded` | `xz_static` | `.gnu_debugdata` decompression in ELF parser |

Sources: [.gitmodules:1-15](), [external/CMakeLists.txt:1-31]()

---

## Dependency Graph

The diagram below maps each native dependency to the Vector code entities that consume it.

**Diagram: Native Dependency Consumers**

```mermaid
graph TD
    subgraph external["external/ (CMake targets)"]
        dobby["dobby"]
        lsplant_static["lsplant_static"]
        lsplt_submodule["lsplt\n(submodule only,\nnot compiled)"]
        fmt_header_only["fmt-header-only"]
        xz_static["xz_static"]
    end

    subgraph native_lib["native/ (libnative.a)"]
        HookBridge["jni::HookBridge\n(ART method hooking)"]
        ElfImage["elf::ElfImage\n(ELF parser)"]
        logging["common::logging\n(LOGV/LOGD/.../LOGE macros)"]
    end

    dobby -->|"HookInline backend"| HookBridge
    lsplant_static -->|"ART hook engine"| HookBridge
    fmt_header_only -->|"format strings"| logging
    xz_static -->|"decompress .gnu_debugdata"| ElfImage
    lsplt_submodule -.->|"available to consumer\nvia include path"| external
```

Sources: [external/CMakeLists.txt:1-31](), [README.md:95-105]()

---

## Build Configuration Diagram

**Diagram: CMake Targets Produced in `external/CMakeLists.txt`**

```mermaid
graph LR
    subgraph sources["Source Files"]
        xz_src["xz-embedded/linux/lib/xz/\nxz_crc32.c\nxz_crc64.c\nxz_dec_lzma2.c\nxz_dec_stream.c"]
        dobby_src["dobby/\n(add_subdirectory)"]
        fmt_src["fmt/\n(add_subdirectory)"]
        lsplant_src["lsplant/lsplant/src/main/jni/\n(add_subdirectory)"]
    end

    subgraph targets["CMake Targets"]
        xz_static["xz_static\n(STATIC)"]
        dobby["dobby"]
        fmt_header_only["fmt-header-only\n(INTERFACE)"]
        lsplant_static["lsplant_static\n(STATIC)"]
    end

    xz_src --> xz_static
    dobby_src --> dobby
    fmt_src --> fmt_header_only
    lsplant_src --> lsplant_static
```

Sources: [external/CMakeLists.txt:7-28]()

---

## Dobby

**Submodule:** `external/dobby` → `https://github.com/JingMatrix/Dobby.git`

Dobby is a multi-platform inline binary hooking library. Within Vector, it is the backend for `HookInline`: when the `jni::HookBridge` module needs to intercept a native function at the instruction level, it delegates to Dobby.

**CMake configuration:**

```cmake
add_subdirectory(dobby)
```

[external/CMakeLists.txt:23]()

No additional compile-time flags are set in the external directory. Dobby is consumed as the `dobby` target by `native/CMakeLists.txt`.

Sources: [.gitmodules:4-6](), [external/CMakeLists.txt:23](), [README.md:102]()

---

## LSPlant

**Submodule:** `external/lsplant` → `https://github.com/JingMatrix/LSPlant.git`

LSPlant is the primary engine for hooking ART-managed Java methods. It provides the method replacement mechanism used by `jni::HookBridge` to implement Xposed-style hooks.

**CMake configuration:**

```cmake
option(LSPLANT_BUILD_SHARED OFF)
option(Plugin.SymbolResolver OFF)
add_subdirectory(lsplant/lsplant/src/main/jni)
target_compile_options(lsplant_static PUBLIC -Wno-gnu-anonymous-struct
	-Wno-gnu-string-literal-operator-template)
```

[external/CMakeLists.txt:19-30]()

| Option | Value | Effect |
|---|---|---|
| `LSPLANT_BUILD_SHARED` | `OFF` | Builds as a static library (`lsplant_static`). |
| `Plugin.SymbolResolver` | `OFF` | Disables the bundled ELF symbol resolver plugin; Vector's own `elf::ElfImage` handles symbol resolution. |
| `-Wno-gnu-anonymous-struct` | `PUBLIC` | Suppresses a Clang warning from LSPlant's internal struct definitions; propagates to consumers. |
| `-Wno-gnu-string-literal-operator-template` | `PUBLIC` | Suppresses warnings regarding string literal operator templates (`operator""_uarr()`) in LSPlant sources. |

The source directory path `lsplant/lsplant/src/main/jni` reflects the Android library layout within the LSPlant submodule.

Sources: [.gitmodules:1-3](), [external/CMakeLists.txt:19-30](), [README.md:100]()

---

## LSPlt

**Submodule:** `external/lsplt` → `https://github.com/JingMatrix/LSPlt.git`

LSPlt provides PLT (Procedure Linkage Table) hooking, which intercepts calls at shared library linkage boundaries rather than by patching instruction bytes inline.

**Note:** LSPlt is included as a Git submodule for convenience but is **not** compiled into the `external` library by default. There is no `add_subdirectory(lsplt)` call in [external/CMakeLists.txt](). The submodule is available on disk for direct inclusion by a consumer or for internal reference.

Sources: [.gitmodules:13-15](), [external/CMakeLists.txt:1-31]()

---

## fmt

**Submodule:** `external/fmt` → `https://github.com/fmtlib/fmt.git`

`fmt` is a type-safe C++ formatting library. It is used throughout the native layer's logging macros (`LOGV`, `LOGD`, etc. defined in `common/`) to format log messages safely and efficiently.

**CMake configuration:**

```cmake
option(FMT_INSTALL OFF)
add_subdirectory(fmt)
target_compile_definitions(fmt-header-only INTERFACE 
    FMT_USE_LOCALE=0 
    FMT_USE_FLOAT=0 
    FMT_USE_DOUBLE=0 
    FMT_USE_LONG_DOUBLE=0 
    FMT_USE_BITINT=0)
```

[external/CMakeLists.txt:21, 24, 31]()

The `INTERFACE` visibility means these definitions propagate to every translation unit that links against `fmt-header-only`.

| Definition | Value | Effect |
|---|---|---|
| `FMT_USE_LOCALE` | `0` | Disables locale-aware formatting. |
| `FMT_USE_FLOAT` | `0` | Disables `float` formatting support. |
| `FMT_USE_DOUBLE` | `0` | Disables `double` formatting support. |
| `FMT_USE_LONG_DOUBLE` | `0` | Disables `long double` formatting support. |
| `FMT_USE_BITINT` | `0` | Disables extended integer formatting. |
| `FMT_INSTALL` | `OFF` | Prevents CMake install rules from being generated. |

Disabling floating-point and locale support reduces binary size and eliminates dependencies on locale data, which is appropriate for an in-process Android injection context.

Sources: [.gitmodules:7-9](), [external/CMakeLists.txt:21-31]()

---

## xz-embedded

**Submodule:** `external/xz-embedded` → `https://github.com/tukaani-project/xz-embedded.git`

xz-embedded is a minimal XZ/LZMA2 decompression library. Within Vector, it is used by `elf::ElfImage` to decompress the `.gnu_debugdata` section found in stripped native libraries. This section contains a compressed MiniDebugInfo ELF that holds symbol names not present in the main binary's symbol table.

**CMake configuration:**

```cmake
set(XZ_SOURCES
	xz_crc32.c
	xz_crc64.c
	# xz_dec_bcj.c
	xz_dec_lzma2.c
	xz_dec_stream.c)
set(XZ_INCLUDES xz-embedded/linux/include/linux xz-embedded/userspace)
list(TRANSFORM XZ_SOURCES PREPEND xz-embedded/linux/lib/xz/)
add_library(xz_static STATIC ${XZ_SOURCES})
target_compile_options(xz_static PRIVATE -DXZ_USE_CRC64)
target_include_directories(xz_static PRIVATE ${XZ_INCLUDES})
```

[external/CMakeLists.txt:7-17]()

Only a subset of the xz-embedded source files is compiled:

| Source File | Included | Purpose |
|---|---|---|
| `xz_crc32.c` | ✅ | CRC-32 integrity checks. |
| `xz_crc64.c` | ✅ | CRC-64 integrity checks. |
| `xz_dec_lzma2.c` | ✅ | LZMA2 decompression core. |
| `xz_dec_stream.c` | ✅ | XZ stream framing. |
| `xz_dec_bcj.c` | ❌ | BCJ branch filters (not needed for `.gnu_debugdata`). |

The `-DXZ_USE_CRC64` compile option activates 64-bit CRC checking. Include paths cover both `xz-embedded/linux/include/linux` (the kernel-style public headers) and `xz-embedded/userspace` (userspace adaptation shims).

Sources: [.gitmodules:10-12](), [external/CMakeLists.txt:7-17](), [README.md:104]()

---

# Page: Java Dependencies: Commons Lang and AXML

# Java Dependencies: Commons Lang and AXML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [external/apache/build.gradle.kts](external/apache/build.gradle.kts)
- [external/axml/build.gradle.kts](external/axml/build.gradle.kts)
- [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java](legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java)

</details>



This page documents the external Java dependency modules in the Vector codebase: `external/apache`, which wraps Apache Commons Lang with build-time code generation to support legacy reflection helpers, and `external/axml`, which wraps the `manifest-editor` library to parse binary `AndroidManifest.xml` files from modules.

Sources: [external/apache/build.gradle.kts:1-38](), [external/axml/build.gradle.kts:1-17]()

---

## Apache Commons Lang Integration (`external/apache`)

Apache Commons Lang (`commons-lang`) provides utility classes used extensively by the legacy Xposed compatibility layer. The Vector framework wraps a subset of these utilities to avoid namespace and class collision issues in target processes.

### Role and Build-Time Code Generation

Because classes like `ClassUtils` and `SerializationUtils` contain self-referential internal calls, copying them or delegating under a new name without renaming internal references would cause `NoClassDefFoundError` or invoke original un-shadowed classes. The build system uses Gradle `Copy` tasks with text replacement to generate renamed counterparts (`ClassUtilsX`, `SerializationUtilsX`) at build time [external/apache/build.gradle.kts:21-34]().

- **`ClassUtilsX` task**: Copies `ClassUtils.java` to `local/generated/`, replaces `"ClassUtils"` with `"ClassUtilsX"`, and renames the file [external/apache/build.gradle.kts:21-26]().
- **`SerializationUtilsX` task**: Performs the identical replacement pattern on `SerializationUtils.java` [external/apache/build.gradle.kts:28-33]().
- **`compileJava` dependency**: Configured to depend explicitly on `ClassUtilsX` and `SerializationUtilsX` execution [external/apache/build.gradle.kts:35-38]().

Additionally, since `MemberUtils` is package-private in Apache Commons Lang (`org.apache.commons.lang3.reflect`), a manual public delegation wrapper named `MemberUtilsX` is provided in the `local/` source set under the same package to expose `compareConstructorFit` and `compareMethodFit` to `XposedHelpers` [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:10]().

**Diagram: Build-Time Generation Flow for Apache Commons Lang**

```mermaid
flowchart TD
    subgraph "Upstream_Source [external/apache/commons-lang]"
        CU["ClassUtils.java"]
        SU["SerializationUtils.java"]
    end

    subgraph "Gradle_Tasks [external/apache/build.gradle.kts]"
        T1["task: ClassUtilsX"]
        T2["task: SerializationUtilsX"]
    end

    subgraph "Generated_Output [local/generated]"
        GCU["ClassUtilsX.java"]
        GSU["SerializationUtilsX.java"]
    end

    subgraph "Manual_Source [local]"
        MUX["MemberUtilsX.java"]
    end

    subgraph "Consumer_Layer [legacy]"
        XH["XposedHelpers.java"]
    end

    CU -->|"filter + rename"| T1
    SU -->|"filter + rename"| T2
    T1 --> GCU
    T2 --> GSU
    GCU --> XH
    GSU --> XH
    MUX --> XH
```

Sources: [external/apache/build.gradle.kts:1-38](), [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:1-12]()

---

## AXML Manifest Parser Integration (`external/axml`)

The `external/axml` Gradle module incorporates the `manifest-editor` library [external/axml/build.gradle.kts:13-14](). Its primary purpose in the Vector architecture is parsing binary Android XML files (`AndroidManifest.xml`) packaged inside installed modules.

### Module Configuration and Source Sets

The `external/axml` module is defined as a standard `java-library` [external/axml/build.gradle.kts:5]() targeting Java compatibility settings shared across the root project [external/axml/build.gradle.kts:1-3](). 

- **Source Directory**: Points to `manifest-editor/lib/src/main/java` [external/axml/build.gradle.kts:13]().
- **Resource Directory**: Points to `manifest-editor/lib/src/main` [external/axml/build.gradle.kts:14]().

This module allows the manager application and daemon components to decode binary compiled XML structures found in module APKs without relying on hidden Android framework APIs (`XmlResourceParser` or `AssetManager` native hooks), ensuring robust off-device or out-of-context manifest inspection.

Sources: [external/axml/build.gradle.kts:1-17]()

---

## Dependency Architecture and Code Entity Mapping

The following diagram associates the logical external wrappers with their concrete code entities across `external/apache`, `external/axml`, and consumer modules.

**Diagram: External Java Dependencies Code Mapping**

```mermaid
flowchart TD
    subgraph "external_apache [external/apache]"
        CU["ClassUtils.java"]
        SU["SerializationUtils.java"]
        MU["MemberUtils.java"]
        
        GCU["ClassUtilsX.java"]
        GSU["SerializationUtilsX.java"]
        MUX["MemberUtilsX.java"]
        
        CU -->|"Copy Task"| GCU
        SU -->|"Copy Task"| GSU
        MU -->|"Same Package Wrapper"| MUX
    end

    subgraph "external_axml [external/axml]"
        ME["manifest-editor\n(Binary AXML Parser)"]
    end

    subgraph "Consumer_Modules"
        XH["XposedHelpers.java"]
        MD["Manager / Daemon\n(Module Inspection)"]
    end

    GCU --> XH
    GSU --> XH
    MUX --> XH
    ME --> MD
```

Sources: [external/apache/build.gradle.kts:1-38](), [external/axml/build.gradle.kts:1-17](), [legacy/src/main/java/de/robv/android/xposed/XposedHelpers.java:9-11]()

---

# Page: Build System and CI

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/core.yml](.github/workflows/core.yml)
- [build.gradle.kts](build.gradle.kts)
- [daemon/build.gradle.kts](daemon/build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This page provides an overview of the dual build system used by the Vector project—combining Gradle for Java/Kotlin modules and CMake for native C++ components—alongside the GitHub Actions pipeline.

For detailed documentation on specific build configurations, see:
- [Gradle Build](#11.1) — settings, version catalog, tasks like `zipAll` and `GenerateSignInfoTask`, and per-module build scripts.
- [CMake Build](#11.2) — native targets, compiler definitions, and external component integration.
- [CI, Release and Translation Workflows](#11.3) — GitHub Actions pipeline, translation checks, signing, and artifact retention.

Sources: [settings.gradle.kts:19-35](), [.github/workflows/core.yml:1-18]()

---

## Dual Build System Architecture

Vector uses two independent build systems that operate on separate layers of the codebase and are integrated through the Android Gradle Plugin (AGP). Gradle manages the multi-module project layout, while AGP delegates native compilation tasks to CMake via `externalNativeBuild` blocks.

| Layer | Build System | Entry Point | Key Output |
|---|---|---|---|
| Framework & App | Gradle (Kotlin DSL) | `settings.gradle.kts` | `.apk`, `.dex`, ZIP release |
| Native Core Engine | CMake | `native/CMakeLists.txt` | `libnative.a` (static) |
| Native Hooks & Dex2Oat | CMake | `dex2oat/src/main/cpp/CMakeLists.txt` | `liboat_hook.so`, `dex2oat` wrapper |
| External Dependencies | CMake | `external/CMakeLists.txt` | `xz_static`, `lsplant_static`, `dobby_static` |

For details, see [Gradle Build](#11.1) and [CMake Build](#11.2).

Sources: [settings.gradle.kts:19-35](), [daemon/build.gradle.kts:59-59](), [build.gradle.kts:12-21]()

---

## Gradle Build Overview

The top-level orchestration is managed by Gradle using Kotlin DSL. The root project defines version sources derived from Git, such as `GitCommitCountValueSource` and `GitLatestTagValueSource`, and configures global project settings. Dependencies are centralized in `libs.versions.toml` using a type-safe version catalog.

- **`settings.gradle.kts`**: Includes 14 sub-modules covering daemon, manager, services, and framework components [settings.gradle.kts:21-35]().
- **`build.gradle.kts`**: Implements Git-driven versioning [build.gradle.kts:23-61]() and task definitions such as `zipAll`.
- **`daemon/build.gradle.kts`**: Defines `GenerateSignInfoTask` to embed manager signing certificates into the daemon [daemon/build.gradle.kts:68-108]().

For details, see [Gradle Build](#11.1).

**Diagram: Gradle Build Structure to Code Entities**

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Build System Entities"]
        RootBuild["Root Build Script"]
        SettingsFile["Settings File"]
        DaemonGradle["Daemon Build Module"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GitCommitCountValueSource["GitCommitCountValueSource"]
        settings["settings.gradle.kts"]
        GenerateSignInfoTask["GenerateSignInfoTask"]
    end

    RootBuild --> GitCommitCountValueSource
    SettingsFile --> settings
    DaemonGradle --> GenerateSignInfoTask
```

Sources: [build.gradle.kts:24-41](), [settings.gradle.kts:19-35](), [daemon/build.gradle.kts:68-108]()

---

## CMake Build Overview

Native components are compiled using CMake, supporting modern C++ standards and Android requirements. CMake targets include `native` (`libnative.a`), `oat_hook` (`liboat_hook.so`), and third-party dependencies managed under `external/` like `lsplant` and `dobby`.

- **`native/CMakeLists.txt`**: Builds the core static library linking public and private targets.
- **`daemon/src/main/jni/CMakeLists.txt`**: Coordinates JNI-layer native compilation for the daemon.
- **`dex2oat/src/main/cpp/CMakeLists.txt`**: Builds the compiler interception wrapper.

For details, see [CMake Build](#11.2).

**Diagram: CMake Build to Native Code Entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Native Build Targets"]
        CoreLib["Core Static Library"]
        Dex2OatHook["Dex2Oat Hook Library"]
        ExternalDeps["External Dependencies"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        libnative["libnative.a"]
        oat_hook["liboat_hook.so"]
        lsplant["lsplant_static"]
    end

    CoreLib --> libnative
    Dex2OatHook --> oat_hook
    ExternalDeps --> lsplant
```

Sources: [daemon/build.gradle.kts:59-59]()

---

## CI, Release and Translation Workflows

The GitHub Actions pipeline defined in `.github/workflows/core.yml` automates testing, translation checks, signing, and artifact packaging. It uses `ccache` and `ninja` to accelerate native compilation steps and executes `./gradlew zipAll` to generate release packages.

- **`core.yml`**: Handles pull requests, master pushes, and tag releases, uploading debug and release Zygisk module archives [.github/workflows/core.yml:1-150]().
- **Translation Checks**: Validates resource files via Python scripts before building [.github/workflows/core.yml:48-52]().
- **Signing**: Injects keystore properties into `gradle.properties` when publishing upstream builds [.github/workflows/core.yml:59-86]().

For details, see [CI, Release and Translation Workflows](#11.3).

Sources: [.github/workflows/core.yml:1-150]()

---

# Page: Gradle Build

# Gradle Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/core.yml](.github/workflows/core.yml)
- [.gitignore](.gitignore)
- [build.gradle.kts](build.gradle.kts)
- [daemon/build.gradle.kts](daemon/build.gradle.kts)
- [dex2oat/build.gradle.kts](dex2oat/build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [services/daemon-service/build.gradle.kts](services/daemon-service/build.gradle.kts)
- [services/manager-service/build.gradle.kts](services/manager-service/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)
- [xposed/build.gradle.kts](xposed/build.gradle.kts)
- [zygisk/build.gradle.kts](zygisk/build.gradle.kts)

</details>



This wiki page covers the full Gradle build infrastructure for the Vector project, detailing the multi-module layout in `settings.gradle.kts`, version management via `libs.versions.toml`, Git-derived version sources in root `build.gradle.kts`, signing info generation tasks, per-module configurations, properties, the wrapper, and the continuous integration workflow.

---

## 1. Project Layout and `settings.gradle.kts`

The root `settings.gradle.kts` file initializes the multi-module build hierarchy, enabling type-safe project accessors and enforcing a strict centralized repository strategy.

### Submodule Architecture
Vector partitions its components into functional Gradle modules separating the daemon, injection logic, UI, services, and external wrappers:

[settings.gradle.kts:19-35]()
*   `:daemon`: The root-privileged background coordinator process.
*   `:dex2oat`: The ART compiler wrapper and execution engine.
*   `:external:axml` & `:external:apache`: Wrapped external Java dependencies.
*   `:hiddenapi:stubs` & `:hiddenapi:bridge`: Restricted Android framework API accessors.
*   `:legacy`: Legacy `de.robv.android.xposed` compatibility layer.
*   `:manager`: The Android Compose-based Manager application.
*   `:manager-ui`: Shared UI component library for the manager.
*   `:services:manager-service` & `:services:daemon-service`: AIDL IPC contracts.
*   `:xposed`: Modern `libxposed` implementation.
*   `:zygisk`: Zygisk native and Kotlin injection module.

### Repository Management
To ensure repeatable builds and prevent supply chain leakage, repository declarations are globally locked down:

[settings.gradle.kts:11-17]()
```kotlin
dependencyResolutionManagement {
    repositoriesMode = RepositoriesMode.FAIL_ON_PROJECT_REPOS
    repositories {
        google()
        mavenCentral()
    }
}
```

```mermaid
graph TD
    root["settings.gradle.kts"] -->|includes| daemon[":daemon"]
    root -->|includes| manager[":manager"]
    root -->|includes| zygisk[":zygisk"]
    root -->|includes| xposed[":xposed"]
    root -->|includes| legacy[":legacy"]
    root -->|includes| dex2oat[":dex2oat"]
    root -->|includes| services["`:services:*`"]
    root -->|includes| hiddenapi["`:hiddenapi:*`"]
    root -->|includes| external["`:external:*`"]
```

Sources: [settings.gradle.kts:1-35]()

---

## 2. Version Catalog — `libs.versions.toml`

Centralized dependency management is implemented via `gradle/libs.versions.toml`, defining versions for AGP, Kotlin, Compose BOM, Material 3 Expressive, Navigation 3, OkHttp, Coil, and dexlib2.

### Key Tooling and Runtime Versions
[gradle/libs.versions.toml:1-20]()
| Dependency / Tool | Version | Role / Description |
|---|---|---|
| `agp` | `9.5.0` | Android Gradle Plugin. |
| `kotlin` | `2.4.21` | Kotlin compiler and plugin suite. |
| `okhttp` | `5.5.1` | HTTP client used for networking and DoH. |
| `m3` | `1.5.0-rc01` | Material 3 Expressive APIs (pinned explicitly over Compose BOM). |
| `nav3` | `1.2.1` | Jetpack Navigation 3 runtime and UI. |
| `compose-bom` | `2026.09.00` | Governs all `androidx.compose` artifacts. |
| `coil` | `3.6.3` | Asynchronous image loading for Compose. |
| `smali-dexlib2` | `3.0.10` | Build-only DEX optimization analyzer tool. |

Sources: [gradle/libs.versions.toml:1-97]()

---

## 3. Root `build.gradle.kts` and Git-Derived Version Sources

The root `build.gradle.kts` configures plugin declarations and defines Gradle `ValueSource` implementations that query Git directly to embed build metadata.

### Git Version Sources
Instead of relying on static strings, versions are computed dynamically using Gradle `ValueSource`:
*   `GitCommitCountValueSource`: Executes `git rev-list --count refs/remotes/origin/master` to obtain the total commit count for version codes [build.gradle.kts:23-41]().
*   `GitLatestTagValueSource`: Executes `git tag --list --sort=-v:refname` to retrieve the latest version tag [build.gradle.kts:43-61]().
*   `GitCommitHashValueSource`: Inspects `HEAD`, environmental overrides (`VECTOR_BUILD_COMMIT`, `VECTOR_BUILD_REPOSITORY`), and local uncommitted change markers (`+`) to build the version hash [build.gradle.kts:124-130]().

### The `zipAll` Task
The root project implements the `zipAll` task, which aggregates compiled outputs across modules into flashable recovery/Zygisk ZIP archives (`Vector-v*-Release.zip` and `Vector-v*-Debug.zip`) [core.yml:125-127]().

```mermaid
graph TD
    git[(Git Repository)] -->|GitCommitCountValueSource| vc["Version Code"]
    git -->|GitLatestTagValueSource| vn["Version Name"]
    git -->|GitCommitHashValueSource| vh["Version Hash"]
    vc --> rootBuild["root build.gradle.kts"]
    vn --> rootBuild
    vh --> rootBuild
    rootBuild -->|zipAll task| zipFiles["Vector-v*-Release.zip / Debug.zip"]
```

Sources: [build.gradle.kts:23-130](), [.github/workflows/core.yml:125-127]()

---

## 4. Per-Module Build Scripts and `GenerateSignInfoTask`

Each module contains a targeted `build.gradle.kts` script configuring its specific compile options, source sets, and native hooks.

### Daemon Sign Info Generation
The `:daemon` module contains a specialized custom task, `GenerateSignInfoTask`, which extracts the manager APK's signing certificate at build time so the daemon can securely verify the manager's runtime signature:

[daemon/build.gradle.kts:68-108]()
```kotlin
abstract class GenerateSignInfoTask : DefaultTask() {
  @get:Input @get:Optional abstract val storeType: Property<String>
  @get:Input @get:Optional abstract val storeFilePath: Property<String>
  @get:Input @get:Optional abstract val storePassword: Property<String>
  @get:Input @get:Optional abstract val keyPassword: Property<String>
  @get:Input @get:Optional abstract val keyAlias: Property<String>
  @get:OutputDirectory abstract val outputDir: DirectoryProperty

  @TaskAction
  fun generate() {
    val outSrc = outputDir.get().file("org/matrix/vector/daemon/utils/SignInfo.kt").asFile
    outSrc.parentFile.mkdirs()
    val certificateInfo = KeystoreHelper.getCertificateInfo(
        storeType.orNull,
        storeFilePath.orNull?.let { File(it) },
        storePassword.orNull,
        keyPassword.orNull,
        keyAlias.orNull,
    )
    PrintStream(outSrc).print(...)
  }
}
```

Sources: [daemon/build.gradle.kts:1-153](), [xposed/build.gradle.kts:1-49]()

---

## 5. Gradle Wrapper and `gradle.properties`

### Gradle Wrapper
Build execution is standardized using the self-bootstrapping Gradle wrapper:
*   `gradle/wrapper/gradle-wrapper.properties`: Pins distribution to **Gradle 9.8.2-bin** [gradle/wrapper/gradle-wrapper.properties:3]().
*   `gradlew` / `gradlew.bat`: POSIX and Windows startup scripts [gradlew:1](), [gradlew.bat:1]().
*   `gradle-wrapper.jar`: Binary bootstrap distribution downloader [gradle/wrapper/gradle-wrapper.jar:1]().

### Global Configuration (`gradle.properties`)
To support the heavy Compose compiler and multi-module native compilation limits, the daemon heap and flags are tuned globally:

[gradle.properties:1-18]()
```properties
android.useAndroidX=true
org.gradle.jvmargs=-Xmx3g -XX:MaxMetaspaceSize=768m -Dfile.encoding=UTF-8
```

Sources: [gradle/wrapper/gradle-wrapper.properties:3](), [gradle.properties:1-18](), [gradlew:1]()

---

## 6. CI Infrastructure and `core.yml`

Automated building, translation checking, signing, and artifact packaging are managed via GitHub Actions in `.github/workflows/core.yml`.

### CI Execution Pipeline
1.  **Translation Check**: Validates locale JSON and string resource integrity before compilation starts [core.yml:48-52]().
2.  **Key Injection**: Decodes signing keystore secrets into `gradle.properties` for official releases and upstream canary builds [core.yml:59-86]().
3.  **Compilation & Assembly**: Sets up Java 21, Gradle, Ninja, and `ccache`, then invokes `./gradlew zipAll` [core.yml:87-127]().
4.  **Artifact Upload**: Extracts release/debug ZIP packages and uploads symbols and mappings [core.yml:128-150]().

```mermaid
graph TD
    trigger["Workflow Dispatch / Push"] --> check["Check Translations"]
    check --> sign["Write Signing Key"]
    sign --> setup["Setup Java 21, Gradle, Ninja, ccache"]
    setup --> build["Execute ./gradlew zipAll"]
    build --> prepare["Prepare Release & Debug Artifacts"]
    prepare --> upload["Upload to GitHub Actions"]
```

Sources: [.github/workflows/core.yml:1-150]()

---

# Page: CMake Build

# CMake Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/src/main/jni/CMakeLists.txt](daemon/src/main/jni/CMakeLists.txt)
- [dex2oat/README.md](dex2oat/README.md)
- [dex2oat/src/main/cpp/CMakeLists.txt](dex2oat/src/main/cpp/CMakeLists.txt)
- [dex2oat/src/main/cpp/dex2oat.cpp](dex2oat/src/main/cpp/dex2oat.cpp)
- [dex2oat/src/main/cpp/include/logging.h](dex2oat/src/main/cpp/include/logging.h)
- [dex2oat/src/main/cpp/include/oat.h](dex2oat/src/main/cpp/include/oat.h)
- [dex2oat/src/main/cpp/oat_hook.cpp](dex2oat/src/main/cpp/oat_hook.cpp)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [native/CMakeLists.txt](native/CMakeLists.txt)

</details>



This page documents the CMake build configuration for Vector's native C++ components. It covers four primary configurations: the external dependency tree in `external/`, the core static library in `native/`, the daemon's native JNI library in `daemon/`, and the specialized `dex2oat` instrumentation suite in `dex2oat/`.

For the external libraries themselves (what they are and why they are used), see [Native Dependencies](#10.1). For the Gradle-side build that wraps the Java/Kotlin modules, see [Gradle Build](#11.1).

---

## Build Graph Overview

**Diagram: CMake Target Dependency Graph**

```mermaid
graph TD
    subgraph "external/CMakeLists.txt"
        xz_static["xz_static\n(STATIC)"]
        dobby_static["dobby_static\n(via add_subdirectory)"]
        lsplant_static["lsplant_static\n(via add_subdirectory)"]
        fmt_header["fmt-header-only\n(via add_subdirectory)"]
    end

    subgraph "native/CMakeLists.txt"
        native["native\n(STATIC — libnative.a)"]
        dex_builder_static["dex_builder_static\n(PRIVATE)"]
    end

    subgraph "daemon/src/main/jni/CMakeLists.txt"
        daemon_lib["daemon\n(SHARED — libdaemon.so)"]
    end

    subgraph "dex2oat/src/main/cpp/CMakeLists.txt"
        dex2oat_bin["dex2oat\n(EXECUTABLE)"]
        oat_hook["oat_hook\n(SHARED — liboat_hook.so)"]
        lsplt_static["lsplt_static\n(via add_subdirectory)"]
    end

    xz_static -->|"PUBLIC"| native
    dobby_static -->|"PUBLIC"| native
    lsplant_static -->|"PUBLIC"| native
    fmt_header -->|"PUBLIC"| native
    dex_builder_static -->|"PRIVATE"| native
    log -->|"PUBLIC"| native

    lsplant_static -->|"PRIVATE"| daemon_lib
    dex_builder_static -->|"PRIVATE"| daemon_lib
    android -->|"PRIVATE"| daemon_lib
    log -->|"PRIVATE"| daemon_lib

    lsplt_static -->|"LINK"| oat_hook
    log -->|"LINK"| oat_hook
    log -->|"LINK"| dex2oat_bin
```

Sources: [external/CMakeLists.txt:1-28](), [native/CMakeLists.txt:1-49](), [daemon/src/main/jni/CMakeLists.txt:1-29](), [dex2oat/src/main/cpp/CMakeLists.txt:1-13]()

---

## `external/CMakeLists.txt`

This file compiles and configures every native C++ dependency. It is pulled into native and daemon builds via `add_subdirectory` [external/CMakeLists.txt:1-31]().

### xz_static

`xz_static` is a minimal static library built from a hand-selected subset of the `xz-embedded` source tree. BCJ filter support (`xz_dec_bcj.c`) is explicitly excluded because it is not needed for decompressing `.gnu_debugdata` ELF sections [external/CMakeLists.txt:7-12]().

| Source File | Path |
|---|---|
| `xz_crc32.c` | `xz-embedded/linux/lib/xz/` |
| `xz_crc64.c` | `xz-embedded/linux/lib/xz/` |
| `xz_dec_lzma2.c` | `xz-embedded/linux/lib/xz/` |
| `xz_dec_stream.c` | `xz-embedded/linux/lib/xz/` |

The private compile definition `-DXZ_USE_CRC64` is set so the library uses the 64-bit CRC checksum path [external/CMakeLists.txt:16](). Include directories are set to `xz-embedded/linux/include/linux` and `xz-embedded/userspace` [external/CMakeLists.txt:13](), both marked `PRIVATE`.

### Dobby and LSPlant

Both are integrated via `add_subdirectory`:
```cmake
add_subdirectory(dobby)
add_subdirectory(lsplant/lsplant/src/main/jni)
```
[external/CMakeLists.txt:23-25]()

Two CMake options gate unnecessary build products:
* `LSPLANT_BUILD_SHARED` set to `OFF` [external/CMakeLists.txt:19]().
* `Plugin.SymbolResolver` set to `OFF` [external/CMakeLists.txt:20]().

After `add_subdirectory`, a `PUBLIC` compile option is applied to `lsplant_static` to suppress a Clang-specific warning:
```cmake
target_compile_options(lsplant_static PUBLIC -Wno-gnu-anonymous-struct)
```
[external/CMakeLists.txt:26]()

### fmt

`fmt` is configured as a header-only library with five compile definitions that disable runtime features that are unnecessary or undesirable in an Android embedded context:

| Definition | Effect |
|---|---|
| `FMT_USE_LOCALE=0` | Disables locale-dependent formatting |
| `FMT_USE_FLOAT=0` | Disables `float` support |
| `FMT_USE_DOUBLE=0` | Disables `double` support |
| `FMT_USE_LONG_DOUBLE=0` | Disables `long double` support |
| `FMT_USE_BITINT=0` | Disables `_BitInt` support |

[external/CMakeLists.txt:31]()

Sources: [external/CMakeLists.txt:1-31]()

---

## `native/CMakeLists.txt`

This file defines the `native` static library target (output: `libnative.a`), which is the core engine linked by the Zygisk consumer module.

### Language Standard and Sources
The project uses the **C++23** standard [native/CMakeLists.txt:5](). All sources under `src/` are gathered with a recursive glob [native/CMakeLists.txt:9]().

### Include Directories
**Diagram: Include Path Visibility for Native Target**

```mermaid
graph LR
    subgraph "native target"
        include_pub["include/\n(PUBLIC)"]
        src_priv["src/\n(PRIVATE)"]
        xz_inc_priv["external/xz-embedded/linux/include\n(PRIVATE)"]
    end

    consumer["Consumer Module"] -->|"inherits"| include_pub
    native_build["native build"] --> src_priv
    native_build --> xz_inc_priv
```

| Directory | Visibility | Reason |
|---|---|---|
| `include/` | `PUBLIC` | Consumer targets inherit the public API headers [native/CMakeLists.txt:25]() |
| `src/` | `PRIVATE` | Internal implementation headers [native/CMakeLists.txt:29]() |
| `external/xz-embedded/linux/include` | `PRIVATE` | xz headers needed only internally [native/CMakeLists.txt:29]() |

### Suppressed Warnings
`-Wpedantic` is enabled, and `IGNORED_WARNINGS` suppresses specific warnings for GCC/Clang extensions [native/CMakeLists.txt:12-20]():
* `-Wno-c99-extensions`
* `-Wno-extra-semi`
* `-Wno-gnu-zero-variadic-macro-arguments`
* `-Wno-gnu-flexible-array-initializer`
* `-Wno-variadic-macros`
* `-Wno-zero-length-array`

### Link Libraries
The library distinguishes between public propagation and private internal usage:
* **PUBLIC**: `dobby_static`, `lsplant_static`, `xz_static`, `log`, `fmt-header-only` [native/CMakeLists.txt:39-45]().
* **PRIVATE**: `dex_builder_static` [native/CMakeLists.txt:47-49]().

Sources: [native/CMakeLists.txt:1-49]()

---

## `daemon/src/main/jni/CMakeLists.txt`

This configuration builds the daemon's native counterpart, a shared library named `libdaemon.so` (`${PROJECT_NAME}`) [daemon/src/main/jni/CMakeLists.txt:2,14]().

### Standards and Sources
* **C++ Standard:** C++23 [daemon/src/main/jni/CMakeLists.txt:4]().
* **Subdirectories:** Pulls in external dependencies via `${VECTOR_ROOT}/external` [daemon/src/main/jni/CMakeLists.txt:6]().
* **Source Files:** Compiles three primary translation units [daemon/src/main/jni/CMakeLists.txt:8-12]():
  * `dex2oat.cpp` [daemon/src/main/jni/CMakeLists.txt:9]()
  * `logcat.cpp` [daemon/src/main/jni/CMakeLists.txt:10]()
  * `obfuscation.cpp` [daemon/src/main/jni/CMakeLists.txt:11]()

### Linking and Include Directories
* **Include Directories:** Points to `CMAKE_CURRENT_SOURCE_DIR` as `PRIVATE` [daemon/src/main/jni/CMakeLists.txt:16]().
* **Libraries Linked:** Links privately against `lsplant_static`, `dex_builder_static`, `android`, and `log` [daemon/src/main/jni/CMakeLists.txt:18]().

### Debug Symbol Management
If `DEBUG_SYMBOLS_PATH` is defined, the build executes post-build extraction mirroring the dex2oat wrapper:
1. Makes an output directory for the `ANDROID_ABI` [daemon/src/main/jni/CMakeLists.txt:22-23]().
2. Extracts debug info using `objcopy --only-keep-debug` into `${PROJECT_NAME}.debug` [daemon/src/main/jni/CMakeLists.txt:24-25]().
3. Strips the shared library using `strip --strip-all` [daemon/src/main/jni/CMakeLists.txt:26]().
4. Links the stripped target back to the debug symbols via `objcopy --add-gnu-debuglink` [daemon/src/main/jni/CMakeLists.txt:27-28]().

Sources: [daemon/src/main/jni/CMakeLists.txt:1-29]()

---

## `dex2oat/src/main/cpp/CMakeLists.txt`

This configuration builds the instrumentation suite for the ART AOT compiler.

### Targets
1. **`dex2oat`**: An executable binary that acts as the wrapper [dex2oat/src/main/cpp/CMakeLists.txt:4]().
2. **`oat_hook`**: A shared library (`liboat_hook.so`) injected via `LD_PRELOAD` [dex2oat/src/main/cpp/CMakeLists.txt:5]().

### Dependencies
The `oat_hook` library uses `lsplt_static` (PLT hooking) to intercept ART internal functions like `art::OatHeader::GetKeyValueStore` [dex2oat/src/main/cpp/oat_hook.cpp:179]().
```cmake
add_subdirectory(${VECTOR_ROOT}/external/lsplt/lsplt/src/main/jni external)
target_link_libraries(oat_hook log lsplt_static)
```
[dex2oat/src/main/cpp/CMakeLists.txt:8,13]()

### Debug Symbol Management
If `DEBUG_SYMBOLS_PATH` is defined, the build performs a post-build command to [dex2oat/src/main/cpp/CMakeLists.txt:15-23]():
1. Create a directory for the specific `ANDROID_ABI`.
2. Extract debug symbols to a `.debug` file using `objcopy --only-keep-debug`.
3. Strip the original binary.
4. Add a `.gnu_debuglink` to the stripped binary.

Sources: [dex2oat/src/main/cpp/CMakeLists.txt:1-24](), [dex2oat/src/main/cpp/oat_hook.cpp:1-185]()

---

# Page: CI, Release and Translation Workflows

# CI, Release and Translation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/core.yml](.github/workflows/core.yml)
- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [build.gradle.kts](build.gradle.kts)
- [crowdin.yml](crowdin.yml)
- [daemon/build.gradle.kts](daemon/build.gradle.kts)
- [gradle.properties](gradle.properties)
- [manager/proguard-rules.pro](manager/proguard-rules.pro)
- [settings.gradle.kts](settings.gradle.kts)
- [zygisk/proguard-rules.pro](zygisk/proguard-rules.pro)

</details>



This page documents the continuous integration (CI) pipelines, release automation, translation synchronization, dependency maintenance, and R8/ProGuard obfuscation rules that govern release builds for the Vector framework. These workflows ensure reproducible builds, secure signing credential injection, multi-architecture native compilation caching, localized string integrity, and safe code shrinking across the codebase.

---

## 1. GitHub Actions CI Pipeline (`core.yml`)

The primary CI pipeline is defined in `[.github/workflows/core.yml:1-150]()`. It triggers on workflow dispatches, pushes to `master`, pull requests, tags matching `v*`, and merge groups, while conditionally skipping `master` push runs for official release commits to prevent duplicate canary publications `[.github/workflows/core.yml:3-18]`.

The workflow executes the following sequential lifecycle:
1. **Checkout**: Checks out the repository with recursive submodules and full fetch depth to retain git history for version evaluation `[.github/workflows/core.yml:38-43]()`.
2. **Translation Verification**: Executes a Python script (`manager/tools/check_translations.py`) against manager and daemon resource folders to catch translation formatting errors early `[.github/workflows/core.yml:48-52]()`.
3. **Signing Credential Injection ("Write key")**: Decodes base64-encoded keystore secrets into `key.jks` and appends store parameters to `gradle.properties` for upstream master/tag builds `[.github/workflows/core.yml:59-86]()`. Unsigned builds are generated on forks or pull requests `[.github/workflows/core.yml:74-75]()`.
4. **Environment Bootstrapping**: Configures Temurin Java 21 `[.github/workflows/core.yml:87-91]()`, Gradle setup actions `[.github/workflows/core.yml:93-94]`, parallel execution properties `[.github/workflows/core.yml:96-101]`, Ninja build system 1.13.2 `[.github/workflows/core.yml:102-106]`, and `ccache` persistence cached across runs via hash keys `[.github/workflows/core.yml:107-116]()`.
5. **Android SDK & Build Execution**: Sets up the Android SDK, removes conflicting default cmake binaries `[.github/workflows/core.yml:117-123]`, and triggers the root Gradle release target `./gradlew zipAll` `[.github/workflows/core.yml:124-127]()`.
6. **Artifact Preparation**: Unzips generated release and debug archives, extracts metadata (version name, version code), and uploads artifacts via GitHub Actions upload-artifact actions `[.github/workflows/core.yml:128-150]()`.

```mermaid
graph TD
    A["Workflow Trigger (push/PR/tag)"] --> B["Checkout with Submodules (.github/workflows/core.yml:38)"]
    B --> C["Check Translations (check_translations.py)"]
    C --> D["Write Key Step (Decode key.jks & gradle.properties)"]
    D --> E["Setup Environment (Java 21, Ninja, ccache, SDK)"]
    E --> F["Execute Gradle Task (./gradlew zipAll)"]
    F --> G["Prepare Artifacts & Extract Version Metadata"]
    G --> H["Upload Release & Debug Zips (upload-artifact)"]

    subsources1["Sources: .github/workflows/core.yml:38-150"]
    style subsources1 fill:none,stroke:none
```
*Sources: [.github/workflows/core.yml:1-150]()*

---

## 2. Build Versioning and Signature Embedding

Version metadata is derived dynamically from Git state using Gradle custom `ValueSource` implementations in `[build.gradle.kts:24-130]()`.

- **`GitCommitCountValueSource`**: Executes `git rev-list --count refs/remotes/origin/master` to retrieve the total commit count used as the monotonic `versionCode` `[build.gradle.kts:24-41]()`.
- **`GitLatestTagValueSource`**: Queries `git tag --list --sort=-v:refname` to parse the latest semver tag for `versionName` initialization `[build.gradle.kts:43-61]()`.
- **`GitCommitHashValueSource`**: Resolves build metadata and commit hashes, formatting suffix metadata (`+` for local dirty modifications vs `-` for CI provenance) to prevent branch confusion `[build.gradle.kts:124-130]()`.

### Manager Certificate Embedding (`GenerateSignInfoTask`)

To enable runtime signature verification of the manager application by the root daemon, `:daemon` generates a `SignInfo.kt` source file at compile time via `GenerateSignInfoTask` in `[daemon/build.gradle.kts:68-108]()`.

```mermaid
graph TD
    A["Manager Signing Config"] -->|KeystoreHelper.getCertificateInfo| B["GenerateSignInfoTask (daemon/build.gradle.kts:68)"]
    B -->|Extracts Certificate DER Bytes| C["Generated Source (SignInfo.kt)"]
    C -->|Bundled into Daemon Runtime| D["VectorDaemon Signature Verification"]

    subsources2["Sources: daemon/build.gradle.kts:68-139"]
    style subsources2 fill:none,stroke:none
```

This task depends on `:manager:validateSigning` tasks, extracts the signing certificate's DER-encoded byte array, and writes `SignInfo.kt` into the daemon's generated source roots `[daemon/build.gradle.kts:110-139]`.

*Sources: [build.gradle.kts:24-130](), [daemon/build.gradle.kts:68-139]()*

---

## 3. Localization and Translation Sync (`crowdin.yml`)

Crowdin integration automates translation synchronization between source code resource files and the Crowdin translation platform.

- **Trigger Workflow**: `.github/workflows/crowdin.yml` runs on workflow dispatches or pushes to `master` affecting core string resource files (`strings.xml`, `strings_*.xml`) across `:manager`, `:manager-ui`, and `:daemon` `[.github/workflows/crowdin.yml:1-20]()`. It invokes the `crowdin/github-action@v2` action to upload source strings and synchronize localizations `[.github/workflows/crowdin.yml:28-38]()`.
- **Mapping Configuration**: `crowdin.yml` specifies project identifiers and language folder overrides (`languages_mapping`) to reconcile Android's legacy resource qualifiers with standard ISO codes (`id` $\rightarrow$ `in`, `he` $\rightarrow$ `iw`, `pt-BR` $\rightarrow$ `pt-rBR`, `zh-CN`/`HK`/`TW` $\rightarrow$ `zh-rCN`/`zh-rHK`/`zh-rTW`) `[crowdin.yml:1-73]()`.

```mermaid
graph TD
    A["Source XMLs (strings.xml, strings_*.xml)"] --> B["Crowdin Action (.github/workflows/crowdin.yml:28)"]
    B -->|Upload Sources & Download Translations| C["Crowdin API Platform"]
    C -->|Apply languages_mapping Override| D["Android Resource Dirs (values-rCN, values-in, etc.)"]

    subsources3["Sources: .github/workflows/crowdin.yml:1-39, crowdin.yml:1-74"]
    style subsources3 fill:none,stroke:none
```
*Sources: [.github/workflows/crowdin.yml:1-38](), [crowdin.yml:1-73]()*

---

## 4. Dependency Management and Maintenance (`dependabot.yml`)

Automated dependency updates are managed via `.github/dependabot.yml` `[.github/dependabot.yml:1-26]()`. Dependabot monitors three package ecosystems:
1. **GitHub Actions**: Monthly update schedule grouped under the `actions` pattern `[.github/dependabot.yml:3-10]()`.
2. **Git Submodules**: Monthly update schedule for native submodules under `external/` grouped under the `submodule` pattern `[.github/dependabot.yml:11-18]()`.
3. **Gradle (Maven Central / Google Maven)**: Daily update schedule for dependencies across build scripts and version catalogs grouped under the `maven` pattern `[.github/dependabot.yml:19-26]()`.

*Sources: [.github/dependabot.yml:1-26]()*

---

## 5. Proguard and R8 Release Configuration

Release builds enforce code shrinking, optimization, and obfuscation via R8 rule files.

### Manager ProGuard Rules (`manager/proguard-rules.pro`)
Key preservation rules in `[manager/proguard-rules.pro:1-62]`:
- **Zygisk Binder Handshake**: Retains `org.matrix.vector.manager.Constants.setBinder(IBinder)` which is invoked reflectively by the native zygisk hooker `[manager/proguard-rules.pro:6-8]()`.
- **Activity Redirection**: Retains `org.matrix.vector.manager.ui.MainActivity` default constructors for parasitic activity launching `[manager/proguard-rules.pro:10-11]()`.
- **IPC & Parcelables**: Preserves all classes in `org.matrix.vector.ipc.**` and `rikka.parcelablelist.**`, along with `CREATOR` fields on `Parcelable` implementations and `values()`/`valueOf()` methods on enums to prevent runtime deserialization crashes during process restoration `[manager/proguard-rules.pro:13-47]()`.
- **Serialization & Library Suppressions**: Keeps `kotlinx.serialization` generated serializers, Gson models, and suppresses warnings for unresolvable platform extensions in OkHttp, BouncyCastle, and `androidx.window` `[manager/proguard-rules.pro:17-61]()`.

### Zygisk ProGuard Rules (`zygisk/proguard-rules.pro`)
Defines preservation rules for entry points called from native code:
- Retains `org.matrix.vector.core.Main.forkCommon(...)` and `BridgeService` methods `[zygisk/proguard-rules.pro:1-9]()`.
- Preserves native methods across all classes with descriptor preservation (`-keepclasseswithmembers,includedescriptorclasses class * { native <methods>; }`) `[zygisk/proguard-rules.pro:4-6]()`.
- Enables class re-packaging and access modification optimizations `[zygisk/proguard-rules.pro:10-11]()`.

```mermaid
graph TD
    A["R8 Code Shrinker & Optimizer"] --> B["manager/proguard-rules.pro (Constants, MainActivity, IPC, Parcelable)"]
    A --> C["zygisk/proguard-rules.pro (Main.forkCommon, native methods)"]
    A --> D["daemon/build.gradle.kts (minifyEnabled true, proguard-rules.pro)"]
    B --> E["Optimized Release APKs & Binaries"]
    C --> E
    D --> E

    subsources4["Sources: manager/proguard-rules.pro:1-62, zygisk/proguard-rules.pro:1-12, daemon/build.gradle.kts:53-57"]
    style subsources4 fill:none,stroke:none
```
*Sources: [manager/proguard-rules.pro:1-61](), [zygisk/proguard-rules.pro:1-11](), [daemon/build.gradle.kts:53-57]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [daemon/README.md](daemon/README.md)
- [daemon/proguard-rules.pro](daemon/proguard-rules.pro)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/Database.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/SystemServerService.kt)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt)
- [manager/src/main/res/values-it/strings.xml](manager/src/main/res/values-it/strings.xml)
- [manager/src/main/res/values-iw/strings.xml](manager/src/main/res/values-iw/strings.xml)
- [manager/src/main/res/values-ja/strings.xml](manager/src/main/res/values-ja/strings.xml)
- [manager/src/main/res/values-ko/strings.xml](manager/src/main/res/values-ko/strings.xml)
- [manager/src/main/res/values-pl/strings.xml](manager/src/main/res/values-pl/strings.xml)
- [xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt](xposed/src/main/kotlin/org/matrix/vector/impl/di/VectorBootstrap.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hookers/AppAttachHooker.kt)
- [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt](xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt)
- [zygisk/src/main/cpp/ipc_bridge.cpp](zygisk/src/main/cpp/ipc_bridge.cpp)
- [zygisk/src/main/cpp/module.cpp](zygisk/src/main/cpp/module.cpp)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used throughout the Vector codebase. It serves as a bridge between high-level architectural concepts and their specific implementations in the code.

## Core Framework and Native Engines

### Zygisk
A feature of Magisk/KernelSU that allows modules to run code in the `zygote` process (the parent of all Android apps). Vector uses this as its primary entry point to inject the framework into every application and the system server.
*   **Code Pointers:** `zygisk/src/main/cpp/module.cpp`, `zygisk/src/main/kotlin/org/matrix/vector/core/Main.kt`.
*   **Sources:** [README.md:16-18](), [zygisk/src/main/cpp/module.cpp:1-50]().

### LSPlant
The primary ART (Android Runtime) hooking engine used by Vector. It provides stable, native-level Java method instrumentation by manipulating ART internal structures.
*   **Code Pointers:** `external/lsplant`.
*   **Sources:** [README.md:18-20](), [external/CMakeLists.txt:25-26]().

### Dobby
A multi-platform instrumentation toolkit used for low-level inline binary hooking. In Vector, it is used to hook native C/C++ functions where PLT hooking is insufficient.
*   **Code Pointers:** `external/dobby`.
*   **Sources:** [README.md:102-102](), [external/CMakeLists.txt:23-23]().

### LSPlt
A Linker/Loader hooking library that intercepts calls at the Procedure Linkage Table (PLT). Vector utilizes this for lightweight native hooking, specifically in the `dex2oat` wrapper.
*   **Code Pointers:** `external/lsplt`, `dex2oat/src/main/cpp/oat_hook.cpp`.
*   **Sources:** [external/CMakeLists.txt:13-15](), [zygisk/src/main/cpp/module.cpp:1-15]().

### VectorModule
The C++ class implementing `zygisk::ModuleBase`. It handles the initial handshake with Zygisk and manages the native context for each process.
*   **Code Pointers:** `zygisk/src/main/cpp/module.cpp`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:76-83]().

### ElfImage
A native parser for ELF files mapped in memory, used alongside symbol caches to resolve functions in libraries like `libbinder.so`.
*   **Code Pointers:** `native/src/elf/elf_image.h`.
*   **Sources:** [zygisk/src/main/cpp/ipc_bridge.cpp:3-5]().

Sources: [README.md:16-20](), [zygisk/src/main/cpp/module.cpp:76-83](), [zygisk/src/main/cpp/ipc_bridge.cpp:3-5](), [external/CMakeLists.txt:13-26]()

---

## Runtime and Hooking APIs

### XposedBridge
The standard Java-side API layer that provides the `de.robv.android.xposed` namespace. It allows legacy modules to interact with Vector using the original Xposed API.
*   **Code Pointers:** `xposed/libxposed/`, `legacy/`.
*   **Sources:** [README.md:83-85](), [.gitmodules:19-21]().

### libxposed
A modern, type-safe hooking API designed to replace the legacy Xposed API. Vector provides a full implementation of both the module-side and service-side `libxposed` specifications.
*   **Code Pointers:** `xposed/`, `services/libxposed`.
*   **Sources:** [README.md:84-91](), [.gitmodules:16-21]().

### VectorChain
The execution engine for Java hooks. It manages a recursive state machine that allows multiple modules to hook the same method and decide whether to call the original implementation via `proceed()`.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt`.
*   **Sources:** [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:1-30]()

### VectorNativeHooker
The bridge component responsible for invoking native JNI methods to establish hooks within the runtime via `HookBridge`.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/hookers/`
*   **Sources:** [README.md:80-84]()

### VectorModuleClassLoader
A specialized class loader used to isolate and load module DEX contents into memory without triggering standard file-system lookups for module classes.
*   **Code Pointers:** `xposed/src/main/kotlin/org/matrix/vector/impl/VectorModuleClassLoader.kt`
*   **Sources:** [zygisk/src/main/cpp/module.cpp:142-173]()

### HookBridge & ResourcesHook
**HookBridge** manages the mapping between ART `ArtMethod` pointers and Java hook callbacks. **ResourcesHook** rewrites binary Android XML resources (`resources.arsc` / layout XMLs) via `libandroidfw` internals to support `XResources`.
*   **Code Pointers:** `native/src/jni/HookBridge.cpp`, `native/src/jni/ResourcesHook.cpp`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:118-131]()

Sources: [README.md:80-91](), [.gitmodules:16-21](), [zygisk/src/main/cpp/module.cpp:118-173]()

---

## Android Runtime and Compilation Concepts

### ART / dex2oat
**ART** is the Android Runtime. **dex2oat** is the ahead-of-time (AOT) compiler that converts DEX files into OAT (machine code) files. Vector intercepts `dex2oat` to prevent method inlining, which would otherwise break hooks.
*   **Code Pointers:** `dex2oat/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:38-39]()

### OAT / DEX
**DEX** (Dalvik Executable) contains Java bytecode. **OAT** is the ELF-wrapped compiled code used by ART. Vector spoofs OAT headers to hide its instrumentation.
*   **Code Pointers:** `dex2oat/src/main/cpp/include/oat.h`.
*   **Sources:** [dex2oat/src/main/cpp/oat_hook.cpp:68-85]()

### PreloadedDex
An RAII wrapper in native code that manages memory allocations for preloaded framework DEX bytes before they are handed over to `InMemoryDexClassLoader`.
*   **Code Pointers:** `native/src/core/context.h`.
*   **Sources:** [zygisk/src/main/cpp/module.cpp:142-145]()

### XResources & XSharedPreferences
Xposed-compatible subsystems. **XResources** intercepts resource inflation to let modules swap out drawables/layouts. **XSharedPreferences** provides direct file-based shared preferences reading across process boundaries with SELinux context handling.
*   **Code Pointers:** `xposed/src/main/kotlin/de/robv/android/xposed/XResources.java`, `xposed/src/main/kotlin/de/robv.android.xposed.XSharedPreferences.java`.
*   **Sources:** [README.md:83-85]()

### SELinux xposed_data Context
A specific SELinux security context (`u:object_r:xposed_data:s0`) used to label Vector's configuration and data directories under `/data/misc`.
*   **Code Pointers:** `zygisk/module/sepolicy.rule`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:130-132]()

Sources: [manager/src/main/res/values-pl/strings.xml:38-39](), [zygisk/src/main/cpp/module.cpp:142-145](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:130-132]()

---

## Daemon, State, and Configuration

### VectorDaemon & VectorService
**VectorDaemon** is the root-privileged out-of-process coordinator launched via `app_process`. **VectorService** is the main Binder service implementation (`IVectorDaemon.Stub`) living inside the daemon.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/VectorDaemon.kt`, `daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35]()

### DaemonState & ProcessScope
**DaemonState** represents the immutable snapshot of the current daemon configurations, loaded modules, and system statuses. **ProcessScope** defines a particular target process (`processName`, `uid`) being evaluated for hook injection.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/DaemonState.kt`, `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ProcessScope.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-37]()

### ConfigCache
The realization pipeline that reads module databases, evaluates scopes, resolves package managers, and atomically swaps out `DaemonState` instances.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83]()

### Module Scope & ScopeOrigin
**Module Scope** defines the whitelist of applications a module is allowed to hook. **ScopeOrigin** designates how a scope was populated (e.g., static declaration via `module.prop` vs. dynamic user configuration).
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/data/ModuleDatabase.kt`, `manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt`.
*   **Sources:** [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:27-51]()

### Parasitic Manager
A deployment mode where the Manager UI is hosted inside another application process to avoid detection by apps scanning for the Vector Manager package name.
*   **Code Pointers:** `zygisk/src/main/kotlin/org/matrix/vector/core/ParasiticManagerHooker.kt`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:64-70]()

Sources: [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:27-51]()

---

## IPC, Services, and Build Tooling

### IPCBridge
A C++ utility facilitating Binder transactions from native code to rendezvous with the system server and fetch the daemon's Binder handle.
*   **Code Pointers:** `zygisk/src/main/cpp/ipc_bridge.cpp`.
*   **Sources:** [zygisk/src/main/cpp/ipc_bridge.cpp:133-137]()

### IVectorDaemon & IManagerService
AIDL service interfaces defining the communication contract between native/manager modules and the core daemon subsystems.
*   **Code Pointers:** `services/daemon-service/`, `services/manager-service/`.
*   **Sources:** [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35]()

### ServiceLocator
A dependency injection container used across the Compose manager application to supply repositories, clients, and state controllers.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt`.
*   **Sources:** [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:95-95]()

### Ambience
Visual canvas renderers (Snow, Maze, Circuit, Matrix) used in the manager home screen to provide interactive themes.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/ui/appearance/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:123-128]()

### Canary Build
Automated CI pre-releases generated via GitHub Actions workflows on pushes to the `master` branch.
*   **Code Pointers:** `.github/workflows/core.yml`.
*   **Sources:** [README.md:48-52]()

### Soft Reboot
A quick restart of Android's runtime environment (`zygote` and user services via `setprop sys.boot_anim 0`) without rebooting the kernel.
*   **Sources:** [README.md:20-22]()

### SignInfo
A build metadata utility task used to embed APK signing credentials and validation info during the Gradle build pipeline.
*   **Code Pointers:** `daemon/src/main/kotlin/org/matrix/vector/daemon/` (GenerateSignInfoTask).
*   **Sources:** [README.md:7-10]()

### Crowdin
The localization platform used to synchronize translations across 40+ language resource directories.
*   **Code Pointers:** `crowdin.yml`.
*   **Sources:** [README.md:8-8]()

### Navigation 3
The modern Jetpack Navigation library providing navigation state and route routing across Compose screens in the manager app.
*   **Code Pointers:** `manager/src/main/kotlin/org/matrix/vector/manager/navigation/`.
*   **Sources:** [manager/src/main/res/values-pl/strings.xml:11-14]()

Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:133-137](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/screens/modules/ScopeViewModel.kt:95-95](), [manager/src/main/res/values-pl/strings.xml:11-128](), [README.md:7-52]()

---

## Architecture Diagrams

### System Entity Mapping: IPC and Daemon Flow
This diagram maps high-level architecture components to the underlying code entities handling IPC transactions.

```mermaid
graph TD
    subgraph "Application Process"
        A["VectorModule (cpp)"] -- "Uses" --> B["ipc_bridge.cpp"]
        B -- "transact('activity')" --> C["Binder Driver"]
    end

    subgraph "System Server"
        C -- "Intercepted by" --> D["SystemServerService.kt"]
        D -- "Proxies" --> E["IVectorDaemon (AIDL)"]
    end

    subgraph "Daemon Process"
        E -- "Implemented by" --> F["VectorService.kt"]
        F -- "Maintains" --> G["ConfigCache.kt"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-dasharray: 5 5
```
Sources: [zygisk/src/main/cpp/ipc_bridge.cpp:81-95](), [zygisk/src/main/cpp/module.cpp:76-83](), [daemon/src/main/kotlin/org/matrix/vector/daemon/VectorService.kt:32-35](), [daemon/src/main/kotlin/org/matrix/vector/daemon/data/ConfigCache.kt:29-83]()

### Hooking Stack: From Java Hookers to ART Engines
This diagram illustrates how API layers bridge user modules down to the runtime hooking engine.

```mermaid
graph BT
    subgraph "Java Space"
        H1["XposedBridge / libxposed"] --> H2["VectorChain.kt"]
        H2 --> H3["VectorNativeHooker.kt"]
    end

    subgraph "JNI / Native Space"
        H3 -- "JNI Call" --> N1["HookBridge.cpp"]
        N1 -- "Uses" --> N2["LSPlant (external/lsplant)"]
        N2 -- "Inline Hook Fallback" --> N3["Dobby (external/dobby)"]
        N2 -- "PLT Hooking" --> N4["LSPlt (external/lsplt)"]
    end

    N2 --> ART["ART ArtMethod"]
```
Sources: [README.md:18-22](), [README.md:100-103](), [external/CMakeLists.txt:23-28](), [xposed/src/main/kotlin/org/matrix/vector/impl/hooks/VectorChain.kt:1-30]()