# Page: Overview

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

# Page: Project Modules and Build Artifact

# Project Modules and Build Artifact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/artifacts/ApkToolPlus.xml](.idea/artifacts/ApkToolPlus.xml)
- [.idea/libraries/apktool.xml](.idea/libraries/apktool.xml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [app/app.iml](app/app.iml)
- [app/src/META-INF/MANIFEST.MF](app/src/META-INF/MANIFEST.MF)
- [lib.Res/src/apktool/apktool.jar](lib.Res/src/apktool/apktool.jar)

</details>



This page describes the IntelliJ IDEA project layout for ApkToolPlus: the purpose of each module, how modules depend on each other, what gets packaged into the final `ApkToolPlus.jar` artifact, and how the JAR's entry point is declared. For details on the external tools and resources vendored inside the artifact, see [Bundled External Tools and Resources](#1.2). For the application startup sequence that occurs after the JAR is launched, see [Application Lifecycle and Configuration](#2).

---

## Module Overview

The project is split into one main application module, one build-utility module, and eight library modules. The separation keeps third-party code, resources, and application logic in distinct compilation units.

| Module | Role | Key Contents |
|---|---|---|
| `app` | Main application module; only module with a runnable `main()` | `com.linchaolong.apktoolplus.Main`, all UI and core logic |
| `app.Builder` | Build-time helper; not shipped in the artifact | `com.linchaolong.apktoolplus.builder.UpdateJiaGuTask` |
| `lib.Utils` | Shared utilities and third-party JARs depot | `StringUtils`, `FileHelper`, `FileWalker`, `Logger`; hosts most bundled JARs in `lib.Utils/libs/` |
| `lib.Res` | Resource bundle | `apktool.jar`, `framework-res.apk` |
| `lib.ApkParser` | APK metadata parsing | `net.dongliu.apk.parser` classes |
| `lib.AXMLPrinter` | Binary XML decoding | `axmlprinter.AXMLPrinter` |
| `lib.JBE` | Java bytecode editor (bundled tool) | JBE UI and engine classes |
| `lib.Jad` | Java decompiler (bundled tool) | Jad binaries/launcher |
| `lib.Proguard` | Code obfuscation (bundled tool) | ProGuard binaries/launcher |
| `lib.JiaGu` | APK protection: DEX encryption, anti-reverse | `DexProtector`, native `.so` files |

Sources: [README.md:64-75]()

---

## Module Dependency Graph

The diagram below shows compile-time module dependencies as declared in `app.iml` and how `app.Builder` relates to the rest of the project.

**Module dependency graph**

```mermaid
graph TD
    app["app\n(com.linchaolong.apktoolplus.Main)"]
    appBuilder["app.Builder\n(UpdateJiaGuTask)"]
    libUtils["lib.Utils\n(FileHelper, StringUtils, Logger)"]
    libRes["lib.Res\n(apktool.jar, framework-res.apk)"]
    libApkParser["lib.ApkParser\n(net.dongliu.apk.parser)"]
    libAXML["lib.AXMLPrinter\n(axmlprinter.AXMLPrinter)"]
    libJBE["lib.JBE\n(Java Bytecode Editor)"]
    libJad["lib.Jad\n(Jad decompiler)"]
    libProguard["lib.Proguard\n(ProGuard)"]
    libJiaGu["lib.JiaGu\n(DexProtector)"]

    app --> libUtils
    app --> libRes
    app --> libApkParser
    app --> libAXML
    app --> libJBE
    app --> libJad
    app --> libProguard

    appBuilder --> libJiaGu
    appBuilder -->|"packages jiagu.zip\ninto app resources"| app
```

Sources: [app/app.iml:1-20](), [README.md:64-98]()

---

## Artifact Composition

Running **Build → Artifacts → ApkToolPlus → Build** in IntelliJ IDEA produces a single fat JAR: `out/artifacts/ApkToolPlus/ApkToolPlus.jar`.

The artifact definition at [`.idea/artifacts/ApkToolPlus.xml`]() specifies two kinds of inclusions:

- **`module-output`** — compiled `.class` files from a module.
- **`dir-copy`** — copies a directory of compiled classes as-is into the JAR root.
- **`extracted-dir`** — unpacks a third-party JAR and merges its contents into the fat JAR root (i.e., the dependency becomes part of the single JAR rather than a separate classpath entry).

### Included Modules (compiled classes)

| Inclusion type | Source |
|---|---|
| `module-output` | `app` |
| `dir-copy` | `out/production/lib.Utils` |
| `dir-copy` | `out/production/lib.ApkParser` |
| `dir-copy` | `out/production/lib.AXMLPrinter` |
| `dir-copy` | `out/production/lib.JBE` |
| `module-output` | `lib.Res` (bundles `apktool.jar` and `framework-res.apk` as classpath resources) |

Sources: [.idea/artifacts/ApkToolPlus.xml:5-29]()

### Bundled and Extracted JARs

All JARs stored under `lib.Utils/libs/` are extracted (unpacked) directly into the artifact root:

| JAR file | Purpose |
|---|---|
| `dx.jar` | Java → Dalvik DEX compilation (`com.android.dx`) |
| `dom4j-1.6.1.jar` | XML manipulation |
| `zip4j_1.3.2.jar` | ZIP file handling |
| `jd-gui-1.4.0.jar` | JD-GUI Java decompiler UI |
| `jpinyin-1.1.8.jar` | Pinyin utility |
| `commons-io-2.4.jar` | Apache Commons IO |
| `pull-parser-2.1.10.jar` | Pull XML parser |
| `asm-debug-all-5.0.3.jar` | ASM bytecode manipulation |
| `dex-ir-2.1-SNAPSHOT.jar` | dex-tools intermediate representation |
| `d2j-smali-2.1-SNAPSHOT.jar` | Smali assembler/disassembler |
| `dex-tools-2.1-SNAPSHOT.jar` | dex2jar tooling core |
| `d2j-jasmin-2.1-SNAPSHOT.jar` | Jasmin assembler for dex2jar |
| `dex-reader-2.1-SNAPSHOT.jar` | DEX file reader |
| `dex-writer-2.1-SNAPSHOT.jar` | DEX file writer |
| `d2j-base-cmd-2.1-SNAPSHOT.jar` | dex2jar command base |
| `dex-reader-api-2.1-SNAPSHOT.jar` | DEX reader API |
| `dex-translator-2.1-SNAPSHOT.jar` | DEX → JVM translation |
| `apktool.jar` (from `lib.Res/src/apktool/`) | APK decoding/building |

Sources: [.idea/artifacts/ApkToolPlus.xml:10-29]()

### Modules Excluded from the Artifact

`lib.Jad`, `lib.Proguard`, and `lib.JiaGu` are **not** included as module outputs in the artifact. Their native binaries and resources are instead bundled separately:

- `lib.Jad` and `lib.Proguard` ship native executables that are launched as external processes at runtime.
- `lib.JiaGu` is repackaged into a `jiagu.zip` resource by `app.Builder` (`UpdateJiaGuTask`) and placed inside the `app` module's resource directory before the artifact is built. See [APK Protection (JiaGu)](#6) for details.

---

## Artifact Structure Diagram

**What goes into ApkToolPlus.jar**

```mermaid
graph TD
    jar["ApkToolPlus.jar\n(out/artifacts/ApkToolPlus/)"]

    appClasses["app module classes\n(com.linchaolong.apktoolplus.*)"]
    libUtilsClasses["lib.Utils classes\n(StringUtils, FileHelper, Logger, ...)"]
    libApkParserClasses["lib.ApkParser classes\n(net.dongliu.apk.parser.*)"]
    libAXMLClasses["lib.AXMLPrinter classes\n(axmlprinter.AXMLPrinter)"]
    libJBEClasses["lib.JBE classes\n(JBE editor)"]
    libResOutput["lib.Res resources\n(apktool.jar, framework-res.apk)"]

    dxJar["dx.jar (extracted)\ncom.android.dx"]
    dex2jarSuite["dex-tools suite (extracted)\ndex-ir, dex-reader, dex-writer,\nd2j-smali, dex-translator, ..."]
    dom4j["dom4j-1.6.1.jar (extracted)"]
    commonsIO["commons-io-2.4.jar (extracted)"]
    asm["asm-debug-all-5.0.3.jar (extracted)"]
    otherLibs["zip4j, jd-gui, jpinyin,\npull-parser (extracted)"]
    apktoolExtracted["apktool.jar (extracted)\nbrut.androlib.*"]

    jar --> appClasses
    jar --> libUtilsClasses
    jar --> libApkParserClasses
    jar --> libAXMLClasses
    jar --> libJBEClasses
    jar --> libResOutput
    jar --> dxJar
    jar --> dex2jarSuite
    jar --> dom4j
    jar --> commonsIO
    jar --> asm
    jar --> otherLibs
    jar --> apktoolExtracted
```

Sources: [.idea/artifacts/ApkToolPlus.xml:1-30]()

---

## MANIFEST.MF and Entry Point

The JAR's manifest at [app/src/META-INF/MANIFEST.MF]() declares:

```
Manifest-Version: 1.0
Class-Path: ./Temp/apktool.jar;./temp/apktool.jar
Main-Class: com.linchaolong.apktoolplus.Main
```

Two points to note:

1. **`Main-Class`** is `com.linchaolong.apktoolplus.Main`. Double-clicking the JAR (with a JDK installed) launches this class directly.

2. **`Class-Path`** references `./Temp/apktool.jar` and `./temp/apktool.jar` (case variants for OS compatibility). Even though `apktool.jar` is extracted into the fat JAR's root, `AppManager` also writes a copy of it to a temp directory at startup. The Class-Path entry ensures the JVM can find it there too. See [AppManager](#2.1) for the freshness-check and extraction logic.

Sources: [app/src/META-INF/MANIFEST.MF:1-4]()

---

## Build Steps Summary

| Step | Action |
|---|---|
| 1 | Open the project in IntelliJ IDEA |
| 2 | (Optional) If `lib.JiaGu` was modified, run `com.linchaolong.apktoolplus.builder.UpdateJiaGuTask` in `app.Builder` to regenerate `jiagu.zip` inside the `app` resources |
| 3 | In IDEA: **Build → Artifacts → ApkToolPlus → Build** |
| 4 | Collect output from `out/artifacts/ApkToolPlus/ApkToolPlus.jar` |

The build requires Apache Ant to be installed and on the `PATH` (used by `app.Builder`'s Ant tasks). The artifact itself is produced by the IDEA artifact builder, not by a standalone Ant script.

Sources: [README.md:82-98](), [README_en.md:80-96]()

---

# Page: Bundled External Tools and Resources

# Bundled External Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/framework-25.jar](framework/framework-25.jar)
- [framework/framework-res.apk](framework/framework-res.apk)
- [lib.JiaGu/project.properties](lib.JiaGu/project.properties)
- [lib.Res/src/apktool/apktool.jar](lib.Res/src/apktool/apktool.jar)
- [lib.Utils/libs/dx.jar](lib.Utils/libs/dx.jar)
- [lib.Utils/libs/json-simple-1.1.jar](lib.Utils/libs/json-simple-1.1.jar)

</details>



This page documents the third-party JARs, APK resources, and native tools that are vendored directly into the ApkToolPlus project. These artifacts are shipped inside the application's modules and are invoked programmatically at runtime to perform APK operations.

For information about how the application locates and deploys these tools at startup, see [AppManager](#2.1). For the module layout that contains these files, see [Project Modules and Build Artifact](#1.1). For the core class that calls these tools, see [Core APK Operations](#3).

---

## Overview

ApkToolPlus does not require users to install external CLI tools on their `PATH`. Instead, it embeds all necessary tool JARs as resources within its module library structure. At runtime, tools are either invoked in-process via their Java entry points or, in the case of `apktool.jar`, deployed to a temp directory by `AppManager` before use.

**Tool Inventory**

| Artifact | Location in Project | Role |
|---|---|---|
| `apktool.jar` | `lib.Res/src/apktool/` | APK decompile, recompile, framework install |
| `dx.jar` | `lib.Utils/libs/` | Java `.class` → Dalvik DEX conversion |
| dex-tools suite | `app` module libs | DEX ↔ JAR conversion |
| `framework-res.apk` | `lib.Res/src/apktool/` | Android framework resources for apktool |
| `framework-25.jar` | `lib.Res/src/apktool/` | Android API stubs for compilation |
| `dom4j-1.6.1.jar` | `app` module libs | XML document manipulation |
| `commons-io-2.4.jar` | `app` module libs | File I/O utilities |
| `json-simple-1.1.jar` | `lib.Utils/libs/` | Lightweight JSON parsing |

Sources: [lib.Res/src/apktool/apktool.jar:1-5](), [lib.Utils/libs/dx.jar:1-4](), [lib.Utils/libs/json-simple-1.1.jar:1-3]()

---

## apktool.jar

**Location:** `lib.Res/src/apktool/apktool.jar`

**Main class:** `brut.apktool.Main`

`apktool.jar` is the core APK manipulation engine. It is bundled inside the `lib.Res` module and is the most central third-party dependency in the entire project. The `AppManager` class extracts this JAR to the application's temp directory on startup, then `ApkToolPlus` invokes it via its Java `main` method.

The JAR contains the full `brut.apktool.*` and `brut.androlib.*` packages, including:

- `brut.apktool.Main` — CLI entry point, exposed as `Main$Verbosity`, `Main$1`, `Main$2` inner classes visible in the JAR
- `org.apache.commons.cli.*` — bundled command-line argument parsing (the JAR is self-contained)
- `brut.androlib.src.SmaliBuilder` — used for smali-to-DEX compilation (invoked by `ApkToolPlus.smali2dex()`)
- `org.jf.baksmali.*` — used for DEX-to-smali disassembly (invoked by `ApkToolPlus.dex2smali()`)

**Operations that use apktool.jar:**

| `ApkToolPlus` method | apktool command |
|---|---|
| `decompile()` | `apktool d` |
| `recompile()` | `apktool b` |
| `installFramework()` | `apktool if` |
| `dex2smali()` | `baksmali` (embedded) |
| `smali2dex()` | `SmaliBuilder` (embedded) |

Sources: [lib.Res/src/apktool/apktool.jar:2-6]()

---

## dx.jar

**Location:** `lib.Utils/libs/dx.jar`

**Main class:** `com.android.dx.command.Main`

`dx.jar` is the Android SDK's `dx` tool, which converts Java `.class` files (bytecode) to Dalvik `.dex` format. It is used by `ApkToolPlus.class2dex()`, which calls `com.android.dx.command.dexer.Main` in-process.

The JAR's manifest declares:

```
Main-Class: com.android.dx.command.Main
Created-By: soong_zip
```

The full `com.android.dex.*` package is bundled within this JAR, providing DEX file read/write support for parsing and writing DEX format structures such as `Dex`, `ClassDef`, `ClassData`, `Code`, and related types.

**Operations that use dx.jar:**

| `ApkToolPlus` method | dx entry point |
|---|---|
| `class2dex()` | `com.android.dx.command.dexer.Main` |
| `class2smali()` | calls `class2dex()` as first step |
| `jar2smali()` | calls `class2smali()` as first step |

Sources: [lib.Utils/libs/dx.jar:1-4]()

---

## dex-tools Suite

**Location:** `app` module libs

The dex-tools suite is a set of JARs derived from the `dex2jar` open-source project. Together they provide bidirectional DEX ↔ JAR conversion.

| JAR | Primary package | Role |
|---|---|---|
| `dex-ir` | `com.googlecode.d2j.dex.*` | DEX intermediate representation |
| `dex-reader` | `com.googlecode.d2j.reader.*` | Parse raw `.dex` files |
| `dex-writer` | `com.googlecode.d2j.writer.*` | Emit `.dex` files |
| `d2j-smali` | `com.googlecode.d2j.smali.*` | Smali assembler/disassembler |
| `dex-tools` | `com.googlecode.dex2jar.tools.*` | CLI entry points: `Dex2jarCmd`, `Jar2Dex` |

**Operations that use dex-tools:**

| `ApkToolPlus` method | dex-tools class |
|---|---|
| `dex2jar()` | `com.googlecode.dex2jar.tools.Dex2jarCmd` |
| `jar2dex()` | `com.googlecode.dex2jar.tools.Jar2Dex` |

Sources: Diagram 1 (project module structure), Diagram 2 (core APK operation pipeline)

---

## framework-res.apk and framework-25.jar

**Location:** `lib.Res/src/apktool/`

These two files are Android framework resources required by `apktool` when decoding APKs that reference AOSP resource IDs.

| File | Purpose |
|---|---|
| `framework-res.apk` | Standard Android framework resource table; installed to apktool's framework cache via `installFramework()` |
| `framework-25.jar` | Android API 25 stubs; used as a classpath reference during compilation steps |

`AppManager` handles installing `framework-res.apk` into the apktool framework directory at startup or when triggered via the settings UI (see [AppManager](#2.1) and [Settings](#5.3)).

Sources: Diagram 1 (lib.Res module contents)

---

## Supporting Library JARs

### dom4j-1.6.1.jar

**Location:** `app` module libs

`dom4j` is an XML document model library used for reading and writing Android XML files (primarily `AndroidManifest.xml`) during the SDK integration pipeline. It is used by `ManifestCombiner` and related classes in the `PackageTool` system.

### commons-io-2.4.jar

**Location:** `app` module libs

Apache Commons IO provides file copy, directory traversal, and stream utilities. Used throughout the codebase, notably in `ApkToolYml.save()` (see [String, YAML, and Logging Utilities](#7.2)) and file-copy operations in `ResMerger`.

### json-simple-1.1.jar

**Location:** `lib.Utils/libs/json-simple-1.1.jar`

A minimal JSON library providing `JSONObject`, `JSONArray`, `JSONValue`, and `JSONParser` (in package `org.json.simple`). Used within the `lib.Utils` module for any configuration or data interchange that requires JSON parsing.

Sources: [lib.Utils/libs/json-simple-1.1.jar:1-27]()

---

## External Runtime Dependencies (Not Bundled)

Two signing tools are not bundled as JARs but are expected to be available on the host system. Their paths are configured through the Settings UI and persisted in `config.properties` (see [Config](#2.2)).

| Tool | Expected source | Used by |
|---|---|---|
| `jarsigner` | JDK installation | `ApkToolPlus.signApk()` (V1 signing) |
| `apksigner` | Android SDK `build-tools` | `ApkToolPlus.signApkV2()` (V2 signing) |

---

## Tool Location Map

The following diagram maps each bundled artifact to its module location and the `ApkToolPlus` method that invokes it.

**Diagram: Bundled Tool Locations and Invocation Points**

```mermaid
graph TD
    subgraph "lib.Res module"
        apktoolJar["apktool.jar\nbrut.apktool.Main"]
        frameworkRes["framework-res.apk"]
        framework25["framework-25.jar"]
    end

    subgraph "lib.Utils/libs"
        dxJar["dx.jar\ncom.android.dx.command.Main"]
        jsonSimple["json-simple-1.1.jar\norg.json.simple.*"]
    end

    subgraph "app module libs"
        dex2jarTools["dex-tools suite\ncom.googlecode.dex2jar.tools.*"]
        dom4j["dom4j-1.6.1.jar"]
        commonsIO["commons-io-2.4.jar"]
    end

    subgraph "ApkToolPlus core facade"
        decompile["decompile()\nrecompile()\ninstallFramework()"]
        class2dex["class2dex()"]
        dex2jar["dex2jar()\njar2dex()"]
        dex2smali["dex2smali()"]
        smali2dex["smali2dex()"]
    end

    apktoolJar --> decompile
    apktoolJar --> dex2smali
    apktoolJar --> smali2dex
    frameworkRes --> decompile
    dxJar --> class2dex
    dex2jarTools --> dex2jar
```

Sources: [lib.Res/src/apktool/apktool.jar:1-5](), [lib.Utils/libs/dx.jar:1-4]()

---

## Invocation Architecture

The following diagram shows precisely which Java class entry points are called for each tool invocation inside `ApkToolPlus`.

**Diagram: Java Entry Points for Each Bundled Tool**

```mermaid
flowchart LR
    subgraph "ApkToolPlus methods"
        A["decompile()"]
        B["recompile()"]
        C["installFramework()"]
        D["dex2smali()"]
        E["smali2dex()"]
        F["class2dex()"]
        G["dex2jar()"]
        H["jar2dex()"]
    end

    subgraph "Bundled entry points"
        AT["brut.apktool.Main\n(apktool.jar)"]
        BK["org.jf.baksmali.Main\n(apktool.jar)"]
        SB["brut.androlib.src.SmaliBuilder\n(apktool.jar)"]
        DX["com.android.dx.command.dexer.Main\n(dx.jar)"]
        D2J["com.googlecode.dex2jar.tools.Dex2jarCmd\n(dex-tools)"]
        J2D["com.googlecode.dex2jar.tools.Jar2Dex\n(dex-tools)"]
    end

    A --> AT
    B --> AT
    C --> AT
    D --> BK
    E --> SB
    F --> DX
    G --> D2J
    H --> J2D
```

Sources: Diagram 2 (Core APK Operation Pipeline), [lib.Utils/libs/dx.jar:1-4](), [lib.Res/src/apktool/apktool.jar:2-6]()

---

# Page: Application Lifecycle and Configuration

# Application Lifecycle and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/Config.java](app/src/com/linchaolong/apktoolplus/Config.java)
- [app/src/com/linchaolong/apktoolplus/core/AppManager.java](app/src/com/linchaolong/apktoolplus/core/AppManager.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java](app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml](app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml)

</details>



This page covers how ApkToolPlus initializes at startup, how the `apktool.jar` dependency is deployed at runtime, how the release vs. development environments are distinguished, what directories the application manages, and how user configuration is persisted via `Config`. For deep dives into individual classes, see [AppManager](#2.1) and [Config](#2.2).

---

## Overview

The application lifecycle is managed by two classes that work in tandem:

| Class | File | Role |
|---|---|---|
| `AppManager` | `app/src/com/linchaolong/apktoolplus/core/AppManager.java` | Environment detection, directory management, `apktool.jar` deployment, browser/Sublime integration, exit guard |
| `Config` | `app/src/com/linchaolong/apktoolplus/Config.java` | Property loading/saving, typed accessors, all configuration keys |

`AppManager.init()` is the single entry point called at startup. It calls `Config.init()` and `initApkTool()` in sequence. The JavaFX entrypoint (`Main`) triggers this before rendering any UI.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88](), [app/src/com/linchaolong/apktoolplus/Config.java:107-127]()

---

## Startup Sequence

**Title: Application Initialization Flow**

```mermaid
sequenceDiagram
    participant Main as "Main (JavaFX)"
    participant AM as "AppManager"
    participant Cfg as "Config (static initializer)"
    participant FS as "Filesystem"

    Main->>AM: "init()"
    AM->>AM: "getRoot().isDirectory() → set isReleased"
    AM->>Cfg: "Config.init()"
    Cfg->>FS: "load config.properties from getRuntimeDir()"
    Cfg->>Cfg: "read MANIFEST.MF for version"
    Cfg->>Cfg: "restore log level, log file output flag"
    Cfg->>Cfg: "set default kAppOutputDir if absent"
    AM->>AM: "initApkTool()"
    AM->>FS: "check Temp/apktool.jar freshness"
    alt "stale or missing"
        AM->>FS: "updateApkTool() → copy/extract to Temp/"
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88](), [app/src/com/linchaolong/apktoolplus/Config.java:86-127]()

---

## Environment Detection

`AppManager.isReleased` is a `static boolean` set during `init()` by checking whether `getRoot()` returns a directory or a `.jar` file:

```
isReleased = !getRoot().isDirectory();
```

- **Development**: `getRoot()` is the `out/production/ApkToolPlus` output directory. `isReleased = false`.
- **Release**: `getRoot()` is `ApkToolPlus.jar` itself. `isReleased = true`.

This flag changes the behavior of `initApkTool()` and `updateApkTool()`:

| Condition | `isReleased = false` (dev) | `isReleased = true` (release) |
|---|---|---|
| Freshness check | Compare mod-time with `lib.Res/src/apktool/apktool.jar` in project | Compare with entry timestamp inside the enclosing `.jar` via `JarUtils.getLastUpdatedTime()` |
| Copy source | `getProjectDir()/lib.Res/src/apktool/apktool.jar` via `FileHelper.copyFile()` | `ClassUtils.releaseResourceToFile()` extracts from JAR classpath |

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:26-78]()

---

## Directory Layout

`AppManager` provides all directory accessors. The structure is relative to the runtime directory (i.e., the folder containing the JAR or `out/production/` in dev).

**Title: Directory Accessor Relationships**

```mermaid
graph TD
    getRoot["getRoot()\njar file OR out/production dir"]
    getRuntimeDir["getRuntimeDir()\ngetRoot().getParentFile()"]
    getProjectDir["getProjectDir()\ngetRuntimeDir()../../.."]
    getTempDir["getTempDir()\ngetRuntimeDir()/Temp/"]
    getOutputDir["getOutputDir()\nfrom Config(kAppOutputDir)\nOR getRuntimeDir()/ApkToolPlus_Files/"]
    getLogDir["getLogDir()\ngetOutputDir()/Log/"]
    apkTool["apkTool\ngetTempDir()/apktool.jar"]
    configFile["configFile\ngetRuntimeDir()/config.properties"]

    getRoot --> getRuntimeDir
    getRuntimeDir --> getProjectDir
    getRuntimeDir --> getTempDir
    getRuntimeDir --> getOutputDir
    getRuntimeDir --> configFile
    getTempDir --> apkTool
    getOutputDir --> getLogDir
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:187-254](), [app/src/com/linchaolong/apktoolplus/Config.java:33]()

| Accessor | Path (release) | Notes |
|---|---|---|
| `getRuntimeDir()` | Folder containing `ApkToolPlus.jar` | Base for all other paths |
| `getTempDir()` | `<runtime>/Temp/` | Created on first access if absent |
| `getOutputDir()` | `<runtime>/ApkToolPlus_Files/` | Overridable via `Config.kAppOutputDir` |
| `getLogDir()` | `<output>/Log/` | Created on first access if absent |
| `getProjectDir()` | `<runtime>/../../` | Dev-mode only; three levels up from class output dir |

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:196-254]()

---

## `apktool.jar` Deployment

`apktool.jar` is a bundled dependency (see [Bundled External Tools and Resources](#1.2)) that must exist on disk to be invoked as a subprocess. `AppManager` manages this lifecycle explicitly:

1. On every startup, `initApkTool()` checks whether `Temp/apktool.jar` exists.
2. If it exists, the modification time is compared against the bundled source.
3. If stale or absent, `updateApkTool()` deletes the old file and copies a fresh one.

A custom `apktool.jar` can be set by the user via `Config.kApkToolPath`. When that key is set and the file exists, `getApkTool()` returns it directly and skips the managed copy entirely.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:32-78]()

---

## Configuration Persistence (`Config`)

`Config` is a pure-static class backed by a `java.util.Properties` object. The backing file is `<runtime>/config.properties`.

### Loading

The `static {}` initializer runs when the class is first referenced — before `Config.init()` is called. It loads `config.properties` if the file exists, silently proceeding with an empty `Properties` object if it does not.

[app/src/com/linchaolong/apktoolplus/Config.java:86-102]()

### `Config.init()`

Called by `AppManager.init()`. Performs:
1. Reads `META-INF/MANIFEST.MF` from the classpath to extract `Manifest-Version` as the application version string.
2. Calls `LogUtils.setLogLevel()` using the persisted `kLogLevel` value.
3. Restores the `LogManager` file-output flag from `kIsLogOutputFile`.
4. Sets `kAppOutputDir` to `AppManager.getOutputDir()` if not already stored.

[app/src/com/linchaolong/apktoolplus/Config.java:107-127]()

### Saving

`Config.save()` is asynchronous. It submits a task to `TaskManager` that writes the `Properties` object to `config.properties`. An optional `Runnable` callback fires after a successful write.

[app/src/com/linchaolong/apktoolplus/Config.java:141-165]()

### Typed Accessors

| Method | Return type | Behavior |
|---|---|---|
| `get(key)` | `String` | Delegates to `Properties.getProperty()` |
| `get(key, defaultVal)` | `String` | Returns `defaultVal` if key absent |
| `getBoolean(key, defaultVal)` | `boolean` | Case-insensitive `"true"` check |
| `getInt(key, defaultVal)` | `int` | `Integer.parseInt()` on stored string |
| `getFile(key)` | `File` | Returns `null` if path is empty/absent |
| `getDir(key)` | `File` | If stored path is a file, returns its parent; returns `null` if path doesn't exist |
| `set(key, String/Boolean/Number)` | `void` | Overloaded; all convert to string storage |

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:192-237]()

---

## Configuration Key Reference

All keys are `public static final String` constants on the `Config` class.

**Title: Config Key Categories**

```mermaid
graph LR
    subgraph "Tool Paths"
        kApkToolPath["kApkToolPath"]
        kApkSignerPath["kApkSignerPath"]
        kSublimePath["kSublimePath"]
        kSublimeCmdParams["kSublimeCmdParams"]
        kFrameworkFilePath["kFrameworkFilePath"]
    end

    subgraph "Keystore / Signing"
        kKeystoreFilePath["kKeystoreFilePath"]
        kKeystoreAlias["kKeystoreAlias"]
        kAliasPassword["kAliasPassword"]
        kKeystorePassword["kKeystorePassword"]
    end

    subgraph "Directory Memory"
        kLastOpenDecompileDir["kLastOpenDecompileDir"]
        kLastOpenRecompileDir["kLastOpenRecompileDir"]
        kLastOpenApkSignDir["kLastOpenApkSignDir"]
        kLastOpenApkInfoDir["kLastOpenApkInfoDir"]
        kLastOpenDex2SmaliDir["kLastOpenDex2SmaliDir"]
        kLastOpenSmali2DexDir["kLastOpenSmali2DexDir"]
        kLastOpenClass2DexDir["kLastOpenClass2DexDir"]
        kLastOpenDex2JarDir["kLastOpenDex2JarDir"]
        kLastOpenJar2SmaliDir["kLastOpenJar2SmaliDir"]
        kLastOpenClass2SmaliDir["kLastOpenClass2SmaliDir"]
        kLastOpenJadDir["kLastOpenJadDir"]
    end

    subgraph "App / UI State"
        kAppOutputDir["kAppOutputDir"]
        kLogLevel["kLogLevel"]
        kIsLogOutputFile["kIsLogOutputFile"]
        kLastPageIndex["kLastPageIndex"]
        kIconShowBorder["kIconShowBorder"]
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:40-77]()

---

## Application Exit Flow

`AppManager.exit()` checks whether any tasks are still queued in `TaskManager` before allowing the process to terminate. If tasks are pending, it shows a confirmation dialog. Once confirmed (or if no tasks are pending), `quit()` runs `Platform.exit()` on the JavaFX thread and installs a `PlatformImpl.FinishListener` that calls `System.exit(0)` to kill the JVM process.

```mermaid
flowchart TD
    exitCall["AppManager.exit()"]
    checkQueue["TaskManager.get().queueSize() > 0?"]
    dialog["Global.dialog() confirmation"]
    quit["quit()"]
    platformExit["Platform.runLater → Platform.exit()"]
    listener["PlatformImpl.FinishListener.exitCalled()"]
    kill["System.exit(0)"]

    exitCall --> checkQueue
    checkQueue -- "yes" --> dialog
    checkQueue -- "no" --> quit
    dialog -- "confirmed" --> quit
    quit --> platformExit --> listener --> kill
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:93-126]()

---

## Sublime Text Integration

`AppManager.showInSublime(File file)` opens a file or directory in Sublime Text. It reads the executable path from `Config.kSublimePath` and optional command parameters from `Config.kSublimeCmdParams`. The placeholder `%target%` in the params string is replaced with the absolute path of the target file before executing via `CmdUtils.exec()`. The `isAdd` variant appends `--add` to the command to add the path to an existing Sublime window.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:282-323]()

---

# Page: AppManager

# AppManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/AppManager.java](app/src/com/linchaolong/apktoolplus/core/AppManager.java)

</details>



`AppManager` is the central lifecycle and environment manager for ApkToolPlus. It handles application startup (including deploying `apktool.jar` to the temp directory), resolves runtime directory paths, manages application exit with a pending-task guard, and provides utilities for opening files in the browser or Sublime Text.

For how configuration values are persisted and retrieved, see [Config](#2.2). For the higher-level context of how `init()` is called at startup, see [Application Lifecycle and Configuration](#2).

---

## Initialization

`AppManager.init()` is the first call made when the application starts. It performs three actions in sequence:

[app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88]()

| Step | Action | Detail |
|---|---|---|
| 1 | Set `isReleased` | Checks whether `getRoot()` returns a file (JAR) or a directory (IDE output). If a file, we're in release mode. |
| 2 | `Config.init()` | Loads `config.properties` and populates all configuration keys. |
| 3 | `initApkTool()` | Ensures a current copy of `apktool.jar` is present in the temp directory. |

**`isReleased` flag:** This boolean distinguishes release mode (running from `ApkToolPlus.jar`) from development mode (running from IntelliJ's `out/production/` directory). Many other methods branch on this flag.

```
isReleased = !getRoot().isDirectory()
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88]()

---

## `apktool.jar` Deployment

`apktool.jar` is bundled inside the application. At startup it is extracted to the `Temp/` directory so it can be invoked as a regular file at runtime. The logic checks whether the copy already in `Temp/` is up to date, and replaces it only when a newer version is available.

**Initialization diagram:**

```mermaid
flowchart TD
    A["initApkTool()"] --> B{"apkTool exists\nin Temp/?"}
    B -- "No" --> U["updateApkTool()"]
    B -- "Yes" --> C{"isReleased?"}
    C -- "Yes (JAR mode)" --> D["JarUtils.getLastUpdatedTime()\ncompare with apkTool.lastModified()"]
    C -- "No (dev mode)" --> E["compare lib.Res/src/apktool/apktool.jar\nlastModified() with apkTool.lastModified()"]
    D --> F{"bundled version\nnewer?"}
    E --> F
    F -- "Yes" --> U
    F -- "No" --> G["Use existing Temp/apktool.jar"]
    U --> H{"isReleased?"}
    H -- "Yes" --> I["ClassUtils.releaseResourceToFile()\nextract from JAR classpath"]
    H -- "No" --> J["FileHelper.copyFile()\ncopy from lib.Res/src/"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:42-78]()

### Key constants and fields

| Symbol | Value | Meaning |
|---|---|---|
| `APKTOOL_FILE` | `"apktool.jar"` | Filename of apktool binary |
| `APKTOOL_PATH` | `"apktool/apktool.jar"` | Classpath-relative path inside the JAR |
| `apkTool` | `new File(getTempDir(), APKTOOL_FILE)` | Live reference to the deployed file in `Temp/` |

**Custom `apktool.jar` override:** Before returning `apkTool`, `getApkTool()` first checks `Config.getFile(Config.kApkToolPath)`. If the user has configured a custom path that exists on disk, it is returned instead and the default deployment is bypassed entirely.

[app/src/com/linchaolong/apktoolplus/core/AppManager.java:32-40]()

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:28-78]()

---

## Directory Accessors

All directory accessors are static methods. They derive their locations relative to the runtime root determined by `getRoot()`.

**Directory resolution diagram:**

```mermaid
flowchart TD
    R["getRoot()\nClassUtils.getProtectionDomain()\n.getCodeSource().getLocation()"]
    R --> RD["getRuntimeDir()\ngetRoot().getParentFile()"]
    RD --> PD["getProjectDir()\ngetRuntimeDir()\n.getParentFile().getParentFile()"]
    RD --> TD["getTempDir()\ngetRuntimeDir() / Temp/"]
    RD --> OD["getOutputDir()\nConfig.kAppOutputDir or\ngetRuntimeDir() / ApkToolPlus_Files/"]
    OD --> LD["getLogDir()\ngetOutputDir() / Log/"]
```

| Method | Returns | Notes |
|---|---|---|
| `getRoot()` | JAR file or `out/production/` dir | The decision point for `isReleased` |
| `getRuntimeDir()` | Parent of `getRoot()` | The working directory where the JAR lives |
| `getProjectDir()` | Two parents above `getRuntimeDir()` | Only meaningful in dev mode; used to locate `lib.Res/src/` |
| `getTempDir()` | `<runtimeDir>/Temp/` | Created automatically if absent; holds `apktool.jar` and intermediate files |
| `getOutputDir()` | `<runtimeDir>/ApkToolPlus_Files/` | Can be overridden by `Config.kAppOutputDir`; created if absent |
| `getLogDir()` | `<outputDir>/Log/` | Created automatically if absent |

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:186-254]()

---

## Application Exit Flow

`exit()` is the public entry point for shutting down the application. It checks whether any tasks are still queued before proceeding.

**Exit flow diagram:**

```mermaid
flowchart TD
    E["AppManager.exit()"] --> Q{"TaskManager.get()\n.queueSize() > 0?"}
    Q -- "Yes" --> D["Global.dialog()\nask user to confirm"]
    D -- "User confirms" --> QT["quit()"]
    Q -- "No" --> QT
    QT --> PL["Platform.runLater()"]
    PL --> AL["PlatformImpl.addListener()\nFinishListener"]
    AL --> PE["Platform.exit()"]
    PE --> SE["exitCalled() →\nSystem.exit(0)"]
```

- `exit()` uses `TaskManager.get().queueSize()` to detect in-progress work. If any tasks are pending, a confirmation dialog is shown before proceeding.
- `quit()` is private. It schedules `Platform.exit()` on the JavaFX thread via `Platform.runLater()`, and registers a `PlatformImpl.FinishListener` so that `System.exit(0)` is called once the platform actually shuts down, ensuring the JVM process terminates.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:93-126]()

---

## Browser Launcher

Three overloads of `browser()` open a URI or file using the system's default application (`java.awt.Desktop`):

| Overload | Parameter | Notes |
|---|---|---|
| `browser(URI uri)` | `java.net.URI` | Core implementation; no-op if `uri` is null |
| `browser(String uri)` | String URL | Parses string to `URI` then delegates |
| `browser(File file)` | `java.io.File` | Converts via `file.toURI()`; no-op if file does not exist |

The `File` overload doubles as a way to launch `.cmd` or other executable files via the OS association.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:129-171]()

---

## Sublime Text Integration

`showInSublime()` opens a file or directory in Sublime Text by constructing a shell command and running it via `CmdUtils.exec()`.

The Sublime Text executable path is read from `Config.kSublimePath`. An optional command-line template stored in `Config.kSublimeCmdParams` supports the `%target%` placeholder, which is replaced with the absolute path of the target file.

```
cmd = sublimePath + " " + finalCmdParams   // with custom template
cmd = sublimePath + " " + file.getAbsolutePath()  // default
cmd = cmd + " --add"                        // if isAdd == true
```

| Method | Signature | Behavior |
|---|---|---|
| `showInSublime(File)` | single file | Opens file, `isAdd = false` |
| `showInSublime(File, boolean isAdd)` | file + add flag | Appends `--add` to command when `isAdd` is `true` |
| `showInSublime(List<File>)` | list of files | Iterates, calls single-file variant for each |

Returns `false` and logs an error if the file does not exist or if `Config.kSublimePath` is not set.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:281-323]()

---

## `copyToTemp` Utility

`copyToTemp(File file, String outName)` copies a file or directory into the temp directory under a given name and returns the destination `File`. Returns `null` if the source is missing or `outName` is empty.

[app/src/com/linchaolong/apktoolplus/core/AppManager.java:263-274]()

---

## Summary of Public API

```mermaid
classDiagram
    class AppManager {
        +boolean isReleased$
        +String APKTOOL_FILE$
        +String APKTOOL_PATH$
        +init()$
        +exit()$
        +getRoot() File$
        +getRuntimeDir() File$
        +getProjectDir() File$
        +getTempDir() File$
        +getOutputDir() File$
        +getLogDir() File$
        +getApkTool() File$
        +initApkTool()$
        +copyToTemp(File, String) File$
        +browser(URI)$
        +browser(String)$
        +browser(File)$
        +showInSublime(File) boolean$
        +showInSublime(File, boolean) boolean$
        +showInSublime(List) void$
        +getVersion() String$
    }
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:1-324]()

---

# Page: Config

# Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/Config.java](app/src/com/linchaolong/apktoolplus/Config.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java](app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml](app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml)

</details>



This page documents the `Config` class, which is the single source of truth for all user-configurable settings in ApkToolPlus. It handles loading from and persisting to `config.properties`, exposes typed accessors for reading values, and provides constants used throughout the application (window dimensions, app name, URLs).

For the application lifecycle context that surrounds `Config` (how `AppManager` initializes directories and calls `Config.init()`), see [AppManager](#2.1). For the UI settings screen that reads and writes these keys, see [Settings](#5.3).

---

## Role in the Application

`Config` is a fully static class — it has no instances. All state is held in a single `java.util.Properties` object loaded at class-initialization time. The file it persists to is `config.properties`, located in the runtime directory resolved by `AppManager.getRuntimeDir()`.

**Persistence file path:**  
`<runtimeDir>/config.properties`

The file is loaded in a `static {}` block and written back via an async `TaskManager` submission. This means reads are always synchronous and writes are non-blocking.

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:30-102]()

---

## Initialization Sequence

**Diagram: Config Lifecycle**

```mermaid
sequenceDiagram
    participant JVM as "JVM Class Loader"
    participant StaticBlock as "static{} block"
    participant Props as "config (Properties)"
    participant File as "config.properties"
    participant Init as "Config.init()"
    participant LogMgr as "LogManager"
    participant AppMgr as "AppManager"

    JVM->>StaticBlock: "class loaded"
    StaticBlock->>File: "check configFile.exists()"
    alt "file exists"
        StaticBlock->>Props: "config.load(FileInputStream)"
    else "file missing"
        StaticBlock->>Props: "empty Properties"
    end
    Note over JVM,Props: "config is now populated (or empty)"
    JVM->>Init: "Config.init() called by Main"
    Init->>Init: "read MANIFEST.MF → version"
    Init->>Props: "getInt(kLogLevel, DEBUG)"
    Init->>LogMgr: "LogUtils.setLogLevel(...)"
    Init->>LogMgr: "setIsLogFileOutput(...)"
    Init->>AppMgr: "getOutputDir() if kAppOutputDir not set"
```

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:86-127]()

The static block runs when the class is first referenced. `Config.init()` is called separately (by application startup code) to perform follow-up initialization that requires other subsystems (e.g., `LogManager`, `AppManager`) to already be ready.

---

## Application-Level Constants

These constants are not persisted — they are hardcoded in the class.

| Constant | Value | Purpose |
|---|---|---|
| `WINDOW_WIDTH` | `960` | Main window width (pixels) |
| `WINDOW_HEIGHT` | `500` | Main window height (pixels) |
| `APP_NAME` | `"ApkToolPlus"` | Used as the comment header in `config.properties` |
| `TRUE` / `FALSE` | `"true"` / `"false"` | Canonical string representations for boolean config values |
| `BLOG_URL` | `https://cyrus-studio.github.io/blog` | Opened by `AboutSettingsActivity.actionBlog()` |
| `GITHUB_URL` | `https://github.com/CYRUS-STUDIO` | Opened by `AboutSettingsActivity.actionGithub()` |
| `DEFAULT_LOADING_IMAGE` | `res/gif/loading.gif` | Default loading GIF URL |

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:19-84]()

---

## Configuration Keys

All keys are `public static final String` constants on the `Config` class. They map directly to keys in `config.properties`.

### Tool Paths

| Key Constant | Property Name | Purpose |
|---|---|---|
| `kApkToolPath` | `keyApkToolPath` | Path to a custom `apktool.jar` override |
| `kApkSignerPath` | `keyApkSignerPath` | Path to `apksigner` executable |
| `kSublimePath` | `sublimePath` | Path to Sublime Text executable |
| `kSublimeCmdParams` | `sublimeCmdParams` | Extra command-line params for Sublime Text |
| `kFrameworkFilePath` | `frameworkFilePath` | Path to a custom framework `.apk` to install |

### Keystore / Signing Credentials

| Key Constant | Property Name | Purpose |
|---|---|---|
| `kKeystoreFilePath` | `keystoreFilePath` | Path to `.jks` / `.keystore` file |
| `kKeystoreAlias` | `alias` | Key alias within the keystore |
| `kAliasPassword` | `aliasPassword` | Password for the alias |
| `kKeystorePassword` | `keystorePassword` | Keystore-level password |

### Last-Opened Directories

These keys track the last directory a user opened in each file dialog, so the dialog reopens in the same location.

| Key Constant | Property Name |
|---|---|
| `kLastOpenDecompileDir` | `lastOpenDecompileDir` |
| `kLastOpenRecompileDir` | `lastOpenRecompileDir` |
| `kLastOpenApkSignDir` | `lastOpenApkSignDir` |
| `kLastOpenApkInfoDir` | `lastOpenApkInfoDir` |
| `kLastOpenJar2SmaliDir` | `lastOpenJar2SmaliDir` |
| `kLastOpenClass2SmaliDir` | `lastOpenClass2SmaliDir` |
| `kLastOpenDex2SmaliDir` | `lastOpenDex2SmaliDir` |
| `kLastOpenSmali2DexDir` | `lastOpenSmali2DexDir` |
| `kLastOpenClass2DexDir` | `lastOpenClass2DexDir` |
| `kLastOpenDex2JarDir` | `lastOpenDex2JarDir` |
| `kLastOpenJadDir` / `kLastOpenJadJarDir` | `lastOpenJadJarDir` |
| `kLastOpenIconDir` | `lastOpenIconDir` |
| `kLastOpenJiaoBiaoDir` | `lastOpenJiaoBiaoDir` |
| `kLastSaveIconDir` | `lastSaveIconDir` |
| `kLastJiaGuAddApkDir` | `lastJiaGuAddApkDir` |
| `kLastOpenApkParserDir` | `lastOpenApkParserDir` |
| `kLastEasySDKOpenDir` | `lastEasySDKOpenDir` |

### Application / UI Preferences

| Key Constant | Property Name | Purpose |
|---|---|---|
| `kAppOutputDir` | `appOutputDir` | Default output directory for built APKs |
| `kLogLevel` | `logLevel` | Integer log level (restored on `init()`) |
| `kIsLogOutputFile` | `isLogOutputFile` | Boolean: whether to write logs to file |
| `kLastPageIndex` | `lastPageIndex` | Last selected tab/page index in the UI |
| `kIconShowBorder` | `iconShowBorder` | Boolean: whether to show icon border in icon tool |

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:39-77]()

