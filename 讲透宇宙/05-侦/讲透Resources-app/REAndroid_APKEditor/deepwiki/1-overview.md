<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/APKEditor · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/com/reandroid/apkeditor/APKEditor.java](src/main/java/com/reandroid/apkeditor/APKEditor.java)
- [src/main/java/com/reandroid/apkeditor/Main.java](src/main/java/com/reandroid/apkeditor/Main.java)
- [src/main/java/com/reandroid/apkeditor/Util.java](src/main/java/com/reandroid/apkeditor/Util.java)
- [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java](src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java)

</details>



APKEditor is a comprehensive command-line tool designed for the manipulation of Android APK resources. Built upon the [ARSCLib](https://github.com/REAndroid/ARSCLib) framework, it provides a unified interface for complex operations such as decompiling resources to human-readable formats, rebuilding binary APKs, merging split APK sets (APKS, XAPK, APKM), and applying advanced resource obfuscation or refactoring.

For technical details about the internal architecture, see [Architecture](#2).

## Key Features and Functionality

APKEditor operates through a sub-command system defined in `Main.java` [src/main/java/com/reandroid/apkeditor/Main.java:36-46](). It supports six primary operations:

| Command | Alias | Description |
|---------|-------|-------------|
| `decode` | `d` | Decodes binary resources to readable JSON, XML, or raw files [README.md:15-15](). |
| `build` | `b` | Recompiles an APK from decoded JSON, XML, or raw source directories [README.md:16-16](). |
| `merge` | `m` | Merges split APKs (XAPK, APKM, APKS) into a single standalone APK [README.md:17-18](). |
| `refactor` | `x` | Refactors obfuscated resource names into readable identifiers [README.md:19-19](). |
| `protect` | `p` | Applies unique obfuscation techniques to protect APK resources [README.md:20-21](). |
| `info` | - | Prints comprehensive metadata and resource information from an APK [README.md:22-22](). |

Sources: [src/main/java/com/reandroid/apkeditor/Main.java:36-46](), [README.md:14-22]()

## System Architecture Overview

The system bridges high-level user commands to low-level byte manipulation via a structured command pattern.

**High-Level Component Map**
```mermaid
graph TD
    User(["User Input"]) -- "args[]" --> Main["Main.main()"]
    Main -- "parse()" --> JCommand["JCommand.jar (CommandParser)"]
    
    subgraph "Command Entity Space"
        JCommand -- "instantiates" --> Options["Options (Base Class)"]
        Options -.-> DecompileOptions["DecompileOptions"]
        Options -.-> BuildOptions["BuildOptions"]
        Options -.-> MergerOptions["MergerOptions"]
        Options -.-> RefactorOptions["RefactorOptions"]
        Options -.-> ProtectorOptions["ProtectorOptions"]
        Options -.-> InfoOptions["InfoOptions"]
    end

    Options -- "newCommandExecutor()" --> Executor["CommandExecutor (Interface)"]
    
    subgraph "Logic Entity Space"
        Executor -.-> Decompiler["Decompiler"]
        Executor -.-> Builder["Builder"]
        Executor -.-> Merger["Merger"]
        Executor -.-> Refactor["Refactor"]
        Executor -.-> Protector["Protector"]
        Executor -.-> Info["Info"]
    end

    Decompiler & Builder & Merger & Refactor & Protector & Info -- "manipulates" --> ARSCLib["ARSCLib.jar (ApkModule)"]
    Decompiler & Builder -- "dex ops" --> SmaliLib["smali.jar (SmaliDecompiler/Compiler)"]
```

Sources: [src/main/java/com/reandroid/apkeditor/Main.java:36-46](), [src/main/java/com/reandroid/apkeditor/Main.java:107-109](), [build.gradle:23-32]()

## Command Execution Flow

The `Main` class serves as the entry point, utilizing `JCommand` for annotation-based argument parsing.

**Sequence of Execution**
```mermaid
sequenceDiagram
    participant U as User
    participant M as Main.java
    participant O as Options (e.g., MergerOptions)
    participant E as Executor (e.g., Merger)
    participant A as ARSCLib (ApkModule)

    U->>M: java -jar APKEditor.jar <cmd> [args]
    M->>M: execute(args)
    M->>O: validate()
    Note over O: Checks input/output paths
    M->>O: runCommand()
    O->>E: newCommandExecutor()
    E->>A: load(File)
    Note over E,A: Resource/Dex Processing
    E->>A: save(File)
    E-->>M: return
    M->>U: System.exit(code)
```

The `run(String[] args)` method in `Main.java` handles the lifecycle of a command, from parsing to validation and finally execution [src/main/java/com/reandroid/apkeditor/Main.java:103-150]().

Sources: [src/main/java/com/reandroid/apkeditor/Main.java:56-59](), [src/main/java/com/reandroid/apkeditor/Main.java:136-137](), [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java:64-66]()

## Integration with External Libraries

APKEditor relies on three core internal/external libraries managed via `build.gradle` [build.gradle:23-32]():

1.  **ARSCLib.jar**: The primary engine for parsing and editing `resources.arsc` and binary XML files [build.gradle:25-25]().
2.  **smali.jar**: A custom build of the smali/baksmali library used for DEX assembly and disassembly [build.gradle:28-28]().
3.  **JCommand.jar**: A lightweight library for mapping CLI arguments to Java class fields using annotations [build.gradle:31-31]().

Sources: [build.gradle:23-32](), [src/main/java/com/reandroid/apkeditor/APKEditor.java:26-28]()

## Versioning and Metadata

The application tracks its versioning through a properties file located at `/apkeditor.properties` [src/main/java/com/reandroid/apkeditor/APKEditor.java:67-67](). This versioning is injected during the build process [build.gradle:34-38](). Users can query the version of both APKEditor and the underlying ARSCLib using the `-v` flag [src/main/java/com/reandroid/apkeditor/Main.java:90-96]().

Sources: [build.gradle:4-5](), [src/main/java/com/reandroid/apkeditor/APKEditor.java:38-40](), [src/main/java/com/reandroid/apkeditor/Main.java:90-96]()

---

### Further Reading
*   [Getting Started](#1.1) — Installation and basic usage.
*   [Contributing Guidelines](#1.2) — How to help improve APKEditor.

---

