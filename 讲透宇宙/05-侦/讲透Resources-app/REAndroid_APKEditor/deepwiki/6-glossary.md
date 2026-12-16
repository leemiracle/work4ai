<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/APKEditor · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libs/ARSCLib.jar](libs/ARSCLib.jar)
- [libs/smali.jar](libs/smali.jar)
- [src/main/java/com/reandroid/apkeditor/APKEditor.java](src/main/java/com/reandroid/apkeditor/APKEditor.java)
- [src/main/java/com/reandroid/apkeditor/Main.java](src/main/java/com/reandroid/apkeditor/Main.java)
- [src/main/java/com/reandroid/apkeditor/Util.java](src/main/java/com/reandroid/apkeditor/Util.java)
- [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java](src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java)
- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/merge/Merger.java](src/main/java/com/reandroid/apkeditor/merge/Merger.java)
- [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java](src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java)
- [src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java](src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java)
- [src/main/java/com/reandroid/apkeditor/protect/Protector.java](src/main/java/com/reandroid/apkeditor/protect/Protector.java)
- [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java](src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java)
- [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java](src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java](src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java](src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the APKEditor project. It serves as a technical reference for onboarding engineers to understand how Android-specific concepts are mapped to the internal class structures and logic.

## Core Concepts

### ARSCLib
The foundational library used by APKEditor for parsing and manipulating Android binary resource files (`.arsc`, binary XML, and APK structures). It is a separate dependency integrated into the project.
*   **Implementation**: `libs/ARSCLib.jar`
*   **Usage**: Cited in `README.md` [README.md:5-5]() and `Main.java` [src/main/java/com/reandroid/apkeditor/Main.java:25-25]().

### Smali / Baksmali
The process of assembling and disassembling Android DEX (Dalvik Executable) files. APKEditor supports two "engines" for this: an internal library and the industry-standard JesusFreke (JF) library.
*   **Internal Engine**: `com.reandroid.dex.model.DexFile` (from ARSCLib).
*   **JF Engine**: `org.jf.smali.Smali` [libs/smali.jar:29-30]().
*   **Orchestration**: `SmaliCompiler` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:37-37]() and `SmaliDecompiler`.

### Framework
A set of resources (usually `framework-res.apk`) required to decode resource IDs into human-readable names. Without a framework, many resource references appear only as hex integers (e.g., `0x01010000`).
*   **Implementation**: `OptionsWithFramework` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44-44]().
*   **Data Flow**: Loaded during the decompile process [README.md:49-51]().

---

## Domain Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ApkModule** | A logical representation of a single APK file, including its resources, manifest, and DEX files. | `com.reandroid.apk.ApkModule` |
| **ApkBundle** | A collection of `ApkModule` objects, typically used when handling Split APKs (XAPK, APKS). | `com.reandroid.apk.ApkBundle` |
| **Confuser** | A sub-system within the `protect` command designed to obfuscate or "break" standard decompilers. | `com.reandroid.apkeditor.protect` |
| **Resource ID** | A 32-bit integer (e.g., `0x7f010001`) identifying a resource. | `com.reandroid.arsc.model.ResourceEntry` |
| **Split JSON** | A mode where large resource tables are partitioned into multiple JSON files by type to save memory. | `DecompileOptions.splitJson` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:57-58]() |

---

## System Mapping Diagrams

### From Natural Language to Code Entities (Decompilation)
This diagram maps the user's request to decompile an APK to the specific classes and methods that handle the lifecycle of that request.

```mermaid
graph TD
    User["'decode -i app.apk'"] -- "Parsed by" --> CommandParser["CommandParser"]
    CommandParser -- "Instantiates" --> DecompileOptions["DecompileOptions"]
    DecompileOptions -- "newCommandExecutor()" --> Decompiler["Decompiler"]
    
    subgraph "Execution Logic"
        Decompiler -- "runCommand()" --> ApkModule["ApkModule.loadApkFile()"]
        ApkModule -- "Extracts" --> TableBlock["TableBlock (Resources)"]
        ApkModule -- "Extracts" --> AndroidManifestBlock["AndroidManifestBlock"]
    end

    subgraph "DEX Processing"
        Decompiler -- "Invokes" --> SmaliDecompiler["SmaliDecompiler"]
        SmaliDecompiler -- "If -dex-lib internal" --> DexDecoderImpl["DexDecoderImpl"]
    end
```
**Sources:** [src/main/java/com/reandroid/apkeditor/Main.java:107-123](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:121-123](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44-44]()

### Protection Sub-systems (Confusers)
The `protect` command uses various "Confusers" to manipulate the APK structure. This diagram maps the protection goals to the code entities responsible for them.

```mermaid
graph LR
    subgraph "Protection Goal"
        M["Hide Entry Points"]
        D["Obfuscate Folders"]
        F["Scramble Filenames"]
        T["Break Resource Table"]
        Z["Corrupt ZIP Headers"]
    end

    subgraph "Code Entity Space"
        M --> ManifestConfuser["ManifestConfuser"]
        D --> DirectoryConfuser["DirectoryConfuser"]
        F --> FileNameConfuser["FileNameConfuser"]
        T --> TableBlock["TableConfuser"]
        Z --> ProtectedFileWriter["ProtectedFileWriter"]
    end

    Protector["Protector.runCommand()"] --> ManifestConfuser
    Protector --> DirectoryConfuser
    Protector --> FileNameConfuser
    Protector --> TableBlock
    Protector -- "If confuse_zip=true" --> ProtectedFileWriter
```
**Sources:** [src/main/java/com/reandroid/apkeditor/protect/Protector.java:46-73](), [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:44-45]()

---

## Technical Definitions

### Resource Table (TableBlock)
The binary structure (`resources.arsc`) containing all value-based resources (strings, integers, colors) and references to file-based resources (layouts, drawables).
*   **File Pointer**: `com.reandroid.arsc.chunk.TableBlock`
*   **Key Function**: `refreshTable()` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:87-87]() ensures all ID references are consistent after modification.

### Manifest Sanitization
The process of removing split-specific attributes (like `splitTypes` or `requiredSplitTypes`) from an `AndroidManifest.xml` during a merge operation to turn a split APK into a standalone APK.
*   **Implementation**: `Merger.sanitizeManifest()` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:140-174]()
*   **Helper**: `AndroidManifestHelper` [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java:1-20]()

### DEX Versioning
Mapping Android API levels to the internal DEX binary version (e.g., API 24+ uses DEX 037/038).
*   **Logic**: `SmaliCompiler.apiToDexVersion(int api)` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:184-188]()

### ZIP Structure Confusion
A protection technique where the ZIP central directory or local headers are modified in a way that standard tools (like `unzip` or `7zip`) cannot parse them, but the Android OS can.
*   **Implementation**: `ProtectedFileWriter` [src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java:1-20]()
*   **Trigger**: `ProtectorOptions.confuse_zip` [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:45-45]()

---
**Sources:**
- [src/main/java/com/reandroid/apkeditor/Main.java:1-152]()
- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:1-172]()
- [src/main/java/com/reandroid/apkeditor/protect/Protector.java:1-75]()
- [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:1-136]()
- [src/main/java/com/reandroid/apkeditor/merge/Merger.java:1-176]()
- [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:1-188]()
- [README.md:1-150]()