---

## Methods

### `init()`

[app/src/com/linchaolong/apktoolplus/Config.java:107-127]()

Performs deferred initialization after the class is loaded:
1. Reads `META-INF/MANIFEST.MF` from the classpath and extracts `Manifest-Version` into the `version` field.
2. Calls `LogUtils.setLogLevel()` with the stored `kLogLevel` value (defaulting to `LogUtils.DEBUG`).
3. Restores `LogManager` file-output flag from `kIsLogOutputFile`.
4. If `kAppOutputDir` is not yet set, writes `AppManager.getOutputDir().getPath()` as the default.

### `save()` and `save(Runnable callback)`

[app/src/com/linchaolong/apktoolplus/Config.java:141-165]()

Persists `config` to `configFile` asynchronously via `TaskManager.get().submit(...)`. The file is written using `Properties.store()`. An optional `callback` `Runnable` is executed on the background thread after the file write completes.

This means `save()` returns immediately on the calling thread — typically the JavaFX UI thread — and the actual I/O happens off-thread.

### Typed Accessors

**Diagram: Accessor Method Relationships**

```mermaid
flowchart TD
    props["config\n(java.util.Properties)"]

    getRaw["get(key, defaultVal)\nconfig.getProperty(key,defaultVal)"]
    getStr["get(key)\nget(key, null)"]
    getBool["getBoolean(key, defaultVal)\nTRUE.equalsIgnoreCase(result)"]
    getIntM["getInt(key, defaultVal)\nInteger.parseInt(result)"]
    getFileM["getFile(key)\nnew File(path)"]
    getDirM["getDir(key)\nresolves file-vs-directory"]

    props --> getRaw
    getRaw --> getStr
    getRaw --> getBool
    getRaw --> getIntM
    getStr --> getFileM
    getStr --> getDirM
```

| Method | Return Type | Behavior on missing key |
|---|---|---|
| `get(key, defaultVal)` | `String` | Returns `defaultVal` |
| `get(key)` | `String` | Returns `null` |
| `getBoolean(key, defaultVal)` | `boolean` | Returns `defaultVal` |
| `getInt(key, defaultVal)` | `int` | Returns `defaultVal` |
| `getFile(key)` | `File` | Returns `null` |
| `getDir(key)` | `File` | Returns `null` |

**`getDir(key)` special behavior:** If the stored path points to a regular file (not a directory), `getDir` returns the file's parent directory. If the path does not exist on disk, it returns `null`.

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:173-218]()

### Setters

| Method | Notes |
|---|---|
| `set(String key, String val)` | Direct `Properties.setProperty()` call |
| `set(String key, Boolean val)` | Converts to `"true"` / `"false"` string constants |
| `set(String key, Number value)` | Converts via `String.valueOf()` |

Calling any `set()` method does **not** automatically trigger a save. Callers must explicitly call `Config.save()` to persist changes.

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:224-238]()

---

## Data Flow Summary

**Diagram: Config Read/Write Flow**

```mermaid
flowchart LR
    disk["config.properties\n(on disk)"]

    subgraph "Startup (static block)"
        load["FileInputStream\nconfig.load()"]
    end

    subgraph "Runtime (in-memory)"
        props["config\njava.util.Properties"]
        set["Config.set(key,val)"]
        get["Config.get / getBoolean\n/ getInt / getFile / getDir"]
    end

    subgraph "Shutdown / User Action"
        task["TaskManager.submit()\n(background thread)"]
        store["FileOutputStream\nconfig.store()"]
    end

    disk -->|"read on class load"| load --> props
    props --> get
    set --> props
    props -->|"Config.save()"| task --> store --> disk
```

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:86-165]()

---

# Page: Core APK Operations

# Core APK Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)

</details>



This page documents the `ApkToolPlus` class ([app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java]()) — the central facade that wraps all APK manipulation operations. Every operation in this class delegates to a bundled external tool via command execution or direct API call.

This page covers the method signatures, parameter contracts, tool delegations, and chaining relationships within `ApkToolPlus`. For how the UI layer calls into these methods, see [User Interface](#5). For how `PackageTool` orchestrates these methods in a full SDK injection pipeline, see [SDK Integration Pipeline](#4).

---

## Overview

`ApkToolPlus` is a static-method utility class. It does not maintain instance state. All methods return a `boolean` success indicator or a `File` result. Errors are reported by invoking a `Callback<Exception>` parameter (where provided), and via `e.printStackTrace()`.

The class covers five operation categories:

| Category | Methods |
|---|---|
| APK decode/build | `decompile()`, `recompile()`, `installFramework()` |
| APK signing | `signApk()` (V1), `signApkV2()` (V2), `installApk()` |
| DEX ↔ Smali conversion | `dex2smali()`, `smali2dex()` |
| Class / JAR ↔ DEX conversion | `class2dex()`, `jar2dex()` (two overloads) |
| Multi-step chains | `class2smali()`, `jar2smali()`, `apk2zip()` |

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:33-498]()

---

## External Tool Dispatch

**Diagram: ApkToolPlus Method-to-Tool Mapping**

```mermaid
flowchart TD
    subgraph "ApkToolPlus static methods"
        decompile["decompile()"]
        recompile["recompile()"]
        installFw["installFramework()"]
        signApk["signApk()"]
        signApkV2["signApkV2()"]
        installApk["installApk()"]
        dex2smali["dex2smali()"]
        smali2dex["smali2dex()"]
        class2dex["class2dex()"]
        jar2dex_file["jar2dex(File,File)"]
        jar2dex_str["jar2dex(File,String)"]
        dex2jar["dex2jar()"]
        apk2zip["apk2zip()"]
        class2smali["class2smali()"]
        jar2smali["jar2smali()"]
    end

    subgraph "External Tools"
        apktoolJar["apktool.jar\n(brut.apktool.Main via CmdUtils)"]
        jarsigner["jarsigner\n(JDK CLI via CmdUtils)"]
        apksigner["apksigner\n(Android SDK CLI via CmdUtils)"]
        adb["adb\n(Android SDK CLI via CmdUtils)"]
        baksmali["org.jf.baksmali.Baksmali\n(direct API)"]
        smaliBuilder["brut.androlib.src.SmaliBuilder\n(direct API)"]
        dxMain["com.android.dx.command.dexer.Main\n(direct API)"]
        dex2jarCmd["com.googlecode.dex2jar.tools.Dex2jarCmd\n(direct API)"]
        jar2dexCmd["com.googlecode.dex2jar.tools.Jar2Dex\n(direct API)"]
        stdApkCmd["com.googlecode.dex2jar.tools.StdApkCmd\n(direct API)"]
    end

    decompile --> apktoolJar
    recompile --> apktoolJar
    installFw --> apktoolJar
    signApk --> jarsigner
    signApkV2 --> apksigner
    installApk --> adb
    dex2smali --> baksmali
    smali2dex --> smaliBuilder
    class2dex --> dxMain
    jar2dex_str --> dxMain
    jar2dex_file --> jar2dexCmd
    dex2jar --> dex2jarCmd
    apk2zip --> stdApkCmd
    class2smali --> class2dex
    class2smali --> dex2smali
    jar2smali --> class2smali
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:1-498]()

---

## APK Decode and Rebuild

### `decompile(File apk, File outDir, Callback<Exception> onException)`

Invokes `apktool d` via `runApkTool()`.

- Always passes `--only-main-classes` to skip secondary DEX files.
- Passes `-f` (force overwrite) when an explicit `outDir` is specified.
- Creates `outDir` via `mkdirs()` before invoking apktool.
- Returns `false` and calls `onException.callback(e)` on any failure.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:75-93]()

### `recompile(File folder, File outApk, Callback<Exception> onException)`

Invokes `apktool b` on a previously decompiled directory.

- If `outApk` is `null`, uses apktool's default output path.
- Otherwise appends `-o <outApk>`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:103-118]()

### `runApkTool(String[] args)`

Private helper called by both `decompile()` and `recompile()`. It:
1. Calls `AppManager.initApkTool()` to ensure the apktool.jar is present in the runtime directory.
2. Builds a `java -jar apktool.jar <args>` command string.
3. Executes it via `CmdUtils.exec()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:486-497]()

### `installFramework(File apkToolFile, File frameworkFile)`

Runs `java -jar apktool.jar if <frameworkFile>` via `CmdUtils.exec()`. Used to register a custom framework APK with apktool so it can be referenced during decompilation of apps that depend on it.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:478-480]()

---

## APK Signing

### `signApk()` — V1 Signing

Two overloads exist:

| Overload | Output Path |
|---|---|
| `signApk(File apk, KeystoreConfig config)` | Same directory as input, named `<name>_signed.apk` |
| `signApk(File apk, File output, KeystoreConfig config)` | Explicit output path |

**Procedure:**
1. Copies the APK to `copy_<name>.apk`.
2. Strips `META-INF/` from the copy via `ZipUtils.removeFileFromZip()` to prevent multiple-signature issues.
3. Builds a `jarsigner` command with `-digestalg SHA1 -sigalg MD5withRSA`.
4. Executes via `CmdUtils.exec()`.
5. Deletes the temporary copy.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:372-420]()

### `signApkV2(File apksigner, File apk, File output, KeystoreConfig config)` — V2 Signing

- Requires an explicit path to the `apksigner` binary (sourced from `Config` / settings UI).
- Follows the same copy-then-sign pattern as `signApk()`.
- Builds: `apksigner sign --ks ... --ks-pass pass:... --ks-key-alias ... --key-pass pass:... --out ...`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:431-463]()

### `KeystoreConfig` Fields

Both signing methods take a `KeystoreConfig` object. Its fields used in command construction:

| Field | Used in command |
|---|---|
| `keystorePath` | `-keystore` / `--ks` |
| `keystorePassword` | `-storepass` / `--ks-pass pass:` |
| `alias` | (last arg) / `--ks-key-alias` |
| `aliasPassword` | `-keypass` / `--key-pass pass:` |

### `installApk(File apkFile)`

Runs `adb install "<path>"` via `CmdUtils.exec()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:482-484]()

---

## Format Conversion

**Diagram: Format Conversion Data Flow**

```mermaid
flowchart LR
    APK[".apk"]
    DEX[".dex"]
    SMALI["smali dir"]
    JAR[".jar"]
    CLASS["classes dir\nor .jar"]
    ZIP[".zip"]

    APK -->|"dex2jar()\nDex2jarCmd.main()"| JAR
    APK -->|"dex2smali()\nBaksmali.disassembleDexFile()"| SMALI
    APK -->|"apk2zip()\nStdApkCmd.main()"| ZIP
    DEX -->|"dex2smali()\nBaksmali.disassembleDexFile()"| SMALI
    DEX -->|"dex2jar()\nDex2jarCmd.main()"| JAR
    SMALI -->|"smali2dex()\nSmaliBuilder.build()"| DEX
    CLASS -->|"class2dex()\ndx dexer.Main.run()"| DEX
    CLASS -->|"class2smali()\nclass2dex then dex2smali"| SMALI
    JAR -->|"jar2dex(File,String)\nclass2dex()"| DEX
    JAR -->|"jar2dex(File,File)\nJar2Dex.main()"| DEX
    JAR -->|"jar2smali()\nclass2smali()"| SMALI
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:120-363]()

