<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/APKEditor · page 3 APK Operations · fetched 2026-11-16 -->

# APK Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/com/reandroid/apkeditor/APKEditor.java](src/main/java/com/reandroid/apkeditor/APKEditor.java)
- [src/main/java/com/reandroid/apkeditor/Main.java](src/main/java/com/reandroid/apkeditor/Main.java)
- [src/main/java/com/reandroid/apkeditor/Util.java](src/main/java/com/reandroid/apkeditor/Util.java)
- [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java](src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



## Purpose and Scope

This document provides a high-level overview of the six primary operations available in APKEditor for analyzing, modifying, building, and protecting Android Package Kit (APK) files. APKEditor leverages the `ARSCLib` library to perform deep manipulation of binary resource files [README.md:3-5]().

The system is organized around a command-pattern architecture where each operation is handled by a specific executor and configuration options class [Main.java:36-46]().

For detailed technical specifications of each operation, refer to the child pages:
- [Decompiling APKs](#3.1) — Binary to readable format conversion.
- [Building APKs](#3.2) — Reassembling APKs from source.
- [Merging APKs](#3.3) — Combining split APKs (XAPK/APKM) into standalones.
- [Refactoring APKs](#3.4) — Renaming obfuscated resource identifiers.
- [Protecting APKs](#3.5) — Applying anti-decompilation techniques.
- [APK Information](#3.6) — Metadata and resource extraction.

## Command Execution Architecture

The entry point for all operations is `com.reandroid.apkeditor.Main` [Main.java:47](). It uses the `JCommand` library to parse arguments into an `Options` subclass, which then instantiates the corresponding `CommandExecutor` [Main.java:97-101](), [Main.java:136]().

### Command Mapping

| Command | Class | Description |
|:---|:---|:---|
| `d` | `DecompileOptions` | Decodes resources to JSON/XML/Raw/Sig [README.md:15](). |
| `b` | `BuildOptions` | Builds binary from JSON/XML/Raw [README.md:16](). |
| `m` | `MergerOptions` | Merges split APKs (XAPK, APKM, APKS) [README.md:17-18](). |
| `x` | `RefactorOptions` | Refactors obfuscated resource names [README.md:19](). |
| `p` | `ProtectorOptions` | Protects/Obfuscates resource files [README.md:20-21](). |
| `info` | `InfoOptions` | Prints APK metadata and resource info [README.md:22](). |

### Logical Flow: CLI to Execution

This diagram maps the natural language commands to the internal code entities responsible for their execution.

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["Command String (d, b, m, x, p, info)"]
    end

    subgraph "Logic Layer (com.reandroid.apkeditor)"
        Main["Main.java"]
        Parser["CommandParser"]
        Opt["Options Subclasses"]
        Exec["CommandExecutor / runCommand()"]
    end

    subgraph "Data Layer"
        AM["ApkModule (ARSCLib)"]
    end

    CMD --> Main
    Main --> Parser
    Parser --> Opt
    Opt -- "newCommandExecutor()" --> Exec
    Exec -- "Manipulates" --> AM
```
Sources: [Main.java:107-136](), [README.md:14-22]()

## Core Operations Overview

### 1. Decompile (decode)
The decompiler converts binary Android resources (like `resources.arsc` and compiled XML) into human-readable JSON or XML formats [README.md:33-35](). It also handles DEX disassembly using either an internal library or `JesusFreke/smali` [README.md:92-99]().
For details, see [Decompiling APKs](#3.1).

### 2. Build (build)
The builder performs the inverse of decompilation. It scans an input directory to determine the project type and reassembles the APK [strings.properties:29-35](). It supports signature restoration if a signature directory is provided [README.md:89]().
For details, see [Building APKs](#3.2).

### 3. Merge (merge)
The merger combines split APK files—common in App Bundles—into a single standalone APK [README.md:17-18](). It handles manifest sanitization and resource synchronization [MergerOptions.java:47-54]().
For details, see [Merging APKs](#3.3).

### 4. Refactor (refactor)
Refactoring is used to restore readability to APKs where resource names have been obfuscated (e.g., `a`, `b`, `c`). It can automatically generate names based on types or use a `public.xml` for mapping [README.md:19]().
For details, see [Refactoring APKs](#3.4).

### 5. Protect (protect)
The protector applies unique obfuscation techniques to resource files and the resource table to hinder reverse engineering [README.md:20-21](). It includes a `DexConfuser` for basic DEX-level protection [strings.properties:54]().
For details, see [Protecting APKs](#3.5).

### 6. APK Information (info)
The info command extracts metadata such as package name, versioning, permissions, and activities [strings.properties:63-92](). It can output data in Text, JSON, or XML formats [strings.properties:85]().
For details, see [APK Information](#3.6).

## Resource Manipulation Model

The following diagram associates the operation logic with the underlying data structures in `ARSCLib` used by `ApkModule`.

```mermaid
classDiagram
    class ApkModule {
        +getTableBlock()
        +getAndroidManifest()
        +getZipEntryMap()
    }
    class TableBlock {
        +listPackages()
        +refresh()
    }
    class PackageBlock {
        +listTypes()
        +getResource(int id)
    }
    class CommandExecutor {
        <<abstract>>
        +runCommand()
    }

    CommandExecutor ..> ApkModule : "operates on"
    ApkModule *-- TableBlock : "contains resources.arsc"
    TableBlock o-- PackageBlock : "contains packages"
    ApkModule ..> Util : "checks protection status"
```
Sources: [Util.java:104-112](), [README.md:5-6]()

## Common Utilities

Operations share several utility functions for file management and protection checks:
*   **File Handling**: `Util.ensureUniqueFile` prevents overwriting existing files by appending increments [Util.java:27-52]().
*   **Cleanup**: `Util.deleteDir` and `Util.deleteEmptyDirectories` handle recursive cleanup of output paths [Util.java:53-101]().
*   **Protection Check**: `Util.isProtected` identifies if an APK has been modified to prevent further editing (e.g., directory-based obfuscation in `AndroidManifest.xml`) [Util.java:104-112]().

Sources: [Util.java:25-114](), [Main.java:1-151]()

---

