<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 3 APK Processing · fetched 2026-11-16 -->

# APK Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)

</details>



This document provides an overview of Apktool's core APK processing pipeline, explaining how Android application packages (`.apk` files) are transformed bidirectionally through decode and build operations. This page focuses on the high-level architecture and workflow orchestration provided by the `ApkDecoder` and `ApkBuilder` classes.

For detailed information about the decoding process, see [APK Decoding](#3.1). For build process details, see [APK Building](#3.2). For configuration options that control processing behavior, see [Configuration System](#3.3).

## Purpose and Scope

APK Processing encompasses the complete lifecycle of transforming APK files:
- **Decoding**: Converting binary APK format into human-readable and editable source files.
- **Building**: Recompiling modified sources back into a functional APK.

The core processing layer coordinates multiple subsystems including DEX disassembly (baksmali), resource decoding, manifest extraction, and file management. All processing operations are parameterized through a `Config` object that flows through the entire pipeline.

## Core Processing Classes

### ApkDecoder

The `ApkDecoder` class orchestrates the complete APK decoding workflow. It manages parallel processing via a `BackgroundWorker`, error propagation, and coordinates specialized decoders for smali and resources.

**Class Structure:**
- Location: `brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java`
- Primary Method: `decode(Path outDir)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136]()
- Key Fields:
  - `mApkFile`: The input APK as an `ApkFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:61-61]()
  - `mConfig`: `Config` object controlling decode behavior [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:62-62]()
  - `mSmaliDecoder`: Specialized decoder for DEX files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:65-65]()
  - `mResDecoder`: `ResDecoder` instance for resources [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:66-66]()
  - `mWorker`: `BackgroundWorker` for parallel processing [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:67-67]()

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-76]()

### ApkBuilder

The `ApkBuilder` class orchestrates APK compilation and packaging. It coordinates source compilation, resource building via `AaptInvoker`, and final APK assembly.

**Class Structure:**
- Location: `brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java`
- Primary Method: `build(Path outFile)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()
- Key Fields:
  - `mApkDir`: The decoded APK directory [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:52-52]()
  - `mConfig`: `Config` object controlling build behavior [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:55-55]()
  - `mApkInfo`: `ApkInfo` metadata loaded from `apktool.yml` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:58-58]()
  - `mSmaliBuilder`: `SmaliBuilder` for DEX files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:59-59]()
  - `mAaptInvoker`: `AaptInvoker` for AAPT/AAPT2 execution [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:60-60]()

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-72]()

## Processing Pipeline Overview

Title: "System Workflow Diagram"
```mermaid
flowchart TB
    subgraph CLI["brut.apktool.Main"]
        Main["Main.java"]
        cmdDecode["cmdDecode"]
        cmdBuild["cmdBuild"]
    end
    
    subgraph Decode["brut.androlib.ApkDecoder"]
        DecEntry["decode"]
        DecSources["decodeSources"]
        DecResources["decodeResources"]
        DecManifest["decodeManifest"]
        DecCopy["copyRawFiles copyOriginalFiles copyUnknownFiles"]
        DecWrite["writeApkInfo"]
    end
    
    subgraph Build["brut.androlib.ApkBuilder"]
        BldEntry["build"]
        BldSources["buildSources"]
        BldResources["buildResources"]
        BldCopy["copyOriginalFiles"]
        BldPackage["buildApkFile"]
    end
    
    subgraph Support["Shared Infrastructure"]
        Config["brut.androlib.Config"]
        Worker["brut.util.BackgroundWorker"]
        ApkInfo["brut.androlib.meta.ApkInfo"]
    end
    
    Main --> cmdDecode
    Main --> cmdBuild
    cmdDecode --> DecEntry
    cmdBuild --> BldEntry
    
    DecEntry --> DecSources
    DecEntry --> DecResources
    DecEntry --> DecManifest
    DecSources --> DecCopy
    DecResources --> DecCopy
    DecManifest --> DecCopy
    DecCopy --> DecWrite
    
    BldEntry --> BldSources
    BldEntry --> BldResources
    BldSources --> BldCopy
    BldResources --> BldCopy
    BldCopy --> BldPackage
    
    Config -.-> DecEntry
    Config -.-> BldEntry
    Worker -.-> DecSources
    Worker -.-> BldSources
    DecWrite --> ApkInfo
    ApkInfo --> BldEntry
```

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:1-185](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()

## Decode Workflow

The decode operation transforms a binary APK into editable source files. The workflow executes three core decoding operations (Sources, Resources, Manifest) followed by file organization tasks.

Title: "Decode Sequence Diagram"
```mermaid
sequenceDiagram
    participant Main as Main
    participant Decoder as ApkDecoder
    participant SmaliDec as SmaliDecoder
    participant ResDec as ResDecoder
    participant FS as FileSystem
    
    Main->>Decoder: decode(outDir)
    activate Decoder
    
    Decoder->>Decoder: Files.exists/delete/create
    
    par Parallel/Sequential Decode Operations
        Decoder->>SmaliDec: decodeSources(outDir)
        SmaliDec-->>Decoder: smali/ directories
    and
        Decoder->>ResDec: decodeResources(outDir)
        ResDec-->>Decoder: res/ directory
    and
        Decoder->>ResDec: decodeManifest(outDir)
        ResDec-->>Decoder: AndroidManifest.xml
    end
    
    Decoder->>FS: copyOriginalFiles(outDir)
    Decoder->>FS: copyRawFiles(outDir)
    Decoder->>FS: copyUnknownFiles(outDir)
    Decoder->>FS: writeApkInfo(outDir)
    
    deactivate Decoder
    Decoder-->>Main: completion
