<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 4 Core Components · fetched 2026-11-16 -->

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