### `dex2smali(File dexFile, File outDir)`

Uses `org.jf.baksmali.Baksmali.disassembleDexFile()` directly (no subprocess). Configures a `BaksmaliOptions` object with:

- `deodex = false`, `debugInfo = true`, `localsDirective = true`, `sequentialLabels = true`
- Job count capped at `min(availableProcessors, 6)`
- Loads the DEX via `DexFileFactory.loadDexContainer()` and selects the `classes.dex` entry from a `MultiDexContainer`

Handles ODEX files by setting `options.inlineResolver` via `InlineMethodResolver`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:174-231]()

### `smali2dex(String smaliDirPath, String dexOutputPath)`

Uses `brut.androlib.src.SmaliBuilder.build(ExtFile, File, int)` directly.

- Deletes any pre-existing output file before building.
- Accepts either a directory or a zip file path as `smaliDirPath`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:291-315]()

### `class2dex(File classesDir, String outputDexPath)`

Uses `com.android.dx.command.dexer.Main` directly via `Arguments`:

```
arguments.outName     = outputDexPath
arguments.strictNameCheck = false
arguments.fileNames   = [classesDir.getPath()]
```

Accepts either a `.jar` file or an unpacked classes directory.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:138-165]()

### `jar2dex` — Two Overloads

There are two distinct methods with the same name serving different purposes:

| Signature | Delegates to | Notes |
|---|---|---|
| `jar2dex(File jarFile, String outputDexPath)` | `class2dex()` | Uses dx tool; accepts `.jar` directly |
| `jar2dex(File jarFile, File dexFile)` | `Jar2Dex.main()` | Uses dex2jar suite's converter |

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:127-129]() and [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:340-346]()

### `dex2jar(File file, File jarFile)`

Calls `Dex2jarCmd.main(file.getPath(), "--output", jarFile.getPath(), "--force")`.

- Accepts either a `.dex` or `.apk` file; the dex2jar library handles APK unwrapping internally.
- `--force` overwrites any existing output file.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:323-331]()

### `class2smali(File classesDir, File outDir)` — Two-Step Chain

This is a composite operation implemented as:

1. Create a temporary `temp.dex` in the parent of `classesDir`.
2. Call `class2dex(classesDir, temp.dex)`.
3. Call `dex2smali(temp.dex, outDir)`.
4. Delete `temp.dex`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:256-282]()

### `jar2smali(File jarFile, File outDir)`

Validates that `jarFile` is a file (not a directory), then delegates entirely to `class2smali()`. The JAR is treated as a class container by the dx tool.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:240-247]()

### `apk2zip(File apkFile, File zipFile)`

Calls `StdApkCmd.main(apkFile.getPath(), "-o", zipFile.getPath())`. Normalizes an APK into a standards-compliant ZIP.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:356-363]()

---

## ClassPath Initialization Helper

### `initClassPath(String[] classpaths)`

Creates a `URLClassLoader` from an array of file paths and sets it as the current thread's context class loader (with the original loader as parent). Returns the new `ClassLoader`.

This is used before operations that need to locate classes at runtime from non-standard locations — for example, when running dx or smali tools against classes that reside outside the standard classpath.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:44-65]()

---

## Error Handling Pattern

All methods follow one of two patterns:

**Pattern A — boolean + Callback** (used by `decompile`, `recompile`):
- Wraps body in `try/catch (Exception e)`
- Calls `e.printStackTrace()`
- If `onException != null`, calls `onException.callback(e)`
- Returns `false` on error, `true` on success

**Pattern B — boolean, no callback** (used by conversion methods):
- Validates preconditions early, logs via `LogUtils.w/e`, returns `false`
- No caller-supplied error handler; errors go to stdout/stderr only

**Pattern C — File return** (used by `signApk`, `signApkV2`):
- Throws `RuntimeException` on input validation failure
- Returns the output `File` on success

---

# Page: Decompile and Recompile

# Decompile and Recompile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)
- [lib.Res/src/apktool/apktool.jar](lib.Res/src/apktool/apktool.jar)

</details>



This page documents the `decompile()` and `recompile()` methods in the `ApkToolPlus` class, how they build and dispatch commands to `apktool.jar`, how output paths are handled, and how exceptions are surfaced to callers.

This page covers only the two core operations. For APK signing, see [APK Signing](#3.2). For format conversion operations (dex↔smali, dex↔jar, etc.), see [Format Conversion](#3.3). For how the UI layer calls these methods, see [ApkTool Module](#5.1). For how the SDK injection pipeline calls them, see [SDK Integration Pipeline (PackageTool)](#4).

---

## Overview

Both `decompile()` and `recompile()` are static methods on the `ApkToolPlus` class ([app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java]()), which acts as a facade over the bundled `apktool.jar`. Neither method embeds `apktool` logic directly — they construct a shell command string and delegate execution to `CmdUtils.exec()` via the private `runApkTool()` helper.

**Diagram: Decompile and Recompile Call Chain**

```mermaid
flowchart TD
    decompile["decompile(apk, outDir, onException)"]
    recompile["recompile(folder, outApk, onException)"]
    runApkTool["runApkTool(args[])"]
    initApkTool["AppManager.initApkTool()"]
    getApkTool["AppManager.getApkTool()"]
    CmdUtils["CmdUtils.exec(cmd)"]
    apktoolJar["apktool.jar (subprocess)"]

    decompile -->|"d --only-main-classes -o outDir -f"| runApkTool
    recompile -->|"b -o outApk"| runApkTool
    runApkTool --> initApkTool
    runApkTool --> getApkTool
    runApkTool --> CmdUtils
    CmdUtils --> apktoolJar
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:75-118](), [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:486-497]()

---

## `runApkTool()` — The Shared Dispatcher

Both operations funnel through the private `runApkTool(String[] args)` method ([app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:486-497]()).

Its responsibilities:

1. Call `AppManager.initApkTool()` to ensure `apktool.jar` has been extracted to the runtime directory (see [AppManager](#2.1)).
2. Retrieve the resolved path of `apktool.jar` via `AppManager.getApkTool()`.
3. Concatenate the command as `java -jar <apktool.jar path> <args...>`.
4. Execute the resulting string with `CmdUtils.exec()`.

The method declares `throws InterruptedException, BrutException, IOException`, which are caught and forwarded by the callers.

---

## `decompile()`

**Signature:**

```
public static boolean decompile(File apk, File outDir, Callback<Exception> onException)
```

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:75-93]()

### Behavior

| Parameter | Behaviour when `null` |
|---|---|
| `apk` | Must not be null; used directly as the positional argument |
| `outDir` | If `null`, no `-o` flag is passed; apktool uses its default output location |
| `onException` | If `null`, exceptions are only printed to stderr; no callback fires |

When `outDir` is non-null, the method first calls `outDir.mkdirs()` to ensure the directory exists, then passes it with `-o`. The `-f` (force) flag is always included, meaning an existing output directory is overwritten without prompting.

> **Note:** There is a null-check ordering issue in the source at [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:77-83]() — `outDir.mkdirs()` is called before the `outDir == null` check. In practice, callers always supply a non-null `outDir`, so this does not cause a runtime error.

### apktool command produced

```
java -jar apktool.jar d --only-main-classes <apk_path> -o <outDir_path> -f
```

**The `--only-main-classes` flag** instructs apktool to disassemble only `classes.dex` (and `classes2.dex`, `classes3.dex`, etc.) from the APK, rather than also disassembling framework classes. This makes decompilation faster and produces less output clutter.

**The `-f` flag** forces overwrite of the output directory if it already exists.

---

## `recompile()`

**Signature:**

```
public static boolean recompile(File folder, File outApk, Callback<Exception> onException)
```

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:103-118]()

### Behavior

| Parameter | Behaviour when `null` |
|---|---|
| `folder` | Must not be null; the decompiled directory passed as the positional argument |
| `outApk` | If `null`, no `-o` flag is passed; apktool writes the output APK to `folder/dist/` |
| `onException` | If `null`, exceptions are only printed to stderr; no callback fires |

Unlike `decompile()`, `recompile()` does not create any directories itself. The `outApk`'s parent directory must already exist, or apktool will fail.

### apktool command produced

```
# With outApk specified:
java -jar apktool.jar b <folder_path> -o <outApk_path>

# Without outApk:
java -jar apktool.jar b <folder_path>
```

---

## Exception Handling Pattern

Both methods follow the same exception handling pattern using the `Callback<Exception>` interface:

**Diagram: Exception Handling Flow**

```mermaid
flowchart TD
    call["Caller invokes decompile() or recompile()"]
    try["try: runApkTool()"]
    success["return true"]
    catch["catch(Exception e)"]
    print["e.printStackTrace()"]
    nullCheck{"onException != null?"}
    cb["onException.callback(e)"]
    retFalse["return false"]

    call --> try
    try --> success
    try --> catch
    catch --> print
    catch --> nullCheck
    nullCheck -- "yes" --> cb --> retFalse
    nullCheck -- "no" --> retFalse
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:85-92](), [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:110-117]()

The return value is `true` on success and `false` on any exception. The `Callback<Exception>` parameter gives callers a hook to act on the exception (e.g., show an error dialog) without requiring a try/catch at the call site.

---

## apktool Flag Reference

| Flag | Applies to | Meaning |
|---|---|---|
| `d` | Decompile | apktool decode sub-command |
| `--only-main-classes` | Decompile | Disassemble only `classes*.dex`, not framework classes |
| `-o <path>` | Both | Specify output path (directory for decode, file for build) |
| `-f` | Decompile | Force overwrite of existing output directory |
| `b` | Recompile | apktool build sub-command |

---

## Interaction with `AppManager`

`runApkTool()` depends on two `AppManager` methods:

- `AppManager.initApkTool()` — Extracts `apktool.jar` from the application bundle to the runtime temp directory if not already present or if stale.
- `AppManager.getApkTool()` — Returns the `File` reference to the deployed `apktool.jar`.

This means neither `decompile()` nor `recompile()` will work if `AppManager` has not been initialized by the application lifecycle. See [AppManager](#2.1) for the full initialization sequence.

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:486-497]()

---

## Usage in the SDK Integration Pipeline

The `PackageTool.build()` pipeline calls both methods in sequence as its first and last substantive steps:

1. `ApkToolPlus.decompile()` — step 1, unpack the input APK for modification.
2. `ApkToolPlus.recompile()` — step 9, rebuild the modified directory back into an APK before signing.

See [SDK Integration Pipeline (PackageTool)](#4) for the full context of how the decompiled directory is modified between these two calls.

---

# Page: APK Signing

# APK Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)

</details>



This page documents the APK signing operations in ApkToolPlus: the V1 (`jarsigner`) and V2 (`apksigner`) signing methods, the `KeystoreConfig` parameter, how the `apksigner` binary path is resolved, and the `installApk()` helper. For the UI controls that invoke these methods, see [ApkTool Module](#5.1). For how signing fits into the full SDK injection pipeline, see [SDK Integration Pipeline (PackageTool)](#4).

---

## Overview

Signing is implemented as static methods on the `ApkToolPlus` class in [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](). Two signing schemes are supported:

| Method | Scheme | Underlying Tool | Tool Resolution |
|---|---|---|---|
| `signApk()` | V1 (JAR signing) | `jarsigner` (JDK) | Must be on system `PATH` |
| `signApkV2()` | V2 (APK signing) | `apksigner` (Android SDK) | Path read from `Config.kApkSignerPath` |

Both methods share the same pre-processing steps: copy the input APK, strip the existing `META-INF` directory to avoid multiple-signature errors, run the signing command, then clean up the copy.

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:372-463]()

---

## KeystoreConfig

Both signing methods accept a `KeystoreConfig` object. The UI layer obtains one via `SettingHelper.getKeystoreConfig()`.

| Field | Maps To (jarsigner) | Maps To (apksigner) |
|---|---|---|
| `keystorePath` | `-keystore` | `--ks` |
| `keystorePassword` | `-storepass` | `--ks-pass pass:` |
| `alias` | last positional arg | `--ks-key-alias` |
| `aliasPassword` | `-keypass` | `--key-pass pass:` |

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:404-414](), [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:447-454]()

---

## V1 Signing — `signApk()`

There are two overloads:

- `signApk(File apk, KeystoreConfig config)` — auto-generates output at `<apk_dir>/<name>_signed.apk`.
- `signApk(File apk, File output, KeystoreConfig config)` — writes to an explicit `output` path.

**Execution flow:**

**Diagram: signApk() Execution Flow**

```mermaid
flowchart TD
    A["signApk(apk, output, config)"]
    B["validate apk file exists"]
    C["copy APK to copy_APK_NAME.apk"]
    D["ZipUtils.removeFileFromZip(apkCopy, META-INF)"]
    E["build jarsigner command string\n-digestalg SHA1 -sigalg MD5withRSA\n-keystore -storepass -keypass -signedjar alias"]
    F["CmdUtils.exec(cmd)"]
    G["FileHelper.delete(apkCopy)"]
    H["return signedApk File"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:388-420]()

The assembled command takes the form:

```
jarsigner -digestalg SHA1 -sigalg MD5withRSA \
  -keystore <keystorePath> \
  -storepass <keystorePassword> \
  -keypass <aliasPassword> \
  -signedjar <output.apk> <copy_input.apk> \
  <alias>
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:404-414]()

---

## V2 Signing — `signApkV2()`

Signature: `signApkV2(File apksigner, File apk, File output, KeystoreConfig config)`

The caller is responsible for resolving the `apksigner` binary and passing it as a `File`. The flow mirrors V1:

**Diagram: signApkV2() Execution Flow**

```mermaid
flowchart TD
    A["signApkV2(apksigner, apk, output, config)"]
    B["validate apk file exists"]
    C["copy APK to copy_APK_NAME.apk"]
    D["ZipUtils.removeFileFromZip(apkCopy, META-INF)"]
    E["build apksigner command string\nsign --ks --ks-pass --ks-key-alias --key-pass --out"]
    F["CmdUtils.exec(cmd)"]
    G["FileHelper.delete(apkCopy)"]
    H["return signedApk File"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:431-463]()

The assembled command takes the form:

```
<apksigner_path> sign \
  --ks <keystorePath> \
  --ks-pass pass:<keystorePassword> \
  --ks-key-alias <alias> \
  --key-pass pass:<aliasPassword> \
  --out <output.apk> <copy_input.apk>
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:448-454]()

---

## apkSigner Path Resolution

The `apksigner` binary is not bundled with ApkToolPlus. Its path is stored in the configuration under the key `Config.kApkSignerPath`. The UI layer (`ApkToolActivity.startApkSignV2()`) reads and validates this path before invoking the core method:

**Diagram: apkSigner Path Resolution**

```mermaid
flowchart LR
    cfg["Config.kApkSignerPath\n(config.properties)"]
    read["Config.get(Config.kApkSignerPath)"]
    validate["validate: not empty\nand File.exists()"]
    call["ApkToolPlus.signApkV2(\n  apkSigner, apk, signedApk, config)"]

    cfg --> read --> validate --> call
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:270-278](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:295-313]()

If `Config.kApkSignerPath` is empty or the file does not exist, `startApkSignV2()` shows a toast and returns without signing.

---

## UI Dispatch — `ApkToolActivity`

`ApkToolActivity` contains the three FXML-bound action handlers for signing:

| Method | Trigger | Core Call |
|---|---|---|
| `startApkSignV1()` | V1 sign button | `ApkToolPlus.signApk(apk, config)` |
| `startApkSignV2()` | V2 sign button | `ApkToolPlus.signApkV2(apkSigner, apk, signedApk, config)` |
| `installSignApk()` | Install button | `ApkToolPlus.installApk(lastSignedApk)` |

Both `startApkSignV1()` and `startApkSignV2()` use the `isSigning` boolean guard to prevent concurrent signing operations, and display a `Loading` overlay via `ViewUtils.showLoading()` while the task runs on a background thread via `TaskManager.get().queue()`.

The `KeystoreConfig` is retrieved by both V1 and V2 handlers via `SettingHelper.getKeystoreConfig()`. If the result is `null` (incomplete settings), the method shows a toast and returns.

**Diagram: UI-to-Core Signing Dispatch**

```mermaid
flowchart TD
    V1btn["startApkSignV1()\n@FXML"]
    V2btn["startApkSignV2()\n@FXML"]
    installBtn["installSignApk()\n@FXML"]

    settingHelper["SettingHelper.getKeystoreConfig()"]
    cfgApkSigner["Config.get(Config.kApkSignerPath)"]

    guardV1["isSigning guard"]
    guardV2["isSigning guard"]

    task1["TaskManager.get().queue()\nApkToolPlus.signApk(apk, config)"]
    task2["TaskManager.get().queue()\nApkToolPlus.signApkV2(apkSigner, apk, signedApk, config)"]
    adb["ApkToolPlus.installApk(lastSignedApk)\nCmdUtils.exec(adb install ...)"]

    V1btn --> settingHelper --> guardV1 --> task1
    V2btn --> settingHelper
    V2btn --> cfgApkSigner --> guardV2 --> task2
    installBtn --> adb
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:222-314]()

---

## `installApk()`

`installApk(File apkFile)` is a thin wrapper that runs `adb install` via the system shell:

```
adb install "<absolute_path_to_apk>"
```

It is called from `ApkToolActivity.installSignApk()` after a signing operation completes. If `lastSignedApk` does not exist (e.g., the user has not yet signed), it falls back to installing the first APK from `signApkList` directly.

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:482-484](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:333-348]()

---

## Signing in the PackageTool Pipeline

Within `PackageTool.build()`, signing is the final step (step 10). The `BuildConfig.signatureMethod` field selects between V1 (`signApk()`) and V2 (`signApkV2()`). The `apksigner` path for V2 is drawn from `BuildConfig.apkSigner`. For full pipeline context, see [SDK Integration Pipeline (PackageTool)](#4) and the `BuildConfig` reference at [BuildConfig Reference](#4.1).

---

# Page: Format Conversion

# Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)
- [lib.JiaGu/project.properties](lib.JiaGu/project.properties)
- [lib.Utils/libs/dx.jar](lib.Utils/libs/dx.jar)
- [lib.Utils/libs/json-simple-1.1.jar](lib.Utils/libs/json-simple-1.1.jar)

</details>



This page documents the format conversion methods in `ApkToolPlus`, the core facade class at `app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java`. These methods translate between Android-related binary formats: `.dex`, `.smali`, `.class`, `.jar`, `.apk`, and `.zip`.

For information about how the core class is structured and invoked from the UI, see the [Core APK Operations](#3) overview. For decompile/recompile operations (which also manipulate APK internals), see [Decompile and Recompile](#3.1).

---

## Supported Conversions

The following table lists every format conversion method, its inputs, outputs, and the underlying tool it delegates to.

| Method | Input | Output | Underlying Tool |
|---|---|---|---|
| `dex2smali` | `.dex` or `.apk` | smali directory | `org.jf.baksmali.Baksmali` |
| `smali2dex` | smali directory or `.zip` | `.dex` | `brut.androlib.src.SmaliBuilder` |
| `class2dex` | `.class` dir or `.jar` | `.dex` | `com.android.dx.command.dexer.Main` |
| `jar2dex` (overload 1) | `.jar` | `.dex` | delegates to `class2dex` |
| `jar2dex` (overload 2) | `.jar` | `.dex` | `com.googlecode.dex2jar.tools.Jar2Dex` |
| `dex2jar` | `.dex` or `.apk` | `.jar` | `com.googlecode.dex2jar.tools.Dex2jarCmd` |
| `class2smali` | `.class` dir or `.jar` | smali directory | `class2dex` → `dex2smali` (two-step) |
| `jar2smali` | `.jar` | smali directory | delegates to `class2smali` |
| `apk2zip` | `.apk` | `.zip` | `com.googlecode.dex2jar.tools.StdApkCmd` |

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:127-363]()

---

## Conversion Graph

This diagram shows all conversion paths as a directed graph, with method names and the external tools they use.

**Diagram: Format conversion paths in `ApkToolPlus`**

```mermaid
flowchart LR
    DEX[".dex"]
    SMALI["smali dir"]
    CLASS[".class dir"]
    JAR[".jar"]
    APK[".apk"]
    ZIP[".zip"]

    DEX -->|"dex2smali()\n[Baksmali.disassembleDexFile]"| SMALI
    SMALI -->|"smali2dex()\n[SmaliBuilder.build]"| DEX
    CLASS -->|"class2dex()\n[dexer.Main.run]"| DEX
    JAR -->|"jar2dex() overload 1\n[delegates to class2dex]"| DEX
    JAR -->|"jar2dex() overload 2\n[Jar2Dex.main]"| DEX
    DEX -->|"dex2jar()\n[Dex2jarCmd.main]"| JAR
    APK -->|"dex2jar()\n[Dex2jarCmd.main reads classes.dex]"| JAR
    CLASS -->|"class2smali()\n[class2dex then dex2smali]"| SMALI
    JAR -->|"jar2smali()\n[delegates to class2smali]"| SMALI
    APK -->|"apk2zip()\n[StdApkCmd.main]"| ZIP
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:127-363]()

---

## Method Reference

### `dex2smali`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:174-231]()

Accepts a `.dex` file (or an `.apk` file, from which baksmali extracts the dex) and a target output directory. Internally:

- Constructs a `BaksmaliOptions` instance with a standard set of flags (debug info enabled, parameter registers enabled, sequential labels, no deodex).
- Loads the dex container via `DexFileFactory.loadDexContainer`, selecting `classes.dex` when multiple entries are present.
- Detects ODEX files (`DexBackedOdexFile`) and sets an appropriate `inlineResolver`.
- Calls `Baksmali.disassembleDexFile` with a job count capped at 6 (one per available CPU core, max 6).

Returns `false` on `IOException`; does not throw.

---

### `smali2dex`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:291-315]()

Accepts a smali directory path (or a `.zip` path) and a desired output `.dex` path. Steps:

1. Wraps the input in `brut.directory.ExtFile`.
2. Calls `FileHelper.makePath` to ensure the output directory hierarchy exists.
3. Deletes any pre-existing file at the output path.
4. Calls `SmaliBuilder.build(smaliDir, dexFile, 0)`.

The API version argument passed to `SmaliBuilder.build` is `0` (uses default).

---

### `class2dex`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:138-165]()

Accepts a `.class` directory or a `.jar` file and an output `.dex` path. Steps:

1. Verifies the input path exists.
2. Calls `FileHelper.makePath` on the output path.
3. Configures a `com.android.dx.command.dexer.Main.Arguments` object:
   - `outName` — the output path
   - `strictNameCheck = false`
   - `fileNames` — the single input path
4. Calls `com.android.dx.command.dexer.Main.run(arguments)`.

---

### `jar2dex` (two overloads)

There are two distinct methods named `jar2dex`:

**Overload 1** — `jar2dex(File jarFile, String outputDexPath)` — is a thin alias for `class2dex`. It simply calls `class2dex(jarFile, outputDexPath)`. The `dx` tool handles `.jar` input transparently.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:127-129]()

**Overload 2** — `jar2dex(File jarFile, File dexFile)` — delegates to the dex-tools library instead:

```
Jar2Dex.main(jarFile.getPath(), "--output", dexFile.getPath())
```

Returns `true` only if the output file exists after the call.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:340-346]()

---

### `dex2jar`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:323-331]()

Accepts a `.dex` or `.apk` file plus a target `.jar` file. Delegates to `Dex2jarCmd.main`:

```
Dex2jarCmd.main(file.getPath(), "--output", jarFile.getPath(), "--force")
```

The `--force` flag overwrites any existing output file. When given an `.apk`, `Dex2jarCmd` automatically extracts and processes `classes.dex` from inside the archive.

Returns `true` if the output `.jar` exists after the call.

---

### `apk2zip`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:356-363]()

Converts an `.apk` to a standards-compliant `.zip` archive using `StdApkCmd`:

```
StdApkCmd.main(apkFile.getPath(), "-o", zipFile.getPath())
```

An APK is structurally a ZIP file, but this operation normalizes alignment and compression. Returns `true` if the output `.zip` exists.

---

### `class2smali` (Two-Step Chain)

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:256-282]()

This method has no direct external tool — it is a composition of two other methods:

**Diagram: `class2smali` internal pipeline**

```mermaid
flowchart LR
    INPUT["classesDir\n(.class dir or .jar)"]
    TEMPDEX["temp.dex\n(in parent dir of classesDir)"]
    OUTPUT["outDir\n(smali files)"]

    INPUT -->|"class2dex(classesDir, temp.dex)"| TEMPDEX
    TEMPDEX -->|"dex2smali(temp.dex, outDir)"| OUTPUT
    TEMPDEX -->|"temp.dex.delete()"| CLEANUP["(deleted after use)"]
```

Steps:
1. Creates a temporary file `temp.dex` in the parent directory of `classesDir`.
2. Deletes any existing `temp.dex`.
3. Calls `class2dex(classesDir, dexFile.getPath())`.
4. On success, calls `dex2smali(dexFile, outDir)`.
5. Deletes `temp.dex` in all cases after the attempt.

Returns `true` only if both `class2dex` and `dex2smali` succeed.

---

### `jar2smali`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:240-247]()

A thin guard wrapper around `class2smali`. Validates that the `.jar` file exists and is not a directory, then delegates:

```java
return class2smali(jarFile, outDir);
```

---

## `initClassPath` Helper

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:44-65]()

Some bundled tools (particularly `dx`) rely on the thread-context `ClassLoader` to locate resources. `initClassPath` constructs a `URLClassLoader` from an array of file paths and installs it as the current thread's context classloader, chaining the original classloader as the parent.

```
Thread.currentThread().setContextClassLoader(urlClassLoader)
```

This is called before invoking tools that dynamically load classes at runtime. Returns the new `URLClassLoader`, or `null` if the input array is null or empty.

---

## Tool-to-Library Mapping

**Diagram: Method-to-library binding for format conversions**

```mermaid
flowchart TD
    subgraph ApkToolPlusMethods["ApkToolPlus (methods)"]
        M1["dex2smali()"]
        M2["smali2dex()"]
        M3["class2dex()"]
        M4["jar2dex() overload 2"]
        M5["dex2jar()"]
        M6["apk2zip()"]
    end

    subgraph BundledLibraries["Bundled Library Classes"]
        L1["org.jf.baksmali.Baksmali\n(baksmali in dex2jar suite)"]
        L2["brut.androlib.src.SmaliBuilder\n(apktool-lib)"]
        L3["com.android.dx.command.dexer.Main\n(dx.jar)"]
        L4["com.googlecode.dex2jar.tools.Jar2Dex\n(dex-tools)"]
        L5["com.googlecode.dex2jar.tools.Dex2jarCmd\n(dex-tools)"]
        L6["com.googlecode.dex2jar.tools.StdApkCmd\n(dex-tools)"]
    end

    M1 --> L1
    M2 --> L2
    M3 --> L3
    M4 --> L4
    M5 --> L5
    M6 --> L6
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:1-28]()

---

## Error Handling

All conversion methods follow a consistent pattern:

- Return `false` (rather than throwing) when input files do not exist.
- Log warnings via `LogUtils.w` before returning `false`.
- Catch `IOException` (and `AndrolibException` in `smali2dex`) internally and print stack traces.
- `class2smali` returns `true` as long as `class2dex` succeeds, even if `dex2smali` fails (it logs the error but does not propagate `false` in that inner branch).

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:256-282]()

---

# Page: SDK Integration Pipeline (PackageTool)

# SDK Integration Pipeline (PackageTool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)

</details>



## Purpose and Scope

This page covers the `PackageTool` system: its role in injecting one or more third-party SDKs into an existing APK, the data model that drives it (`BuildConfig`/`SDKConfig`), and the ordered sequence of operations in `PackageTool.build()`. The pipeline is the most complex subsystem in the codebase and coordinates nearly every core facility.

