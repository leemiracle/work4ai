<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/APKEditor · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [src/main/java/com/reandroid/apkeditor/APKEditor.java](src/main/java/com/reandroid/apkeditor/APKEditor.java)
- [src/main/java/com/reandroid/apkeditor/Main.java](src/main/java/com/reandroid/apkeditor/Main.java)
- [src/main/java/com/reandroid/apkeditor/Options.java](src/main/java/com/reandroid/apkeditor/Options.java)
- [src/main/java/com/reandroid/apkeditor/Util.java](src/main/java/com/reandroid/apkeditor/Util.java)
- [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java](src/main/java/com/reandroid/apkeditor/utils/StringHelper.java)

</details>



This document outlines the core architecture of APKEditor, describing its key components and how they interact to provide APK manipulation capabilities. It covers the command-line interface, command processing flow, core libraries, and extensibility model.

## High-Level System Overview

APKEditor is designed with a clear command pattern architecture, where each major operation (decompile, build, merge, refactor, protect, info) is encapsulated in its own `CommandExecutor` implementation. The system is built upon the `ARSCLib` core library for Android resource manipulation and uses `smali` tools for Dalvik bytecode processing.

### System Components Diagram

The following diagram associates the natural language functional areas with the specific code entities that implement them.

```mermaid
graph TD
    subgraph "CLI Entry & Parsing"
        CLI["Main.java"]
        JCMD["JCommand.jar"]
        RS["ResourceStrings.java"]
    end

    subgraph "Command Logic"
        BaseOpt["Options.java"]
        Exec["CommandExecutor.java"]
    end

    subgraph "Core Engines"
        ARSC["ARSCLib.jar"]
        SMALI["smali.jar"]
    end

    CLI -->|uses| JCMD
    CLI -->|localizes via| RS
    CLI -->|dispatches to| BaseOpt
    BaseOpt -->|instantiates| Exec
    Exec -->|manipulates resources via| ARSC
    Exec -->|processes DEX via| SMALI
```

Sources: [src/main/java/com/reandroid/apkeditor/Main.java:35-52](), [build.gradle:23-31](), [src/main/java/com/reandroid/apkeditor/Options.java:56-63]()

## Command Processing Flow

When a user executes APKEditor from the command line, the program follows a systematic flow managed by `com.reandroid.apkeditor.Main`. It utilizes the `com.reandroid.jcommand.CommandParser` to map arguments to `Options` subclasses.

```mermaid
sequenceDiagram
    participant User
    participant Main as Main.java
    participant Parser as CommandParser
    participant Opt as Options subclass
    participant Exec as CommandExecutor
    
    User->>Main: java -jar APKEditor.jar <command>
    Main->>Parser: parse(this, args)
    Parser-->>Main: onOptionSelected(Object)
    Main->>Opt: validate()
    Main->>Opt: runCommand()
    Opt->>Exec: newCommandExecutor()
    Opt->>Exec: runCommand()
    Exec-->>User: Console Output/Files
```

Sources: [src/main/java/com/reandroid/apkeditor/Main.java:56-150](), [src/main/java/com/reandroid/apkeditor/Options.java:52-60]()

## Core Architecture Components

### Command Line Interface

The entry point `Main.java` uses `@MainCommand` to define the primary operations: `DecompileOptions`, `BuildOptions`, `MergerOptions`, `RefactorOptions`, `ProtectorOptions`, and `InfoOptions` [src/main/java/com/reandroid/apkeditor/Main.java:36-46](). It handles global flags like `-h`/`-help` and `-v`/`-version` [src/main/java/com/reandroid/apkeditor/Main.java:75-96]().

### Options System

The `Options` class is the base for all command configurations. It defines common parameters like `inputFile`, `outputFile`, and `force` [src/main/java/com/reandroid/apkeditor/Options.java:31-36](). 

Key responsibilities include:
*   **Validation**: `validateInput` and `validateOutput` ensure files exist or can be created [src/main/java/com/reandroid/apkeditor/Options.java:74-119]().
*   **Execution**: The `runCommand()` method triggers the `CommandExecutor` [src/main/java/com/reandroid/apkeditor/Options.java:56-60]().
*   **Help Generation**: Uses `SubCommandHelpBuilder` to format CLI help [src/main/java/com/reandroid/apkeditor/Options.java:46-51]().

For details, see [Command System](#2.2).

### Core Libraries

APKEditor relies on three internal/external JARs located in the `libs/` directory:
1.  **ARSCLib.jar**: Handles the heavy lifting of `ApkModule` management, resource table (`TableBlock`) manipulation, and manifest editing [build.gradle:25]().
2.  **smali.jar**: Provides the infrastructure for `SmaliCompiler` and `SmaliDecompiler` [build.gradle:28]().
3.  **JCommand.jar**: A specialized library for annotation-based CLI parsing [build.gradle:31]().

For details, see [Core Libraries](#2.1).

## Utility and Helper Systems

The codebase includes several utility layers to handle common tasks:
*   **File Manipulation**: `Util.java` provides recursive directory deletion and unique file name generation [src/main/java/com/reandroid/apkeditor/Util.java:27-101]().
*   **String Formatting**: `StringHelper.java` manages complex console table alignment and wrapping [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java:46-170]().
*   **Metadata**: `APKEditor.java` tracks application versioning and repository information [src/main/java/com/reandroid/apkeditor/APKEditor.java:24-69]().

For details, see [Utilities and Logging](#2.3).

## Data Flow: From Input to Output

The system treats APKs as an `ApkModule`. The flow typically involves loading a ZIP/APK, modifying its internal structures (like `ZipEntryMap`), and writing it back to disk.

```mermaid
graph LR
    Input["File/Directory"] -->|Options.inputFile| Load["ApkModule.load()"]
    Load -->|Modifies| Transform["CommandExecutor Logic"]
    Transform -->|Options.outputFile| Save["ApkModule.writeApk()"]
    
    subgraph "Transformation Examples"
        direction TB
        T1["Refactor Names"]
        T2["Merge Splits"]
        T3["Confuse Resources"]
    end
```

Sources: [src/main/java/com/reandroid/apkeditor/Options.java:101-137](), [src/main/java/com/reandroid/apkeditor/Util.java:104-112]()

## Child Pages
*   [Core Libraries](#2.1) — Detail the core libraries: ARSCLib, smali.jar, JCommand, and Commons.
*   [Command System](#2.2) — Structure of commands, parsing, and execution patterns.
*   [Utilities and Logging](#2.3) — Shared utility classes and logging infrastructure.

---

