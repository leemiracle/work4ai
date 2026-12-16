<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/artifacts/ApkToolPlus.xml](.idea/artifacts/ApkToolPlus.xml)
- [.idea/libraries/apktool.xml](.idea/libraries/apktool.xml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [app/app.iml](app/app.iml)
- [app/src/META-INF/MANIFEST.MF](app/src/META-INF/MANIFEST.MF)

</details>



This page describes what ApkToolPlus is, the problems it solves, its major feature areas, and the high-level module and architectural layout of the codebase. For details on any specific subsystem, follow the links to the relevant wiki pages.

---

## What is ApkToolPlus?

ApkToolPlus is a cross-platform, visual desktop application for analyzing and manipulating Android APK files. It is written in Java and built on JavaFX. The entry point is `com.linchaolong.apktoolplus.Main`, declared in [app/src/META-INF/MANIFEST.MF:3]().

The application bundles several established open-source tools (apktool, dex2jar, dx, baksmali, JBE, Jad, Proguard) into a single runnable JAR, providing a unified GUI over these tools. It also includes an APK protection module (`lib.JiaGu`) for DEX encryption and anti-reverse engineering.

The final build artifact is `ApkToolPlus.jar`, produced under `out/artifacts/ApkToolPlus/` via IntelliJ's artifact build system. See [1.1](#1.1) for details on the build layout and [1.2](#1.2) for bundled external tools.

---

## Feature Areas

| # | Feature | Description |
|---|---------|-------------|
| 1 | **ApkTool** | Decompile, recompile, and sign APK files |
| 2 | **APK Protection (JiaGu)** | DEX encryption, anti-reverse engineering, secondary-packaging prevention |
| 3 | **ApkInfoPrinter** | View APK metadata: `AndroidManifest.xml`, signature, version; supports drag-and-drop |
| 4 | **Source Viewer** | View APK Java source via JD-GUI; supports multi-dex |
| 5 | **Format Conversion** | `jar2smali`, `class2smali`, `dex2smali`, `apk2smali`, `smali2dex`, `class2dex` |
| 6 | **Icon Badge Generator** | Generate icon badges/overlays |
| 7 | **Bundled Tools** | JD (Java decompiler), JAD, JBE (bytecode editor), Proguard (obfuscation) |

Sources: [README.md:15-62](), [README_en.md:15-62]()

---

## Project Module Structure

The project is organized as an IntelliJ IDEA multi-module workspace. All modules are compiled and merged into a single `ApkToolPlus.jar` artifact.

**Module Map:**

```mermaid
graph TD
    app["app\ncom.linchaolong.apktoolplus.Main"]
    builder["app.Builder\ncom.linchaolong.apktoolplus.builder.UpdateJiaGuTask"]

    libUtils["lib.Utils\nStringUtils, FileHelper, FileWalker, Logger"]
    libRes["lib.Res\napktool.jar, framework-res.apk"]
    libApkParser["lib.ApkParser\nnet.dongliu.apk.parser"]
    libAXML["lib.AXMLPrinter\nAXMLPrinter2"]
    libJiaGu["lib.JiaGu\nDEX encryption / anti-reverse"]
    libJBE["lib.JBE\nJava bytecode editor"]
    libJad["lib.Jad\nJava decompiler (Jad)"]
    libProguard["lib.Proguard\nCode obfuscation (Proguard)"]

    app --> libUtils
    app --> libRes
    app --> libApkParser
    app --> libAXML
    app --> libJiaGu
    app --> libJBE
    app --> libJad
    app --> libProguard

    builder -->|"repackages lib.JiaGu into app"| app
    builder --> libJiaGu
```

Sources: [README.md:64-76](), [app/app.iml:1-19](), [.idea/artifacts/ApkToolPlus.xml:1-30]()

---

## Module Roles

| Module | Key Classes / Contents | Purpose |
|--------|------------------------|---------|
| `app` | `Main`, `AppManager`, `Config`, `ApkToolPlus`, `PackageTool`, UI activities | Main application: UI, lifecycle, all APK operations |
| `app.Builder` | `UpdateJiaGuTask` | Ant task to compile and package `lib.JiaGu` |
| `lib.Utils` | `StringUtils`, `FileHelper`, `FileWalker`, `Logger` | Shared utilities |
| `lib.Res` | `apktool.jar`, `framework-res.apk` | Vendored resources deployed at runtime |
| `lib.ApkParser` | `net.dongliu.apk.parser` | APK metadata parsing |
| `lib.AXMLPrinter` | `axmlprinter.AXMLPrinter` | Binary XML decoding |
| `lib.JiaGu` | `DexProtector`, native `.so` files | DEX encryption and dynamic loading |
| `lib.JBE` | JBE classes | Java bytecode editing |
| `lib.Jad` | Jad binaries | Java decompilation |
| `lib.Proguard` | Proguard classes | Java code obfuscation |

Sources: [README.md:64-76](), [app/app.iml:10-17]()

---

## Core Operation Pipeline

The `ApkToolPlus` class (in the `app` module) acts as a facade that chains bundled JARs to implement each APK manipulation operation. All UI modules delegate to it.

**`ApkToolPlus` method-to-tool mapping:**

```mermaid
flowchart LR
    subgraph "Input Formats"
        apkIn[".apk"]
        dexIn[".dex"]
        jarIn[".jar / .class"]
        smaliIn["smali/"]
        dirIn["decompiled dir/"]
    end

    subgraph "ApkToolPlus (core facade)"
        decompile["decompile()"]
        recompile["recompile()"]
        signApk["signApk()"]
        signApkV2["signApkV2()"]
        dex2smali["dex2smali()"]
        smali2dex["smali2dex()"]
        class2dex["class2dex()"]
        dex2jar["dex2jar()"]
        jar2smali["jar2smali()"]
        class2smali["class2smali()"]
    end

    subgraph "Bundled Tools"
        apktoolJar["apktool.jar"]
        baksmali["org.jf.baksmali"]
        smaliBuilder["brut.androlib.src.SmaliBuilder"]
        dxMain["com.android.dx.command.dexer.Main (dx.jar)"]
        dex2jarCmd["com.googlecode.dex2jar.tools.* (dex-tools suite)"]
        jarsigner["jarsigner (JDK)"]
        apksigner["apksigner (Android SDK)"]
    end

    apkIn --> decompile --> apktoolJar
    dirIn --> recompile --> apktoolJar
    apkIn --> signApk --> jarsigner
    apkIn --> signApkV2 --> apksigner
    dexIn --> dex2smali --> baksmali
    smaliIn --> smali2dex --> smaliBuilder
    jarIn --> class2dex --> dxMain
    dexIn --> dex2jar --> dex2jarCmd
    jarIn --> jar2smali --> class2smali --> class2dex
```

For full documentation of each method, see [3](#3).

Sources: [README.md:15-48](), [.idea/artifacts/ApkToolPlus.xml:10-26]()

---

## SDK Integration Pipeline (PackageTool)

The most complex system in the codebase is `PackageTool.build()`, which orchestrates SDK injection into an existing APK. It takes a `BuildConfig` object specifying the input APK, SDK list, signing config, and various merge parameters, then executes a multi-step pipeline:

```mermaid
flowchart TD
    BC["BuildConfig\n(apk, sdkList, packageName,\nkeystoreConfig, abiFilters, ...)"]
    BC --> PT["PackageTool.build()"]
    PT --> D["1. ApkToolPlus.decompile()"]
    D --> M["2. ManifestCombiner.combine()"]
    M --> R["3. ResMerger.copyRes() / copySo()"]
    R --> A["4. Copy assets (assetsFileList)"]
    A --> CF["5. FileConfigTool.setParam().save()"]
    CF --> RC["6. ApkToolPlus.recompile()"]
    RC --> S["7. signApk() or signApkV2()"]
    S --> OUT["Signed output .apk"]
```

For full documentation, see [4](#4).

Sources: [README.md:23-29]()

---

## UI Architecture

The application UI is built with JavaFX. `com.linchaolong.apktoolplus.Main` is the JavaFX entry point, and it initializes `AppManager` for lifecycle management and `Config` for persistent settings.

```mermaid
graph TD
    Main["com.linchaolong.apktoolplus.Main\n(JavaFX Application)"]
    AppMgr["AppManager\n(init, dirs, apktool.jar deploy)"]
    Cfg["Config\n(config.properties)"]

    Main --> AppMgr
    Main --> Cfg

    subgraph "ApkTool Module"
        ATV["ApkToolView (FXML)"]
        ATA["ApkToolActivity\n(decompile / recompile / sign handlers)"]
        ATV --> ATA
    end

    subgraph "Info Module"
        AIPA["ApkInfoPrinterActivity\n(drag-drop, metadata display)"]
    end

    subgraph "Settings Module"
        ATSA["ApkToolSettingsActivity\n(tool paths, keystore)"]
        ASA["AboutSettingsActivity"]
    end

    Main --> ATA
    Main --> AIPA
    Main --> ATSA
    Main --> ASA

    ATA --> ApkToolPlus["ApkToolPlus (core facade)"]
    AIPA --> ApkToolPlus
```

For full documentation of the UI, see [5](#5).

Sources: [README.md:88-98](), [app/src/META-INF/MANIFEST.MF:3]()

---

## Build Artifact

The deployable artifact is `ApkToolPlus.jar`, assembled by IntelliJ from the following components (see [.idea/artifacts/ApkToolPlus.xml:1-30]()):

| Component | Source |
|-----------|--------|
| `app` compiled output | `out/production/app` |
| `lib.Utils` compiled output | `out/production/lib.Utils` |
| `lib.ApkParser` compiled output | `out/production/lib.ApkParser` |
| `lib.AXMLPrinter` compiled output | `out/production/lib.AXMLPrinter` |
| `lib.JBE` compiled output | `out/production/lib.JBE` |
| `lib.Res` compiled output | `out/production/lib.Res` (includes `apktool.jar`) |
| `dx.jar` (extracted) | `lib.Utils/libs/dx.jar` |
| `dex-tools` suite (extracted) | `lib.Utils/libs/dex-*.jar`, `d2j-*.jar` |
| `dom4j-1.6.1.jar` (extracted) | `lib.Utils/libs/` |
| `commons-io-2.4.jar` (extracted) | `lib.Utils/libs/` |
| `apktool.jar` (extracted) | `lib.Res/src/apktool/apktool.jar` |

The `MANIFEST.MF` sets `Main-Class: com.linchaolong.apktoolplus.Main` and adds `apktool.jar` to the runtime `Class-Path` at `./Temp/apktool.jar` and `./temp/apktool.jar` — the locations where `AppManager` deploys it at startup.

For module-by-module detail see [1.1](#1.1); for external tools see [1.2](#1.2).

Sources: [.idea/artifacts/ApkToolPlus.xml:1-30](), [app/src/META-INF/MANIFEST.MF:1-4]()

---