Related pages:
- For the individual APK operations (`decompile`, `recompile`, `signApk`) called by this pipeline, see [Core APK Operations](#3).
- For the manifest merging internals, see [Manifest Merging](#4.2).
- For resource and asset merging details, see [Resource and Asset Merging](#4.3).
- For `FileConfigTool` and `SmaliTool`, see [File Configuration and Smali Modification](#4.4).

---

## Overview

`PackageTool` takes a base APK and a list of SDK packages, decompiles the APK, injects each SDK's code, resources, assets, and manifest entries, then recompiles and signs the result. It is parameterized entirely through a `BuildConfig` object.

**Entry point:** `PackageTool.build(BuildConfig buildConfig)`
[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

---

## Data Model

### BuildConfig Fields

`BuildConfig` is a plain-data inner class of `PackageTool` with public fields. All pipeline behavior is driven by these fields.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:257-278]()

| Field | Type | Role |
|---|---|---|
| `apk` | `File` | Source APK to be repackaged |
| `sdkList` | `SDKConfig[]` | Ordered list of SDKs to inject |
| `packageName` | `String` | Override package name (applicationId) |
| `icon` | `File` | Replacement app icon PNG |
| `label` | `String` | Replacement app label string |
| `keystoreConfig` | `KeystoreConfig` | Signing credentials |
| `copyFile` | `Map<File,String>` | Arbitrary extra files to copy into decompile dir |
| `assetsFileList` | `Map<File,String>` | Extra assets copied to `assets/` in decompile dir |
| `abiFilters` | `String[]` | Keep only listed ABI directories under `lib/` |
| `signatureMethod` | `String` | `"V1"` or `"V2"` (default) |
| `landscape` | `boolean` | Select landscape vs. portrait SDK manifest variant |
| `targetSdkVersion` | `String` | Written to `apktool.yml` before recompile |
| `versionCode` | `String` | Override version code |
| `versionName` | `String` | Override version name |
| `applicationName` | `String` | SDK Application subclass name |
| `overrideApplication` | `boolean` | Replace rather than extend existing Application class |
| `suffix` | `String` | Appended to signed APK filename |
| `channel` | `String` | Channel tag (currently stored, not directly consumed by `build()`) |
| `apkSigner` | `File` | Path to `apksigner` binary for V2 signing |

### SDKConfig Fields

Each entry in `sdkList` is an `SDKConfig`, which identifies one SDK directory and its per-SDK overrides.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:243-255]()

| Field | Type | Role |
|---|---|---|
| `path` | `File` | Root directory of the SDK package |
| `metaData` | `Map<String,String>` | `<meta-data>` entries to inject into manifest |
| `placeHolderValues` | `Map<String,String>` | Manifest placeholder substitution map |
| `assetsFileList` | `Map<File,String>` | Per-SDK additional assets |
| `fileConfig` | `FileConfig` | Key/value replacements to apply to a specific file |
| `splashSetting` | `ManifestCombiner.SplashSetting` | Splash screen injection config |

An SDK directory is expected to contain this layout:

```
<sdk.path>/
  AndroidManifest.xml          # landscape or default manifest
  AndroidManifest-port.xml     # portrait manifest (optional)
  jar/                         # .jar files → converted to smali
  smali/                       # pre-built smali files
  smali_lib/                   # additional smali files
  assets/                      # assets to merge
  res/                         # resources to merge
  appcompat-v7_res/            # fallback appcompat resources
  lib/                         # native .so files per ABI
```

---

## Pipeline: `PackageTool.build()`

**Figure 1 — `build()` execution sequence**

```mermaid
flowchart TD
    BC["BuildConfig"] --> build["PackageTool.build()"]

    build --> step1["1. Clean decompile dir\nFileHelper.delete(decompileDir)"]
    step1 --> step2["2. Decompile APK\nApkToolPlus.decompile()"]
    step2 --> step3["3. ABI filter\ndelete non-matching lib/ subdirs"]
    step3 --> step4["4. Copy top-level assets\nbuildConfig.assetsFileList"]
    step4 --> step5["5. Merge each SDK\nmergeSDK() per sdkList entry"]
    step5 --> step6["6. Copy extra files\ncopyFile(decompileDir, buildConfig.copyFile)"]
    step6 --> step7["7. Set targetSdkVersion\nApkToolYml.setTargetVersion().save()"]
    step7 --> step8["8. Recompile APK\nApkToolPlus.recompile()"]
    step8 --> step9["9. Sign APK\nsignApk() or signApkV2()"]
    step9 --> out["Output: name_signed[_suffix].apk"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

### Step-by-step notes

**Step 1–2: Decompile**

The source APK is decompiled with `--only-main-classes` and `-f` (force overwrite). Output directory is `<apk_parent>/<apk_name_no_suffix>/`.

**Step 3: ABI filtering**

If `buildConfig.abiFilters` is non-empty, every subdirectory of `lib/` whose name is not in the filter list is deleted. This trims native libraries down to the target ABI set.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:184-200]()

**Step 4: Top-level asset copy**

`buildConfig.assetsFileList` maps source `File` → relative destination path inside `assets/`. Each entry is copied with `FileHelper.copyFile()`.

**Step 5: SDK merge loop**

`mergeSDK()` is called once per `SDKConfig` in `sdkList` order. This is where the bulk of injection occurs (see below).

**Step 6: Extra file copy**

`buildConfig.copyFile` is a `Map<File,String>`. Each entry copies a source file into the decompile directory at the given relative path.

**Step 7: targetSdkVersion**

If `buildConfig.targetSdkVersion` is set, `ApkToolYml` reads `apktool.yml`, calls `setTargetVersion()`, and saves it before recompile.

**Step 8–9: Recompile and sign**

`ApkToolPlus.recompile()` rebuilds the APK. If `keystoreConfig` is set, the unsigned build artifact is signed using either V1 (`jarsigner`) or V2 (`apksigner`) depending on `buildConfig.signatureMethod`. The intermediate recompile artifact is deleted after signing.

---

## `mergeSDK()` Detail

**Figure 2 — `mergeSDK()` internal flow**

```mermaid
flowchart TD
    sdk["SDKConfig"] --> msdk["mergeSDK(sdk, buildConfig, decompileDir)"]

    msdk --> j2s["jar2smali()\nconvert sdk/jar/*.jar → sdk/smali/"]
    j2s --> mf["Select manifest\nAndroidManifest.xml or AndroidManifest-port.xml"]
    mf --> mc["ManifestCombiner.combine()\nmerge SDK manifest into decompile dir"]
    mc --> cs["FileHelper.copyDir()\ncopy smali/ + smali_lib/ into decompile smali/"]
    cs --> ca["FileHelper.copyDir()\ncopy sdk/assets/ into decompile assets/"]
    ca --> caf["Copy sdk.assetsFileList entries"]
    caf --> cr["ResMerger.copyRes()\ncopy sdk/res/ into decompile res/"]
    cr --> sn["ResMerger.setString()\nset app_name in res/values/strings.xml"]
    sn --> av7["ResMerger.copyRes()\ncopy appcompat-v7_res/ if !hasSupportV7()"]
    av7 --> so["ResMerger.copySo()\ncopy sdk/lib/ into decompile lib/"]
    so --> fc["FileConfigTool.setParams().save()\nif sdk.fileConfig != null"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:37-143]()

### Manifest selection

The `buildConfig.landscape` flag controls which manifest file is loaded from the SDK directory:

| `landscape` | File tried first | Fallback |
|---|---|---|
| `true` | `AndroidManifest.xml` | — |
| `false` | `AndroidManifest-port.xml` | `AndroidManifest.xml` |

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:46-53]()

### ManifestCombiner configuration

A new `ManifestCombiner` is constructed for every SDK merge, targeting the decompiled directory's `AndroidManifest.xml` as both main file and output.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:58-97]()

The following setters are called conditionally:

| Condition | Setter called |
|---|---|
| Always | `setApplicationId(buildConfig.packageName)` |
| Always | `setLabel(buildConfig.label)` |
| `sdk.splashSetting != null` | `setSplashSetting(sdk.splashSetting)` |
| `buildConfig.versionCode` non-empty | `setVersionCode()` |
| `buildConfig.versionName` non-empty | `setVersionName()` |
| `buildConfig.applicationName` non-empty | `setApplicationName(name, overrideApplication)` |
| `sdk.metaData` non-empty | `setMetadata(sdk.metaData)` |
| `sdk.placeHolderValues` non-empty | `setPlaceHolderValues(sdk.placeHolderValues)` |
| `buildConfig.icon != null` | `setIcon("@mipmap/<appIconName>")` + file copy |

### Icon injection

When `buildConfig.icon` is set, the icon PNG is copied directly to `res/mipmap-xxxhdpi-v4/<appIconName>.png` inside the decompile directory, and `ManifestCombiner.setIcon()` updates the manifest attribute.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:91-94]()

### AppCompat V7 detection

Before copying appcompat resources, `hasSupportV7()` reads `res/values/styles.xml` from the decompile directory and checks for the string `Theme.AppCompat.Light.NoActionBar`. If found, the appcompat copy is skipped.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:145-156]()

---

## Key Classes and Their Roles

**Figure 3 — Class relationships in the PackageTool package**

```mermaid
classDiagram
    class PackageTool {
        +String appIconName
        +build(BuildConfig)
        -mergeSDK(SDKConfig, BuildConfig, File)
        -jar2smali(File jarDir, File smaliDir)
        -hasSupportV7(File decompileDir) bool
        +copyFile(File decompileDir, Map)
    }

    class BuildConfig {
        +File apk
        +SDKConfig[] sdkList
        +String packageName
        +File icon
        +String label
        +KeystoreConfig keystoreConfig
        +Map copyFile
        +Map assetsFileList
        +String[] abiFilters
        +String signatureMethod
        +String targetSdkVersion
        +boolean landscape
        +boolean overrideApplication
        +String applicationName
        +String suffix
        +File apkSigner
    }

    class SDKConfig {
        +File path
        +Map metaData
        +Map placeHolderValues
        +Map assetsFileList
        +FileConfig fileConfig
        +SplashSetting splashSetting
    }

    class FileConfig {
        +String path
        +Map config
    }

    class ManifestCombiner {
        +combine() bool
        +setApplicationId(String)
        +setApplicationName(String, bool)
        +setIcon(String)
        +setLabel(String)
        +setVersionCode(String)
        +setVersionName(String)
        +setMetadata(Map)
        +setPlaceHolderValues(Map)
        +setSplashSetting(SplashSetting)
        +setSmaliDir(File)
    }

    class FileConfigTool {
        +setParam(String, String)
        +setParams(Map)
        +save()
    }

    class ApkToolPlus {
        +decompile(File, File, Callback)
        +recompile(File, File, Callback)
        +jar2smali(File, File)
        +signApk(File, File, KeystoreConfig)
        +signApkV2(File, File, File, KeystoreConfig)
    }

    class ApkToolYml {
        +setTargetVersion(String)
        +save()
    }

    PackageTool --> BuildConfig
    BuildConfig --> SDKConfig
    SDKConfig --> FileConfig
    PackageTool --> ManifestCombiner
    PackageTool --> FileConfigTool
    PackageTool --> ApkToolPlus
    PackageTool --> ApkToolYml
```

Sources:
[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:1-280]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:1-527]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:1-41]()
[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:1-498]()

---

## Output File Naming

The following naming convention is used, all relative to the source APK's parent directory:

| File | Name pattern |
|---|---|
| Decompile directory | `<name>/` |
| Recompiled APK | `<name>_recompile.apk` |
| Signed APK | `<name>_signed.apk` or `<name>_signed_<suffix>.apk` |

Where `<name>` is the APK filename without extension (`FileHelper.getNoSuffixName(buildConfig.apk)`).

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:170-176]()

---

## Signing Dispatch

Signing only occurs if `buildConfig.keystoreConfig` is non-null. The method is chosen by `buildConfig.signatureMethod`:

```
if signatureMethod == "V1" (case-insensitive):
    ApkToolPlus.signApk(recompileApk, signedApk, keystoreConfig)
else:
    ApkToolPlus.signApkV2(apkSigner, recompileApk, signedApk, keystoreConfig)
```

The recompile artifact (`<name>_recompile.apk`) is deleted after the signed output is produced.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:228-240]()

For details on the signing implementations, see [APK Signing](#3.2).

---

# Page: BuildConfig Reference

# BuildConfig Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)

</details>



This page is a complete reference for the `BuildConfig` inner class of `PackageTool`, describing every field, its type, and exactly how `PackageTool.build()` consumes it during the SDK injection pipeline. For a high-level description of the overall `PackageTool` pipeline and how the build steps sequence, see [section 4](#4). For the manifest merging step specifically, see [section 4.2](#4.2). For resource and asset merging, see [section 4.3](#4.3).

---

## Class Location

`BuildConfig` is a public static inner class of `PackageTool`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:257-278]()

The single entry point that reads `BuildConfig` is `PackageTool.build()`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

---

## Field Reference

The table below lists every field in declaration order.

| Field | Type | Nullable / Default | Purpose |
|---|---|---|---|
| `apk` | `File` | Required | The input `.apk` file. Provides the base name and parent directory for all intermediate and output files. |
| `sdkList` | `SDKConfig[]` | Required | Ordered list of SDKs to inject. Each entry is fully merged into the decompiled APK in sequence. |
| `packageName` | `String` | Optional | Overrides the APK's `package` attribute in `AndroidManifest.xml` and fixes `android:authorities` to prevent install conflicts. |
| `icon` | `File` | Optional | A PNG image copied to `res/mipmap-xxxhdpi-v4/<appIconName>.png`. Also sets `android:icon` in the manifest. |
| `label` | `String` | Optional | Sets `android:label` in the manifest and updates the `app_name` entry in `res/values/strings.xml`. |
| `keystoreConfig` | `KeystoreConfig` | Optional | Keystore credentials for signing. If `null`, signing is skipped and only the unsigned recompiled APK is produced. |
| `copyFile` | `Map<File, String>` | Optional | Extra file copies applied after all SDKs are merged. Key is the source `File`; value is the relative destination path inside the decompiled directory. |
| `landscape` | `boolean` | Default: `false` | Selects which SDK manifest to use. `true` → `AndroidManifest.xml`; `false` → `AndroidManifest-port.xml` (falls back to `AndroidManifest.xml` if absent). |
| `apkSigner` | `File` | Required for V2 | Path to the `apksigner` binary. Passed directly to `ApkToolPlus.signApkV2()`. |
| `targetSdkVersion` | `String` | Optional | Written into `apktool.yml` via `ApkToolYml.setTargetVersion()` after all SDKs are merged. |
| `versionCode` | `String` | Optional | Passed to `ManifestCombiner.setVersionCode()` for each SDK merge. |
| `versionName` | `String` | Optional | Passed to `ManifestCombiner.setVersionName()` for each SDK merge. |
| `applicationName` | `String` | Optional | Fully-qualified custom `Application` subclass name. See [application name injection](#application-name-injection) below. |
| `overrideApplication` | `boolean` | Default: `false` | When `true`, unconditionally replaces any existing `android:name` on `<application>`. When `false`, rewires the existing class's `.super` in Smali instead. |
| `suffix` | `String` | Optional | Appended to the signed output filename: `<name>_signed_<suffix>.apk`. Empty means `<name>_signed.apk`. |
| `abiFilters` | `String[]` | Optional | Keeps only the listed ABI subdirectories under `lib/`. All other ABI directories are deleted from the decompiled output. |
| `signatureMethod` | `String` | Default: V2 | `"V1"` routes to `ApkToolPlus.signApk()` (jarsigner). Any other value routes to `ApkToolPlus.signApkV2()` (apksigner). |
| `channel` | `String` | Optional | Stored on the config but **not currently read** by `PackageTool.build()`. Reserved for channel-specific customization. |
| `assetsFileList` | `Map<File, String>` | Optional | Asset files copied into `assets/` in the decompiled directory **before** SDK merging begins. Key is source `File`; value is the relative filename under `assets/`. |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:257-278]()

---

## Field-to-Step Mapping

The diagram below shows which `BuildConfig` field drives which step inside `PackageTool.build()`, referencing actual method calls in the code.

**Diagram: BuildConfig fields mapped to build() steps**

```mermaid
flowchart TD
    subgraph "BuildConfig fields"
        apk["apk"]
        abiFilters["abiFilters"]
        assetsFileList["assetsFileList"]
        sdkList["sdkList"]
        copyFile["copyFile"]
        targetSdkVersion["targetSdkVersion"]
        keystoreConfig["keystoreConfig"]
        signatureMethod["signatureMethod"]
        apkSigner["apkSigner"]
        suffix["suffix"]
        packageName["packageName"]
        label["label"]
        icon["icon"]
        landscape["landscape"]
        versionCode["versionCode"]
        versionName["versionName"]
        applicationName["applicationName"]
        overrideApplication["overrideApplication"]
    end

    subgraph "build() steps"
        S1["ApkToolPlus.decompile()"]
        S2["delete ABI dirs\nfrom lib/"]
        S3["copy assetsFileList\nto assets/"]
        S4["mergeSDK() loop"]
        S5["copyFile()"]
        S6["ApkToolYml.setTargetVersion()"]
        S7["ApkToolPlus.recompile()"]
        S8["ApkToolPlus.signApk()\nor signApkV2()"]
        S9["output filename\nconstruction"]
    end

    apk --> S1
    apk --> S9
    abiFilters --> S2
    assetsFileList --> S3
    sdkList --> S4
    copyFile --> S5
    targetSdkVersion --> S6
    keystoreConfig --> S8
    signatureMethod --> S8
    apkSigner --> S8
    suffix --> S9
    packageName --> S4
    label --> S4
    icon --> S4
    landscape --> S4
    versionCode --> S4
    versionName --> S4
    applicationName --> S4
    overrideApplication --> S4

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:168-241]()

---

## Field Details

### `apk`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:170-173]()

`build()` strips the filename suffix to derive the base name. It then uses that to construct:
- `decompileDir` — `<parent>/<name>/`
- `recompileApk` — `<parent>/<name>_recompile.apk`
- `signedApk` — `<parent>/<name>_signed[_<suffix>].apk`

### `abiFilters`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:185-200]()

Applied immediately after decompile. Any directory inside `lib/` whose name does **not** match one of the strings in `abiFilters` is deleted. If `abiFilters` is null or empty, all ABI directories are kept.

### `assetsFileList` (top-level)

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:203-209]()

This is the `BuildConfig`-level assets list, copied before any SDK is merged. Each entry maps a source `File` to a relative path string under `assets/`. Note: `SDKConfig` also has its own `assetsFileList` field, applied per-SDK inside `mergeSDK()`.

### `sdkList`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:212-214]()

Each `SDKConfig` entry is passed to `mergeSDK()`. SDKs are applied in array order; later SDKs may overwrite files from earlier ones. See [SDKConfig Reference](#sdkconfig-reference) below.

### `landscape`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:46-53]()

Inside `mergeSDK()`, this boolean selects the SDK manifest variant. When `false`, the pipeline prefers `AndroidManifest-port.xml` (portrait) and falls back to `AndroidManifest.xml`.

### `packageName`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:63]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:97-108]()

Forwarded to `ManifestCombiner.setApplicationId()`. That method also updates any `android:authorities` values in the manifest that used the old package name, preventing `FileProvider` conflicts when the package changes.

### Application Name Injection

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:78-79]()
[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:390-415]()

The behavior of `applicationName` and `overrideApplication` together:

| `overrideApplication` | Existing `android:name` | Result |
|---|---|---|
| `true` | Any | `android:name` is unconditionally set to `applicationName` |
| `false` | Absent | `android:name` is added with value `applicationName` |
| `false` | Present, same as `applicationName` | No change |
| `false` | Present, different | Original class's `.super` directive is rewritten in Smali to point to `applicationName` via `SmaliTool` |

### `icon`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:91-93]()

The source `File` is copied to `res/mipmap-xxxhdpi-v4/<appIconName>.png` inside the decompiled directory, where `appIconName` is the string passed to the `PackageTool` constructor. The manifest's `android:icon` attribute is then updated to `@mipmap/<appIconName>`.

### `label`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:120-125]()

Sets `android:label` in the merged manifest and also updates the `app_name` key in `res/values/strings.xml` via `ResMerger.setString()`.

### `keystoreConfig` and `signatureMethod`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:229-239]()

If `keystoreConfig` is `null`, the signing block is skipped entirely and the recompiled (unsigned) APK remains as output. When present, `signatureMethod` is compared case-insensitively to `"V1"`:

- `"V1"` → `ApkToolPlus.signApk()` (V1 / jarsigner)
- anything else → `ApkToolPlus.signApkV2()` (V2 / apksigner; requires `apkSigner`)

### `targetSdkVersion`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:220-222]()

Applied after all SDK merges but before recompile. Uses `ApkToolYml` to modify the `apktool.yml` file in the decompiled directory.

### `suffix`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:175]()

When non-empty, the signed output file is named `<name>_signed_<suffix>.apk`. When empty or null, it is `<name>_signed.apk`.

### `channel`

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:277]()

Declared but not read anywhere in `PackageTool.build()`. It is available for callers that subclass or extend the build process to perform channel-specific injection.

---

## SDKConfig Reference

`SDKConfig` is a second public static inner class used as the element type of `BuildConfig.sdkList`.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:243-250]()

| Field | Type | Purpose |
|---|---|---|
| `path` | `File` | Root directory of the SDK. All sub-paths (`smali/`, `smali_lib/`, `jar/`, `assets/`, `res/`, `lib/`, etc.) are resolved relative to this. |
| `metaData` | `Map<String, String>` | Key-value pairs injected as `<meta-data>` elements into `<application>` in the merged manifest. |
| `placeHolderValues` | `Map<String, String>` | Placeholder substitutions forwarded to `ManifestMerger2.setPlaceHolderValues()`. |
| `assetsFileList` | `Map<File, String>` | Per-SDK asset files. Key is source `File`; value is relative destination path under `assets/`. Applied during `mergeSDK()`. |
| `fileConfig` | `FileConfig` | Key-value text replacements applied to a single file in the decompiled directory via `FileConfigTool`. |
| `splashSetting` | `ManifestCombiner.SplashSetting` | If set, rewires the main launch activity to a SDK-provided splash activity and records the original `MainActivity` in a `<meta-data>` tag. |

The `SDKConfig.path` directory is expected to follow this layout:

```
<sdk.path>/
  AndroidManifest.xml          # landscape or fallback
  AndroidManifest-port.xml     # portrait (optional)
  jar/                         # .jar files → converted to smali
  smali/                       # pre-built smali files
  smali_lib/                   # additional smali library files
  assets/                      # assets directory copied wholesale
  res/                         # resources merged via ResMerger.copyRes()
  appcompat-v7_res/            # appcompat resources (copied if not already present)
  lib/                         # .so files merged via ResMerger.copySo()
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:37-143](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:243-250]()

---

## FileConfig Reference

`FileConfig` is a third public static inner class, used as `SDKConfig.fileConfig`.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:252-255]()

| Field | Type | Purpose |
|---|---|---|
| `path` | `String` | Path relative to the decompiled directory of the file to modify. |
| `config` | `Map<String, String>` | Key-value pairs; each key is a substring to find; each value is the replacement string. Applied by `FileConfigTool.setParams().save()`. |

`FileConfig` is consumed by `mergeSDK()`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:138-142]()

---

## BuildConfig Class Hierarchy Diagram

**Diagram: PackageTool inner classes and their relationships**

```mermaid
classDiagram
    class PackageTool {
        -String appIconName
        +build(BuildConfig buildConfig)
        +copyFile(File decompileDir, Map copyFile)
        -mergeSDK(SDKConfig sdk, BuildConfig buildConfig, File decompileDir)
        -jar2smali(File jarDir, File smaliDir)
        -hasSupportV7(File decompileDir) boolean
    }

    class BuildConfig {
        +File apk
        +SDKConfig[] sdkList
        +String packageName
        +File icon
        +String label
        +KeystoreConfig keystoreConfig
        +Map~File_String~ copyFile
        +boolean landscape
        +File apkSigner
        +String targetSdkVersion
        +String versionCode
        +String versionName
        +String applicationName
        +boolean overrideApplication
        +String suffix
        +String[] abiFilters
        +String signatureMethod
        +String channel
        +Map~File_String~ assetsFileList
    }

    class SDKConfig {
        +File path
        +Map~String_String~ metaData
        +Map~String_String~ placeHolderValues
        +Map~File_String~ assetsFileList
        +FileConfig fileConfig
        +SplashSetting splashSetting
    }

    class FileConfig {
        +String path
        +Map~String_String~ config
    }

    class KeystoreConfig {
        <<external>>
    }

    PackageTool ..> BuildConfig : "consumes in build()"
    PackageTool ..> SDKConfig : "consumes in mergeSDK()"
    BuildConfig --> SDKConfig : "sdkList"
    BuildConfig --> KeystoreConfig : "keystoreConfig"
    SDKConfig --> FileConfig : "fileConfig"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:243-278]()

---

## Output File Naming

`build()` derives all intermediate and output paths from `BuildConfig.apk` and `BuildConfig.suffix`:

| File | Path Pattern |
|---|---|
| Decompile directory | `<apk.parent>/<name>/` |
| Recompiled APK | `<apk.parent>/<name>_recompile.apk` |
| Signed APK (`suffix` empty) | `<apk.parent>/<name>_signed.apk` |
| Signed APK (`suffix` set) | `<apk.parent>/<name>_signed_<suffix>.apk` |

The recompiled APK is deleted after successful signing.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:170-176](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:225-239]()

---

# Page: Manifest Merging

# Manifest Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java)
- [app/src/com/linchaolong/apktoolplus/utils/Logger.java](app/src/com/linchaolong/apktoolplus/utils/Logger.java)
- [lib.Utils/libs/guava-22.0.jar](lib.Utils/libs/guava-22.0.jar)

</details>



This page documents the manifest merging subsystem used in the SDK integration pipeline. Specifically, it covers the `ManifestCombiner` class and its supporting tools (`SmaliTool`, `FileConfigTool`) as they are used during manifest merge. For the broader pipeline that calls this subsystem, see the [SDK Integration Pipeline overview](#4). For the `FileConfigTool` and `SmaliTool` in their general context, see [File Configuration and Smali Modification](#4.4).

---

## Role in the Pipeline

During `PackageTool.build()`, each SDK's `AndroidManifest.xml` must be merged into the decompiled APK's `AndroidManifest.xml`. This happens in `mergeSDK()` at step 2 of the pipeline. A `ManifestCombiner` instance is constructed, configured with all relevant overrides, and then `combine()` is called to produce the merged output file.

**Diagram: ManifestCombiner position in PackageTool.mergeSDK()**

```mermaid
flowchart TD
    MS["PackageTool.mergeSDK()"]
    MC["new ManifestCombiner(mainFile, libFiles[], output)"]
    CFG["configure:\n.setApplicationId()\n.setLabel()\n.setVersionCode()\n.setVersionName()\n.setApplicationName()\n.setMetadata()\n.setPlaceHolderValues()\n.setIcon()\n.setSplashSetting()\n.setSmaliDir()"]
    COMB["ManifestCombiner.combine()"]
    OUT["merged AndroidManifest.xml written to output"]

    MS --> MC
    MC --> CFG
    CFG --> COMB
    COMB --> OUT
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:37-98]()

---

## ManifestCombiner

**File:** `app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java`

`ManifestCombiner` wraps the Android `ManifestMerger2` library to merge one or more SDK manifest files into the main APK manifest. After the merge, it applies a set of post-merge modifications using the DOM API before writing the final XML.

### Constructor

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:58-63]()

| Parameter | Type | Description |
|---|---|---|
| `mainFile` | `File` | The APK's decompiled `AndroidManifest.xml` (read/write target) |
| `libFiles` | `File[]` | One or more SDK manifest files to merge in |
| `output` | `File` | Destination for the merged result (usually same as `mainFile`) |

On construction, `init()` is called immediately. It parses `mainFile` to extract the `package` attribute as `applicationId`, then calls `fixFileProviderConflict()`.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:33-90]()

---

## combine() Execution Flow

`combine()` is the main entry point that performs the merge and all post-merge modifications.

**Diagram: combine() internal flow**