```

**Key Methods:**
- `decodeSources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:138-153]() - Handles DEX file disassembly or raw copying.
- `decodeResources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:179-189]() - Processes resources or copies `resources.arsc` raw.
- `decodeManifest()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:191-201]() - Extracts and decodes manifest.
- `copyRawFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:227-241]() - Copies assets and raw resources.
- `copyOriginalFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:243-258]() - Preserves original signatures/certificates.
- `copyUnknownFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:260-277]() - Handles non-standard files.
- `writeApkInfo()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:279-320]() - Generates `apktool.yml` metadata via `ApkInfo`.

For detailed decode process documentation, see [APK Decoding](#3.1).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-320]()

## Build Workflow

The build operation recompiles source files into a functional APK. The workflow assembles compiled components and packages them with proper compression settings.

Title: "Build Sequence Diagram"
```mermaid
sequenceDiagram
    participant Main as Main
    participant Builder as ApkBuilder
    participant SmaliBldr as SmaliBuilder
    participant AaptInv as AaptInvoker
    participant Zip as ZipOutputStream
    
    Main->>Builder: build(outFile)
    activate Builder
    
    Builder->>Builder: ApkInfo.load(apktool.yml)
    Builder->>Builder: Files.createDirectories(build/apk)
    
    par Parallel/Sequential Build Operations
        Builder->>SmaliBldr: buildSources()
        SmaliBldr-->>Builder: classes.dex files
    and
        Builder->>AaptInv: buildResources()
        AaptInv-->>Builder: resources.arsc
    end
    
    Builder->>Builder: copyOriginalFiles()
    
    alt if !mConfig.isNoApk()
        Builder->>Zip: buildApkFile(outFile)
        Zip-->>Builder: final APK
    end
    
    deactivate Builder
    Builder-->>Main: completion
```

**Key Methods:**
- `buildSources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-151]() - Compiles smali directories or copies raw DEX.
- `buildResources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:182-205]() - Routes to resource compilation via `AaptInvoker`.
- `copyOriginalFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:319-341]() - Restores signatures if configured.
- `buildApkFile()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:343-380]() - Packages everything into final APK using `ZipUtils`.

For detailed build process documentation, see [APK Building](#3.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-380]()

## Configuration System

The `Config` class is a central configuration object that parameterizes all processing operations. It contains settings for both decode and build workflows and flows through the entire processing pipeline.

Title: "Configuration Component Relationship"
```mermaid
graph LR
    subgraph ConfigSpace["brut.androlib.Config"]
        C["Config"]
    end

    subgraph ProcessorSpace["Orchestration Layer"]
        AD["ApkDecoder"]
        AB["ApkBuilder"]
    end

    subgraph ToolSpace["Specialized Engines"]
        SD["SmaliDecoder"]
        RD["ResDecoder"]
        SB["SmaliBuilder"]
        AI["AaptInvoker"]
    end

    C -- "mDecodeSources" --> AD
    C -- "mDecodeResources" --> AD
    C -- "mJobs" --> AD
    C -- "mJobs" --> AB
    
    AD -- "mBaksmaliDebugMode" --> SD
    AD -- "Config" --> RD
    AB -- "minSdkVersion" --> SB
    AB -- "Config" --> AI
```

### Configuration Categories

| Category | Key Options | Reference |
|----------|-------------|-----------|
| Source Processing | `mDecodeSources`, `mBaksmaliDebugMode` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:39-40]() |
| Resource Processing | `mDecodeResources`, `mDecodeResolve`, `mKeepBrokenResources` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:41-44]() |
| Asset Processing | `mDecodeAssets` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:46-46]() |
| Build Options | `mNoApk`, `mNoCrunch`, `mCopyOriginal`, `mDebuggable`, `mNetSecConf` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:48-53]() |
| Common Options | `mJobs`, `mFrameworkDirectory`, `mFrameworkTag`, `mForced` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:31-35]() |

For detailed configuration documentation, see [Configuration System](#3.3).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-239]()

## Parallelization and Performance

Both `ApkDecoder` and `ApkBuilder` support multi-threaded processing for performance optimization using a `BackgroundWorker`.

### BackgroundWorker System

When `Config.getJobs() > 1`, processing operations create a `BackgroundWorker` to parallelize independent tasks like smali disassembly and assembly.

**Parallelizable Operations:**

| Operation | Method | Parallel Tasks |
|-----------|--------|----------------|
| DEX Disassembly | `decodeSourcesSmali()` | One job per DEX file [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:155-169]() |
| DEX Assembly | `buildSourcesSmali()` | One job per smali directory [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:153-167]() |

**Error Handling in Parallel Mode:**
Both classes use `AtomicReference<Exception> mFirstError` to capture the first error from any thread. After parallel work completes, the main thread checks `mFirstError.get()` and throws the captured exception [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:112-117]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-87](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-79]()

## CLI Integration

The `Main` class routes user commands to the appropriate processing operation:

**Command Routing:**
- `cmdDecode()` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]() - Parses decode options, creates `ApkDecoder`, invokes `decode()`.
- `cmdBuild()` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]() - Parses build options, creates `ApkBuilder`, invokes `build()`.

**Option Parsing:**
- Options defined as `Option` objects [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:51-185]().
- Apache Commons CLI parser processes arguments [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]()
- Parsed values populate the `Config` object [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]()

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:1-185](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-136](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()

---

