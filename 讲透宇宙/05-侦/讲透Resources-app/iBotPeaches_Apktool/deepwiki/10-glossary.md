<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe](brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe)
- [brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml](brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml)

</details>



This glossary defines technical terms, domain-specific jargon, abbreviations, and internal architectural concepts used within the Apktool codebase. It serves as a reference for onboarding engineers to understand how Android-specific concepts map to Java implementation.

## Core Domain Terms

### APK (Android Package)
The standard package format for Android applications. In Apktool, an APK is typically wrapped or accessed via `ApkFile` or directory abstractions to handle its contents as either a ZIP archive or a flat directory on disk.
*   **Implementation**: `brut.androlib.ApkFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:68-75]().
*   **Decoding/Building**: Managed by `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-81]() and `ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:48-73]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-81](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:48-73]()

### ARSC (Android Resource Table)
The `resources.arsc` file found inside an APK. It contains the compiled binary resource table that maps resource IDs to values or file paths.
*   **Implementation**: `brut.androlib.res.table.ResTable`.
*   **Data Flow**: Parsed into a `ResTable` object during decoding using `BinaryResourceParser` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147]()

### Framework
A set of resources provided by the Android OS or device manufacturers (e.g., `framework-res.apk`). Apktool requires these to resolve resource IDs not defined within the app itself.
*   **Implementation**: `brut.androlib.res.Framework`.
*   **Management**: Framework files are installed and stored in platform-specific default directories managed via `Main` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:69-82]().

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:69-82]()

### Smali / Baksmali
The assembler and disassembler for the DEX format used by Dalvik/ART. Apktool integrates these to convert binary `.dex` files into human-readable `.smali` files and back.
*   **Implementation**: `brut.androlib.smali.SmaliDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-85]() and `SmaliBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:76-76]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-85](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:76-76]()

---

## Architectural Concepts

### BackgroundWorker
A concurrency utility used to parallelize CPU-intensive tasks like Smali disassembly/assembly. It manages a pool of threads based on the user-provided `jobs` configuration.
*   **Implementation**: `brut.util.BackgroundWorker`.
*   **Usage**: Initialized in `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:86-86]() and `ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78-78]() when `mConfig.getJobs() > 1`.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-87](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78-78]()

### Config
A configuration object that carries all user-defined parameters from the CLI (verbosity, framework paths, decoding flags) through the entire processing pipeline.
*   **Implementation**: `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

## Code Entity Mapping

### Action to Entity Mapping
This diagram bridges user-facing commands to the core classes that execute them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DecodeAnAPK"]
        B["InstallFramework"]
    end

    subgraph "CodeEntitySpace"
        A --> Main["Main.java"]
        Main --> Decoder["ApkDecoder.java"]
        Decoder --> SmaliDec["SmaliDecoder.java"]
        Decoder --> ResDec["ResDecoder.java"]

        B --> Main
        Main --> Frame["Framework.java"]
    end
```
Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-86]()

### Data Flow: Resource Parsing
This diagram tracks the transformation of the binary `resources.arsc` file into a structured `ResTable`.

```mermaid
flowchart LR
    subgraph "InputSpace"
        ARSC["resources.arsc"]
    end

    subgraph "ProcessingSpace"
        BRP["BinaryResourceParser.java"]
    end

    subgraph "ObjectSpace"
        RT["ResTable.java"]
        RP["ResPackage.java"]
    end

    ARSC --> BRP
    BRP --> RT
    RT --> RP
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:31-53]()

---

## Technical Abbreviations & Jargon

| Term | Full Name / Definition | Code Pointer |
| :--- | :--- | :--- |
| **AAPT / AAPT2** | Android Asset Packaging Tool. Used to compile and link resources. | `brut.androlib.res.AaptManager` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java]() |
| **DEX** | Dalvik Executable. The compiled code format for Android. | `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:137-152]() |
| **Config** | Container for execution options managed across CLI and library. | `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]() |

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:137-152](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

## Build System Terminology

### Version Suffixes and Configurations
*   **Config**: Central container for execution options managed via `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]().
*   **Version Management**: Tracks current apktool release strings and runtime configurations across CLI and library components [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41]().

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()