```mermaid
flowchart TD
    A["combine()"]
    B["checkFile(): mainFile exists, libFiles not empty, output not null"]
    C["ManifestMerger2.newMerger(mainFile, StdLogger, MergeType.APPLICATION)\n.addLibraryManifests(libFiles)\n.setOverride(PACKAGE, applicationId)\n.withFeatures(REMOVE_TOOLS_DECLARATIONS)"]
    D["setOverride(VERSION_CODE) if versionCode set"]
    E["setOverride(VERSION_NAME) if versionName set"]
    F["setPlaceHolderValues(placeHolderValues) if not empty"]
    G["merger.merge() -> MergingReport"]
    H["mergingReport.getMergedDocument() -> XmlDocument"]
    I["set android:icon on application node"]
    J["set android:label on application node"]
    K["setApplicationName logic\n(override or SmaliTool.setSuper)"]
    L["setSplashActivity() if splashSetting != null"]
    M["addMetadata(xmlDocument)"]
    N["xmlDocument.prettyPrint()"]
    O["FileUtils.write(output, prettyPrint)"]

    A --> B
    B -->|"valid"| C
    C --> D --> E --> F --> G --> H
    H -->|"document present"| I --> J --> K --> L --> M --> N --> O
    B -->|"invalid"| FAIL["return false"]
    H -->|"absent"| FAIL2["Logger.error / return false"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:347-441]()

---

## ApplicationId and FileProvider Conflict Resolution

### setApplicationId()

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:97-108]()

When a new package name is provided, `setApplicationId()` does two things:

1. **Updates `android:authorities`** — Uses `FileConfigTool` to do a string replacement of the old `applicationId` inside `android:authorities="..."` with the new package name. This prevents installation conflicts from mismatched authority strings.
2. **Calls `fixFileProviderConflict()`** — Re-checks for the `FileProvider` conflict after the ID change.

### fixFileProviderConflict()

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:113-141]()

Both the main manifest and the SDK manifest may declare `android.support.v4.content.FileProvider`. Having two `<provider>` tags with the same class name causes a build conflict. The resolution is:

- If both `mainFile` and any file in `libFiles` contain the string `android.support.v4.content.FileProvider`, the `FileProvider` entry is removed from `mainFile` by calling `removeFileProvider(mainFile)`.
- The SDK's `FileProvider` declaration (from the library manifest) survives and is merged in.

### removeFileProvider()

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:146-176]()

Parses the manifest file as a DOM, iterates all `<provider>` elements, finds the one with `android:name` equal to `android.support.v4.content.FileProvider`, removes it from the `<application>` element, and writes the document back via `writeDocument()`.

---

## Application Name and Smali Superclass Rewriting

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:390-415]()

The `setApplicationName(applicationName, overrideApplication)` configuration controls how the `android:name` attribute on `<application>` is handled post-merge.

**Diagram: setApplicationName logic**

```mermaid
flowchart TD
    A["applicationName is set in combine()"]
    B["applicationNode = getXml().getElementsByTagName('application').item(0)"]
    C["applicationNameNode = applicationNode.getAttributes().getNamedItem('android:name')"]
    D{"applicationNameNode == null\nOR overrideApplication == true"}
    E["setAttribute android:name = applicationName\n(override/set directly)"]
    F{"originalApplicationName\n== applicationName"}
    G["SmaliTool(smaliDir / originalApplicationName.smali)\n.setSuper(applicationName).save()"]
    H["Logger.error: already equal, skip"]

    A --> B --> C --> D
    D -->|"yes"| E
    D -->|"no"| F
    F -->|"not equal"| G
    F -->|"equal"| H
```

The key case is when the APK already has a custom `Application` subclass (e.g. `com.example.MyApp`) and the SDK needs to inject its own `Application` (e.g. `com.sdk.SdkApp`). Rather than replacing the existing class, `ManifestCombiner` rewrites the decompiled Smali file for `MyApp` to extend `SdkApp` instead of `android.app.Application`, chaining the two application classes.

`SmaliTool` handles this rewrite:

[app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:1-45]()

1. Reads all lines from the `.smali` file.
2. Locates the line containing `.super `.
3. Replaces it with `.super L<superClass>;` (converting dot-notation to Smali slash-notation).
4. Writes all lines back.

> **Note:** `android:extractNativeLibs` is also removed from the application node if present, to avoid runtime issues when injecting the SDK.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:390-415](), [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:1-45]()

---

## Metadata Injection

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:303-320]()

`setMetadata(Map<String, String>)` accumulates key-value pairs into `metaDataMap`. After the merge, `addMetadata(xmlDocument)` appends a `<meta-data android:name="..." android:value="..."/>` child element to the `<application>` node for each entry.

This is used to inject SDK configuration values (API keys, channel IDs, etc.) into the merged manifest without modifying the source manifest files.

```
metaDataMap entries  →  <meta-data android:name="KEY" android:value="VALUE"/>
                         (appended as children of <application>)
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:260-320]()

---

## Placeholder Substitution

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:283-296](), [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:368-370]()

`setPlaceHolderValues(Map<String, String>)` passes a map of placeholder substitutions directly to `ManifestMerger2.Invoker.setPlaceHolderValues()`. This is the standard Android manifest placeholder mechanism (e.g. `${applicationId}` in library manifests) and allows SDK manifests to use placeholder tokens that are resolved at merge time.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:283-296]()

---

## Splash Screen Configuration

`setSplashSetting(SplashSetting)` enables the SDK to inject a splash screen activity as the new launcher activity, while preserving the original launcher activity as a secondary target.

### SplashSetting Fields

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:505-525]()

| Field | Type | Description |
|---|---|---|
| `splashActivity` | `String` | Fully-qualified class name of the SDK's splash activity |
| `mainActivityMetaKey` | `String` | Metadata key under which the original main activity name is stored |
| `launchMode` | `String` | Optional `android:launchMode` value for the splash activity (0=standard, 1=singleTop, 2=singleTask, 3=singleInstance) |

### setSplashActivity() Logic

[app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:443-503]()

**Diagram: setSplashActivity() execution**

```mermaid
flowchart TD
    A["setSplashActivity(xmlDocument, splashSetting)"]
    B["iterate all activity elements"]
    C["find activity with intent-filter containing\naction android.intent.action.MAIN"]
    D["record mainActivity = android:name of that activity"]
    E["clone that activity node -> splashNode"]
    F["set splashNode android:name = splashSetting.splashActivity"]
    G["append splashNode to applicationNode"]
    H["remove intent-filter from original mainActivity\n(it is no longer the launcher)"]
    I["set android:launchMode on splashNode\nif splashSetting.launchMode is set"]
    J["return mainActivity name"]
    K["caller: setMetadata(mainActivityMetaKey, mainActivity)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

The result is that the SDK's splash activity becomes the launcher, and the original main activity's name is stored in a `<meta-data>` tag so the SDK can start it programmatically.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:418-425](), [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:443-503]()

---

## Configuration API Reference

All setter methods return `this`, supporting a fluent builder pattern.

| Method | Effect |
|---|---|
| `setApplicationId(String)` | Updates `android:authorities` and sets the package override for the merge |
| `setIcon(String)` | Sets `android:icon` on `<application>` post-merge (e.g. `@mipmap/ic_launcher`) |
| `setLabel(String)` | Sets `android:label` on `<application>` post-merge |
| `setVersionCode(String)` | Overrides `android:versionCode` via `ManifestMerger2.SystemProperty` |
| `setVersionName(String)` | Overrides `android:versionName` via `ManifestMerger2.SystemProperty` |
| `setApplicationName(String, boolean)` | Overrides or chains `android:name` on `<application>`; if `overrideApplication=false`, rewrites Smali superclass |
| `setMetadata(Map)` | Injects `<meta-data>` entries into `<application>` after merge |
| `setPlaceHolderValues(Map)` | Passes placeholder substitutions to `ManifestMerger2` |
| `setSmaliDir(File)` | Directory containing decompiled Smali files; required for superclass rewriting |
| `setSplashSetting(SplashSetting)` | Reconfigures launcher activity to the SDK's splash screen |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:97-340]()

---

## Manifest Selection: Landscape vs. Portrait

In `PackageTool.mergeSDK()`, the SDK manifest file selected before constructing `ManifestCombiner` depends on `BuildConfig.landscape`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:46-53]()

| `landscape` value | File tried first | Fallback |
|---|---|---|
| `true` | `AndroidManifest.xml` | — |
| `false` | `AndroidManifest-port.xml` | `AndroidManifest.xml` |

This allows SDKs to ship separate manifests for portrait-only games.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:46-53]()

---

## Dependencies

| Component | Used by ManifestCombiner for |
|---|---|
| `com.android.manifmerger.ManifestMerger2` | Core XML manifest merging |
| `com.android.utils.StdLogger` | Merge logging at VERBOSE level |
| `com.android.manifmerger.XmlDocument` | Post-merge DOM access and `prettyPrint()` |
| `org.w3c.dom.*` | DOM manipulation for metadata, icon, label, FileProvider removal |
| `FileConfigTool` | String replacement in `android:authorities` when applicationId changes |
| `SmaliTool` | Rewriting `.super` directive in the app's Smali file |
| `org.apache.commons.io.FileUtils` | Reading/writing manifest files |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:1-30]()

---

# Page: Resource and Asset Merging

# Resource and Asset Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java)
- [app/src/com/linchaolong/apktoolplus/utils/Logger.java](app/src/com/linchaolong/apktoolplus/utils/Logger.java)
- [lib.Utils/libs/guava-22.0.jar](lib.Utils/libs/guava-22.0.jar)

</details>



This page covers how the SDK integration pipeline merges resources, native libraries, and asset files from SDK packages into a decompiled APK directory. The main class responsible is `ResMerger`, called from `PackageTool.mergeSDK()` and `PackageTool.build()`.

For the overall `PackageTool` build pipeline and its step ordering, see [4](). For manifest merging specifically, see [4.2](). For `FileConfigTool` key-value substitution, see [4.4]().

---

## Responsibilities

| Component | Class / Method | Role |
|---|---|---|
| Native library merging | `ResMerger.copySo()` | Copies `.so` files into ABI subdirectories, guided by what already exists in the target |
| Resource file copying | `ResMerger.copyRes()` | Copies res directories, renaming `values/` files with a source-directory prefix |
| String value injection | `ResMerger.setString()` | Inserts or overwrites `<string>` entries in an Android `strings.xml` |
| Multi-source res merge | `ResMerger.mergeRes()` | Flattens multiple SDK `res/` trees into one output directory, resolving conflicts |
| Asset file copying | `PackageTool.build()`, `PackageTool.mergeSDK()` | Copies entries from `assetsFileList` maps into the decompiled `assets/` directory |
| ABI filtering | `PackageTool.build()` | Prunes ABI subdirectories from the decompiled `lib/` directory |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:1-150](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:100-135]()

---

## Call Sites in PackageTool

**Build-level asset copying** happens before SDK merging begins. `PackageTool.build()` iterates over `buildConfig.assetsFileList` and copies each file into `<decompileDir>/assets/`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:202-209]()

Then, for each SDK, `mergeSDK()` performs the following sequence:

**SDK merge sequence (resource and asset steps):**

```mermaid
flowchart TD
    mergeSDK["mergeSDK()"]
    mergeSDK --> A["copy sdk/assets/ → decompileDir/assets/\nFileHelper.copyDir()"]
    A --> B["copy sdk.assetsFileList entries\n→ decompileDir/assets/{destPath}\nFileHelper.copyFile()"]
    B --> C["ResMerger.copyRes(sdk/res, decompileDir/res)"]
    C --> D["ResMerger.setString(strings.xml)\nset app_name = buildConfig.label"]
    D --> E["ResMerger.copyRes(sdk/appcompat-v7_res, decompileDir/res)\n(only if target lacks supportV7)"]
    E --> F["ResMerger.copySo(sdk/lib, decompileDir/lib)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:100-135]()

---

## ABI Filtering

Before any SDK is merged, `PackageTool.build()` applies `buildConfig.abiFilters` to prune native library directories that do not match any allowed ABI.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:184-200]()

The logic iterates over subdirectories of `<decompileDir>/lib/`. For each directory, if its name does not appear in `abiFilters`, the directory is deleted via `FileHelper.delete()`. If `abiFilters` is null or empty, all ABI directories are preserved.

| Scenario | Outcome |
|---|---|
| `abiFilters = ["armeabi-v7a", "x86"]` | Only `armeabi-v7a/` and `x86/` directories kept |
| `abiFilters = null` | No directories removed |
| `abiFilters = []` | No directories removed |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:184-200]()

---

## ResMerger.copySo()

`copySo(File soDir, File destDir)` copies native `.so` libraries from the SDK's `lib/` directory into the decompiled APK's `lib/` directory.

[app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:12-26]()

The key behavior is **target-directory-guided copying**:

- If `destDir` already exists and contains ABI subdirectories (e.g., `armeabi-v7a/`, `x86/`), then only SDK ABI directories whose names match an existing subdirectory in `destDir` are copied. This prevents injecting `.so` files for ABIs not present in the original APK.
- If `destDir` does not exist or is empty, the entire `soDir` is copied wholesale via `FileHelper.copyDir()`.

**copySo logic diagram:**

```mermaid
flowchart TD
    start["copySo(soDir, destDir)"]
    start --> check{"destDir exists and\nhas subdirectories?"}
    check -->|"Yes"| loop["for each subdirectory in destDir"]
    loop --> match{"soDir/{subdir}\nexists?"}
    match -->|"Yes"| copy1["FileHelper.copyDir(soDir/{subdir}, destDir/{subdir})"]
    match -->|"No"| skip["skip"]
    copy1 --> loop
    check -->|"No"| copy2["FileHelper.copyDir(soDir, destDir)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:12-26]()

---

## ResMerger.copyRes()

`copyRes(File srcDir, File destDir)` copies an SDK `res/` directory into the APK's `res/` directory.

[app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:28-63]()

The critical design point is how `values` directories are handled. In a decompiled APK, each `res/values*/` file is a separate XML file. Copying an SDK's `strings.xml` directly would overwrite the APK's `strings.xml`. To prevent this, any file inside a directory whose name starts with `"values"` is renamed at the destination:

```
<srcDirName>_<originalFileName>
```

For example, if `srcDir` is named `res` and a file `values/strings.xml` is being copied, the destination becomes:

```
res/values/res_strings.xml
```

Non-`values` directories (e.g., `drawable`, `layout`, `mipmap`) are copied without renaming.

**copyRes behavior table:**

| Source file | Source parent dir | Starts with "values"? | Destination file |
|---|---|---|---|
| `strings.xml` | `values` | Yes | `values/res_strings.xml` |
| `colors.xml` | `values-night` | Yes | `values-night/res_colors.xml` |
| `icon.png` | `mipmap-hdpi` | No | `mipmap-hdpi/icon.png` |
| `activity_main.xml` | `layout` | No | `layout/activity_main.xml` |

**copyRes logic diagram:**

```mermaid
flowchart TD
    start["copyRes(srcDir, destDir)"]
    start --> exists{"srcDir exists?"}
    exists -->|"No"| end1["return"]
    exists -->|"Yes"| mkdirs["mkdirs destDir if absent"]
    mkdirs --> loop["for each subdir in srcDir"]
    loop --> isDir{"is directory?"}
    isDir -->|"Yes"| valuesCheck{"name starts\nwith 'values'?"}
    valuesCheck -->|"Yes"| rename["destFile = destDir/{subdir}/{srcDir.name}_{file.name}"]
    valuesCheck -->|"No"| noRename["destFile = destDir/{subdir}/{file.name}"]
    rename --> copyFile["FileHelper.copyFile(srcFile, destFile)"]
    noRename --> copyFile
    copyFile --> loop
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:28-63]()

---

## ResMerger.setString()

`setString(File stringsXml, File output, Map<String, String> values)` updates string resource values in an Android `strings.xml` file.

[app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:65-88]()

It parses the file using `dom4j`'s `DocumentHelper.parseText()`, then for each key-value pair in `values`:

- If a `<string name="{key}">` element exists in `//resources`, its text is replaced.
- If it does not exist, a new `<string name="{key}">` element is appended to `<resources>`.

The result is written back to `output` (which may be the same file as `stringsXml`).

In `PackageTool.mergeSDK()`, this is called specifically to update `app_name` with `buildConfig.label`:

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:119-125]()

---

## ResMerger.mergeRes()

`mergeRes(File[] dirList, File outDir)` is a standalone utility that merges multiple project directories — each potentially containing a `res/` subtree — into a single flat output directory.

[app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:91-148]()

This method is distinct from `copyRes()`: it is designed for pre-build resource consolidation from multiple SDK source roots rather than injecting into a live decompiled tree.

**Behavior:**

1. Cleans `outDir` via `FileHelper.cleanDirectory()`.
2. For each directory in `dirList`, derives a `rootName` by lowercasing the directory name and replacing `-` and `.` with `_`.
3. Uses `FileWalker` to find any subdirectory named `"res"` within the source directory.
4. For each file in that `res/` tree:
   - Non-values files: copied to `{parentDirName}/{file.name}` in `outDir`.
   - Values files: copied to `{parentDirName}/{rootName}_{file.name}` in `outDir`, using an integer suffix (`0_`, `1_`, ..., up to `9_`) if the target path already exists.

**Conflict resolution for values files:**

```mermaid
flowchart TD
    valuesFile["values file to copy"]
    valuesFile --> calcDest["destFile = outDir/{parentName}/{rootName}_{fileName}"]
    calcDest --> exists{"destFile exists?"}
    exists -->|"No"| doCopy["FileHelper.copyFile()"]
    exists -->|"Yes"| tryI["try suffix i=0..9\noutDir/{parentName}/{rootName}_{i}_{fileName}"]
    tryI --> found{"destFile with\nsuffix free?"}
    found -->|"Yes"| doCopy
    found -->|"No (all taken)"| logError["Logger.error: file exists"]
    logError --> doCopy
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:91-148]()

---

## Asset Copying

Asset copying occurs at two levels in the pipeline.

### Build-level assets (`buildConfig.assetsFileList`)

Processed in `PackageTool.build()` before any SDK merging. The `assetsFileList` field is a `Map<File, String>` where the key is the source file and the value is the relative destination path under `assets/`.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:202-209]()

### SDK-level assets (`sdk.assetsFileList` and `sdk/assets/`)

Processed in `PackageTool.mergeSDK()` for each SDK:

1. The entire `sdk/assets/` directory is copied into `<decompileDir>/assets/` via `FileHelper.copyDir()`.
2. Then, per-file entries in `sdk.assetsFileList` (a `Map<File, String>`) are copied individually to `<decompileDir>/assets/{destPath}`.

[app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:104-113]()

Both levels use the same destination format: `<decompileDir>/assets/<relativePath>`.

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:104-113](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:202-209]()

---

## Summary: ResMerger API

| Method | Signature | Purpose |
|---|---|---|
| `copySo` | `(File soDir, File destDir)` | Copy `.so` files, constrained to existing ABI dirs in target |
| `copyRes` | `(File srcDir, File destDir)` | Copy `res/` tree, prefixing `values/` files to avoid collisions |
| `setString` | `(File stringsXml, File output, Map<String,String> values)` | Upsert string entries in `strings.xml` |
| `mergeRes` | `(File[] dirList, File outDir)` | Flatten multiple `res/` trees into one directory with suffix-based conflict resolution |

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/ResMerger.java:1-150]()

---

# Page: File Configuration and Smali Modification

# File Configuration and Smali Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java](app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java)
- [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java](app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java)

</details>



This page documents two focused utility classes in the SDK integration pipeline: `FileConfigTool`, which performs key-value string substitution in arbitrary files within a decompiled APK directory, and `SmaliTool`, which reads and rewrites the `.super` directive in a Smali source file to redirect application class inheritance.

For the broader SDK injection pipeline that calls these tools, see [SDK Integration Pipeline (PackageTool)](#4). For manifest merging (which also delegates to `SmaliTool`), see [Manifest Merging](#4.2).

---

## FileConfigTool

**Location:** [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:1-41]()

`FileConfigTool` provides plain-text token replacement over a single file. It is the mechanism used to inject SDK-specific runtime configuration values (such as API keys, endpoint URLs, or SDK identifiers) into configuration files that live inside the decompiled APK directory.

### Class Structure

| Member | Type | Purpose |
|---|---|---|
| `file` | `File` | Target file to read and rewrite |
| `params` | `Map<String, String>` | Ordered key→value replacement pairs |
| `FileConfigTool(File)` | constructor | Sets the target file |
| `setParam(String, String)` | method | Adds a single replacement entry; returns `this` |
| `setParams(Map<String, String>)` | method | Replaces the entire params map; returns `this` |
| `save()` | method | Reads file, applies all replacements, writes back |

### Operation

The `save()` method [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:27-38]() works in three steps:

1. Reads the entire file content as a `String` via `FileUtils.readFileToString`.
2. Iterates over `params` in insertion order (since `params` is a `LinkedHashMap`) and applies `String.replace(key, value)` sequentially.
3. Writes the modified content back to the same file via `FileUtils.writeStringToFile`.

> **Note:** Replacement is sequential and uses literal `String.replace` (not regex). If an earlier replacement produces a string that matches a later key, it will also be replaced. Order of insertion into `params` therefore matters.

### How It Is Invoked in PackageTool

`FileConfigTool` is used in two places within the pipeline:

**1. Per-SDK file configuration** — inside `PackageTool.mergeSDK()` [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:137-142]():

```
if (sdk.fileConfig != null) {
    new FileConfigTool(new File(decompileDir, sdk.fileConfig.path))
            .setParams(sdk.fileConfig.config)
            .save();
}
```

The `SDKConfig.fileConfig` field is a `PackageTool.FileConfig` struct with two fields: `path` (a relative path within the decompiled directory) and `config` (the key→value map).

**2. Fixing `android:authorities` on package name change** — inside `ManifestCombiner.setApplicationId()` [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:101]():

```
new FileConfigTool(mainFile).setParam("android:authorities=\"" + this.applicationId, "android:authorities=\"" + applicationId).save();
```

Here `FileConfigTool` is applied directly to `AndroidManifest.xml` to rewrite `FileProvider` authority strings so they do not conflict when the package name changes.

### Configuration Data Model

**Title: FileConfig data model and FileConfigTool call chain**

```mermaid
classDiagram
    class SDKConfig {
        +File path
        +FileConfig fileConfig
    }
    class FileConfig {
        +String path
        +Map~String_String~ config
    }
    class FileConfigTool {
        -File file
        -Map~String_String~ params
        +setParam(String key, String value) FileConfigTool
        +setParams(Map params) FileConfigTool
        +save()
    }
    SDKConfig --> FileConfig : "fileConfig"
    FileConfig --> FileConfigTool : "instantiated with\ndecompileDir + path"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:1-41](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:137-142](), [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:252-255](), [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:97-107]()

---

## SmaliTool

**Location:** [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:1-45]()

`SmaliTool` is a single-purpose editor for `.smali` files. Its sole operation is to locate the `.super` directive in the file and replace it with a new superclass name. This is used to rewire the application class inheritance chain when an SDK's `Application` subclass needs to be inserted between the original app's `Application` class and `android.app.Application`.

### Class Structure

| Member | Type | Purpose |
|---|---|---|
| `file` | `File` | The `.smali` file being edited |
| `lines` | `List<String>` | All lines of the file, loaded in constructor |
| `superIndex` | `int` | Line index of the `.super` directive |
| `SmaliTool(File)` | constructor | Reads the file; scans for `.super ` to set `superIndex` |
| `setSuper(String)` | method | Replaces the `.super` line; returns `this` |
| `save()` | method | Writes all lines back to the file |

### Constructor Logic

[app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:14-29]()

The constructor reads all lines from the file using `FileUtils.readLines`. It then iterates through them to find the first line containing `.super ` and stores its index in `superIndex`.

### setSuper Logic

[app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:31-35]()

`setSuper(String superClass)` removes the existing `.super` line and inserts a replacement at the same index. The new line is formatted in Smali descriptor syntax:

```
.super L<package/path/ClassName>;
```

Dots in the fully-qualified class name are replaced with `/`, and the name is wrapped in `L...;`. For example, passing `"com.example.MyApp"` produces `.super Lcom/example/MyApp;`.

### How It Is Invoked in ManifestCombiner

`SmaliTool` is called from `ManifestCombiner.combine()` [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:402-409]() when all of the following conditions hold:

1. An `applicationName` has been set on the combiner (the SDK's `Application` class).
2. The main manifest already declares an `android:name` on the `<application>` element (the app's original `Application` class).
3. `overrideApplication` is `false` — meaning the intent is to extend, not replace.
4. The original application name and the SDK application name are different.
5. `smaliDir` is non-null and exists.

Under these conditions, the original app `Application` class (e.g. `com.game.MyApplication`) must extend the SDK's `Application` class rather than `android.app.Application`. `SmaliTool` opens the corresponding `.smali` file and rewrites its `.super` directive to point to the SDK class.

**Title: SmaliTool invocation path from ManifestCombiner.combine()**

```mermaid
flowchart TD
    A["ManifestCombiner.combine()"]
    B{"applicationName set?\noriginal != SDK name?\nsmaliDir exists?"}
    C["SmaliTool(smaliDir + originalApplicationName + .smali)"]
    D["SmaliTool.setSuper(applicationName)"]
    E["SmaliTool.save()"]
    F["Write .super Lcom/sdk/SdkApp; to .smali file"]
    G["overrideApplication=true\nor names equal\nor no smaliDir"]
    H["Set android:name directly\nvia setAttribute"]

    A --> B
    B -- "conditions met" --> C
    C --> D
    D --> E
    E --> F
    B -- "otherwise" --> G
    G --> H
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:1-45](), [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:390-415]()

---

## Relationship Between the Two Tools

Both `FileConfigTool` and `SmaliTool` share the same operational pattern: read file contents into memory, apply targeted in-memory modifications, write the result back to disk. Neither parses structured formats in a deep way — `FileConfigTool` operates on raw strings, and `SmaliTool` treats the `.smali` file as a list of lines.

**Title: FileConfigTool and SmaliTool roles in PackageTool.mergeSDK()**

```mermaid
sequenceDiagram
    participant PT as "PackageTool.mergeSDK()"
    participant MC as "ManifestCombiner.combine()"
    participant ST as "SmaliTool"
    participant FCT as "FileConfigTool"

    PT->>MC: "combine()"
    MC->>ST: "new SmaliTool(originalApp.smali)"
    ST-->>ST: "readLines(), find .super index"
    MC->>ST: "setSuper(sdkApplicationName)"
    MC->>ST: "save()"
    ST-->>ST: "writeLines() back to .smali"

    PT->>FCT: "new FileConfigTool(decompileDir/sdk.fileConfig.path)"
    PT->>FCT: "setParams(sdk.fileConfig.config)"
    PT->>FCT: "save()"
    FCT-->>FCT: "readFileToString, replace all keys, writeStringToFile"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/packagetool/PackageTool.java:37-143](), [app/src/com/linchaolong/apktoolplus/core/packagetool/ManifestCombiner.java:347-441](), [app/src/com/linchaolong/apktoolplus/core/packagetool/FileConfigTool.java:27-39](), [app/src/com/linchaolong/apktoolplus/core/packagetool/SmaliTool.java:31-43]()

---

## Summary

| Class | File | Input | Output | Use Case |
|---|---|---|---|---|
| `FileConfigTool` | `FileConfigTool.java` | Any text file + `Map<String,String>` | Same file with tokens replaced | Injecting SDK config values; fixing `android:authorities` |
| `SmaliTool` | `SmaliTool.java` | A `.smali` file + new superclass name | Same `.smali` with `.super` rewritten | Rewiring `Application` inheritance for SDK injection |

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/gradle.xml](.idea/gradle.xml)
- [.idea/vcs.xml](.idea/vcs.xml)
- [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java](app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml](app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml)

</details>



This page covers the JavaFX UI architecture used in ApkToolPlus: the `Activity` base class, the FXML/controller binding pattern, the `ToggleGroup`-based pane switching, and the `TaskManager` async pattern that keeps the UI responsive during long-running APK operations.

For details on what each UI module *does* (the underlying APK operations they invoke), see the module-specific child pages: [ApkTool Module](#5.1), [APK Info Printer](#5.2), and [Settings](#5.3). For the core operation logic itself, see [Core APK Operations](#3).

---

## Architecture Overview

The UI layer is built on JavaFX with an FXML-based MVC pattern. Each screen is divided into two layers:

- A **View class** (e.g. `ApkToolView`) declares `@FXML`-injected controls and wires up `ToggleGroup` logic.
- An **Activity class** (e.g. `ApkToolActivity`) extends the View and provides `@FXML` action handler methods.

Both inherit from the `Activity` base class, which provides shared utilities such as `showToast()` and `Global.toast()`.

**UI Class Hierarchy and FXML Binding**

```mermaid
classDiagram
    class Activity {
        +showToast(msg)
    }
    class ApkToolView {
        +toggleDecompile: ToggleButton
        +toggleRecompile: ToggleButton
        +toggleApkSign: ToggleButton
        +paneDecompile: StackPane
        +paneRecompile: StackPane
        +paneApkSign: StackPane
        +initialize(URL, ResourceBundle)
        #togglePage(flag: Integer)
    }
    class ApkToolActivity {
        -decompileApkList: List~File~
        -recompileApkDir: File
        -signApkList: List~File~
        -isDecompiling: boolean
        -isRecompiling: boolean
        -isSigning: boolean
        +selectDecompileApk()
        +startDecompile()
        +selectRecompileApk()
        +startRecompile()
        +selectSignApk()
        +startApkSignV1()
        +startApkSignV2()
        +installSignApk()
    }
    class ApkInfoPrinterActivity {
        +printApk()
        +onDragOverLinkFile(DragEvent)
        +onDragDroppedHandleFiles(DragEvent)
        -showManifest(file: File)
        -buildMetaDataTree(ApkMeta): String
        +close()
    }

    Activity <|-- ApkToolView
    ApkToolView <|-- ApkToolActivity
    Activity <|-- ApkInfoPrinterActivity
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:1-124](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-377](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:1-168]()

---

## FXML/Controller Binding Pattern

Each UI module consists of a paired `.fxml` layout file and a controller class. The `fx:controller` attribute in the FXML root element names the controller class that JavaFX instantiates and injects `@FXML` fields into.

| FXML File | `fx:controller` | Purpose |
|---|---|---|
| `apktool.fxml` | `ApkToolActivity` | Decompile / recompile / sign panes |
| *(apkinfoprinter.fxml)* | `ApkInfoPrinterActivity` | APK metadata and manifest viewer |
| *(settings.fxml)* | `ApkToolSettingsActivity` | Tool paths and keystore configuration |
| *(about.fxml)* | `AboutSettingsActivity` | Blog and GitHub links |

The `apktool.fxml` root element declares the binding:

```
fx:controller="com.linchaolong.apktoolplus.module.apktool.ApkToolActivity"
```

Button `onAction` attributes reference controller methods by name, e.g.:

```
onAction="#selectDecompileApk"
onAction="#startDecompile"
onAction="#openDecompileOut"
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml:16-127]()

