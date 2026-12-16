<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 10 Glossary · fetched 2026-11-16 -->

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