---

## ToggleGroup-Based Pane Switching

The ApkTool module displays three mutually exclusive panes — decompile, recompile, and sign — controlled by a `ToggleGroup`. This pattern is implemented in `ApkToolView.initialize()`.

**ToggleGroup wiring**

```mermaid
flowchart TD
    TG["ToggleGroup"]
    TD["toggleDecompile\nuserData=1"]
    TR["toggleRecompile\nuserData=2"]
    TS["toggleApkSign\nuserData=3"]
    TG --> TD
    TG --> TR
    TG --> TS

    L["selectedToggleProperty\nListener"]
    TG --> L

    L -- "flag=1" --> PD["paneDecompile.setVisible(true)"]
    L -- "flag=2" --> PR["paneRecompile.setVisible(true)"]
    L -- "flag=3" --> PA["paneApkSign.setVisible(true)"]

    L -- "on change" --> HIDE["all panes setVisible(false)"]
    HIDE --> PD
    HIDE --> PR
    HIDE --> PA
```

Each `ToggleButton` stores an integer flag in its `userData`. When the `ToggleGroup`'s selected toggle changes, the listener reads the `userData` integer and calls `togglePage(flag)`, which hides all three `StackPane`s and then sets only the matching one visible.

If the user attempts to deselect all toggles (i.e., `newValue == null`), the listener re-selects the previous toggle via `toggleGroup.selectToggle(oldValue)` to prevent a state where no pane is shown.

On startup, `toggleGroup.selectToggle(toggleDecompile)` defaults to the decompile pane.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:96-122](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-30]()

---

## Async Task Pattern (TaskManager + Loading)

All APK operations (decompile, recompile, sign) are long-running. To avoid freezing the JavaFX UI thread, they are dispatched to `TaskManager.get().queue(Runnable)`. A `Loading` indicator is shown on the pane before dispatch and hidden when the task completes.

**Async operation lifecycle**

```mermaid
sequenceDiagram
    participant UI as "JavaFX UI Thread"
    participant TM as "TaskManager.get()"
    participant Core as "ApkToolPlus"

    UI->>UI: "Set isDecompiling = true"
    UI->>UI: "ViewUtils.showLoading(paneDecompile, ..., timeout)"
    UI->>TM: "queue(Runnable)"
    TM-->>Core: "ApkToolPlus.decompile(apk, dir, callback)"
    Core-->>TM: "returns boolean isSuccess"
    TM->>UI: "isDecompiling = false"
    TM->>UI: "ViewUtils.hideLoading(paneDecompile, loading)"
    TM->>UI: "btnOpenDecompileOut.setVisible(true)"
    TM->>UI: "showToast(...)"
```

The guard flags (`isDecompiling`, `isRecompiling`, `isSigning`) prevent double-submission: if a user clicks the action button while an operation is already running, `showToast("正在反编译..")` is displayed and the method returns immediately.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:58-96](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:139-178](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:220-314]()

---

## UI Utility Classes

The following utility classes are used across the UI layer:

| Class | Package | Role |
|---|---|---|
| `FileSelecter` | `com.linchaolong.apktoolplus.ui` | Wraps `FileChooser`; supports single and multi-file dialogs, extension filters, and initial directory |
| `DirectorySelecter` | `com.linchaolong.apktoolplus.ui` | Wraps `DirectoryChooser`; supports initial directory |
| `Loading` | `com.linchaolong.apktoolplus.ui` | Overlay indicator shown on a `Pane` during async operations |
| `DialogPlus` | `com.linchaolong.apktoolplus.ui` | Displays alert dialogs (used in `ApkInfoPrinterActivity` on parse errors) |
| `ViewUtils` | `com.linchaolong.apktoolplus.utils` | Static helpers: `showLoading(Pane, message, timeout)`, `hideLoading(Pane, Loading)` |

`FileSelecter` usage follows a builder pattern:

```
FileSelecter.create(window)
    .setTitle("选择apk（可多选）")
    .addFilter("apk")
    .setInitDir(lastDir)
    .showMultiDialog();
```

`DirectorySelecter` follows the same pattern but calls `showDialog()` and returns a single `File`.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:36-50](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:120-134](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:51-61]()

---

## Module Map

**UI modules and their code entities**

```mermaid
graph TD
    subgraph "JavaFX Entry"
        Main["Main\n(JavaFX Application)"]
    end

    subgraph "ApkTool Module\napktool.fxml"
        ATV["ApkToolView\n@FXML controls\nToggleGroup init"]
        ATA["ApkToolActivity\naction handlers\n(startDecompile, startRecompile,\nstartApkSignV1, startApkSignV2)"]
        ATV --> ATA
    end

    subgraph "ApkInfo Module\napkinfoprinter.fxml"
        AIPA["ApkInfoPrinterActivity\n(printApk, showManifest,\nonDragDroppedHandleFiles)"]
    end

    subgraph "Settings Module\nsettings.fxml"
        ATSA["ApkToolSettingsActivity\n(tool paths, keystore)"]
        ASA["AboutSettingsActivity\n(blog, github)"]
    end

    Main --> ATA
    Main --> AIPA
    Main --> ATSA
    Main --> ASA

    ATA --> ATP["ApkToolPlus\n(core facade)"]
    AIPA --> AParseer["ApkParser\n+ AXMLPrinter"]
    ATSA --> Cfg["Config\n(config.properties)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:1-20](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-20](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:1-35]()

---

## Config Persistence for UI State

Each module saves and restores the last-opened directory using `Config.set()` and `Config.getDir()`. This allows file/directory dialogs to open in the same location the user last navigated to.

| Config Key | Module | Used By |
|---|---|---|
| `Config.kLastOpenDecompileDir` | ApkTool | `selectDecompileApk()` |
| `Config.kLastOpenRecompileDir` | ApkTool | `selectRecompileApk()`, `openRecompileOut()` |
| `Config.kLastOpenApkSignDir` | ApkTool | `selectSignApk()`, `openApkSignOut()` |
| `Config.kLastOpenApkInfoDir` | ApkInfo | `printApk()`, `showManifest()` |

See [Config](#2.2) for the full list of configuration keys and the async save mechanism.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:36-49](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:120-133](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:52-78]()

---

# Page: ApkTool Module

# ApkTool Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml](app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml)

</details>



This page covers the ApkTool module's UI layer: the two-class controller hierarchy (`ApkToolView` / `ApkToolActivity`), the FXML layout, three-pane toggle navigation, file selection helpers, in-progress guard flags, the Loading indicator lifecycle, and V1/V2 signing dispatch.

For the underlying APK operations these handlers call into (`decompile`, `recompile`, `signApk`, `signApkV2`), see [Core APK Operations](#3). For keystore configuration and the `apkSigner` path setting, see [Settings](#5.3).

---

## Class Hierarchy

The module is split into two classes in the same package:

| Class | File | Role |
|---|---|---|
| `ApkToolView` | `ApkToolActivity.java` (base) / `ApkToolView.java` | FXML field declarations, `ToggleGroup` wiring, `togglePage()` pane switching |
| `ApkToolActivity` | `ApkToolActivity.java` | All `@FXML` action handlers; extends `ApkToolView` |

`ApkToolView` extends `Activity` (the base class) and implements `Initializable` so JavaFX calls its `initialize()` method after FXML injection. `ApkToolActivity` inherits everything and adds business logic.

The FXML file declares `fx:controller="com.linchaolong.apktoolplus.module.apktool.ApkToolActivity"`, binding the entire layout to `ApkToolActivity`.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class Activity {
        +showToast(msg)
    }
    class ApkToolView {
        +toggleDecompile: ToggleButton
        +toggleRecompile: ToggleButton
        +toggleApkSign: ToggleButton
        +paneDecompile: StackPane
        +paneRecompile: StackPane
        +paneApkSign: StackPane
        +initialize(URL, ResourceBundle)
        #togglePage(flag: Integer)
    }
    class ApkToolActivity {
        -decompileApkList: List~File~
        -isDecompiling: boolean
        -recompileApkDir: File
        -isRecompiling: boolean
        -signApkList: List~File~
        -isSigning: boolean
        -lastSignedApk: File
        -lastDecompileDir: File
        +selectDecompileApk()
        +startDecompile()
        +openDecompileOut()
        +selectRecompileApk()
        +startRecompile()
        +openRecompileOut()
        +selectSignApk()
        +startApkSignV1()
        +startApkSignV2()
        +openApkSignOut()
        +installSignApk()
    }
    Activity <|-- ApkToolView
    ApkToolView <|-- ApkToolActivity
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:1-124](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-377]()

---

## Three-Pane Toggle UI

The UI is divided into three logically independent `StackPane` panels, with only one visible at a time. Navigation is controlled by a `ToggleGroup` containing three `ToggleButton` controls.

**Pane toggle structure:**

```mermaid
flowchart TD
    TG["ToggleGroup\n(selectedToggleProperty listener)"]
    TG --> |"userData=1"| T1["toggleDecompile\n(反编译)"]
    TG --> |"userData=2"| T2["toggleRecompile\n(回编译)"]
    TG --> |"userData=3"| T3["toggleApkSign\n(apk签名)"]
    T1 --> |"togglePage(1)"| P1["paneDecompile\nStackPane visible=true"]
    T2 --> |"togglePage(2)"| P2["paneRecompile\nStackPane visible=true"]
    T3 --> |"togglePage(3)"| P3["paneApkSign\nStackPane visible=true"]
```

The `initialize()` method in `ApkToolView` wires the `ToggleGroup` and sets integer `userData` on each toggle button [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:97-122](). The `selectedToggleProperty` listener calls `togglePage(flag)`, which sets exactly one pane's `visible` property to `true` and the others to `false` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:76-94]().

If the user attempts to de-select the active toggle (leaving `newValue` null), the listener re-selects `oldValue`, preventing an empty-panel state.

On startup, `toggleGroup.selectToggle(toggleDecompile)` activates pane 1 by default. `btnOpenDecompileOut` and `btnOpenRecompileOut` are hidden initially and revealed only after a successful operation.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:96-122](), [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml:22-26]()

---

## Decompile Pane

**FXML controls:** `textFieldDecompileApkList`, `btnSelectDecompileApk`, `btnDecompile`, `btnOpenDecompileOut`

### File Selection

`selectDecompileApk()` uses `FileSelecter` to open a multi-select dialog filtered to `.apk` files [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:36-50](). The last-opened directory is persisted to `Config` under the key `Config.kLastOpenDecompileDir` and restored on the next open.

Selected paths are concatenated with `;` separators via `getStringList()` and displayed in `textFieldDecompileApkList`.

### Decompile Action

`startDecompile()` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:58-96]() follows this sequence:

1. **Guard check** — if `decompileApkList` is null/empty, show toast and return.
2. **Reentrance guard** — if `isDecompiling == true`, show toast and return. Set `isDecompiling = true`.
3. **Loading indicator** — `ViewUtils.showLoading(paneDecompile, ..., 20000)` overlays a spinner with a 20-second timeout.
4. **Async task** — `TaskManager.get().queue(...)` runs the operation off the UI thread.
5. **Per-APK loop** — calls `ApkToolPlus.decompile(apk, lastDecompileDir, exceptionCallback)` for each file. Output directory is `<apk_parent>/<apk_name_no_extension>`.
6. **Completion** — clears `isDecompiling`, hides `loading`, makes `btnOpenDecompileOut` visible.

`openDecompileOut()` calls `FileHelper.showInExplorer(lastDecompileDir)` to reveal the output in the system file manager.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:21-104]()

---

## Recompile Pane

**FXML controls:** `textFieldRecompileApkDir`, `btnSelectRecompileApk`, `btnRecompile`, `btnOpenRecompileOut`

### Directory Selection

`selectRecompileApk()` uses `DirectorySelecter` (not `FileSelecter`) because the recompile input is a directory of decompiled APK sources, not a file [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:121-134](). The selected path is persisted under `Config.kLastOpenRecompileDir`.

### Recompile Action

`startRecompile()` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:139-178]() follows the same pattern:

1. Validates `recompileApkDir` is set and exists.
2. `isRecompiling` guard prevents concurrent runs.
3. `ViewUtils.showLoading(paneRecompile, ..., 18000)` — 18-second timeout.
4. `TaskManager.get().queue(...)` calls `ApkToolPlus.recompile(recompileApkDir, null, exceptionCallback)`.
5. On success, reveals `btnOpenRecompileOut`.

`openRecompileOut()` opens `<recompileDir>/dist`, which is apktool's default output subdirectory.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:107-186]()

---

## Sign Pane

**FXML controls:** `textFieldSignApkList`, `btnSelectSignApk`, `btnApkSignV1`, `btnApkSignV2`, `btnOpenApkSignOut`, `btnInstallSignApk`

The sign pane supports both V1 (JAR signing via `jarsigner`) and V2 (APK Signature Scheme v2 via `apksigner`). Both buttons are always present; the user picks which signing method to apply.

### File Selection

`selectSignApk()` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:203-217]() is identical in structure to the decompile APK selector — multi-select dialog, `.apk` filter, `Config.kLastOpenApkSignDir` persistence.

### V1 Signing (`startApkSignV1`)

[app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:222-257]()

1. Loads `KeystoreConfig` via `SettingHelper.getKeystoreConfig()`. If null, shows error toast.
2. Validates `signApkList` is non-empty.
3. `isSigning` reentrance guard.
4. `ViewUtils.showLoading(paneApkSign, ..., 15000)` — 15-second timeout.
5. Calls `ApkToolPlus.signApk(apk, config)` in a loop; result stored in `lastSignedApk`.

### V2 Signing (`startApkSignV2`)

[app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:262-314]()

Additional preconditions before the loop:
- `Config.kApkSignerPath` must be set and the file must exist. If not, shows error toast.

The output file name is `<apk_name_no_extension>_signed.apk` in the same directory as the source APK. Calls `ApkToolPlus.signApkV2(apkSigner, apk, signedApk, config)`.

### Output and Install

`openApkSignOut()` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:320-327]() reveals `lastSignedApk` in the system file manager if it exists; otherwise falls back to the last open sign directory.

`installSignApk()` [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:332-348]() uses `ApkToolPlus.installApk()`. Priority order:
1. `lastSignedApk` if it exists.
2. First item from `signApkList` if list is non-empty.
3. Toast "apk文件不存在" otherwise.

**Signing dispatch diagram:**

```mermaid
flowchart TD
    SA["selectSignApk()\nFileSelecter multi-select\n.apk filter"]
    SA --> SL["signApkList: List~File~"]

    SL --> V1["startApkSignV1()\nbtnApkSignV1"]
    SL --> V2["startApkSignV2()\nbtnApkSignV2"]

    V1 --> KC1["SettingHelper.getKeystoreConfig()"]
    KC1 --> |"config != null"| S1["ApkToolPlus.signApk(apk, config)\njarsigner"]
    S1 --> LSA["lastSignedApk"]

    V2 --> KC2["SettingHelper.getKeystoreConfig()"]
    V2 --> AP["Config.kApkSignerPath\nfile existence check"]
    KC2 --> |"config != null"| S2["ApkToolPlus.signApkV2(apkSigner, apk, signedApk, config)\napksigner"]
    AP --> S2
    S2 --> LSA

    LSA --> OO["openApkSignOut()\nFileHelper.showInExplorer(lastSignedApk)"]
    LSA --> IN["installSignApk()\nApkToolPlus.installApk(lastSignedApk)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:189-348](), [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml:93-119]()

---

## Loading Indicator and Async Pattern

All three operations follow the same async pattern:

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant TM as "TaskManager"
    participant Core as "ApkToolPlus"

    UI->>UI: "set isXxx = true"
    UI->>UI: "ViewUtils.showLoading(pane, msg, timeout)"
    UI->>TM: "queue(Runnable)"
    TM->>Core: "decompile() / recompile() / signApk()"
    Core-->>TM: "result / exception callback"
    TM->>UI: "set isXxx = false"
    TM->>UI: "ViewUtils.hideLoading(pane, loading)"
    TM->>UI: "btnOpenXxxOut.setVisible(true)"
    TM->>UI: "showToast(message)"
```

The `timeout` parameter passed to `showLoading` is a maximum duration (in milliseconds) after which the loading indicator auto-dismisses even if the task has not completed:
- Decompile: 20,000 ms
- Recompile: 18,000 ms
- Sign: 15,000 ms

The boolean guard flags (`isDecompiling`, `isRecompiling`, `isSigning`) prevent a second invocation from being queued while the first is still running. They are reset to `false` inside the queued `Runnable`, not on the UI thread.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:65-96](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:152-178](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:240-256]()

---

## Config Keys Used

| Config Key | Purpose | Pane |
|---|---|---|
| `Config.kLastOpenDecompileDir` | Last directory used in decompile file dialog | Decompile |
| `Config.kLastOpenRecompileDir` | Last directory used in recompile dir dialog; also used by `openRecompileOut()` as the `dist` parent | Recompile |
| `Config.kLastOpenApkSignDir` | Last directory used in sign file dialog | Sign |
| `Config.kApkSignerPath` | Path to the `apksigner` tool executable | Sign (V2 only) |

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:37-48](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:122-132](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:204-215](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:270-279]()

---

## FXML Layout Summary

The layout file [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml:1-128]() defines:

- Root: `AnchorPane` with `fx:controller` set to `ApkToolActivity`
- Toggle row: `HBox` containing three `ToggleButton` elements with CSS classes `toggle_button_left`, `toggle_button_center`, `toggle_button_right`
- Content area: an `AnchorPane` containing three overlapping `StackPane` panels (`paneDecompile`, `paneRecompile`, `paneApkSign`)
- Each pane contains a horizontal `HBox` with a read-only `TextField` for displaying selected path(s), action buttons, and a conditionally visible "open output" button
- Stylesheets: `main.css`, `apktool.css` for the root; `ui.css` and `common.css` referenced on individual controls

---

# Page: APK Info Printer

# APK Info Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/gradle.xml](.idea/gradle.xml)
- [.idea/vcs.xml](.idea/vcs.xml)
- [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java](app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java)

</details>



This page documents the APK Info Printer feature of ApkToolPlus: its UI entry point, the two input mechanisms (file dialog and drag-and-drop), the two file-type processing branches (`.apk` vs standalone binary XML), and the external libraries used to decode and display content.

For details on how the UI base class and activity lifecycle work, see the UI overview at [5](#5). For the ApkTool decompile/recompile UI module, see [5.1](#5.1).

---

## Overview

The APK Info Printer reads an `.apk` file or a raw binary `AndroidManifest.xml` and displays:

- Parsed APK metadata (package name, version, SDK targets, icon, label)
- Certificate/signature information
- The human-readable decoded `AndroidManifest.xml` content

All logic lives in a single controller class: `ApkInfoPrinterActivity` at [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:32-168]().

---

## Input Paths

There are two ways to supply a file to the printer:

| Input Method | Entry Point | FXML Element |
|---|---|---|
| File dialog | `printApk()` | `btnOpen` (Button) |
| Drag-and-drop | `onDragDroppedHandleFiles()` | Drop target region |

Both paths converge on the private `showManifest(File file)` method [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:76-131](), which performs all parsing and display.

**Input Path Flow Diagram:**

```mermaid
flowchart TD
    A["btnOpen clicked"] --> B["printApk()"]
    B --> C["FileSelecter.create()\n.addFilter(apk, xml)\n.showDialog()"]
    C --> D["File selected"]

    E["File dragged onto window"] --> F["onDragOverLinkFile(DragEvent)\naccept LINK transfer mode"]
    F --> G["onDragDroppedHandleFiles(DragEvent)\nextract first file from Dragboard"]
    G --> D

    D --> H["showManifest(File file)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:51-61](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:133-154]()

---

## File-Type Branching

Inside `showManifest()`, the file suffix is checked via `FileHelper.isSuffix(file, "apk")` to determine which parsing path to take.

**Processing Branch Diagram:**

```mermaid
flowchart TD
    IN["showManifest(File file)"]
    IN --> CHECK["FileHelper.isSuffix(file, \"apk\")"]

    CHECK -- "true (.apk)" --> APK_META["ApkParser(file)\n.getApkMeta()\nbuildMetaDataTree()"]
    APK_META --> APK_CERT["ApkParser\n.getCertificateMetaList()\nappend CertificateMeta.toString()"]
    APK_CERT --> APK_ZIP["ZipFile(file)\nZipUtils.getEntryInputStream(\"AndroidManifest.xml\")"]
    APK_ZIP --> APK_AX["AXMLPrinter.decode(InputStream)\n-> manifestData"]
    APK_ZIP -- "IOException" --> ERR["DialogPlus.alert()\nreturn"]

    CHECK -- "false (.xml)" --> XML_AX["AXMLPrinter.decode(File)\n-> manifestData"]

    APK_AX --> OUT["textAreaContent.setText(apkParserData)\ntextAreaContent.appendText(\nxmlFormatter.format(manifestData))"]
    XML_AX --> OUT

    OUT --> LABEL["labelFilePath.setText(file.getPath())"]
    OUT --> CFG["Config.set(kLastOpenApkInfoDir,\nfile.getParentFile().getPath())"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:76-131]()

---

## APK Parsing Branch (`.apk` files)

When the input is an APK, three sub-operations occur in sequence:

### 1. Metadata via `ApkParser`

`ApkParser` (from `lib.ApkParser`, `net.dongliu.apk.parser`) opens the APK and extracts an `ApkMeta` object. The private method `buildMetaDataTree(ApkMeta)` formats it as a labeled string block [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:63-74]():

| Field | Accessor |
|---|---|
| `packageName` | `apkMeta.getPackageName()` |
| `label` | `apkMeta.getLabel()` |
| `icon` | `apkMeta.getIcon()` |
| `versionName` | `apkMeta.getVersionName()` |
| `versionCode` | `apkMeta.getVersionCode()` |
| `minSdkVersion` | `apkMeta.getMinSdkVersion()` |
| `targetSdkVersion` | `apkMeta.getTargetSdkVersion()` |
| `maxSdkVersion` | `apkMeta.getMaxSdkVersion()` |

### 2. Certificate Info via `ApkParser`

`parser.getCertificateMetaList()` returns a `List<CertificateMeta>`. Each entry's `toString()` is appended under a `#签名信息` header [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:92-99]().

Both steps above are enclosed in a try-with-resources block that catches `CertificateException`, `IOException`, and `ParserException`. A `ParserException` is logged via `LogUtils.e()` but does not halt execution.

### 3. Binary Manifest via `ZipFile` + `AXMLPrinter`

The APK is opened as a `ZipFile`. `ZipUtils.getEntryInputStream(apkFile, "AndroidManifest.xml")` extracts the entry as a stream. `AXMLPrinter.decode(InputStream)` (from `lib.AXMLPrinter`) converts the binary XML to a plain text string. Streams are closed via `IOUtils.close()` [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:108-120]().

An `IOException` at this stage triggers `DialogPlus.alert()` with the file path and an early return.

---

## Standalone Binary XML Branch (`.xml` files)

For a standalone binary `AndroidManifest.xml`, the APK-specific steps are skipped entirely. `AXMLPrinter.decode(File)` is called directly [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:123](), returning a `StringBuilder` containing the decoded XML.

---

## Output Rendering

After parsing, the `textAreaContent` (`TextArea`) is populated in two steps:

1. `textAreaContent.setText(apkParserData.toString())` — sets the metadata and certificate block (empty string for XML-only input)
2. `textAreaContent.appendText(xmlFormatter.format(manifestData.toString()))` — appends the formatted manifest

`xmlFormatter` is an instance of `XmlFormatter` (instantiated as a field [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:46]()). It takes the raw decoded XML string and returns a pretty-printed version.

The file path is shown in `labelFilePath` beneath the text area.

---

## Directory Persistence

The last-opened directory is stored in and retrieved from `Config` using the key `Config.kLastOpenApkInfoDir`:

- **Read**: `Config.getDir(Config.kLastOpenApkInfoDir)` — used as the initial directory for `FileSelecter`
- **Write**: `Config.set(Config.kLastOpenApkInfoDir, file.getParentFile().getPath())` — saved on every successful file open

For full details on the `Config` persistence mechanism, see [2.2](#2.2).

---

## Component Dependency Map

```mermaid
graph TD
    ApkInfoPrinterActivity["ApkInfoPrinterActivity\n(controller)"]

    ApkInfoPrinterActivity --> FileSelecter["FileSelecter\n(file dialog, .apk/.xml filter)"]
    ApkInfoPrinterActivity --> Config["Config\nkLastOpenApkInfoDir"]
    ApkInfoPrinterActivity --> DialogPlus["DialogPlus\n(error alerts)"]
    ApkInfoPrinterActivity --> XmlFormatter["XmlFormatter\n(pretty-print XML)"]

    ApkInfoPrinterActivity --> ApkParser["net.dongliu.apk.parser.ApkParser\nApkMeta, CertificateMeta"]
    ApkInfoPrinterActivity --> AXMLPrinter["axmlprinter.AXMLPrinter\n.decode(InputStream)\n.decode(File)"]
    ApkInfoPrinterActivity --> ZipFile["java.util.zip.ZipFile\n+ ZipUtils.getEntryInputStream()"]
    ApkInfoPrinterActivity --> IOUtils["IOUtils.close()"]

    subgraph "lib.ApkParser"
        ApkParser
    end

    subgraph "lib.AXMLPrinter"
        AXMLPrinter
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:1-28]()

---

## FXML-Bound Fields

| Field | Type | Role |
|---|---|---|
| `textAreaContent` | `TextArea` | Displays all parsed output |
| `btnOpen` | `Button` | Triggers `printApk()` file dialog |
| `labelFilePath` | `Label` | Shows path of the currently loaded file |
| `btnClose` | `Button` | Calls `close()` to close the window via `Stage.close()` |

Sources: [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:36-44](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:159-162]()

---

## Error Handling Summary

| Error Type | Source | Handling |
|---|---|---|
| `CertificateException` | `ApkParser.getCertificateMetaList()` | `printStackTrace()`, continue |
| `IOException` | `ApkParser` open | `printStackTrace()`, continue |
| `ParserException` | `ApkParser` metadata/cert | `LogUtils.e()`, continue |
| `IOException` | `ZipFile` / manifest extract | `DialogPlus.alert()`, early `return` |

Sources: [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:100-119]()

---

# Page: Settings

# Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/Config.java](app/src/com/linchaolong/apktoolplus/Config.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java](app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java](app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml](app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml)
- [app/src/com/linchaolong/apktoolplus/module/settings/settings_apktool.fxml](app/src/com/linchaolong/apktoolplus/module/settings/settings_apktool.fxml)

</details>



This page covers the Settings UI module: the two settings panels (`ApkToolSettingsActivity` and `AboutSettingsActivity`), what each field controls, how values are read back from and written to `Config`, and the async framework installation flow.

For general information on how `Config` stores and persists values, see [Config](#2.2). For how the APK signing flow uses the keystore values configured here, see [APK Signing](#3.2).

---

## Module Overview

The Settings area is split into two panels, each backed by its own FXML and controller:

| Panel | FXML | Controller |
|---|---|---|
| Tool & Keystore settings | `settings_apktool.fxml` | `ApkToolSettingsActivity` |
| About / links | `settings_about.fxml` | `AboutSettingsActivity` |

**Settings panel layout (ApkTool Settings):**

```mermaid
flowchart TD
    Root["ScrollPane (settings_apktool.fxml)"]

    Root --> FW["btnInstallFramework\n'Install Framework'"]
    Root --> AT["textFieldApkToolPath\n+ btnSelectApkTool"]
    Root --> AS["textFieldApkSignerPath\n+ btnSelectApkSigner"]
    Root --> KS["textFieldKeystorePath\n+ btnSelectKeystore"]
    Root --> AL["textFieldAlias\n+ textFieldAliasPassword (PasswordField)"]
    Root --> KP["textFieldKeystorePassword (PasswordField)"]
    Root --> TA["textArea (read-only)\nkeytool -list output"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/settings_apktool.fxml:1-164]()

---

## ApkToolSettingsActivity

`ApkToolSettingsActivity` is the controller for the main settings panel. It implements `Initializable` and extends `Activity`.

[app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:1-195]()

### FXML-Bound Fields

| Field | Type | Config Key | Notes |
|---|---|---|---|
| `textFieldApkToolPath` | `TextField` | `Config.kApkToolPath` | Non-editable; set via file dialog |
| `textFieldApkSignerPath` | `TextField` | `Config.kApkSignerPath` | Non-editable; set via file dialog |
| `textFieldKeystorePath` | `TextField` | `Config.kKeystoreFilePath` | Non-editable; set via file dialog |
| `textFieldAlias` | `TextField` | `Config.kKeystoreAlias` | Editable; live-save on change |
| `textFieldAliasPassword` | `PasswordField` | `Config.kAliasPassword` | Editable; live-save on change |
| `textFieldKeystorePassword` | `PasswordField` | `Config.kKeystorePassword` | Editable; live-save on change |
| `textArea` | `TextArea` | — | Read-only; displays `keytool -list` output |
| `btnInstallFramework` | `Button` | `Config.kFrameworkFilePath` | Triggers `selectFramework()` |

[app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:27-50]()

---

### Initialization Sequence

The `initialize()` method runs during FXML loading:

1. **`initData()`** — Calls `ViewUtils.review(field, configKey)` for each field, restoring previously saved values from `config.properties`. After loading the keystore path and password, calls `showKeystoreList()` to populate the `textArea`.
2. **`listenerInputAndSave()`** — Attaches a change listener to the three editable fields so any edit is persisted to `Config` immediately.

```mermaid
sequenceDiagram
    participant FX as "JavaFX FXML Loader"
    participant AI as "ApkToolSettingsActivity.initialize()"
    participant ID as "initData()"
    participant VU as "ViewUtils.review()"
    participant LI as "ViewUtils.listenerInputAndSave()"
    participant SK as "showKeystoreList()"

    FX->>AI: initialize()
    AI->>ID: initData()
    ID->>VU: review(textFieldApkToolPath, kApkToolPath)
    ID->>VU: review(textFieldApkSignerPath, kApkSignerPath)
    ID->>VU: review(textFieldKeystorePath, kKeystoreFilePath)
    ID->>VU: review(textFieldAlias, kKeystoreAlias)
    ID->>VU: review(textFieldAliasPassword, kAliasPassword)
    ID->>VU: review(textFieldKeystorePassword, kKeystorePassword)
    ID->>SK: showKeystoreList(keystorePath, keystorePassword)
    AI->>LI: listenerInputAndSave(textFieldAlias, kKeystoreAlias)
    AI->>LI: listenerInputAndSave(textFieldAliasPassword, kAliasPassword, true)
    AI->>LI: listenerInputAndSave(textFieldKeystorePassword, kKeystorePassword, true)
```

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:131-159]()

---

### Save Mechanisms

There are two distinct patterns for persisting settings, depending on the field type:

**File-select triggered save** — Used for path fields (`ApkTool`, `apkSigner`, `keystore`). After the user confirms a file in the dialog, the path is written to `Config` immediately via `Config.set()`. No further save action is needed.

**Live-save via `listenerInputAndSave`** — Used for `textFieldAlias`, `textFieldAliasPassword`, and `textFieldKeystorePassword`. A `TextProperty` change listener calls `Config.set(key, value)` and schedules a background write via `TaskManager` on every keystroke.

The boolean `true` parameter in the password field calls indicates password masking behavior within `ViewUtils.listenerInputAndSave`.

```mermaid
flowchart LR
    subgraph "File Path Fields"
        FD["FileSelecter.showDialog()"] --> CS["Config.set(key, path)"]
    end
    subgraph "Text / Password Fields"
        TF["TextProperty change event"] --> LI["ViewUtils.listenerInputAndSave()"]
        LI --> CS2["Config.set(key, value)"]
        CS2 --> TM["TaskManager async write\nconfig.properties"]
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:55-100](), [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:131-139]()

---

### File Selection Actions

Each path field is populated exclusively through a file dialog; the `TextField` is set `editable="false"` in the FXML. `FileSelecter` handles the native OS file picker.

| Method | File Filters | Config Key Written |
|---|---|---|
| `selectApkTool()` | `.jar` | `Config.kApkToolPath` |
| `selectApkSigner()` | `.bat`, `.sh` | `Config.kApkSignerPath` |
| `selectKeystore()` | `.keystore`, `.jks`, `*` | `Config.kKeystoreFilePath` |

Each method also reads the previously saved path using `Config.getDir(key)` and passes it to `FileSelecter.setInitDir()` so the dialog opens in the last-used directory.

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:55-100]()

---

### Framework Installation

`selectFramework()` opens a file dialog accepting `.jar` and `.apk` files. If a file is selected, it dispatches an async install job via `TaskManager`. A guard flag `isInstallFrameworking` prevents concurrent installs.

```mermaid
flowchart TD
    BT["btnInstallFramework clicked\nselectFramework()"]
    BT --> GD{"isInstallFrameworking?"}
    GD -- "yes" --> RET["return (no-op)"]
    GD -- "no" --> FD["FileSelecter.showDialog()\nfilter: jar, apk, *"]
    FD --> CF["Config.set(kFrameworkFilePath, path)"]
    CF --> BL["btnInstallFramework.setText('Installing...')"]
    BL --> TM["TaskManager.get().queue(background)"]
    TM --> IF["ApkToolPlus.installFramework(\n  AppManager.getApkTool(), file)"]
    IF --> FG["isInstallFrameworking = false"]
    FG --> TT["Global.toast('Install Finish')"]
    TT --> UI["runOnUiThread:\nbtnInstallFramework.setText('Install Framework')"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:106-129]()

---

### Keystore Info Display

`showKeystoreList()` runs a `keytool -list -v` command against the configured keystore and shows the full output in the read-only `textArea`. This executes at startup during `initData()` if both `keystorePath` and `keystorePassword` are non-empty.

The password stored in `Config` is Base64-encoded; `showKeystoreList()` decodes it using `Base64Utils.decode()` before constructing the command string:

```
keytool -list -v -keystore <keystorePath> -storepass <decodedPassword>
```

The resulting standard output from `CmdUtils.execAndGetOutput()` is set directly on `textArea`.

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/ApkToolSettingsActivity.java:167-194]()

---

## AboutSettingsActivity

`AboutSettingsActivity` is the controller for `settings_about.fxml`. It contains two hyperlink actions only.

[app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java:1-38]()

| Action Method | Calls | URL |
|---|---|---|
| `actionBlog()` | `AppManager.browser(Config.BLOG_URL)` | `https://cyrus-studio.github.io/blog` |
| `actionGithub()` | `AppManager.browser(Config.GITHUB_URL)` | `https://github.com/CYRUS-STUDIO` |

`AppManager.browser()` opens the URL in the system's default browser.

Sources: [app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java:26-35](), [app/src/com/linchaolong/apktoolplus/Config.java:83-84]()

---

## Config Keys Summary

All settings values are stored in `config.properties` via the `Config` class. The constants below map the UI fields to their persisted keys:

| `Config` Constant | Property Key | Used By |
|---|---|---|
| `Config.kApkToolPath` | `"keyApkToolPath"` | `selectApkTool()`, `AppManager.getApkTool()` |
| `Config.kApkSignerPath` | `"keyApkSignerPath"` | `selectApkSigner()`, APK V2 signing |
| `Config.kKeystoreFilePath` | `"keystoreFilePath"` | `selectKeystore()`, signing operations |
| `Config.kKeystoreAlias` | `"alias"` | Live-save text field |
| `Config.kAliasPassword` | `"aliasPassword"` | Live-save password field |
| `Config.kKeystorePassword` | `"keystorePassword"` | Live-save password field, `showKeystoreList()` |
| `Config.kFrameworkFilePath` | `"frameworkFilePath"` | `selectFramework()` |

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:67-75]()

---

# Page: APK Protection (JiaGu)

# APK Protection (JiaGu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java](app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java)
- [app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip](app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip)
- [lib.JiaGu/project.properties](lib.JiaGu/project.properties)
- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java)
- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java)
- [lib.Utils/libs/dx.jar](lib.Utils/libs/dx.jar)
- [lib.Utils/libs/json-simple-1.1.jar](lib.Utils/libs/json-simple-1.1.jar)

</details>



This page covers the purpose, structure, and integration of the `lib.JiaGu` module — the APK protection ("加固", jiāgù) subsystem of ApkToolPlus. It describes what protection goals the module pursues, how `jiagu.zip` is structured and produced, and how the module is wired into the main application.

For a detailed treatment of the runtime DEX decryption and ClassLoader-replacement logic, see [DEX Encryption and Dynamic Loading](#6.1). For the Ant build task that produces the `jiagu.zip` artifact, see [JiaGu Build and Update Pipeline](#6.2).

---

## Purpose

`lib.JiaGu` implements client-side APK hardening. Its stated goals are:

- **DEX encryption** — the protected application's original DEX file is encrypted and stored; it is decrypted at runtime rather than read directly by the Android class loader.
- **Anti-reverse engineering** — by withholding a plain-text DEX file, static analysis tools (dex2jar, jadx, etc.) cannot directly decompile the application.
- **Secondary-packaging prevention** — the native decryption key is embedded in a `.so` library, making repacking without the correct native binary non-functional.

The module is an Android library project (`lib.JiaGu/project.properties`) targeting `android-24`, and its compiled + obfuscated output is distributed as a zip archive (`jiagu.zip`) embedded inside the main `ApkToolPlus.jar`.

---

## Module Relationships

**Module Dependency Diagram**

```mermaid
graph TD
    app["app\n(main module)"]
    builder["app.Builder\n(Ant build module)"]
    libJiaGu["lib.JiaGu\n(Android library)"]
    jiaguZip["jiagu.zip\n(archive artifact)"]

    libJiaGu -->|"compiled + proguarded\nby UpdateJiaGuTask"| jiaguZip
    jiaguZip -->|"embedded in\napp resources"| app
    builder -->|"produces"| jiaguZip
    app -->|"reads at runtime"| jiaguZip
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:1-120](), [lib.JiaGu/project.properties:1-18]()

---

## Contents of `jiagu.zip`

`jiagu.zip` is created by `UpdateJiaGuTask.updateJiaGuZip()` and contains exactly two top-level entries:

| Entry | Description |
|---|---|
| `smali/` | Smali source converted from the proguard-obfuscated `jiagu_proguard.jar` |
| `libs/` | Native `.so` files for supported ABIs (e.g. `armeabi`, `armeabi-v7a`, `x86`) |

The smali directory holds the protection bootstrap code that will be merged into a target APK during the protection process. The native `.so` files provide the `ApkToolPlus.decrypt()` JNI method used by `DexProtector`.

**jiagu.zip Internal Structure**

```mermaid
graph TD
    root["jiagu.zip"]
    smali["smali/\n(from jiagu_proguard.jar)"]
    libs["libs/"]
    armeabi["armeabi/\n*.so"]
    armeabiv7a["armeabi-v7a/\n*.so"]
    x86["x86/\n*.so"]

    root --> smali
    root --> libs
    libs --> armeabi
    libs --> armeabiv7a
    libs --> x86
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:82-115]()

---

## Key Source Files

| File | Class | Role |
|---|---|---|
| `lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java` | `DexProtector` | Runtime DEX decryption and ClassLoader injection |
| `lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java` | `IOUtils` | Stream close helper |
| `app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java` | `UpdateJiaGuTask` | Ant task: compiles lib.JiaGu → produces jiagu.zip |

The `DynamicDexClassLoder` class (referenced in `DexProtector` at [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:151-158]()) is also part of `lib.JiaGu` and provides in-memory DEX loading.

---

## Runtime Protection Flow

At runtime inside a protected APK, the protection bootstrap (injected as smali) instantiates `DexProtector` and uses it to decrypt and load the original DEX.

**Runtime DEX Protection Sequence**

```mermaid
sequenceDiagram
    participant App as "Protected App (boot)"
    participant DP as "DexProtector"
    participant AT as "android.app.ActivityThread"
    participant LA as "android.app.LoadedApk"
    participant N as "ApkToolPlus.decrypt() (native)"
    participant CL as "DexClassLoader /\nDynamicDexClassLoder"

    App->>DP: "new DexProtector(context)"
    DP->>AT: "reflect: currentActivityThread()"
    DP->>AT: "reflect: mPackages field"
    DP->>LA: "obtain LoadedApk WeakReference"

    App->>DP: "loadEncryptDex(inputStream)"
    DP->>N: "ApkToolPlus.decrypt(encryptedBytes)"
    N-->>DP: "plaintext DEX bytes"
    DP->>CL: "new DexClassLoader(decryptedFile, ...)"
    DP->>LA: "reflect: set mClassLoader = newClassLoader"
    CL-->>App: "ClassLoader active for app classes"
```

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:29-115]()

---

## Build and Distribution Pipeline

The `UpdateJiaGuTask` Ant task (`app.Builder` module) is responsible for producing `jiagu.zip` from the `lib.JiaGu` source. Its `execute()` method delegates to `updateJiaGuZip()`.

**UpdateJiaGuTask Build Pipeline**

```mermaid
flowchart TD
    A["lib.JiaGu project\n(source)"]
    B["ant compile\n(via build.xml)"]
    C["bin/jiagu_proguard.jar\n(proguard-obfuscated)"]
    D["ApkToolPlus.jar2smali()\n→ bin/smali/"]
    E["libs/ directories\n(filter: *.so files only)"]
    F["ZipUtils.zip(\nsmali + libs\n→ jiagu.zip)"]
    G["outFileList[0]\n(primary jiagu.zip)"]
    H["outFileList[1..n]\n(distribution copies)"]

    A --> B --> C --> D
    A --> E
    D --> F
    E --> F
    F --> G
    G -->|"FileHelper.copyFile()"| H
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:50-118]()

The `outFileList` is configured by the Ant build script. The first entry is the canonical output path; any additional entries receive copies for distribution (e.g., embedded into the `app` module resources directory).

The constant `JiaGu.JIAGU_ZIP` (referenced via `UpdateJiaGuTask.JIAGU_ZIP` at [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:20]()) defines the archive file name shared between the build task and the runtime loader.

---

## Integration into the Main App

The main `app` module reads `jiagu.zip` at runtime via the `JiaGu` class (package `com.linchaolong.apktoolplus.core.jiagu`). This class exposes the protection functionality to the UI and to `PackageTool`. During a protect operation, the contents of `jiagu.zip` — the smali bootstrap code and native libraries — are merged into the target APK's decompiled directory before recompilation.

This means the JiaGu system operates in two distinct phases:

| Phase | Location | Action |
|---|---|---|
| **Build time** | `app.Builder` / `UpdateJiaGuTask` | Compile lib.JiaGu → jiagu.zip |
| **Tool runtime** | `app` / `JiaGu` core class | Extract jiagu.zip → inject into target APK |
| **Protected APK runtime** | Inside the target device | `DexProtector` decrypts and loads original DEX |

For the detailed mechanics of each phase, see [DEX Encryption and Dynamic Loading](#6.1) and [JiaGu Build and Update Pipeline](#6.2).

---

# Page: DEX Encryption and Dynamic Loading

# DEX Encryption and Dynamic Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java)
- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java)

</details>



This page documents the runtime DEX protection mechanism inside the `lib.JiaGu` module, specifically the `DexProtector` class and its supporting utility `IOUtils`. The scope covers how an encrypted DEX is decrypted at runtime and how the application's `ClassLoader` is replaced so the decrypted classes are available to the running app.

For the build-time pipeline that produces the encrypted DEX and packages it into `jiagu.zip`, see [JiaGu Build and Update Pipeline](#6.2). For a general overview of the JiaGu module's purpose and structure, see [APK Protection (JiaGu)](#6).

---

## System Overview

At runtime, the protected APK's `Application` subclass calls into `DexProtector` to:

1. Locate the encrypted DEX asset.
2. Decrypt it using a native call.
3. Load it with a new `ClassLoader`.
4. Replace the system's `ClassLoader` reference so the app continues normally with the real classes available.

**Two loading strategies** are provided, differing in where the decrypted bytes live during loading:

| Strategy | Method | Decrypted bytes location | ClassLoader type |
|---|---|---|---|
| Temp-file | `loadEncryptDex()` | Written to `apktoolplus_dex/` private dir | `DexClassLoader` |
| In-memory | `loadEncryptDexMemory()` | Kept in a `byte[]` | `DynamicDexClassLoder` |

---

## Class and Responsibility Map

**Class diagram: DexProtector and collaborators**

```mermaid
classDiagram
    class DexProtector {
        -Context context
        -Class loadedApkClass
        -WeakReference loadedApkRef
        +DexProtector(Context ctx)
        +getAppClassLoader() ClassLoader
        -setAppClassLoader(ClassLoader) bool
        +loadEncryptDex(InputStream) ClassLoader
        +loadEncryptDexMemory(InputStream) ClassLoader
        +loadEncryptDexMemory(byte[]) ClassLoader
        +createEncryptDexLoader(InputStream, String, ClassLoader) ClassLoader
        +decryptDex(InputStream, File) bool
        +decryptDex(File, File) bool
        -deleteDir(File)
        -copyFile(File, File)
    }

    class DynamicDexClassLoder {
        +DynamicDexClassLoder(Context, byte[], String, ClassLoader, String, String)
    }

    class DexClassLoader {
        +DexClassLoader(String, String, String, ClassLoader)
    }

    class ApkToolPlus {
        +decrypt(byte[]) byte[]
    }

    class IOUtils {
        +close(Closeable)
    }

    DexProtector --> DynamicDexClassLoder : "creates (in-memory path)"
    DexProtector --> DexClassLoader : "creates (temp-file path)"
    DexProtector --> ApkToolPlus : "calls native decrypt()"
    DexProtector --> IOUtils : "closes streams"
```

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:1-313](), [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java:1-23]()

---

## Initialization: Reflection-Based ClassLoader Access

The `DexProtector` constructor establishes access to the application's live `ClassLoader` by drilling into Android internals via reflection. It does **not** replace the `ClassLoader` during construction; it only captures the necessary field references.

**Sequence diagram: DexProtector constructor**

```mermaid
sequenceDiagram
    participant Caller as "Application.attachBaseContext()"
    participant DP as "DexProtector"
    participant AT as "ActivityThread (via reflection)"
    participant LP as "LoadedApk (via reflection)"

    Caller->>DP: "new DexProtector(ctx)"
    DP->>AT: "Class.forName(android.app.ActivityThread)"
    DP->>AT: "currentActivityThread()"
    AT-->>DP: "activityThread instance"
    DP->>AT: "getDeclaredField(mPackages)"
    AT-->>DP: "mPackages Map"
    DP->>LP: "mPackages.get(packageName)"
    LP-->>DP: "WeakReference<LoadedApk> loadedApkRef"
    DP->>LP: "Class.forName(android.app.LoadedApk)"
    LP-->>DP: "loadedApkClass stored"
```

The two stored references — `loadedApkRef` and `loadedApkClass` — are then used by `getAppClassLoader()` and `setAppClassLoader()` to read and write the `mClassLoader` field on the `LoadedApk` instance.

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:29-58]()

### `getAppClassLoader()` and `setAppClassLoader()`

Both methods access `loadedApkClass.getDeclaredField("mClassLoader")` with `setAccessible(true)`. `getAppClassLoader()` returns the current value; `setAppClassLoader(newClassLoader)` writes the replacement.

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:64-96]()

---

## Loading Strategy 1: Temp-File (`DexClassLoader`)

`loadEncryptDex(InputStream dexInput)` delegates to `createEncryptDexLoader()`, then calls `setAppClassLoader()` with the result.

**Flow diagram: temp-file loading path**

```mermaid
flowchart TD
    A["loadEncryptDex(InputStream)"]
    B["getAppClassLoader()"]
    C["createEncryptDexLoader(in, classes.dex, parent)"]
    D["decryptDex(in, decryptFile)\napktoolplus_dex/classes.dex"]
    E["ApkToolPlus.decrypt(dexBytes)\nnative call"]
    F["new DexClassLoader(decryptFile, odexDir, libPath, parent)"]
    G["deleteDir(decryptFile.parentFile)\napktoolplus_dex/ removed"]
    H["setAppClassLoader(dexClassLoader)"]
    I["return newClassLoader"]

    A --> B
    A --> C
    C --> D
    D --> E
    E --> D
    D --> F
    F --> G
    G --> H
    H --> I
```

Key directory paths used by `createEncryptDexLoader()`:

| Purpose | Path expression | Directory name |
|---|---|---|
| Optimized DEX output | `context.getDir("apktoolplus_odex", MODE_PRIVATE)` | `apktoolplus_odex` |
| Temporary decrypted DEX | `context.getDir("apktoolplus_dex", MODE_PRIVATE)` | `apktoolplus_dex` |
| Native libraries | `context.getApplicationInfo().nativeLibraryDir` | system-assigned |

After `DexClassLoader` is created from the decrypted file on disk, the entire `apktoolplus_dex/` directory is **deleted** by `deleteDir()` to minimize exposure of the plaintext DEX.

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:104-115](), [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:176-209](), [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:211-216]()

---

## Loading Strategy 2: In-Memory (`DynamicDexClassLoder`)

`loadEncryptDexMemory(InputStream)` reads the entire encrypted stream into a `ByteArrayOutputStream`, then calls `loadEncryptDexMemory(byte[])`. The byte-array overload creates a `DynamicDexClassLoder` directly — no temp file is written.

```mermaid
flowchart TD
    A["loadEncryptDexMemory(InputStream in)"]
    B["read in -> ByteArrayOutputStream\nusing 5 MB chunks"]
    C["loadEncryptDexMemory(byte[] dexBytes)"]
    D["getAppClassLoader()"]
    E["new DynamicDexClassLoder(context, dexBytes, null, appClassLoader,\ngetPackageResourcePath(), getDir(.dex, MODE_PRIVATE))"]
    F["setAppClassLoader(newClassLoader)"]
    G["return DynamicDexClassLoder"]

    A --> B --> C
    C --> D
    C --> E
    E --> F
    F --> G
```

`DynamicDexClassLoder` receives the raw `byte[]` directly, bypassing any filesystem write of the decrypted payload. The `.dex` private directory passed as `odexDir` is used for the internal optimization step performed by the Dalvik/ART runtime itself.

Note: `IOUtils.close(in)` is called in the `finally` block of the `InputStream` overload to ensure the stream is closed regardless of errors.

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:123-166]()

---

## DEX Decryption: `decryptDex()`

`decryptDex()` is a `static` method with two overloads:

| Overload | Signature |
|---|---|
| From stream | `decryptDex(InputStream in, File outFile)` |
| From file | `decryptDex(File encryptFile, File outFile)` |

The file overload simply opens a `FileInputStream` and calls the stream overload.

The stream overload's logic:

1. Read all bytes from `in` into a `ByteArrayOutputStream`.
2. Call **`ApkToolPlus.decrypt(dexBytes)`** — this is a `native` method. The actual decryption algorithm lives in native code (a bundled `.so` library); no Java-side algorithm is present.
3. Write the returned plaintext bytes to `outFile` via `FileOutputStream`.
4. Close both `in` and `out` via `IOUtils.close()` in a `finally` block.

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:248-311]()

---

## `IOUtils.close()`

`IOUtils` contains a single public method that safely closes any `Closeable`, swallowing `IOException` and null-checking the argument.

```
IOUtils.close(Closeable c)
  if c == null → return
  c.close() → catch IOException, print stack trace
```

It is called in `DexProtector` at every point where an `InputStream` or `FileOutputStream` must be released:
- After reading encrypted bytes in `decryptDex()` [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:285-286]()
- After reading the stream in `loadEncryptDexMemory(InputStream)` [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:136]()

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java:1-23]()

---

## Complete Runtime Data Flow

**End-to-end flow diagram: encrypted DEX to live ClassLoader**

```mermaid
flowchart LR
    subgraph Assets ["APK Assets"]
        enc["encrypted classes.dex"]
    end

    subgraph DexProtector ["DexProtector"]
        read["read InputStream"]
        decrypt["ApkToolPlus.decrypt()\nnative .so"]
        strategy{"loading\nstrategy"}
        tempfile["write to apktoolplus_dex/\ncreate DexClassLoader\ndelete temp dir"]
        inmem["pass byte[] to\nDynamicDexClassLoder"]
        replace["setAppClassLoader()\n→ LoadedApk.mClassLoader"]
    end

    subgraph Android ["Android Runtime"]
        AT["ActivityThread.mPackages"]
        LA["LoadedApk.mClassLoader"]
        app["App class resolution"]
    end

    enc --> read --> decrypt --> strategy
    strategy -->|"loadEncryptDex"| tempfile --> replace
    strategy -->|"loadEncryptDexMemory"| inmem --> replace
    replace --> LA
    AT --> LA --> app
```

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:1-313]()

---

## Constants and Sizing

| Constant | Value | Purpose |
|---|---|---|
| `BUFF_SIZE` | `1024 * 1024 * 5` (5 MB) | Read buffer size for stream reads |
| `TAG` | `"ApkProtect"` | Android `Log` tag |

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:22-23]()

---

# Page: JiaGu Build and Update Pipeline

# JiaGu Build and Update Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java](app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java)
- [app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip](app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip)

</details>



## Purpose and Scope

This page documents the `UpdateJiaGuTask` Ant task in the `app.Builder` module. Its sole responsibility is to compile the `lib.JiaGu` protection library, convert it to smali, collect native `.so` libraries, and package everything into a `jiagu.zip` artifact that the main `app` module can consume at runtime.

For details on how the runtime side uses `jiagu.zip` (DEX decryption, ClassLoader replacement, dynamic loading), see [DEX Encryption and Dynamic Loading](#6.1). For an overview of the JiaGu module and its role in the broader application, see [APK Protection (JiaGu)](#6).

---

## Module Placement

`UpdateJiaGuTask` lives in the `app.Builder` module — a dedicated build-tooling module separate from the main `app` module. It is not part of the distributed application; it is only run by developers to regenerate `jiagu.zip` when `lib.JiaGu` source changes.

**Pipeline at a glance:**

```mermaid
flowchart LR
    libJiaGu["lib.JiaGu\n(Java/native source)"]
    builder["app.Builder\nUpdateJiaGuTask.execute()"]
    jiaguZip["jiagu.zip\n(smali + .so files)"]
    appModule["app/src/com/linchaolong/\napktoolplus/core/jiagu/jiagu.zip"]

    libJiaGu --> builder
    builder --> jiaguZip
    jiaguZip --> appModule
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:1-120]()

---

## Key Class: `UpdateJiaGuTask`

| Member | Type | Purpose |
|---|---|---|
| `JIAGU_ZIP` | `static final String` | Archive filename constant, sourced from `JiaGu.JIAGU_ZIP` |
| `projectDir` | `File` | Root directory of the `lib.JiaGu` Ant project |
| `outFileList` | `List<File>` | One or more output paths where `jiagu.zip` will be written/copied |
| `setProjectDir(File)` | method | Ant setter for the `projectDir` attribute |
| `addOutFile(File)` | method | Ant adder for nested `<outFile>` elements |
| `execute()` | method (override) | Ant entry point; delegates to `updateJiaGuZip()` |
| `updateJiaGuZip()` | method | Main pipeline implementation |

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:18-43]()

---

## Build Pipeline: `updateJiaGuZip()`

The pipeline runs in five sequential phases:

```mermaid
flowchart TD
    P1["Phase 1: Compile lib.JiaGu\nant compile -f build.xml"]
    P2["Phase 2: Convert JAR to Smali\nApkToolPlus.jar2smali(jiagu_proguard.jar, bin/smali)"]
    P3["Phase 3: Collect Native Libs\ncopy .so dirs from libs/ to bin/libs/"]
    P4["Phase 4: Zip Artifact\nZipUtils.zip([smali, libs], jiagu.zip)"]
    P5["Phase 5: Distribute\ncopy jiagu.zip to additional outFileList entries"]

    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:50-118]()

### Phase 1 — Compile lib.JiaGu

`updateJiaGuZip()` locates `build.xml` inside `projectDir` and invokes the `compile` Ant target via a shell command. The command is OS-aware:

- **Windows:** `ant.bat compile -f <path>/build.xml`
- **Other:** `ant compile -f <path>/build.xml`

After compilation, the method checks that `bin/` exists and is non-empty. If not, it logs an error and aborts.

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:55-73]()

### Phase 2 — Convert JAR to Smali

The compiled output is expected at `bin/jiagu_proguard.jar`. This JAR is converted to a smali directory at `bin/smali` using `ApkToolPlus.jar2smali()`. Any existing `bin/smali` directory is deleted first with `FileHelper.delete(smali)`.

`ApkToolPlus.jar2smali()` performs a two-step conversion internally: JAR → DEX (via `dx`), then DEX → smali (via `baksmali`). See [Format Conversion](#3.3) for details.

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:76-84]()

### Phase 3 — Collect Native Libraries

The task iterates over all subdirectories in the `libs/` folder of the `lib.JiaGu` project. A subdirectory is copied to `bin/libs/` only if it contains at least one file with a `.so` suffix. This effectively filters to ABI directories (e.g., `armeabi`, `armeabi-v7a`, `x86`) and skips any non-native directories.

```mermaid
flowchart TD
    libsDir["projectDir/libs/"]
    forEachDir["for each subdirectory"]
    hasSo{"contains .so file?"}
    copyDir["FileHelper.copy(dir, bin/libs/)"]
    skip["skip"]

    libsDir --> forEachDir
    forEachDir --> hasSo
    hasSo -- "yes" --> copyDir
    hasSo -- "no" --> skip
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:87-101]()

### Phase 4 — Zip Artifact

`ZipUtils.zip()` is called with both `bin/smali` and `bin/libs` as inputs. The output is written to `outFileList.get(0)` — the primary output path. Any pre-existing file at that path is deleted first.

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:103-107]()

### Phase 5 — Distribute

For each additional entry in `outFileList` (index 1 and beyond), the task checks that the target's parent directory exists, then copies the primary `jiagu.zip` there using `FileHelper.copyFile()`. This is how the generated artifact is placed into `app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip` for inclusion in the distributed application.

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:109-115]()

---

## jiagu.zip Archive Contents

The resulting archive has a fixed internal structure. At runtime, `JiaGu` unpacks this zip and uses its contents to inject protection into a target APK.

```
jiagu.zip
├── smali/
│   └── com/linchaolong/apktoolplus/jiagu/
│       ├── ProxyApplication.smali
│       └── utils/
│           ├── a.smali
│           ├── b.smali
│           ├── c.smali
│           └── ApkToolPlus.smali
└── libs/
    ├── armeabi/
    │   └── libapktoolplus_jiagu.so
    ├── armeabi-v7a/
    │   └── libapktoolplus_jiagu.so
    └── x86/
        └── libapktoolplus_jiagu.so
```

| Path in zip | Origin | Role |
|---|---|---|
| `smali/com/.../ProxyApplication.smali` | `jiagu_proguard.jar` → smali | Proxy `Application` class injected into target APK |
| `smali/com/.../utils/a.smali` | `jiagu_proguard.jar` → smali | Utility class (obfuscated) |
| `smali/com/.../utils/b.smali` | `jiagu_proguard.jar` → smali | Utility class (obfuscated) |
| `smali/com/.../utils/c.smali` | `jiagu_proguard.jar` → smali | Utility class (obfuscated) |
| `smali/com/.../utils/ApkToolPlus.smali` | `jiagu_proguard.jar` → smali | Native bridge; wraps `ApkToolPlus.decrypt()` |
| `libs/armeabi/libapktoolplus_jiagu.so` | `lib.JiaGu/libs/armeabi/` | Native DEX decryption implementation |
| `libs/armeabi-v7a/libapktoolplus_jiagu.so` | `lib.JiaGu/libs/armeabi-v7a/` | Native DEX decryption implementation |
| `libs/x86/libapktoolplus_jiagu.so` | `lib.JiaGu/libs/x86/` | Native DEX decryption implementation |

Sources: [app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip:1-98]()

---

## Code Entity Map

This diagram maps the natural-language description of each pipeline step to the specific code entities that implement it.

```mermaid
flowchart TD
    subgraph "UpdateJiaGuTask"
        execute["execute()"]
        updateJiaGuZip["updateJiaGuZip()"]
        execute --> updateJiaGuZip
    end

    subgraph "Phase 1: Compile"
        OSUtils["OSUtils.isWindows()"]
        CmdUtils["CmdUtils.exec()"]
        updateJiaGuZip --> OSUtils
        updateJiaGuZip --> CmdUtils
    end

    subgraph "Phase 2: JAR to Smali"
        FileHelperDelete["FileHelper.delete(smali)"]
        jar2smali["ApkToolPlus.jar2smali(jarProguardFile, smali)"]
        updateJiaGuZip --> FileHelperDelete
        updateJiaGuZip --> jar2smali
    end

    subgraph "Phase 3: Native Libs"
        isSuffix["FileHelper.isSuffix(subFile, so)"]
        copyDir["FileHelper.copy(file, libs)"]
        updateJiaGuZip --> isSuffix
        isSuffix --> copyDir
    end

    subgraph "Phase 4: Zip"
        ZipUtils["ZipUtils.zip([smali, libs], jiaguZip)"]
        updateJiaGuZip --> ZipUtils
    end

    subgraph "Phase 5: Distribute"
        FileHelperCopyFile["FileHelper.copyFile(jiaguZip, outFile)"]
        updateJiaGuZip --> FileHelperCopyFile
    end
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:50-118]()

---

## Error Handling

The task uses early-return guards rather than exceptions. Each phase checks a precondition and logs an error then returns if it fails.

| Check | Location | Error message |
|---|---|---|
| `build.xml` exists in `projectDir` | Before Ant compile | `"build.xml is not exists!!!"` |
| `bin/` exists and is non-empty after compile | After Ant compile | `"project is build failure!!!"` |
| `bin/jiagu_proguard.jar` exists | Before jar2smali | `"jar file is not exists : <path>"` |

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:57-79]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java](app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java)
- [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java](app/src/com/linchaolong/apktoolplus/utils/FileWalker.java)
- [app/src/com/linchaolong/apktoolplus/utils/Logger.java](app/src/com/linchaolong/apktoolplus/utils/Logger.java)
- [lib.Utils/libs/guava-22.0.jar](lib.Utils/libs/guava-22.0.jar)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java)

</details>



This page provides an overview of the shared utility classes available across the ApkToolPlus codebase. It covers where each utility lives, what category of functionality it provides, and which parts of the system use it most heavily.

Detailed API-level documentation for each utility class is in the child pages:
- For file I/O helpers, see [File Utilities](#7.1)
- For string, YAML, and logging helpers, see [String, YAML, and Logging Utilities](#7.2)

For context on how these utilities fit into the larger system, see [Overview](#1) and [Project Modules and Build Artifact](#1.1).

---

## Module Locations

Utility classes are spread across two modules. `lib.Utils` is a shared library module that other modules depend on. The `app` module contains additional utilities that are only used within the main application.

**Utility class to source file mapping:**

| Class | Module | Package | File |
|---|---|---|---|
| `FileHelper` | `lib.Utils` | `com.linchaolong.apktoolplus.utils` | `lib.Utils/src/.../utils/FileHelper.java` |
| `StringUtils` | `lib.Utils` | `com.linchaolong.apktoolplus.utils` | `lib.Utils/src/.../utils/StringUtils.java` |
| `FileWalker` | `app` | `com.linchaolong.apktoolplus.utils` | `app/src/.../utils/FileWalker.java` |
| `Logger` | `app` | `com.linchaolong.apktoolplus.utils` | `app/src/.../utils/Logger.java` |
| `ApkToolYml` | `app` | `com.linchaolong.apktoolplus.core` | `app/src/.../core/ApkToolYml.java` |

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:1-17](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-3](), [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-5](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-8](), [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-9]()

---

## Utility Class Overview

**Module dependency diagram — utilities in context:**

```mermaid
graph TD
    subgraph "lib.Utils module"
        FH["FileHelper\n(file copy, delete, move,\ntraversal, path creation)"]
        SU["StringUtils\n(isEmpty, isEquals,\nisEqualsIgnoreCase)"]
        FH_iface["FileHelper.FileHandler\n(functional interface)"]
        FH --> FH_iface
    end

    subgraph "app module — utils package"
        FW["FileWalker\n(abstract walk / handle)"]
        LOG["Logger\n(print → stdout,\nerror → stderr)"]
    end

    subgraph "app module — core package"
        AYml["ApkToolYml\n(read/write apktool.yml,\nsetTargetVersion, save)"]
    end

    subgraph "app module — consumers"
        PT["PackageTool"]
        MC["ManifestCombiner"]
        RM["ResMerger"]
        ACT["UI Activity classes"]
        APK["ApkToolPlus"]
    end

    PT --> FH
    PT --> SU
    PT --> AYml
    RM --> FH
    MC --> SU
    APK --> FH
    APK --> LOG
    ACT --> LOG
    ACT --> FH
    ACT --> SU
    PT --> FW
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:1-312](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17](), [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-25](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26](), [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-46]()

---

## Functional Summary

**What each utility class does at a glance:**

| Class | Primary Responsibility | Key Methods / Members |
|---|---|---|
| `FileHelper` | File and directory I/O operations | `copyDir`, `copyFile`, `copy`, `delete`, `move`, `cleanDirectory`, `exists`, `makePath`, `getNoSuffixName`, `isSuffix`, `listAllFiles`, `showInExplorer`, `recusive` |
| `FileHelper.FileHandler` | Callback interface for `recusive()` traversal | `boolean handle(File)` |
| `StringUtils` | Null-safe string predicates | `isEmpty`, `isEquals`, `isEqualsIgnoreCase` |
| `FileWalker` | Abstract recursive directory walker | `walk(String)`, abstract `handle(File)` |
| `Logger` | Console output routing | `print(...)` → `System.out`, `error(...)` → `System.err`, `TAG = "ApkToolPlus"` |
| `ApkToolYml` | Read and modify `apktool.yml` | `setTargetVersion(String)`, `save()` |

---

## Key Design Patterns

**`FileHelper.recusive` and `FileHandler`**

`FileHelper` implements recursive file traversal using the `FileHandler` functional interface. Callers pass a lambda or anonymous class; returning `true` from `handle()` continues recursion into subdirectories, returning `false` stops it.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:93-108]()

`listAllFiles()` is a built-in use of this pattern that collects every file and directory under a root:

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:263-270]()

**`FileWalker` abstract class**

`FileWalker` provides an alternative traversal strategy as an abstract class. Subclasses implement `handle(File)`. Unlike `FileHelper.recusive`, the walk always descends into all subdirectories — there is no early-stop mechanism.

[app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:5-25]()

**`FileHelper` dependency on other utilities**

`FileHelper.showInExplorer()` internally uses `StringUtils.isEmpty()` to guard against null/blank paths and `OSUtils.isWindows()` + `CmdUtils.exec()` to issue OS-specific shell commands.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:286-296]()

**`ApkToolYml` — line-based YAML editing**

`ApkToolYml` does not parse YAML structurally. It reads all lines from `apktool.yml` via Apache Commons IO's `FileUtils.readLines()`, locates the `targetSdkVersion` line by index during construction, and replaces it on `setTargetVersion()`. `save()` writes all lines back with `FileUtils.writeLines()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:15-44]()

---

## Usage Across the Codebase

**Call flow diagram — utility usage in the PackageTool pipeline:**

```mermaid
sequenceDiagram
    participant PT as "PackageTool.build()"
    participant FH as "FileHelper"
    participant SU as "StringUtils"
    participant AYml as "ApkToolYml"
    participant LOG as "Logger"

    PT->>FH: "copyDir() — merge SDK resources"
    PT->>FH: "copyFile() — copy icons, extra files"
    PT->>SU: "isEmpty() — validate config fields"
    PT->>AYml: "setTargetVersion().save()"
    PT->>LOG: "print() — progress messages"
    PT->>FH: "delete() — clean up temp dirs"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:32-44](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:116-174](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:5-7](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:10-25]()

---

## Child Pages

| Page | Topic |
|---|---|
| [File Utilities (7.1)](#7.1) | `FileHelper`, `FileWalker`, `FileHandler` interface — full API reference |
| [String, YAML, and Logging Utilities (7.2)](#7.2) | `StringUtils`, `ApkToolYml`, `Logger` — full API reference |

---

# Page: File Utilities

# File Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java](app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java)
- [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java](app/src/com/linchaolong/apktoolplus/utils/FileWalker.java)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java)

</details>



This page covers the two file-related utility classes used across the ApkToolPlus codebase: `FileHelper` (in `lib.Utils`) and `FileWalker` (in the `app` module). These classes provide the foundational file I/O primitives used by the APK pipeline, resource merging, and other subsystems.

For string utilities and logging, see [String, YAML, and Logging Utilities](#7.2). For how these utilities are used in the SDK injection pipeline, see [SDK Integration Pipeline](#4).

---

## FileHelper

**Location:** [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java]()

`FileHelper` is a static-method utility class providing file/directory operations. It wraps Apache Commons IO (`org.apache.commons.io.FileUtils`) for most I/O operations and adds higher-level abstractions on top.

### Constants

| Constant | Value | Purpose |
|---|---|---|
| `TAG` | `"FileHelper"` | Log tag |
| `KB` | `1024` | 1 kilobyte |
| `MB` | `KB * 1024` | 1 megabyte |
| `GB` | `MB * 1024` | 1 gigabyte |

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:17-21]()

---

### Method Reference

#### Name Utilities

**`getNoSuffixName(File file)`** — Returns the filename without its extension. If no dot is found in the name, returns the full name unchanged.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:23-30]()

**`isSuffix(File file, String suffix)`** — Returns `true` if `file` exists and its extension (case-insensitive) matches the provided `suffix` string (supplied *without* the leading dot).

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:39-48]()

#### Path Creation

**`makePath(String path)`** — Creates the path on disk. If the path contains a `.` (heuristic for a file path), it creates the parent directory hierarchy. If it does not contain a dot, it is treated as a directory and created with `mkdir()`. Returns `false` if the path is malformed.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:56-85]()

#### Copy Operations

| Method | Behavior |
|---|---|
| `copyDir(File dir, File copy)` | Copies `dir` into `copy`, including the directory itself (`includeDir = true`). Delegates to `FileUtils.copyDirectoryToDirectory`. |
| `copyDir(File dir, File copy, boolean includeDir)` | When `includeDir` is `false`, copies only the *contents* of `dir` into `copy` using `FileUtils.copyDirectory`. |
| `copyFile(File file, File copy)` | Copies a single file. Delegates to `FileUtils.copyFile`. |
| `copy(File file, File copy)` | Dispatches to `copyFile` or `copyDir` based on `file.isFile()`. |

All copy methods return `true` if the destination exists after the operation, `false` on `IOException`.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:116-174]()

#### Delete and Clean

**`delete(File file)`** — Deletes a file or recursively deletes a directory. Uses `FileUtils.deleteDirectory` for directories.

**`cleanDirectory(File dir)`** — Deletes all contents of a directory without removing the directory itself. Delegates to `FileUtils.cleanDirectory`. Returns `false` if the target is a file or does not exist.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:182-215]()

#### Existence and Move

**`exists(File file)`** — Null-safe wrapper around `file.exists()`.

**`move(File file, File dest)`** — Moves a file or directory using `FileUtils.moveFile` / `FileUtils.moveDirectory`. Returns `false` if source does not exist or an `IOException` is thrown.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:224-255]()

#### File Listing

**`listAllFiles(File file)`** — Returns a flat `List<File>` of all files and subdirectories under `file`. Implemented by calling `recusive()` with a `FileHandler` that unconditionally returns `true` (walk everything) and accumulates every visited node.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:263-270]()

#### Explorer Integration

**`showInExplorer(File file)`** and **`showInExplorer(String path)`** — Opens the system file explorer at the given file's location. On Windows, calls `explorer.exe /select,<path>`; on Linux/macOS, calls `open <path>`. Uses `OSUtils.isWindows()` and `CmdUtils.exec()`.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:277-296]()

---

### The `FileHandler` Interface

`FileHandler` is a single-method interface (functional interface) nested inside `FileHelper`:

```
boolean handle(File file);
```

- When used with `recusive()`, returning `true` tells the traversal to recurse into the file's children (if it is a directory).
- Returning `false` stops descent into that branch.

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:304-311]()

---

### `recusive()` — Recursive Traversal

**`recusive(File file, FileHandler fileHandler)`** — Depth-first traversal of a file tree. For each node, `fileHandler.handle(file)` is called. If it returns `true` and the node is a directory, the method recurses into all children via `file.listFiles()`.

```mermaid
flowchart TD
    A["recusive(file, handler)"]
    B{"file null\nor not exists?"}
    C["return"]
    D["handler.handle(file)"]
    E{"returns true?"}
    F{"file.isDirectory()?"}
    G["for each child in file.listFiles()"]
    H["recusive(child, handler)"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D --> E
    E -- "no" --> C
    E -- "yes" --> F
    F -- "no" --> C
    F -- "yes" --> G
    G --> H
    H --> G
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:93-108]()

---

### FileHelper Method Map

```mermaid
graph TD
    subgraph "FileHelper (static methods)"
        GNS["getNoSuffixName()"]
        IS["isSuffix()"]
        MP["makePath()"]
        CD1["copyDir(dir, copy)"]
        CD2["copyDir(dir, copy, includeDir)"]
        CF["copyFile()"]
        CO["copy()"]
        DEL["delete()"]
        CLEAN["cleanDirectory()"]
        EX["exists()"]
        MV["move()"]
        LAF["listAllFiles()"]
        SIE1["showInExplorer(File)"]
        SIE2["showInExplorer(String)"]
        REC["recusive()"]
        FH["FileHandler (interface)"]
    end

    subgraph "Apache Commons IO"
        FCU["FileUtils.copyDirectoryToDirectory"]
        FCD["FileUtils.copyDirectory"]
        FCF["FileUtils.copyFile"]
        FDD["FileUtils.deleteDirectory"]
        FCC["FileUtils.cleanDirectory"]
        FMD["FileUtils.moveDirectory"]
        FMF["FileUtils.moveFile"]
    end

    subgraph "OS / Process"
        OSU["OSUtils.isWindows()"]
        CMDU["CmdUtils.exec()"]
    end

    CD1 --> FCU
    CD2 --> FCD
    CD2 --> FCU
    CF --> FCF
    CO --> CF
    CO --> CD1
    DEL --> FDD
    CLEAN --> FCC
    MV --> FMD
    MV --> FMF
    LAF --> REC
    REC --> FH
    SIE1 --> SIE2
    SIE2 --> OSU
    SIE2 --> CMDU
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:1-312]()

---

## FileWalker

**Location:** [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java]()

`FileWalker` is an abstract class providing a simpler, unconditional depth-first traversal. Unlike `FileHelper.recusive()`, the `handle()` return value does not control recursion — every node in the tree is always visited.

### Structure

```mermaid
classDiagram
    class FileWalker {
        +walk(path String) void
        +handle(file File) void*
    }
```

- **`walk(String path)`** — Takes a root path string, lists its children, and recursively calls `walk()` on subdirectories before calling `handle()` on each entry (post-order for directories, immediate for files).
- **`handle(File file)`** — Abstract method. Implementors define what to do with each visited `File`.

### Traversal Order

`walk()` visits directories recursively first, then calls `handle()` on the directory itself, meaning subdirectory contents are processed before the parent directory node is handled. Files are handled immediately on encounter.

```mermaid
flowchart TD
    A["walk(path)"]
    B["root = new File(path)"]
    C["list = root.listFiles()"]
    D{"list is null?"}
    E["return"]
    F["for each f in list"]
    G{"f.isDirectory()"}
    H["walk(f.getAbsolutePath())"]
    I["handle(f)"]
    J["handle(f)"]

    A --> B --> C --> D
    D -- "yes" --> E
    D -- "no" --> F
    F --> G
    G -- "yes" --> H --> I
    G -- "no" --> J
    I --> F
    J --> F
```

Sources: [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-25]()

---

## FileHelper vs FileWalker

| Feature | `FileHelper.recusive()` + `FileHandler` | `FileWalker` |
|---|---|---|
| **Location** | `lib.Utils` module | `app` module |
| **Traversal control** | `handle()` return value gates recursion | Always recurses unconditionally |
| **Traversal order** | Pre-order (handle before children) | Post-order for directories |
| **Usage pattern** | Functional (lambda-compatible interface) | Subclass and override `handle()` |
| **Used by** | `listAllFiles()`, `ResMerger`, pipeline utilities | `app` module internals |

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:93-108](), [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-25]()

---

# Page: String, YAML, and Logging Utilities

# String, YAML, and Logging Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java](app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java)
- [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java](app/src/com/linchaolong/apktoolplus/utils/FileWalker.java)
- [app/src/com/linchaolong/apktoolplus/utils/Logger.java](app/src/com/linchaolong/apktoolplus/utils/Logger.java)
- [lib.Utils/libs/guava-22.0.jar](lib.Utils/libs/guava-22.0.jar)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java)

</details>



This page documents three small utility classes used across the `app` and `lib.Utils` modules: `StringUtils`, `ApkToolYml`, and `Logger`. These are low-level helpers with no dependencies on each other. For file system utilities (`FileHelper`, `FileWalker`) in the same module, see page [7.1](#7.1).

---

## Overview

The three utilities cover distinct concerns:

| Class | Module | File | Concern |
|---|---|---|---|
| `StringUtils` | `lib.Utils` | [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17]() | Null-safe string predicates |
| `ApkToolYml` | `app` | [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-46]() | Read/modify/write `apktool.yml` |
| `Logger` | `app` | [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26]() | Structured stdout/stderr output |

**Module-level dependency overview:**

```mermaid
graph TD
    A["app module"]
    B["lib.Utils module"]
    C["StringUtils\n(lib.Utils/src/.../utils/StringUtils.java)"]
    D["ApkToolYml\n(app/src/.../core/ApkToolYml.java)"]
    E["Logger\n(app/src/.../utils/Logger.java)"]
    F["org.apache.commons.io.FileUtils\n(commons-io-2.4.jar)"]

    A --> B
    B --> C
    A --> D
    A --> E
    D --> F
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17](), [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-46](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26]()

---

## StringUtils

`StringUtils` is a single static utility class in the `lib.Utils` module. It provides three null-safe string comparison methods, avoiding `NullPointerException`s that would occur with direct `String` method calls on potentially-null inputs.

### Methods

| Method | Signature | Returns `true` when |
|---|---|---|
| `isEmpty` | `isEmpty(String str)` | `str` is `null` or blank (after `trim()`) |
| `isEquals` | `isEquals(String str, String other)` | `str` is non-null and `str.equals(other)` |
| `isEqualsIgnoreCase` | `isEqualsIgnoreCase(String str, String other)` | `str` is non-null and `str.equalsIgnoreCase(other)` |

All three methods are `public static`, so no instantiation is required.

**Key implementation detail:** `isEmpty` trims the string before checking length ([lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:5-7]()), so a string containing only spaces is treated as empty. `isEquals` and `isEqualsIgnoreCase` guard against a null `str` but do _not_ guard against a null `other` — if `other` is null, `String.equals(null)` returns `false`, which is the expected behavior.

```mermaid
flowchart LR
    input["str (String, possibly null)"]
    isEmpty["isEmpty(str)\nstr == null || str.trim().length() == 0"]
    isEquals["isEquals(str, other)\nstr != null && str.equals(other)"]
    isEqualsIgnoreCase["isEqualsIgnoreCase(str, other)\nstr != null && str.equalsIgnoreCase(other)"]
    bool["boolean"]

    input --> isEmpty --> bool
    input --> isEquals --> bool
    input --> isEqualsIgnoreCase --> bool
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17]()

---

## ApkToolYml

`ApkToolYml` handles reading, modifying, and writing back the `apktool.yml` file that `apktool` generates when decompiling an APK. This YAML file contains metadata about the decompiled APK, including the `targetSdkVersion`. The `PackageTool` pipeline uses `ApkToolYml` to set this value before recompilation (see page [4](#4)).

### Structure

```mermaid
classDiagram
    class ApkToolYml {
        -File file
        -List~String~ lines
        -int targetSdkVersionIndex
        +ApkToolYml(File file)
        +setTargetVersion(String targetVersion) ApkToolYml
        +save() void
    }
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:9-46]()

### Read–Modify–Write Flow

```mermaid
sequenceDiagram
    participant caller as "Caller (e.g. PackageTool)"
    participant yml as "ApkToolYml"
    participant fc as "FileUtils (commons-io)"
    participant disk as "apktool.yml on disk"

    caller->>yml: "new ApkToolYml(file)"
    yml->>fc: "FileUtils.readLines(file)"
    fc->>disk: "read all lines"
    disk-->>fc: "List<String> lines"
    fc-->>yml: "store lines, scan for targetSdkVersion index"

    caller->>yml: "setTargetVersion(targetVersion)"
    yml->>yml: "lines.remove(targetSdkVersionIndex)"
    yml->>yml: "lines.add(targetSdkVersionIndex, new line)"

    caller->>yml: "save()"
    yml->>fc: "FileUtils.writeLines(file, lines)"
    fc->>disk: "overwrite file"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:15-44]()

### Constructor

The constructor ([app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:15-30]()) does two things:

1. Reads all lines from the YAML file via `FileUtils.readLines(file)` from Apache Commons IO.
2. Scans the lines to find the index of the line containing `"targetSdkVersion"`. This index is stored in `targetSdkVersionIndex` and used by subsequent operations.

`IOException` during read is caught and printed to stderr via `e.printStackTrace()` — no re-throw occurs.

### `setTargetVersion`

[app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:32-36]()

Replaces the `targetSdkVersion` line in the in-memory `lines` list with a new line of the exact format:

```
  targetSdkVersion: '<targetVersion>'
```

The leading two spaces preserve the YAML indentation that `apktool` expects. Returns `this` for method chaining.

### `save`

[app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:38-43]()

Writes the in-memory `lines` list back to the original file using `FileUtils.writeLines(file, lines)`. Overwrites the file completely. `IOException` is caught and printed but not re-thrown.

---

## Logger

`Logger` is a minimal static logging facade in the `app` module. It routes messages to `System.out` (standard output) or `System.err` (standard error) depending on severity.

### Constants and Methods

| Symbol | Type | Value / Behavior |
|---|---|---|
| `TAG` | `static final String` | `"ApkToolPlus"` |
| `print(String msg)` | static | `System.out.println(msg)` |
| `print(String format, String... msg)` | static | `System.out.printf(format + "%n", msg)` |
| `error(String msg)` | static | `System.err.println(msg)` |
| `error(String format, String... msg)` | static | `System.err.printf(format + "%n", msg)` |

### Output Routing

```mermaid
flowchart LR
    caller["Caller"]
    print1["Logger.print(String msg)"]
    print2["Logger.print(String format, String... msg)"]
    error1["Logger.error(String msg)"]
    error2["Logger.error(String format, String... msg)"]
    stdout["System.out\n(stdout)"]
    stderr["System.err\n(stderr)"]

    caller --> print1 --> stdout
    caller --> print2 --> stdout
    caller --> error1 --> stderr
    caller --> error2 --> stderr
```

Sources: [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26]()

### Usage Notes

- `TAG` is declared but not automatically prepended by any of the methods. Callers include it in the format string manually if needed.
- The formatted variants use `%n` (platform line separator) appended to the caller-provided format string, matching standard Java printf conventions.
- There is no log level filtering, file output, or timestamp support — this class is purely a thin wrapper around `System.out`/`System.err`.

---

## Utility Interaction Map

This diagram shows which higher-level systems invoke each utility class, using the actual class names as they appear in the codebase.

```mermaid
graph TD
    PackageTool["PackageTool\n(app/src/.../core/PackageTool.java)"]
    ApkToolYml["ApkToolYml\n(app/src/.../core/ApkToolYml.java)"]
    ApkToolYmlFile["apktool.yml\n(decompiled APK output dir)"]
    FileUtils["org.apache.commons.io.FileUtils"]

    ManifestCombiner["ManifestCombiner\n(app/src/.../core/...)"]
    StringUtils["StringUtils\n(lib.Utils/src/.../utils/StringUtils.java)"]

    AppManager["AppManager\n(app/src/.../AppManager.java)"]
    Logger["Logger\n(app/src/.../utils/Logger.java)"]
    SystemOut["System.out / System.err"]

    PackageTool -->|"setTargetVersion().save()"| ApkToolYml
    ApkToolYml -->|"readLines / writeLines"| FileUtils
    ApkToolYml -->|"reads and writes"| ApkToolYmlFile

    ManifestCombiner -->|"null checks, equality"| StringUtils

    AppManager -->|"status messages"| Logger
    Logger -->|"routes to"| SystemOut
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-46](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26]()