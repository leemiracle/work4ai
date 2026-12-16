# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)
- [src/main/resources/apkeditor.properties](src/main/resources/apkeditor.properties)

</details>



APKEditor is a technical tool designed for the manipulation, decompilation, and reconstruction of Android binary resource files. It provides a command-line interface (CLI) to handle complex operations such as merging split APKs, refactoring resource names, and protecting resources against reverse engineering.

## Installation and Requirements

APKEditor is a Java-based application. To run or build it, ensure your environment meets the following requirements:

*   **Java Runtime Environment (JRE):** Version 8 or higher [build.gradle:7-10]().
*   **Java Development Kit (JDK):** Required if you intend to build the project from source.

### Building from Source
The project uses Gradle as its build system. To create a "fat JAR" (an executable JAR containing all necessary dependencies), follow these steps:

1.  **Clone the repository** to your local machine.
2.  **Navigate to the root directory** where `build.gradle` is located.
3.  **Run the Gradle build task**:
    *   **Windows:** `gradlew.bat fatJar`
    *   **Linux/macOS:** `./gradlew fatJar`

The build process is configured in `build.gradle` to exclude test classes and bundle dependencies from the `libs/` directory, specifically `ARSCLib.jar`, `smali.jar`, and `JCommand.jar` [build.gradle:23-32, 43-46](). The resulting JAR will have its `Main-Class` attribute set to `com.reandroid.apkeditor.Main` [build.gradle:50-54]().

### Build Process Data Flow

The following diagram illustrates the build pipeline from source to the executable artifact.

**Build Pipeline Diagram**
```mermaid
graph TD
    subgraph "Source Code"
        SRC["Java Source Files"]
        RES["apkeditor.properties"]
    end

    subgraph "Dependencies (libs/)"
        ARSC["ARSCLib.jar"]
        SMALI["smali.jar"]
        JCMD["JCommand.jar"]
    end

    subgraph "Gradle Build Task: fatJar"
        PRO["processResources"]
        COMP["compileJava"]
        JAR["Jar Task"]
    end

    SRC --> COMP
    RES --> PRO
    PRO --> JAR
    COMP --> JAR
    ARSC --> JAR
    SMALI --> JAR
    JCMD --> JAR

    JAR --> OUT["APKEditor-1.4.8.jar"]

    style OUT stroke-width:4px
```
**Sources:** [build.gradle:23-57](), [src/main/resources/apkeditor.properties:1-5]()

---

## Command Line Usage

Once built, you can run APKEditor using the `java -jar` command. The entry point for all operations is the `Main` class.

### Basic Syntax
```bash
java -jar APKEditor.jar <command> [options]
```

### Supported Commands
APKEditor utilizes a command-pattern architecture where each sub-command is mapped to a specific executor class.

| Command | Purpose |
| :--- | :--- |
| `d` / `decode` | Decompile an APK into a directory of resources and Smali code. |
| `b` / `build` | Rebuild an APK from a previously decompiled directory. |
| `m` / `merge` | Merge split APKs (XAPK, APKS, APKM) into a single standalone APK. |
| `r` / `refactor` | Rename obfuscated resources to readable names based on types. |
| `p` / `protect` | Apply confusion techniques to protect resources from decompilers. |
| `i` / `info` | Print detailed information about an APK's resources and manifest. |

---

## Usage Examples

### 1. Decoding an APK
To decompile an APK into a readable project structure:
```bash
java -jar APKEditor.jar decode -i original.apk -o output_dir
```
By default, this will extract resources into XML format and disassemble DEX files into Smali.

### 2. Building an APK
To compile the modified resources back into a signed/unsigned APK:
```bash
java -jar APKEditor.jar build -i output_dir -o modified.apk
```

### 3. Merging Split APKs
Split APKs (often distributed as `.apks` or `.xapk`) can be merged into a single file:
```bash
java -jar APKEditor.jar merge -i split_bundle_directory -o merged.apk
```

### 4. Refactoring Resources
This command is useful for reversing obfuscation by renaming resource entries (e.g., `res/drawable/a.xml` to `res/drawable/icon.xml` based on the resource table):
```bash
java -jar APKEditor.jar refactor -i original.apk -o refactored.apk
```

### 5. Protecting Resources
Applies various confusion techniques to make the APK harder to analyze:
```bash
java -jar APKEditor.jar protect -i input.apk -o protected.apk
```

---

## Execution Logic and Architecture

When a command is executed, the `Main` class delegates the arguments to the `JCommand` library, which parses the options and invokes the corresponding command executor.

**Command Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Main["com.reandroid.apkeditor.Main"]
    participant JCmd["JCommand Library"]
    participant Executor["Command Executor (e.g., Decompiler)"]

    User->>Main: java -jar APKEditor.jar <cmd> <args>
    Main->>JCmd: Parse args
    JCmd-->>Main: Return Options Object
    Main->>Executor: execute(Options)
    Executor->>Executor: Run operation (Decode/Build/etc.)
    Executor-->>User: Output File/Directory
```
**Sources:** [build.gradle:52-53](), [build.gradle:31-31]()

### Application Metadata
The application identifies itself using properties defined in `apkeditor.properties`, which are expanded during the `processResources` Gradle task [build.gradle:34-38]().

| Property | Value |
| :--- | :--- |
| `app.name` | APKEditor [src/main/resources/apkeditor.properties:1]() |
| `app.version` | 1.4.8 (Current) [build.gradle:5](), [src/main/resources/apkeditor.properties:2]() |
| `app.repo` | https://github.com/REAndroid/APKEditor [src/main/resources/apkeditor.properties:3]() |

**Sources:** [build.gradle:1-57](), [src/main/resources/apkeditor.properties:1-5]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/gradle_build.yml](.github/workflows/gradle_build.yml)
- [.github/workflows/gradle_build_beta.yml](.github/workflows/gradle_build_beta.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



This document outlines the process and standards for contributing to the APKEditor project. APKEditor is an open-source tool for manipulating Android APK files, including functionality for decompiling, building, merging, refactoring, and protecting APK packages.

## Code of Conduct

We as members, contributors, and leaders pledge to make participation in our community a harassment-free experience for everyone, regardless of age, body size, visible or invisible disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation [CODE_OF_CONDUCT.md:3-10]().

### Our Standards
Examples of behavior that contributes to a positive environment include:
* Demonstrating empathy and kindness toward others [CODE_OF_CONDUCT.md:20-20]().
* Being respectful of differing opinions and experiences [CODE_OF_CONDUCT.md:21-21]().
* Giving and gracefully accepting constructive feedback [CODE_OF_CONDUCT.md:22-22]().
* Focusing on what is best for the overall community [CODE_OF_CONDUCT.md:25-26]().

Unacceptable behavior includes sexualized language, trolling, personal or political attacks, and public or private harassment [CODE_OF_CONDUCT.md:28-37]().

Sources: [CODE_OF_CONDUCT.md:1-128]()

## Issue Reporting

Before creating a new issue, please ensure it does not already exist in the issue tracker. Blank issues are disabled; you must use the provided templates [.github/ISSUE_TEMPLATE/config.yml:1-1]().

### Bug Reports
When filing a bug report, use the standard template and include:
1. **Description**: A clear and concise description of the bug [.github/ISSUE_TEMPLATE/bug_report.md:10-11]().
2. **Reproduction Steps**: Version used, operating system, and the specific command executed [.github/ISSUE_TEMPLATE/bug_report.md:13-17]().
3. **Logs**: Relevant log or stacktrace output [.github/ISSUE_TEMPLATE/bug_report.md:19-21]().
4. **Sample APK**: If possible, attach or share the APK file used when the error occurred [.github/ISSUE_TEMPLATE/bug_report.md:22-24]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-27](), [.github/ISSUE_TEMPLATE/config.yml:1-2]()

## Pull Request Process

The project uses GitHub Actions to validate contributions. Every push or pull request to the `master` branch triggers automated builds [.github/workflows/gradle_build.yml:3-7]().

### CI Pipeline
The CI environment uses Ubuntu with JDK 8 (Temurin distribution) [.github/workflows/gradle_build.yml:15-23]().

| Workflow | Trigger | Task | Artifact |
| :--- | :--- | :--- | :--- |
| **Build Jar** | push/PR to master | `./gradlew fatJar` | `build/libs` [.github/workflows/gradle_build.yml:26-30]() |
| **Build Beta Jar** | push/PR to master | `./gradlew betaJar` | `build/libs` [.github/workflows/gradle_build_beta.yml:26-30]() |

### Submission Guidelines
1. **Fork and Branch**: Create a feature branch from `master`.
2. **Code Standards**: Ensure your code follows the existing style and includes the Apache 2.0 license header.
3. **PR Template**: Use the provided PR template when opening your request [.github/pull_request_template.md:1-1]().
4. **Validation**: Ensure the Gradle `fatJar` task passes locally before submission.

Sources: [.github/workflows/gradle_build.yml:1-31](), [.github/workflows/gradle_build_beta.yml:1-31](), [.github/pull_request_template.md:1-1]()

## Security Policy

Please refer to the `SECURITY.md` file for instructions on reporting security vulnerabilities. We take the security of our users seriously and appreciate responsible disclosure [SECURITY.md:1-3]().

Sources: [SECURITY.md:1-3]()

## Development Workflow

The following diagram maps the contribution flow to the automated build entities:

**CI/CD Entity Mapping**
```mermaid
graph TD
    subgraph "Local_Development"
        A["Developer_Code"] -- "gradlew fatJar" --> B["Local_Build"]
    end

    subgraph "GitHub_Infrastructure"
        C[".github/workflows/gradle_build.yml"]
        D[".github/workflows/gradle_build_beta.yml"]
        
        E["ubuntu-latest (Runner)"]
        F["setup-java (JDK 8)"]
        G["setup-gradle"]
    end

    A -- "git push / PR" --> C
    A -- "git push / PR" --> D
    
    C --> E
    D --> E
    E --> F
    F --> G
    G -- "run: ./gradlew fatJar" --> H["Artifact: APKEditor.jar"]
    G -- "run: ./gradlew betaJar" --> I["Artifact: APKEditor-Beta.jar"]
```

Sources: [.github/workflows/gradle_build.yml:13-30](), [.github/workflows/gradle_build_beta.yml:13-30]()

## Project Architecture for Contributors

Contributors should familiarize themselves with the command-pattern architecture used in `APKEditor.java`.

**Command Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "Main (APKEditor.java)"
    participant Opt as "Options (Options.java)"
    participant Exec as "CommandExecutor"
    
    CLI->>Opt: parse(args)
    Note over Opt: Uses JCommand annotations
    Opt-->>CLI: Options Instance
    CLI->>Exec: create(Options)
    CLI->>Exec: runCommand()
    Exec->>Exec: onBeforeExecute()
    Exec->>Exec: onExecute()
    Exec->>Exec: onAfterExecute()
```

Sources: [src/main/java/com/reandroid/apkeditor/APKEditor.java:1-69]() (referenced from existing page content).

---

# Page: Architecture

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

# Page: Core Libraries

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ARSCLib.jar](libs/ARSCLib.jar)
- [libs/JCommand.jar](libs/JCommand.jar)
- [src/main/java/com/reandroid/apkeditor/CommandExecutor.java](src/main/java/com/reandroid/apkeditor/CommandExecutor.java)

</details>



This page documents the core libraries that power APKEditor's functionality for manipulating Android APK files. These libraries provide the foundation for all APK operations, including resource table manipulation, DEX bytecode processing, and command-line interface management.

## Overview

APKEditor is built upon four primary pillars of library support:

1.  **ARSCLib**: The engine for Android resource table (`resources.arsc`) manipulation and binary XML serialization.
2.  **Smali**: Integrated via `smali.jar` for DEX assembly (smali to DEX) and disassembly (DEX to smali).
3.  **JCommand**: A specialized library for CLI parsing, option building, and command execution flow.
4.  **Commons**: Shared utilities for diagnostics, I/O streaming, and logging.

```mermaid
graph TD
    subgraph "Core Libraries [Code Entity Space]"
        ARSCLib["ARSCLib.jar"]
        SmaliJar["smali.jar"]
        JCommand["JCommand.jar"]
        REAndroidCommon["com.reandroid.common"]
    end
    
    subgraph "Functionality [Natural Language Space]"
        ResManip["Resource Table Manipulation"]
        DexOps["DEX Assembly/Disassembly"]
        CLIParsing["CLI Argument Parsing"]
        DiagUtils["Diagnostics & I/O Utilities"]
    end
    
    ARSCLib --- ResManip
    SmaliJar --- DexOps
    JCommand --- CLIParsing
    REAndroidCommon --- DiagUtils

    classDef library stroke-width:2px;
    class ARSCLib,SmaliJar,JCommand,REAndroidCommon library;
```

Sources: [libs/ARSCLib.jar:1-10](), [libs/JCommand.jar:1-10](), [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:18-24]()

## ARSCLib (Android Resource Library)

`ARSCLib` is the most critical dependency, providing the low-level mapping of Android's binary formats into manageable object models. It handles the complexity of the `resources.arsc` file and binary XML formats.

### Key Components
*   **TableBlock**: Represents the entire `resources.arsc` file. It manages `PackageBlock` objects which contain the actual resource entries.
*   **ApkModule**: The primary container class in ARSCLib used by APKEditor to represent a loaded APK. It encapsulates the `ZipEntryMap`, `TableBlock`, and `AndroidManifestBlock`.
*   **ZipEntryMap**: A high-performance map of ZIP entries that allows for on-the-fly modification of APK contents without full extraction.

### Data Flow in CommandExecutor
The `CommandExecutor` class utilizes ARSCLib to perform high-level APK transformations. For instance, it uses `ApkModule` to manage signature blocks and native library extraction logic.

```mermaid
sequenceDiagram
    participant CE as "CommandExecutor"
    participant AM as "ApkModule"
    participant ZM as "ZipEntryMap"
    
    CE->>AM: getZipEntryMap()
    AM-->>CE: ZipEntryMap instance
    CE->>ZM: removeIf(Pattern) [Signature Removal]
    CE->>AM: setApkSignatureBlock(null)
    Note over CE, AM: applyExtractNativeLibs()
    AM->>AM: setExtractNativeLibs(Boolean)
```

Sources: [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:139-148](), [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:65-84](), [libs/ARSCLib.jar:21-22]()

## Smali Library

Integrated as `smali.jar`, this library provides the necessary tools for handling Dalvik Executable (DEX) files. APKEditor bridges its own internal logic with the Smali engine to allow developers to edit code in a human-readable format.

*   **Disassembly**: Converts binary `.dex` files into `.smali` text files.
*   **Assembly**: Re-assembles `.smali` source files back into valid `.dex` files for inclusion in a built APK.

Sources: [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:18-20]()

## JCommand (CLI Framework)

`JCommand` is a dedicated library for managing the command-line interface. It simplifies the process of defining options and mapping them to execution logic.

### Implementation Details
*   **OptionStringBuilder**: A utility class used to construct help menus and validate input strings.
*   **SpreadSheet**: A utility within JCommand (found in `com.reandroid.jcommand.utils`) used for structured data representation, often utilized during info reporting or refactoring logs.

```mermaid
graph LR
    subgraph "JCommand Internal [Code Entity Space]"
        OSB["OptionStringBuilder"]
        SS["SpreadSheet"]
        Row["SpreadSheet$Row"]
    end
    
    subgraph "CLI Execution [Natural Language Space]"
        Args["Command Line Arguments"]
        Help["Help Text Generation"]
        Data["Tabular Data Output"]
    end
    
    Args --> OSB
    OSB --> Help
    SS --> Data
    Row --> SS
```

Sources: [libs/JCommand.jar:7-10](), [libs/JCommand.jar:18-20](), [libs/JCommand.jar:35-37]()

## REAndroid Common (Shared Utilities)

The `com.reandroid.common` package within the core libraries provides essential cross-cutting concerns:

| Class | Purpose | Key Functions |
| :--- | :--- | :--- |
| `DiagnosticsReporter` | Error reporting and health checks | `report()`, `DiagnosticMessage` |
| `BytesInputStream` | Memory-efficient byte handling | Stream-based access to byte arrays |
| `FileChannelInputStream` | High-performance I/O | Utilizes `FileChannel` for faster APK reads |
| `Namespace` | Resource naming management | Handling XML namespaces and prefixes |

### Logging Integration
The `CommandExecutor` implements `APKLogger` and `XmlCoderLogger`, routing all internal library logs through a unified `Logger` utility to ensure consistent output across different execution environments.

Sources: [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:29-39](), [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:96-115](), [libs/ARSCLib.jar:7-9](), [libs/ARSCLib.jar:22-24](), [libs/ARSCLib.jar:27-29]()

## Versioning and Identification

The system provides a unified way to identify the versions of these core libraries during execution. The `logVersion()` method in `CommandExecutor` aggregates this data for debugging purposes.

```java
public void logVersion() {
    logMessage("Using: " + APKEditor.getName() + " version " + APKEditor.getVersion() + 
               ", " + ARSCLib.getName() + " version " + ARSCLib.getVersion());
}
```

Sources: [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:135-137]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/JCommand.jar](libs/JCommand.jar)
- [src/main/java/com/reandroid/apkeditor/APKEditor.java](src/main/java/com/reandroid/apkeditor/APKEditor.java)
- [src/main/java/com/reandroid/apkeditor/CommandExecutor.java](src/main/java/com/reandroid/apkeditor/CommandExecutor.java)
- [src/main/java/com/reandroid/apkeditor/Main.java](src/main/java/com/reandroid/apkeditor/Main.java)
- [src/main/java/com/reandroid/apkeditor/Options.java](src/main/java/com/reandroid/apkeditor/Options.java)
- [src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java](src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java)
- [src/main/java/com/reandroid/apkeditor/ResourceStrings.java](src/main/java/com/reandroid/apkeditor/ResourceStrings.java)
- [src/main/java/com/reandroid/apkeditor/Util.java](src/main/java/com/reandroid/apkeditor/Util.java)
- [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java](src/main/java/com/reandroid/apkeditor/utils/StringHelper.java)
- [src/main/resources/strings/strings-ar.properties](src/main/resources/strings/strings-ar.properties)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



The APKEditor Command System provides a robust architecture for processing command-line operations on APK files. This document explains how commands are structured, parsed, validated, and executed within the APKEditor application, specifically focusing on the interaction between the `Options` base classes, the `CommandExecutor` pattern, and the `JCommand` parsing engine.

## 1. Overview

The Command System is built on top of the `JCommand` library, which provides annotations for defining and parsing command-line arguments. The system follows a clear separation of concerns with distinct components:

1.  **Command Options** (`Options`): Classes that define parameters and metadata for each command using `JCommand` annotations.
2.  **Command Executors** (`CommandExecutor`): Classes that implement the actual functional logic for an operation.
3.  **Command Parser** (`CommandParser`): The engine that bridges CLI strings to Java objects.
4.  **Localization** (`ResourceStrings`): A system for providing multi-language help and error messages.

### Command System Architecture

```mermaid
classDiagram
    class Main {
        +main(String[] args)
        +execute(String[] args)
        -run(String[] args)
    }
    
    class Options {
        +File inputFile
        +File outputFile
        +boolean force
        +boolean help
        +validate()
        +validateValues()
        +runCommand()
        +newCommandExecutor()*
    }

    class OptionsWithFramework {
        +Integer frameworkVersion
        +List~File~ frameworks
        +getFrameworks()
    }
    
    class CommandExecutor {
        -T options
        -String mLogTag
        +runCommand()*
        +logMessage(String msg)
    }
    
    class ResourceStrings {
        <<Singleton>>
        +INSTANCE
        +getString(String key)
    }
    
    Main --> Options : "parses into"
    Main ..> ResourceStrings : "uses for errors"
    Options <|-- OptionsWithFramework
    Options --> CommandExecutor : "creates via newCommandExecutor()"
    Options ..> ResourceStrings : "uses for help"
    CommandExecutor --> Options : "references"
```

**Sources:** [src/main/java/com/reandroid/apkeditor/Main.java:36-50](), [src/main/java/com/reandroid/apkeditor/Options.java:29-63](), [src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java:24-30](), [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:29-49](), [src/main/java/com/reandroid/apkeditor/ResourceStrings.java:43-46]()

## 2. Command Processing Flow

The `Main` class serves as the entry point, delegating parsing to `CommandParser`.

```mermaid
sequenceDiagram
    participant CLI as "Terminal/User"
    participant M as Main.java
    participant CP as JCommand:CommandParser
    participant O as Options Subclass
    participant RS as ResourceStrings
    participant E as CommandExecutor Subclass
    
    CLI->>M: java -jar APKEditor.jar <cmd> [args]
    M->>CP: parse(this, args)
    CP->>O: Instantiate & Set @OptionArg fields
    O-->>M: return Option instance
    M->>O: validate()
    Note over O: Checks file existence &<br/>output path safety
    M->>O: runCommand()
    O->>E: newCommandExecutor()
    O->>E: executor.runCommand()
    E->>CLI: Log progress/errors
    M->>RS: getString(key) if Exception
```

**Sources:** [src/main/java/com/reandroid/apkeditor/Main.java:107-136](), [src/main/java/com/reandroid/apkeditor/Options.java:52-59](), [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:47-49]()

## 3. Command Options and Annotations

The system uses `com.reandroid.jcommand.annotations` to define the CLI interface.

### The Options Base Class
The `Options` class defines the standard flags used across most commands:
*   `-i`: `inputFile` [src/main/java/com/reandroid/apkeditor/Options.java:31-32]()
*   `-o`: `outputFile` [src/main/java/com/reandroid/apkeditor/Options.java:33-34]()
*   `-f`: `force` (flag to overwrite output) [src/main/java/com/reandroid/apkeditor/Options.java:35-36]()
*   `-h`: `help` [src/main/java/com/reandroid/apkeditor/Options.java:38-39]()

### OptionsWithFramework
Commands that require Android framework resources (like `decode` or `build`) extend `OptionsWithFramework`. This adds:
*   `-framework-version`: `frameworkVersion` [src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java:26-27]()
*   `-framework`: `frameworks` (a list of framework APK/JAR files) [src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java:28-29]()

### JCommand Integration in Main
The `Main` class is annotated with `@MainCommand`, which acts as a registry for all sub-commands:
*   **Sub-commands**: Defined in the `options` array (e.g., `DecompileOptions.class`, `BuildOptions.class`) [src/main/java/com/reandroid/apkeditor/Main.java:36-46]().
*   **Global Flags**: `-h`/`-help` and `-v`/`-version` are handled via `@OtherOption` methods `onMainHelp()` and `onPrintVersion()` [src/main/java/com/reandroid/apkeditor/Main.java:75-96]().

**Sources:** [src/main/java/com/reandroid/apkeditor/Options.java:29-40](), [src/main/java/com/reandroid/apkeditor/OptionsWithFramework.java:24-30](), [src/main/java/com/reandroid/apkeditor/Main.java:36-46]()

## 4. The CommandExecutor Pattern

Execution is decoupled from option parsing using the `CommandExecutor<T extends Options>` generic class. 

### Key Functions
*   `runCommand()`: The primary execution method. Subclasses must implement this [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:47-49]().
*   `logMessage(String msg)`: Standardized logging that prefixes messages with a `mLogTag` [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:96-101]().
*   `applyExtractNativeLibs()`: A shared utility to modify the `extractNativeLibs` attribute in the `AndroidManifest` based on user options [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:65-84]().
*   `clearMeta()`: Shared utility to remove `META-INF` signatures from an `ApkModule` [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:139-142]().

**Sources:** [src/main/java/com/reandroid/apkeditor/CommandExecutor.java:29-148]()

## 5. Localization and ResourceStrings

APKEditor uses a property-based localization system via the `ResourceStrings` class. This class implements `CommandStringResource` to provide strings to the `JCommand` help builder.

### Data Flow for Strings
1.  **Detection**: `ResourceStrings` detects the system locale using `Locale.getDefault()` [src/main/java/com/reandroid/apkeditor/ResourceStrings.java:80-83]().
2.  **Loading**: It looks for files in `/strings/strings-[lang].properties` (e.g., `strings-fr.properties`) [src/main/java/com/reandroid/apkeditor/ResourceStrings.java:138-140]().
3.  **Fallback**: If a key is missing in the localized file, it falls back to the default `strings.properties` [src/main/java/com/reandroid/apkeditor/ResourceStrings.java:64-72]().
4.  **Usage**: Annotations like `@OptionArg(description = "force_delete")` use the key `force_delete` which is resolved to "Force delete output path" in `strings.properties` [src/main/resources/strings/strings.properties:59-59]().

**Sources:** [src/main/java/com/reandroid/apkeditor/ResourceStrings.java:43-72](), [src/main/resources/strings/strings.properties:1-60]()

## 6. Error Handling and ARGException

Error handling is centralized in the `Main.run()` method. The system distinguishes between different types of failures:

| Exception Type | Handling Behavior |
|:---|:---|
| `CommandException` | Specifically for CLI argument errors. The message is localized using `ResourceStrings` [src/main/java/com/reandroid/apkeditor/Main.java:112-113](). |
| `EncodeException` / `XmlEncodeException` | Specific to resource compilation failures. Prints the error message directly [src/main/java/com/reandroid/apkeditor/Main.java:141-144](). |
| `Exception` (Generic) | Prints "ERROR:" followed by a full stack trace to `System.err` [src/main/java/com/reandroid/apkeditor/Main.java:144-148](). |

### Validation Exceptions
The `Options.validate()` method throws `CommandException` for common path errors:
*   `missing_input_file`: If `-i` is null [src/main/java/com/reandroid/apkeditor/Options.java:77-78]().
*   `no_such_file`: If the input path doesn't exist [src/main/java/com/reandroid/apkeditor/Options.java:87-88]().
*   `path_already_exists`: If the output exists and `-f` was not used [src/main/java/com/reandroid/apkeditor/Options.java:116-118]().

**Sources:** [src/main/java/com/reandroid/apkeditor/Main.java:108-150](), [src/main/java/com/reandroid/apkeditor/Options.java:64-119]()

---

# Page: Utilities and Logging

# Utilities and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/Options.java](src/main/java/com/reandroid/apkeditor/Options.java)
- [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java](src/main/java/com/reandroid/apkeditor/utils/StringHelper.java)
- [src/main/java/com/reandroid/commons/utils/ElapsedTime.java](src/main/java/com/reandroid/commons/utils/ElapsedTime.java)
- [src/main/java/com/reandroid/commons/utils/ShutdownHook.java](src/main/java/com/reandroid/commons/utils/ShutdownHook.java)
- [src/main/java/com/reandroid/commons/utils/StringUtil.java](src/main/java/com/reandroid/commons/utils/StringUtil.java)
- [src/main/java/com/reandroid/commons/utils/log/ChildLogger.java](src/main/java/com/reandroid/commons/utils/log/ChildLogger.java)
- [src/main/java/com/reandroid/commons/utils/log/ConsoleUtil.java](src/main/java/com/reandroid/commons/utils/log/ConsoleUtil.java)
- [src/main/java/com/reandroid/commons/utils/log/FileLogger.java](src/main/java/com/reandroid/commons/utils/log/FileLogger.java)
- [src/main/java/com/reandroid/commons/utils/log/Logger.java](src/main/java/com/reandroid/commons/utils/log/Logger.java)
- [src/main/java/com/reandroid/commons/utils/log/StdLogger.java](src/main/java/com/reandroid/commons/utils/log/StdLogger.java)
- [src/main/java/com/reandroid/commons/utils/log/WriterLogger.java](src/main/java/com/reandroid/commons/utils/log/WriterLogger.java)

</details>



The APKEditor codebase relies on a set of shared utility classes and a flexible logging framework to handle common tasks such as console interaction, file management, string manipulation, and execution timing. These utilities are designed to be decoupled from the core APK logic, providing a consistent environment for both CLI and programmatic usage.

## Logging System

The logging architecture is built around the abstract `Logger` class, which supports multiple output destinations (Standard Error, Files) and hierarchical sub-loggers. It provides specialized methods for time-sensitive logging and formatted error reporting.

### Core Logging Components

*   **`Logger`**: The base abstract class defining the API for logging (`info`, `warn`, `error`) and managing sub-loggers. It tracks elapsed time to prefix log lines with timestamps [src/main/java/com/reandroid/commons/utils/log/Logger.java:9-15]().
*   **`StdLogger`**: An implementation that writes to `System.err`. It includes logic for "same-line" updates, frequently used for progress bars or status updates in a terminal [src/main/java/com/reandroid/commons/utils/log/StdLogger.java:5-13]().
*   **`FileLogger`**: An implementation that writes logs to a physical file. It features automatic file rotation when a line limit (`MAX_LINES = 25000`) is reached, appending numeric suffixes (e.g., `_0001.log`) to new log files [src/main/java/com/reandroid/commons/utils/log/FileLogger.java:17-25, 229-229]().
*   **`WriterLogger`**: A bridge class that allows any `java.io.Writer` to act as a backend for the logging system [src/main/java/com/reandroid/commons/utils/log/WriterLogger.java:9-16]().

### Data Flow: Log Message Processing

The following diagram illustrates how a log message propagates from a caller through the `Logger` instance to its various implementations and sub-loggers.

**Log Message Propagation**
```mermaid
graph TD
    "Caller" -- "info(msg)" --> "Logger[Logger]"
    "Logger[Logger]" -- "buildLine()" --> "InternalBuffer[StringBuilder]"
    "InternalBuffer[StringBuilder]" -- "writeLine(line)" --> "StdLogger[StdLogger]"
    "InternalBuffer[StringBuilder]" -- "writeLine(line)" --> "FileLogger[FileLogger]"
    "Logger[Logger]" -- "foreach subLogger" --> "SubLogger[Logger]"
    
    subgraph "Output Destinations"
        "StdLogger[StdLogger]" -- "println()" --> "SystemErr[System.err]"
        "FileLogger[FileLogger]" -- "write()" --> "LogFile[File]"
    end
```
Sources: [src/main/java/com/reandroid/commons/utils/log/Logger.java:62-71](), [src/main/java/com/reandroid/commons/utils/log/StdLogger.java:15-26](), [src/main/java/com/reandroid/commons/utils/log/FileLogger.java:45-58]()

### Console Management

`ConsoleUtil` provides platform-specific logic to determine the terminal width. This is used by `StdLogger` to properly clear the current line before printing a "same-line" update, ensuring that long previous messages are fully overwritten.

*   **Windows**: Executes `mode con` and parses the `Columns` value [src/main/java/com/reandroid/commons/utils/log/ConsoleUtil.java:86-107]().
*   **Unix/Linux**: Executes `stty size < /dev/tty` [src/main/java/com/reandroid/commons/utils/log/ConsoleUtil.java:59-84]().

Sources: [src/main/java/com/reandroid/commons/utils/log/ConsoleUtil.java:31-47](), [src/main/java/com/reandroid/commons/utils/log/StdLogger.java:37-52]()

---

## Utility Classes

### String and Table Formatting

The project uses two primary string utilities: `StringUtil` for general data conversion and `StringHelper` for complex CLI table formatting.

| Class | Key Functions | Purpose |
| :--- | :--- | :--- |
| `StringUtil` | `toFileSize(long)` | Converts bytes to human-readable strings (KB, MB, GB) [src/main/java/com/reandroid/commons/utils/StringUtil.java:36-59](). |
| `StringUtil` | `toReadableDate(long)` | Formats timestamps into `YYYY-MM-DD HH:mm:ss` [src/main/java/com/reandroid/commons/utils/StringUtil.java:60-80](). |
| `StringHelper` | `printTwoColumns(...)` | Aligns text into two columns with a specified width and separator [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java:110-126](). |
| `StringHelper` | `printNameAndValues(...)` | Formats an `Object[][]` into a structured table for CLI display [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java:49-71](). |

Sources: [src/main/java/com/reandroid/commons/utils/StringUtil.java:5-81](), [src/main/java/com/reandroid/apkeditor/utils/StringHelper.java:23-170]()

### Time and Lifecycle Management

*   **`ElapsedTime`**: Used for measuring execution duration. It supports pausing/resuming and provides formatted strings for elapsed or remaining time (e.g., `02:15.500`) [src/main/java/com/reandroid/commons/utils/ElapsedTime.java:5-11, 63-87]().
*   **`ShutdownHook`**: Implements a singleton listener pattern. It registers a JVM shutdown hook to ensure resources like `FileLogger` are properly flushed and closed before the application exits [src/main/java/com/reandroid/commons/utils/ShutdownHook.java:6-41]().

**System Lifecycle and Shutdown Flow**
```mermaid
graph LR
    "JVM[JVM Runtime]" -- "Trigger" --> "ShutdownHook[ShutdownHook]"
    "ShutdownHook[ShutdownHook]" -- "onShutdown()" --> "WriterLogger[WriterLogger]"
    "WriterLogger[WriterLogger]" -- "flush/close" --> "Writer[java.io.Writer]"
    "ShutdownHook[ShutdownHook]" -- "onShutdown()" --> "OtherListeners[ShutdownListener]"
```
Sources: [src/main/java/com/reandroid/commons/utils/ShutdownHook.java:23-29](), [src/main/java/com/reandroid/commons/utils/log/WriterLogger.java:27-40]()

### File and Option Validation

The `Options` base class utilizes shared logic to validate input and output paths before a command begins execution.

*   **`validateInputFile`**: Ensures the provided `File` exists and matches the expected type (File vs Directory) [src/main/java/com/reandroid/apkeditor/Options.java:81-99]().
*   **`validateOutput`**: Checks if the output path already exists. If it does, it requires the `force` flag (`-f`) to be true; otherwise, it throws a `CommandException` [src/main/java/com/reandroid/apkeditor/Options.java:101-119]().
*   **`generateOutputFromInput`**: A helper to automatically derive an output file name from an input file by appending suffixes (e.g., `input.apk` becomes `input_rebuilt.apk`) [src/main/java/com/reandroid/apkeditor/Options.java:123-137]().

Sources: [src/main/java/com/reandroid/apkeditor/Options.java:29-137]()

---

# Page: APK Operations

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

# Page: Decompiling APKs

# Decompiling APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java](src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java)
- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java](src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java)
- [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java](src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



## Purpose and Scope

This document explains how to use APKEditor's decompilation functionality to extract and decode Android Package Kit (APK) files into various human-readable formats. The decompilation process involves converting binary XML, resource tables (ARSC), and DEX bytecode into editable formats like XML, JSON, or Smali.

## Decompilation Overview

APKEditor's decompiler is centered around the `Decompiler` class, which orchestrates the extraction of APK contents based on user-defined `DecompileOptions`. It supports multiple output formats and handles complex tasks such as framework resource resolution and DEX profile decoding.

```mermaid
flowchart TD
    A["Input APK"] --> B["Decompiler::runCommand()"]
    B --> C{"DecompileOptions::type"}
    C -->|"TYPE_XML"| D["ApkModuleXmlDecoder"]
    C -->|"TYPE_JSON"| E["ApkModuleJsonDecoder"]
    C -->|"TYPE_RAW"| F["ApkModuleRawDecoder"]
    C -->|"TYPE_SIG"| G["Decompiler::dumpSignatureBlock()"]
    
    B --> H["SmaliDecompiler"]
    H --> I["Smali Files (.smali)"]
    
    B --> J["DexProfileDecoderImpl"]
    J --> K["JSON Profile (.json)"]
```

Sources: [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:35-65](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:46-55]()

## Command Structure and Options

The decompile command is identified by `d` or `decode` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:29-30](). It inherits from `OptionsWithFramework` to support Android framework dependencies required for resource resolution [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44]().

### DecompileOptions Flags

| Option | Flag | Description |
|--------|------|-------------|
| `-t` | `type` | Output format: `xml`, `json`, `raw`, or `sig` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:46-55]() |
| `-split-json` | `splitJson` | Partitions large resource tables into multiple JSON files [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:57-58]() |
| `-res-dir` | `resDirName` | Overrides the default `res` directory name [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:63-64]() |
| `-dex` | `dex` | If true, keeps DEX files in raw binary format instead of decompiling to Smali [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:69-70]() |
| `-dex-lib` | `dexLib` | Chooses between `internal` (supports up to DEX 042) or `jf` (JesusFreke/smali) [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:84-91]() |
| `-comment-level` | `commentLevel` | Sets Smali verbosity from `off` to `full` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:96-106]() |
| `-dex-profile` | `dexProfile` | Decodes `assets/dexopt` binary profiles to JSON [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:111-112]() |

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44-115]()

## Implementation Details

### The Decompiler Execution
The `Decompiler` class extends `CommandExecutor<DecompileOptions>` [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:30](). Its `runCommand()` method performs the following lifecycle:
1. **Loading**: Loads the APK into an `ApkModule` using the provided input file and frameworks [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:39-41]().
2. **Protection Check**: Calls `Util.isProtected(apkModule)` to identify if the APK uses known protection/obfuscation techniques that prevent standard decompilation [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:46-51]().
3. **Decoder Selection**: Instantiates a specific `ApkModuleDecoder` (XML, JSON, or Raw) based on the `type` option [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:69-78]().
4. **Smali & Profile Setup**: Configures the `SmaliDecompiler` for bytecode and `DexProfileDecoderImpl` for optimization profiles [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:80-83]().

```mermaid
sequenceDiagram
    participant D as Decompiler
    participant M as ApkModule
    participant SD as SmaliDecompiler
    participant DP as DexProfileDecoderImpl
    
    D->>M: loadApkFile(inputFile, frameworks)
    D->>D: getApkModuleDecoder(apkModule)
    Note over D: Selects XML, JSON, or Raw
    D->>SD: new SmaliDecompiler(tableBlock, options)
    D->>DP: new DexProfileDecoderImpl(options)
    D->>M: decode(outputFile)
```

Sources: [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:35-85]()

### Framework Resolution
To provide accurate Smali comments (e.g., resource names instead of IDs), the decompiler resolves framework resources. It attempts to find a match in this order:
1. User-provided framework files via `-framework` [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:111-124]().
2. Internal frameworks matching the preferred version [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:139-141]().
3. The "Current" or "Latest" internal framework as a fallback [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:143-147]().

Sources: [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:108-153]()

### Dex Profile Decoding
The `DexProfileDecoderImpl` handles the extraction of Android's ART optimization profiles found in `assets/dexopt` [src/main/resources/strings/strings.properties:39]().
- **Activation**: Triggered by the `-dex-profile` flag [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java:49-51]().
- **Process**: It uses `ProfileDirectory` to read profiles from the APK's ZIP entries and links them to the loaded DEX files before decoding them into a JSON directory [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java:42-46]().

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java:27-65]()

### Signature Dumping
When the output type is set to `sig` (or the `-sig` directory is provided), the decompiler extracts the `ApkSignatureBlock` directly from the `ArchiveFile` [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:157-158](). This writes the raw signature data to the specified directory using `writeSplitRawToDirectory` [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:163]().

Sources: [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:154-165]()

## Technical Entity Mapping

The following diagram associates high-level decompilation tasks with their corresponding implementation classes and methods.

```mermaid
classDiagram
    class "Decompile CLI" as CLI {
        -DecompileOptions options
        +newCommandExecutor()
    }
    class "Core Executor" as Decompiler {
        +runCommand()
        -getSmaliDecompiler()
        -getInternalFrameworkForDexComment()
    }
    class "Bytecode Engine" as SmaliDecompiler {
        +setApkLogger()
    }
    class "Profile Handler" as DexProfileDecoderImpl {
        +decodeDexProfile()
    }
    class "Signature Handler" as ApkSignatureBlock {
        +writeSplitRawToDirectory()
    }

    CLI --> Decompiler : creates
    Decompiler --> SmaliDecompiler : initializes
    Decompiler --> DexProfileDecoderImpl : initializes
    Decompiler --> ApkSignatureBlock : extracts from ArchiveFile
```

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:121-123](), [src/main/java/com/reandroid/apkeditor/decompile/Decompiler.java:30-165](), [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java:27-35]()

## Usage Examples

| Goal | Command |
|      |         |
| **Standard XML** | `java -jar APKEditor.jar d -i input.apk` [src/main/resources/strings/strings.properties:40]() |
| **JSON Output** | `java -jar APKEditor.jar d -t json -i input.apk` |
| **Specific Framework** | `java -jar APKEditor.jar d -i input.apk -framework framework-res.apk` [src/main/resources/strings/strings.properties:43]() |
| **Signature Dump** | `java -jar APKEditor.jar d -t sig -i input.apk -sig signatures_dir` [src/main/resources/strings/strings.properties:44]() |

Sources: [src/main/resources/strings/strings.properties:40-44]()

---

# Page: Building APKs

# Building APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java](src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java)
- [src/main/java/com/reandroid/apkeditor/compile/Builder.java](src/main/java/com/reandroid/apkeditor/compile/Builder.java)
- [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java](src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java)
- [src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java](src/main/java/com/reandroid/apkeditor/decompile/DexProfileDecoderImpl.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



This page documents the process of building Android application packages (APKs) using APKEditor. Building takes decompiled APK content and recompiles it into a functioning APK file. For information about decompiling APKs, see [Decompiling APKs](3.1).

## Overview

The `Builder` component enables compilation of APK files from various decompiled formats. The build process handles resource compilation, DEX file compilation from Smali, signature restoration, and APK packaging.

```mermaid
flowchart TD
    Input["Input Directory/File"] --> Builder["Builder.runCommand()"]
    Builder --> |"Raw Format"| RawEncoder["ApkModuleRawEncoder"]
    Builder --> |"XML Format"| XmlEncoder["ApkModuleXmlEncoder"]
    Builder --> |"JSON Format"| JsonEncoder["ApkModuleJsonEncoder"]
    Builder --> |"Signature Restoration"| SignatureRestorer["ApkSignatureBlock"]
    
    RawEncoder --> SmaliCompiler["SmaliCompiler"]
    XmlEncoder --> SmaliCompiler["SmaliCompiler"]
    JsonEncoder --> SmaliCompiler["SmaliCompiler"]
    
    RawEncoder --> DexProf["DexProfileEncoderImpl"]
    XmlEncoder --> DexProf
    JsonEncoder --> DexProf
    
    RawEncoder --> ApkModule["ApkModule"]
    XmlEncoder --> ApkModule
    JsonEncoder --> ApkModule
    SignatureRestorer --> ApkWriter["ApkFileWriter"]
    
    ApkModule --> |"writeApk()"| OutputAPK["Output APK File"]
    ApkWriter --> OutputAPK["Output APK File"]
```

Sources: [src/main/java/com/reandroid/apkeditor/compile/Builder.java:41-54](), [src/main/java/com/reandroid/apkeditor/compile/Builder.java:77-78](), [src/main/java/com/reandroid/apkeditor/compile/Builder.java:102-103](), [src/main/java/com/reandroid/apkeditor/compile/Builder.java:127-128]()

## Build Options and Types

APKEditor supports four primary build types, determined by the input format. The `BuildOptions` class parses command-line flags and can automatically detect the build type by scanning the input directory.

| Build Type | Description | Input Format | Flag |
|------------|-------------|--------------|---------------|
| `raw` | Builds from binary format resources | Binary XML and ARSC | `-t raw` |
| `xml` | Builds from human-readable XML | Decoded XML resources | `-t xml` |
| `json` | Builds from JSON representation | JSON resource definitions | `-t json` |
| `sig` | Restores signatures to an APK | APK + Signature Directory | `-t sig` |

### Key Build Flags
- `-vrd`: Validates the resources directory structure [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:62-63]().
- `-res-dir`: Renames the resources root directory (e.g., `res` to `r`) [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:65-66]().
- `-no-cache`: Ignores built cached `.dex` files and forces Smali re-build [src/main/resources/strings/strings.properties:34-34]().
- `-dex-lib`: Selects the DEX library backend (`internal` or `jf`) [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:71-78]().
- `-extractNativeLibs`: Configures the `extractNativeLibs` attribute in the manifest and controls `.so` compression [src/main/resources/strings/strings.properties:58-58]().
- `-dex-profile`: Enables encoding of decoded DEX profile JSON files back to binary [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:83-84]().

Sources: [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:41-85](), [src/main/java/com/reandroid/apkeditor/compile/BuildOptions.java:103-121]()

## Build Implementation

The `Builder` class extends `CommandExecutor` and dispatches the build process based on the selected type.

### XML and JSON Building
Both XML and JSON builders follow a similar flow: initializing an encoder, attaching a `SmaliCompiler`, and scanning the directory to populate an `ApkModule`.

```mermaid
sequenceDiagram
    participant B as Builder
    participant E as ApkModuleEncoder
    participant S as SmaliCompiler
    participant M as ApkModule
    
    B->>S: getSmaliCompiler()
    B->>E: setDexEncoder(SmaliCompiler)
    B->>E: setDexProfileEncoder(DexProfileEncoderImpl)
    B->>E: scanDirectory(inputFile)
    E->>M: getApkModule()
    B->>M: applyExtractNativeLibs()
    B->>M: writeApk(outputFile)
```

For XML builds, the `Builder` also handles framework pathing by adding external framework files via `loadedModule.addExternalFramework(file)` [src/main/java/com/reandroid/apkeditor/compile/Builder.java:109-111]().

Sources: [src/main/java/com/reandroid/apkeditor/compile/Builder.java:69-115]()

### Signature Restoration
The `restoreSignatures` method uses `ApkSignatureBlock` to scan a directory for signature files and applies them to an `ApkFileWriter`.

```mermaid
classDiagram
    class Builder {
        +restoreSignatures()
    }
    class ApkSignatureBlock {
        +scanSplitFiles(File signaturesDirectory)
    }
    class ApkFileWriter {
        +setApkSignatureBlock(ApkSignatureBlock block)
        +write()
    }
    Builder --> ApkSignatureBlock : creates
    Builder --> ApkFileWriter : configures
```

Sources: [src/main/java/com/reandroid/apkeditor/compile/Builder.java:55-68]()

## Framework Pathing and Resolution
During XML or Raw builds, the `Builder` configures framework dependencies to ensure resource IDs are correctly resolved:
1. **Preferred Version**: Set via `loadedModule.setPreferredFramework(options.frameworkVersion)` [src/main/java/com/reandroid/apkeditor/compile/Builder.java:108-108]().
2. **External Files**: Added via `loadedModule.addExternalFramework(file)` for custom `framework-res.apk` or `android.jar` paths [src/main/java/com/reandroid/apkeditor/compile/Builder.java:109-111]().

Sources: [src/main/java/com/reandroid/apkeditor/compile/Builder.java:108-111](), [src/main/java/com/reandroid/apkeditor/compile/Builder.java:133-136]()

## DEX Profile Encoding
The `DexProfileEncoderImpl` class handles the conversion of decoded DEX profile JSON files back into binary format for `assets/dexopt`.

- **Detection**: It checks for a directory named `ProfileFile.DECODE_DIR_NAME` (typically `PROFILES`) within the input [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java:39-39]().
- **Syncing**: It synchronizes the profile with the compiled DEX files found in the `.cache` or `dex` directory [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java:46-51]().
- **Output**: Writes the resulting binary to `assets/dexopt/` [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java:53-55]().

Sources: [src/main/java/com/reandroid/apkeditor/compile/DexProfileEncoderImpl.java:28-63]()

## Summary of Command Execution
The `Builder` serves as the entry point for the build operation, orchestrating specialized encoders based on `BuildOptions`.

```mermaid
flowchart LR
    subgraph "Execution Logic (Builder.java)"
    Run["runCommand()"] --> TypeCheck{"Check options.type"}
    TypeCheck --> |"SIG"| Restore["restoreSignatures()"]
    TypeCheck --> |"RAW"| Raw["buildRaw()"]
    TypeCheck --> |"XML"| Xml["buildXml()"]
    TypeCheck --> |"JSON"| Json["buildJson()"]
    end
    
    subgraph "Encoders"
    Raw --> RawEnc["ApkModuleRawEncoder"]
    Xml --> XmlEnc["ApkModuleXmlEncoder"]
    Json --> JsonEnc["ApkModuleJsonEncoder"]
    end
```

Sources: [src/main/java/com/reandroid/apkeditor/compile/Builder.java:41-54]()

---

# Page: Merging APKs

# Merging APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java](src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java)
- [src/main/java/com/reandroid/apkeditor/merge/Merger.java](src/main/java/com/reandroid/apkeditor/merge/Merger.java)
- [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java](src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



## Purpose and Scope

The APK Merging feature of APKEditor provides functionality to merge multiple split APK files into a single standalone APK. Split APKs (often distributed as XAPK, APKM, or APKS archives) are commonly used to reduce initial download size or separate resources by device configuration. This document explains the technical implementation of the merging process, options available, and internal operations performed during merging, such as manifest sanitization and native library extraction handling.

## System Architecture

The APK merging functionality is implemented within the `Merger` class [src/main/java/com/reandroid/apkeditor/merge/Merger.java:44](), which extends the `CommandExecutor` abstract class [src/main/java/com/reandroid/apkeditor/merge/Merger.java:44](). The merger works with the `MergerOptions` class [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java:33]() that defines the configuration parameters for the merging process.

### Merger System Components

```mermaid
classDiagram
    class CommandExecutor {
        <<abstract>>
        +runCommand()
        +logMessage()
    }
    
    class Merger {
        -extractFile(File)
        -toTmpDir(File)
        -fixFilePermissions(ArchiveFile)
        -sanitizeManifest(ApkModule)
        -removeSplitsTableEntry(ResXmlElement, ApkModule)
        -applyExtractNativeLibs(ApkModule, String)
        +runCommand()
    }
    
    class MergerOptions {
        +String extractNativeLibs
        +boolean validateResDir
        +boolean cleanMeta
        +boolean validateModules
        +String resDirName
        +newCommandExecutor()
        +getExtractNativeLibs()
    }
    
    class ApkBundle {
        +loadApkDirectory(File, boolean)
        +mergeModules(boolean)
    }
    
    class ApkModule {
        +getAndroidManifest()
        +getTableBlock()
        +setResourcesRootDir(String)
        +validateResourcesDir()
        +writeApk(File)
    }
    
    class AndroidManifestHelper {
        +removeAttributeFromManifestById()
        +removeAttributeFromManifestByName()
        +removeAttributeFromManifestAndApplication()
        +listSplitRequired(ResXmlElement)
    }
    
    CommandExecutor <|-- Merger
    Merger --> MergerOptions : uses
    Merger --> ApkBundle : uses
    Merger --> AndroidManifestHelper : uses
    ApkBundle --> ApkModule : contains
    Merger --> ApkModule : modifies
```

Sources: [src/main/java/com/reandroid/apkeditor/merge/Merger.java:44-99](), [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java:33-85](), [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java:32-135]()

## Merger Workflow

The APK merging process follows a specific sequence of operations to properly combine multiple APK files into a single functional APK.

```mermaid
flowchart TD
    A["Input Validation"] --> B["Extract Archives (if needed)"]
    B --> C["Scan for APK Files"]
    C --> D["Load APKs into ApkBundle"]
    D --> E["Check for Protected APKs via Util.isProtected()"]
    E --> F["Merge Modules with ApkBundle.mergeModules()"]
    F --> G["Rename Resources Root Dir (if resDirName set)"]
    G --> H["Validate Resource Directories (if validateResDir enabled)"]
    H --> I["Clear META-INF (if cleanMeta enabled)"]
    I --> J["Sanitize AndroidManifest.xml"]
    J --> K["Refresh Table and Manifest"]
    K --> L["Apply Native Libs Extraction Settings"]
    L --> M["Write Merged APK to Output File"]
```

Sources: [src/main/java/com/reandroid/apkeditor/merge/Merger.java:51-98]()

## Available Options

The merging process can be customized with the following options through the `MergerOptions` class:

| Option | CLI Flag | Description | Default |
|--------|----------|-------------|---------|
| Extract Native Libs | `-extractNativeLibs` | Sets `extractNativeLibs` attribute and applies `.so` compression | `manifest` |
| Validate Resource Directories | `-vrd` | Ensures resource directories are valid and properly structured | `false` |
| Clean META-INF | `-clean-meta` | Removes META-INF directory contents from the merged APK | `false` |
| Validate Modules | `-validate-modules` | Performs additional validation on modules before merging | `false` |
| Resource Directory Name | `-res-dir <name>` | Sets a custom name for the resources root directory | `null` |

Sources: [src/main/java/com/reandroid/apkeditor/merge/MergerOptions.java:36-57](), [src/main/resources/strings/strings.properties:58]()

## Implementation Details

### Input Handling and Extraction

When a merge operation is initiated, the system processes the input, which can be either a directory or an archive file (XAPK, APKM, APKS). If the input is a file, it is extracted to a temporary directory using `extractFile(File)` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:100-117](). During extraction, file permissions are normalized to `666` (rw-all) via `fixFilePermissions(ArchiveFile)` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:118-126]().

### Manifest Sanitization

Sanitization is critical for turning a split-set into a standalone APK. The `Merger` uses `AndroidManifestHelper` to strip split-related attributes and metadata.

```mermaid
sequenceDiagram
    participant M as Merger
    participant H as AndroidManifestHelper
    participant AMB as AndroidManifestBlock
    
    M->>M: sanitizeManifest(apkModule)
    M->>H: removeAttributeFromManifestById(manifest, ID_requiredSplitTypes)
    M->>H: removeAttributeFromManifestById(manifest, ID_splitTypes)
    M->>H: removeAttributeFromManifestByName(manifest, NAME_splitTypes)
    M->>H: removeAttributeFromManifestAndApplication(manifest, ID_isSplitRequired)
    
    M->>H: listSplitRequired(application)
    H-->>M: List of <meta-data> elements
    
    loop for each meta-data element
        M->>M: removeSplitsTableEntry(meta, apkModule)
        Note over M: Removes entry from TableBlock and ZipEntryMap
        M->>AMB: application.remove(meta)
    end
```

The following manifest attributes are specifically targeted:
- `AndroidManifest.ID_requiredSplitTypes` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:147-148]()
- `AndroidManifest.ID_splitTypes` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:149-150]()
- `AndroidManifest.ID_isSplitRequired` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:158-160]()
- Metadata elements starting with `com.android.vending.` or `com.android.stamp.` [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java:60-61]()

Sources: [src/main/java/com/reandroid/apkeditor/merge/Merger.java:140-174](), [src/main/java/com/reandroid/apkeditor/common/AndroidManifestHelper.java:34-63]()

### Resource and ZIP Synchronization

When split metadata is removed, the `Merger` also cleans up the associated resources. The method `removeSplitsTableEntry` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:175-224]() looks up the resource ID associated with the metadata value. If found, it:
1. Resolves the `Entry` from the `TableBlock` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:191-192]().
2. Iterates through `ResValue` items to find file paths [src/main/java/com/reandroid/apkeditor/merge/Merger.java:196-200]().
3. Removes the corresponding files from the `ZipEntryMap` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:206]().
4. Deletes the resource entry from the table [src/main/java/com/reandroid/apkeditor/merge/Merger.java:214]().

### Native Library Handling

The `-extractNativeLibs` option allows users to override how native libraries (`.so` files) are handled in the final APK. The `applyExtractNativeLibs` method [src/main/java/com/reandroid/apkeditor/merge/Merger.java:225-231]() (internal implementation in `ApkModule`) can set the manifest attribute and toggle between compressed storage or uncompressed storage with 4096-byte alignment.

Sources: [src/main/java/com/reandroid/apkeditor/merge/Merger.java:89](), [src/main/resources/strings/strings.properties:58]()

## Usage Example

The APK merger is invoked via the `m` or `merge` command:

```bash
# Basic merge of an XAPK file
java -jar APKEditor.jar m -i input.xapk -o output.apk

# Merge with custom resource directory name and META-INF cleaning
java -jar APKEditor.jar m -i split_dir/ -res-dir resources_new -clean-meta
```

Sources: [README.md:17-18](), [src/main/resources/strings/strings.properties:30-31]()

## Limitations

1. **Protected APKs**: The merger checks if any module is protected using `Util.isProtected(apkModule)` [src/main/java/com/reandroid/apkeditor/merge/Merger.java:66](). If protection is detected, the process is aborted to prevent corrupted output [src/main/java/com/reandroid/apkeditor/merge/Merger.java:70]().
2. **Signature Restoration**: Merging inherently invalidates the original APK signatures. Users must re-sign the resulting APK. The `-clean-meta` flag is recommended to remove stale signature files [src/main/java/com/reandroid/apkeditor/merge/Merger.java:82-85]().

---

# Page: Refactoring APKs

# Refactoring APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java](src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java)
- [src/main/java/com/reandroid/apkeditor/refactor/EntryRefactor.java](src/main/java/com/reandroid/apkeditor/refactor/EntryRefactor.java)
- [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java](src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java)
- [src/main/java/com/reandroid/apkeditor/refactor/PublicXmlRefactor.java](src/main/java/com/reandroid/apkeditor/refactor/PublicXmlRefactor.java)
- [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java](src/main/java/com/reandroid/apkeditor/refactor/Refactor.java)
- [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java](src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java)
- [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java](src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java)
- [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java](src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java)
- [src/main/java/com/reandroid/apkeditor/refactor/TypeNameMap.java](src/main/java/com/reandroid/apkeditor/refactor/TypeNameMap.java)
- [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java](src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java)
- [src/main/resources/color_names.txt](src/main/resources/color_names.txt)

</details>



## Purpose and Scope

This document details the APK refactoring functionality in APKEditor, which enables users to fix and rename obfuscated resource names in Android APK files. The primary focus is on restoring meaningful resource names and types to improve readability and enable easier modifications of APK resources. For information about other APK operations like decompiling or building, see [Decompiling APKs](3.1) and [Building APKs](3.2).

## Overview

Android applications often have their resource names obfuscated during the build process to reduce APK size and make reverse engineering more difficult. This obfuscation can make it challenging to modify or analyze these applications. The refactoring system in APKEditor provides solutions to this problem through several approaches:

1.  **Type Name Refactoring** - Identifies and renames obfuscated resource type names (e.g., `string`, `layout`, `drawable`) using `TypeNameRefactor` [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:43-51]().
2.  **Public XML-based Refactoring** - Uses a `public.xml` file as a reference to rename resources via `PublicXmlRefactor` [src/main/java/com/reandroid/apkeditor/refactor/PublicXmlRefactor.java:26-34]().
3.  **Automatic Refactoring** - Automatically detects and renames resources based on heuristic analysis using `AutoRefactor` [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:30-36]() and `StringValueNameGenerator` [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:13-21]().

## Refactoring System Architecture

The refactoring logic is orchestrated by the `Refactor` class, which extends `CommandExecutor` [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:25-28](). It consumes `RefactorOptions` to determine which sub-systems to trigger [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:30-61]().

### Class Relationship Diagram

```mermaid
classDiagram
    class Refactor {
        +runCommand()
    }
    
    class RefactorOptions {
        +File publicXml
        +boolean fixTypeNames
        +boolean cleanMeta
        +validateValues()
    }
    
    class TypeNameRefactor {
        -ApkModule apkModule
        -TypeNameMap refactoredTypeMap
        +refactor()
    }
    
    class TypeNameMap {
        -Map<Integer, TypeName> map
        +add(int id, String name)
        +toXMLDocument()
    }
    
    class PublicXmlRefactor {
        -ApkModule apkModule
        -File pubXmlFile
        +refactor()
    }
    
    class AutoRefactor {
        -ApkModule mApkModule
        +refactor()
        +refactorFilePaths()
    }

    class StringValueNameGenerator {
        -TableBlock tableBlock
        +refactor()
    }
    
    Refactor ..> RefactorOptions : uses
    Refactor --> TypeNameRefactor : executes
    Refactor --> PublicXmlRefactor : executes
    Refactor --> AutoRefactor : executes
    Refactor --> StringValueNameGenerator : executes
    TypeNameRefactor *-- TypeNameMap : tracks
```

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:25-74](), [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:43-51](), [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:31-41](), [src/main/java/com/reandroid/apkeditor/refactor/TypeNameMap.java:23-27](), [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:30-36](), [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:13-21]()

## Refactoring Process Flow

The execution logic follows a strict order: type fixing, then entry renaming (either via XML or Auto-logic), followed by metadata cleanup [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:44-65]().

```mermaid
sequenceDiagram
    participant C as Refactor
    participant T as TypeNameRefactor
    participant P as PublicXmlRefactor
    participant A as AutoRefactor
    participant S as StringValueNameGenerator

    C->>T: refactor() if fixTypeNames
    T->>T: scanXml() / scanTableEntries()
    
    alt publicXml exists
        C->>P: refactor()
    else 
        C->>A: refactor()
        C->>S: refactor()
    end
    
    C->>C: clearMeta() if cleanMeta
```

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:44-65](), [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:55-66](), [src/main/java/com/reandroid/apkeditor/refactor/PublicXmlRefactor.java:35-51](), [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:37-40]()

## Type Name Refactoring

`TypeNameRefactor` attempts to restore the original resource type names (e.g., changing an obfuscated `a` type to `layout`) [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:55-66]().

### Detection Heuristics

The system scans `AndroidManifest.xml`, binary XML resource files, and the `TableBlock` to find usage patterns that hint at the original type [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:59-64]().

| Target Type | Detection Logic | Code Reference |
| :--- | :--- | :--- |
| `layout` | Presence of `LinearLayout`, `RelativeLayout`, or `FrameLayout` | [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:379-385]() |
| `drawable` | Presence of `vector`, `shape`, `bitmap`, or `nine-patch` | [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:355-367]() |
| `menu` | Root element is `<menu>` | [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:307-310]() |
| `array` | Complex entry matching `ArrayBag.isArray()` | [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:139-153]() |
| `plurals` | Complex entry matching `PluralsBag.isPlurals()` | [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:154-168]() |

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/TypeNameRefactor.java:139-385]()

## Automatic Refactoring and Name Generation

When a `public.xml` is not provided, the system uses `AutoRefactor` and `StringValueNameGenerator` to create human-readable names [src/main/java/com/reandroid/apkeditor/refactor/Refactor.java:54-61]().

### AutoRefactor Logic
1.  **Resource Names**: Validates existing names using `TableIdentifier`. If invalid/obfuscated, it triggers `EntryRefactor` [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:55-73]().
2.  **File Paths**: Corrects resource file paths to match the standard `res/type-config/name.ext` format using `ResFile.buildPath()` [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:41-54]().

### StringValueNameGenerator
This class generates names for string resources based on their content [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:22-30]().
*   **English Priority**: Prefers English configurations for name generation [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:67-93]().
*   **URL Detection**: If a string is a URL, it generates a name like `url_domain_path` [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:160-202]().
*   **Path Detection**: Detects vector path data [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:153-159]().
*   **Content Summarization**: Cleans special characters and uses the first few words of the string [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:203-214]().

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/AutoRefactor.java:37-73](), [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:37-66](), [src/main/java/com/reandroid/apkeditor/refactor/StringValueNameGenerator.java:141-214]()

## Obfuscation Detection (RefactorUtil)

`RefactorUtil` provides static utility methods to determine if resource names are obfuscated [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:26-44]().

| Criteria | Description | Code Reference |
| :--- | :--- | :--- |
| **Duplicates** | Checks if a collection of names contains duplicates | [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:45-50]() |
| **Equal Length** | Obfuscators often use fixed-length names (e.g., all 2 chars) | [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:51-65]() |
| **Short Length** | Checks if most names are 3 characters or fewer | [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:66-79]() |
| **Sequential** | Detects if names follow a hash-sequence pattern | [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:80-103]() |

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/RefactorUtil.java:27-103]()

## Color Name Refactoring

The `HtmlColor` class is used to map hex color values to human-readable names using a lookup table in `color_names.txt` [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java:208-213]().

*   **Distance Calculation**: Uses Euclidean distance in RGB space to find the "closest" known color name if an exact match isn't found [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java:79-87]().
*   **Tolerance**: `getBestMatch` accepts a tolerance parameter to control matching strictness [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java:181-207]().

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java:79-87](), [src/main/java/com/reandroid/apkeditor/refactor/HtmlColor.java:181-207](), [src/main/resources/color_names.txt:1-317]()

## Command Line Usage

The refactoring functionality is exposed through the `refactor` (alternate `x`) command [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:24-30]().

| Option | Description |
| :--- | :--- |
| `-public-xml` | File path to a `public.xml` for manual renaming [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:33-34]() |
| `-fix-types` | Boolean flag to enable `TypeNameRefactor` [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:36-37]() |
| `-clean-meta` | Boolean flag to delete `META-INF/` (removes old signatures) [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:39-40]() |

**Sources:** [src/main/java/com/reandroid/apkeditor/refactor/RefactorOptions.java:24-40]()

---

# Page: Protecting APKs

# Protecting APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/protect/Confuser.java](src/main/java/com/reandroid/apkeditor/protect/Confuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/DexArrayPayloadConfuser.java](src/main/java/com/reandroid/apkeditor/protect/DexArrayPayloadConfuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/DexConfuseTask.java](src/main/java/com/reandroid/apkeditor/protect/DexConfuseTask.java)
- [src/main/java/com/reandroid/apkeditor/protect/DexConfuser.java](src/main/java/com/reandroid/apkeditor/protect/DexConfuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/DexStringFogger.java](src/main/java/com/reandroid/apkeditor/protect/DexStringFogger.java)
- [src/main/java/com/reandroid/apkeditor/protect/DirectoryConfuser.java](src/main/java/com/reandroid/apkeditor/protect/DirectoryConfuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/FileNameConfuser.java](src/main/java/com/reandroid/apkeditor/protect/FileNameConfuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java](src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java)
- [src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java](src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java)
- [src/main/java/com/reandroid/apkeditor/protect/Protector.java](src/main/java/com/reandroid/apkeditor/protect/Protector.java)
- [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java](src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java)
- [src/main/java/com/reandroid/apkeditor/protect/TableConfuser.java](src/main/java/com/reandroid/apkeditor/protect/TableConfuser.java)
- [src/main/java/com/reandroid/apkeditor/utils/CyclicIterator.java](src/main/java/com/reandroid/apkeditor/utils/CyclicIterator.java)
- [src/main/resources/protect_dic_dir_name.txt](src/main/resources/protect_dic_dir_name.txt)
- [src/main/resources/protect_dic_file_name.txt](src/main/resources/protect_dic_file_name.txt)

</details>



## Introduction

The APK protection feature of APKEditor provides mechanisms to protect Android application packages against decompilation and reverse engineering attempts. This document explains how to use the protection functionality to obfuscate APK resources, making them more difficult to decompile and analyze.

Protection in APKEditor involves multiple techniques that intentionally confuse or obfuscate different parts of the APK structure, including the Android manifest, resource tables, file and directory names, DEX bytecode, and the underlying ZIP structure.

Sources: [src/main/java/com/reandroid/apkeditor/protect/Protector.java:1-73]()

## Protection Process Overview

The protection process is managed by the `Protector` class, which extends `CommandExecutor`. It loads an `ApkModule` and sequentially executes various "confuser" sub-systems.

### Execution Flow

```mermaid
flowchart TD
    A["Input APK"] --> B["Protector.runCommand()"]
    B --> C["Util.isProtected(module)"]
    C -->|"Not protected"| D["Run protection steps"]
    C -->|"Already protected"| E["Log & Exit"]
    D --> F1["ManifestConfuser.confuse()"]
    D --> F2["DirectoryConfuser.confuse()"]
    D --> F3["FileNameConfuser.confuse()"]
    D --> F4["TableConfuser.confuse()"]
    D --> F5["DexConfuser.confuse()"]
    F1 & F2 & F3 & F4 & F5 --> G["TableBlock.refresh()"]
    G --> H{"ProtectorOptions.confuse_zip?"}
    H -->|"true"| I["ProtectedFileWriter.write()"]
    H -->|"false"| J["ApkModule.writeApk()"]
    I --> K["Protected APK"]
    J --> K
```

Sources: [src/main/java/com/reandroid/apkeditor/protect/Protector.java:46-73]()

## Protection Components

The system architecture bridges the high-level protection commands to specific code entities responsible for data manipulation.

### System Mapping

```mermaid
classDiagram
    class Protector {
        -ApkModule mApkModule
        +runCommand()
    }
    
    class ProtectorOptions {
        +boolean skipManifest
        +boolean confuse_zip
        +int dexLevel
        +Set<String> keepTypes
        +loadDirectoryNameDictionary()
        +loadFileNameDictionary()
    }
    
    class Confuser {
        <<abstract>>
        #Protector protector
        +confuse()*
    }
    
    class DexConfuseTask {
        <<abstract>>
        +confuseLevel()
        +apply(DexClass)
        +apply(DexMethod)*
    }
    
    Protector --> ProtectorOptions : "reads"
    Protector ..> ManifestConfuser : "executes"
    Protector ..> DirectoryConfuser : "executes"
    Protector ..> FileNameConfuser : "executes"
    Protector ..> TableConfuser : "executes"
    Protector ..> DexConfuser : "executes"
    
    Confuser <|-- ManifestConfuser
    Confuser <|-- DirectoryConfuser
    Confuser <|-- FileNameConfuser
    Confuser <|-- TableConfuser
    Confuser <|-- DexConfuser
    
    DexConfuser o-- DexConfuseTask : "manages"
    DexConfuseTask <|-- DexArrayPayloadConfuser
    DexConfuseTask <|-- DexStringFogger
```

Sources: 
- [src/main/java/com/reandroid/apkeditor/protect/Protector.java:24-43]()
- [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:39-58]()
- [src/main/java/com/reandroid/apkeditor/protect/Confuser.java:27-38]()
- [src/main/java/com/reandroid/apkeditor/protect/DexConfuser.java:32-45]()
- [src/main/java/com/reandroid/apkeditor/protect/DexConfuseTask.java:24-53]()

## Confuser Sub-Systems

### ManifestConfuser
The `ManifestConfuser` manipulates the `AndroidManifestBlock` to break standard XML parsers used by decompilers.
*   **placeBadChunk**: Inserts `UnknownResXmlNode` objects with `ChunkType.PACKAGE` or `XML_END_NAMESPACE` at the beginning of the manifest [src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java:96-108]().
*   **confuseAttributes**: Randomizes attribute unit sizes and injects attributes with names containing escaped XML tags like ` >\n  </` to trick text-based parsers [src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java:57-70]().
*   **confuseOffset**: Injects a `ByteArray` of `-1` values into the `ResXmlElement` placeholders to disrupt offset-based reading [src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java:72-95]().

### DirectoryConfuser & FileNameConfuser
These confusers rename resource paths using a `CyclicIterator` fed by dictionaries (default or user-provided).
*   They iterate through `ResFile` entries in the `ApkModule` [src/main/java/com/reandroid/apkeditor/protect/FileNameConfuser.java:41-52]().
*   If a file is stored (uncompressed), it updates the `UncompressedFiles` mapping [src/main/java/com/reandroid/apkeditor/protect/DirectoryConfuser.java:46-48]().
*   They skip types defined in `ProtectorOptions.keepTypes` (defaults to "font") [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:68-74]().

### TableConfuser
The `TableConfuser` targets the `TableBlock` (resources.arsc).
*   **confuseWithUnknownChunk**: Injects an `UnknownChunk` containing repository metadata strings into the `TableBlock`'s first placeholder [src/main/java/com/reandroid/apkeditor/protect/TableConfuser.java:41-60]().
*   **confuseTypeNames**: Swaps standard resource type names (e.g., changing "attr" to "style", "mipmap" to "id") within the `TypeStringPool` to mislead resource resolution tools [src/main/java/com/reandroid/apkeditor/protect/TableConfuser.java:61-82]().

### DexConfuser
The `DexConfuser` applies bytecode-level transformations to `DexFile` objects.
*   It operates based on the `dexLevel` option [src/main/java/com/reandroid/apkeditor/protect/DexConfuser.java:111-128]().
*   **DexArrayPayloadConfuser**: Injects `Opcode.ARRAY_PAYLOAD` instructions with randomized widths and junk data into methods to confuse static analysis [src/main/java/com/reandroid/apkeditor/protect/DexArrayPayloadConfuser.java:39-52]().
*   **DexStringFogger**: A placeholder for string encryption (currently disabled/internal) [src/main/java/com/reandroid/apkeditor/protect/DexStringFogger.java:21-38]().

Sources:
- [src/main/java/com/reandroid/apkeditor/protect/ManifestConfuser.java:45-55]()
- [src/main/java/com/reandroid/apkeditor/protect/TableConfuser.java:36-40]()
- [src/main/java/com/reandroid/apkeditor/protect/DexConfuser.java:48-70]()

## ZIP Structure Confusion

When `-confuse-zip` is enabled, the `ProtectedFileWriter` is used instead of standard APK writing.

### ZIP Confusion Implementation

```mermaid
sequenceDiagram
    participant P as Protector
    participant W as ProtectedFileWriter
    participant AFW as ApkFileWriter
    
    P->>W: write()
    W->>AFW: createApkFileWriter()
    W->>AFW: setHeaderInterceptor(this)
    AFW->>W: onWriteLfh(LocalFileHeader)
    Note over W: If critical file, setEncryption(true)
    AFW->>W: onWriteCeh(CentralEntryHeader)
    Note over W: Sync encryption flag to Central Directory
    AFW->>P: write() completed
```

The `ProtectedFileWriter` implements `HeaderInterceptor` to modify ZIP headers on-the-fly. It marks critical files (`AndroidManifest.xml`, `resources.arsc`, `.dex`, and `.so` libs) as encrypted in both the `LocalFileHeader` and `CentralEntryHeader` [src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java:53-83](). This often prevents standard ZIP extractors from processing the APK, while Android's installer ignores these flags.

Sources: [src/main/java/com/reandroid/apkeditor/protect/ProtectedFileWriter.java:33-51]()

## Protection Options

| Option | Type | Description |
|--------|------|-------------|
| `-skip-manifest` | flag | Disables `ManifestConfuser` [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:41-42]() |
| `-confuse-zip` | flag | Enables `ProtectedFileWriter` for ZIP header manipulation [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:44-45]() |
| `-keep-type` | String | Adds a resource type to the exclusion list (e.g., "layout") [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:47-48]() |
| `-dic-dir-names` | File | Path to a custom directory name dictionary [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:50-51]() |
| `-dic-file-names` | File | Path to a custom file name dictionary [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:53-54]() |
| `-dex-level` | int | Sets the intensity of `DexConfuser` tasks [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:56-57]() |

Sources: [src/main/java/com/reandroid/apkeditor/protect/ProtectorOptions.java:32-58]()

---

# Page: APK Information

# APK Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/info/Info.java](src/main/java/com/reandroid/apkeditor/info/Info.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java](src/main/java/com/reandroid/apkeditor/info/InfoOptions.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java](src/main/java/com/reandroid/apkeditor/info/InfoWriter.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java)

</details>



The APK Information feature of APKEditor provides a comprehensive tool for extracting and displaying detailed information from Android APK files. This functionality allows users to examine package metadata, application components, resources, DEX content, and more without having to decompile the entire application.

## 1. System Overview

The APK Information system is designed to provide flexible, configurable extraction of metadata from APK files with support for multiple output formats. It is implemented as a `CommandExecutor` that processes `InfoOptions`.

### 1.1. Core Class Diagram

The following diagram maps the logical components to their respective classes in the codebase.

```mermaid
classDiagram
    class CommandExecutor {
        <<abstract>>
        +runCommand()*
    }
    class Info {
        -InfoWriter mInfoWriter
        +runCommand()
        -print(ApkModule)
        -printResources(ApkModule)
        -printDex(ApkModule)
        -getInfoWriter()
    }
    class InfoOptions {
        +String type
        +boolean verbose
        +boolean packageName
        +boolean resources
        +boolean dex
        +validateValues()
        +newCommandExecutor()
    }
    class InfoWriter {
        <<abstract>>
        #Writer writer
        +writeStringPool(String, StringPool)
        +writeXmlDocument(String, ResXmlDocument)
        +writeDexInfo(DexDirectory)
        +writeResources(ResourceEntry, boolean)
        +flush()
    }
    
    CommandExecutor <|-- Info
    Info o-- InfoOptions : uses
    Info o-- InfoWriter : delegates to
    InfoWriter <|-- InfoWriterJson
    InfoWriter <|-- InfoWriterXml
    InfoWriter <|-- InfoWriterText
```

Sources: [src/main/java/com/reandroid/apkeditor/info/Info.java:45-50](), [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:36-126](), [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:37-41]()

## 2. Information Extraction Flow

The extraction process begins by loading an `ApkModule`. The `Info` executor then iterates through requested metadata types (Manifest, Resources, DEX, etc.) and uses an `InfoWriter` implementation to format the output.

```mermaid
sequenceDiagram
    participant User
    participant Info as "Info Executor"
    participant ApkModule as "ApkModule (REAndroid)"
    participant Writer as "InfoWriter Implementation"
    
    User->>Info: runCommand()
    Info->>ApkModule: loadApkFile(inputFile, frameworks)
    
    Note over Info, ApkModule: Extraction Phase
    Info->>ApkModule: getAndroidManifest()
    Info->>Writer: writeNameValue("package", packageName)
    
    alt resources flag enabled
        Info->>ApkModule: getTableBlock()
        Info->>Writer: writeResources(packageBlock, filters, verbose)
    end
    
    alt dex flag enabled
        Info->>ApkModule: getZipEntryMap()
        Info->>Writer: writeDexInfo(dexDirectory)
    end
    
    Info->>Writer: flush()
    Info->>Writer: close()
```

Sources: [src/main/java/com/reandroid/apkeditor/info/Info.java:52-75](), [src/main/java/com/reandroid/apkeditor/info/Info.java:76-107](), [src/main/java/com/reandroid/apkeditor/info/Info.java:119-133]()

## 3. Command-Line Options

The `InfoOptions` class defines the flags available for the `info` command. It extends `OptionsWithFramework` to allow resource resolution against framework APKs.

| Option | Flag | Description |
|--------|------|-------------|
| Output Type | `-t` | Supports `text`, `json`, or `xml` [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:38-39]() |
| Verbose | `-v` | Enables detailed resource entry printing [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:41-42]() |
| Resources | `-resources` | Prints the entire resource table [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:80-81]() |
| DEX Info | `-dex` | Prints DEX version and string markers [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:87-88]() |
| Signatures | `-signatures` | Extracts certificate info from `ApkSignatureBlock` [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:90-91]() |
| XML Tree | `-xmltree` | Dumps the structure of a specific XML file [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:101-102]() |

### 3.1. Default Behavior
If no specific info flags are provided, `initializeDefaults()` enables a standard set of metadata: app name, icon, activities, package name, and version info [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:166-180]().

## 4. InfoWriter Implementations

The `InfoWriter` base class provides common utilities for value decoding and base64 encoding [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:93-112]().

### 4.1. InfoWriterText
Produces human-readable output, often mimicking the style of Android's `aapt dump`. It uses manual indentation and prefix labels (e.g., `E:` for elements, `A:` for attributes) [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:100-115]().

### 4.2. InfoWriterXml
Uses `KXmlSerializer` to generate structured XML. It can serialize entire `ResXmlDocument` objects by delegating to the document's own `serialize` method [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:89-110]().

### 4.3. InfoWriterJson
Utilizes `JSONWriter` and `JSONObject`. It is particularly useful for programmatic analysis of resource tables. For complex entries (bags), it serializes parent IDs and child map arrays [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:170-176]().

## 5. Implementation Details

### 5.1. DEX Information Extraction
DEX info extraction is optimized to only load string data required for identifying DEX markers (like `D8` or `R8` metadata), rather than parsing the entire bytecode [src/main/java/com/reandroid/apkeditor/info/Info.java:140-142]().

### 5.2. Resource Resolution
When a specific resource is requested via `-res`, the system can accept hex IDs or reference strings (e.g., `@string/app_name`). It uses `ValueCoder.encode` for hex and `ReferenceString.parseReference` for named resources [src/main/java/com/reandroid/apkeditor/info/Info.java:172-184]().

### 5.3. Output Validation
`InfoOptions` validates that the output file extension matches the selected `-t` format. For example, if `-t json` is selected, the output file must end in `.json` [src/main/java/com/reandroid/apkeditor/info/InfoOptions.java:145-164]().

Sources: [src/main/java/com/reandroid/apkeditor/info/Info.java:45-192](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:41-176](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:43-185](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:48-176]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java](src/main/java/com/reandroid/apkeditor/info/InfoWriter.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



This page documents the various output formats available in APKEditor for displaying and exporting APK information and decompiled resources. When using the `info` command or the `decode` command, APKEditor allows outputting data in different structured formats to facilitate both human readability and machine processing.

## Output Format Architecture

APKEditor implements a Strategy pattern for handling different output formats, primarily through the `InfoWriter` hierarchy for the `info` command. The abstract `InfoWriter` class defines the interface for all output writers, which is then implemented by format-specific classes.

### InfoWriter Class Hierarchy

```mermaid
classDiagram
    class "InfoWriter" {
        <<abstract>>
        +writeStringPool(String, StringPool)
        +writeXmlDocument(String, ResXmlDocument)
        +writeCertificates(List~CertificateBlock~, boolean)
        +writeDexInfo(DexFile, boolean)
        +writeResources(ResourceEntry, boolean)
        +writePackageNames(Collection~PackageBlock~)
        +writeEntries(String, List~Entry~)
        +writeArray(String, Object[])
        +writeNameValue(String, Object)
        +flush()
    }
    
    class "InfoWriterJson" {
        -JSONWriter mJsonWriter
        -JSONObject mJsonObject
        +writeResources(PackageBlock, List~String~, boolean)
        +writeEntry(Entry)
    }
    
    class "InfoWriterXml" {
        -KXmlSerializer mSerializer
        -int mIndent
        +writeDexLayout(KXmlSerializer, DexLayout)
        +writeSectionInfo(KXmlSerializer, DexLayout)
    }
    
    class "InfoWriterText" {
        +writeElement(ResXmlElement)
        +writeAttribute(int, ResXmlAttribute)
    }
    
    "InfoWriter" <|-- "InfoWriterJson"
    "InfoWriter" <|-- "InfoWriterXml"
    "InfoWriter" <|-- "InfoWriterText"
```

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:37-72](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:41-52](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:48-55](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:43-47]()

## Available Output Formats

APKEditor supports several primary output formats defined in `DecompileOptions` and `InfoOptions`:

1.  **XML Format (`-t xml`)**: The default format for decompilation. It converts binary Android XMLs back to readable XML and extracts resources into `res/values/` files. [XML and Text Output](#4.1).
2.  **JSON Format (`-t json`)**: Represents the entire resource table, manifest, and DEX markers as a JSON structure. [JSON Output](#4.2).
3.  **Text Format**: Used primarily by the `info` command for console-friendly, indented plain-text output.
4.  **Raw Format (`-t raw`)**: Keeps resources in their original binary format but organizes them into a directory structure.
5.  **Signature Format (`-t sig`)**: Specifically used to dump or restore APK signature blocks and certificates.

### Decompile Type Selection

The `-t` flag in `DecompileOptions` controls the output strategy used by the `Decompiler`.

```mermaid
graph LR
    subgraph "DecompileOptions"
        TYPE_XML["TYPE_XML (xml)"]
        TYPE_JSON["TYPE_JSON (json)"]
        TYPE_RAW["TYPE_RAW (raw)"]
        TYPE_SIG["TYPE_SIG (sig)"]
    end

    TYPE_XML --> XML_OUT["ResXmlDocument / res/values/*.xml"]
    TYPE_JSON --> JSON_OUT["ResourceTable.json / split-json"]
    TYPE_RAW --> RAW_OUT["Binary .arsc / .xml / .png"]
    TYPE_SIG --> SIG_OUT["Signature Block / .cer"]
```

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:46-55](), [src/main/resources/strings/strings.properties:42-44]()

## Format Details

### XML and Text Output
The XML format is designed for compatibility with standard Android build tools. It uses `KXmlSerializer` to reconstruct the `ResXmlDocument` hierarchy. The Text format, implemented in `InfoWriterText`, provides a "dump" style view of internal structures like the `StringPool`.

- **String Pool**: Lists unique strings, their encoding (UTF-8/UTF-16), and styles.
- **Manifest**: Serializes `ResXmlElement` and `ResXmlAttribute` into a standard readable format.

For details, see [XML and Text Output](#4.1).

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:50-83](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:58-87]()

### JSON Output
The JSON format is generated by `InfoWriterJson`. It is highly structured and ideal for automated tools. It includes `DexFile` versions, `Marker` objects (DEX markers), and full `PackageBlock` contents.

- **Split JSON**: Large resource tables can be partitioned using the `-split-json` flag to avoid massive single files.
- **DEX Markers**: Captures toolchain information (e.g., R8, D8 versioning) embedded in DEX files.

For details, see [JSON Output](#4.2).

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:89-99](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:57-58]()

### Signature and Raw Formats
- **Raw**: Useful for debugging resource obfuscation or when the user wants to manually handle binary resources without decompilation overhead.
- **Sig**: Targeted at signature migration. It allows extracting the `ApkSignatureBlock` and `CertificateBlock` into a directory, which can later be restored during the build process using `-sig`.

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:43-49](), [src/main/resources/strings/strings.properties:32]()

## Common Implementation Details

All `InfoWriter` implementations utilize shared logic for processing low-level ARSC and DEX entities:

1.  **Value Resolution**: `getValueAsString(Value)` handles the conversion of `ValueType.REFERENCE`, `ValueType.ATTRIBUTE`, and `ValueType.STRING` into their textual representation.
2.  **Hex Formatting**: Uses `HexUtil` for consistent 8-digit hexadecimal resource IDs (e.g., `0x7f010000`).
3.  **Base64 Support**: Certificates can be optionally output as Base64 strings using `toBase64(byte[])`.

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:93-112](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:80-82]()

---

# Page: XML and Text Output

# XML and Text Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java](src/main/java/com/reandroid/apkeditor/info/InfoWriter.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java)

</details>



The `InfoWriterXml` and `InfoWriterText` classes are specialized implementations of the `InfoWriter` base class. They are responsible for serializing internal Android binary structures—such as the Resource Table (`.arsc`), Binary XML (e.g., `AndroidManifest.xml`), and DEX headers—into human-readable or machine-parsable formats.

### Core Architecture

The output system follows a provider pattern where `InfoWriter` defines the contract for various APK components, and subclasses handle the specific formatting logic.

#### InfoWriter Class Hierarchy
The following diagram illustrates how the system bridges high-level APK components to specific output implementations.

**Title: InfoWriter Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["APK Metadata"]
        B["Resource Table"]
        C["Binary XML"]
        D["DEX Information"]
    end

    subgraph "Code Entity Space (com.reandroid.apkeditor.info)"
        direction TB
        E["InfoWriter (Abstract)"]
        F["InfoWriterText"]
        G["InfoWriterXml"]
        
        E -- "defines" --> H["writeStringPool()"]
        E -- "defines" --> I["writeXmlDocument()"]
        E -- "defines" --> J["writeDexInfo()"]
        E -- "defines" --> K["writeResources()"]

        F -- "implements" --> E
        G -- "implements" --> E

        H -.-> L["StringPool"]
        I -.-> M["ResXmlDocument"]
        J -.-> N["DexFile"]
        K -.-> O["ResourceEntry"]
    end

    A --- E
    B --- K
    C --- I
    D --- J
```
**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:37-72](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:43-43](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:48-48]()

---

### XML Output (InfoWriterXml)

`InfoWriterXml` utilizes `KXmlSerializer` to produce structured XML documents. It is designed for programmatic analysis and precise representation of resource attributes.

#### 1. String Pool Representation
The string pool is serialized with metadata including the count of unique strings, style count, and encoding (UTF-8 vs UTF-16).
- **Tag:** `<string-pool>`
- **Attributes:** `source`, `count`, `styles`, `sorted`, `utf8`, `bytes` [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml:65-71]()
- **Children:** `<string>` tags containing the raw text and the `id` (index) [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml:77-80]()

#### 2. Resource Table Layout
Resources are grouped by their package and type. The writer handles both simple values and complex "bag" resources (e.g., styles, arrays).
- **Resource Entry:** Represented by the `<resource>` tag, including the hex `id`, `type`, and `name` [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml:34-39]().
- **Configurations:** Each configuration (qualifier set) is wrapped in a `<config>` tag [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:124-124]().
- **Values vs Bags:** Simple values use the `<value>` tag, while complex maps use `<bag>` and `<item>` tags [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:125-127]().

#### 3. Binary XML Serialization
For documents like `AndroidManifest.xml`, the writer uses `ResXmlDocument.serialize()`. If a `PackageBlock` is available, it attempts to decode resource IDs back into their named references (e.g., `@string/app_name`) [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml:89-106]().

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:58-110](), [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:120-129]()

---

### Text Output (InfoWriterText)

`InfoWriterText` produces a CLI-friendly format similar to Android's `aapt dump` output. It uses indentation and prefixes to denote structure.

#### Data Flow: Binary XML to Text
The following diagram details how `InfoWriterText` traverses a `ResXmlDocument` to produce a tree-like text output.

**Title: Text Serialization Data Flow**
```mermaid
sequenceDiagram
    participant D as ResXmlDocument
    participant W as InfoWriterText
    participant T as Writer (Output)

    W->>D: iterator()
    loop For each ResXmlNode
        alt is ResXmlElement
            W->>W: writeElement(element)
            W->>T: write("E: " + name + line)
            loop For each ResXmlAttribute
                W->>W: writeAttribute(attr)
                W->>T: write("A: " + name + "=" + value)
            end
        else is ResXmlTextNode
            W->>W: writeTextNode(text)
            W->>T: write("T: " + text)
        end
    end
```
**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:86-139]()

#### Output Syntax Conventions
| Prefix | Description | Example |
| :--- | :--- | :--- |
| `N:` | Namespace declaration | `N: android=http://schemas.android.com/apk/res/android` |
| `E:` | XML Element | `E: manifest (line=1)` |
| `A:` | XML Attribute | `A: android:versionCode(0x0101021b)="1"` |
| `T:` | Text Content | `T: "sample text"` |

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:110-152]()

---

### Shared Serialization Logic

Both writers rely on static utility methods in the `InfoWriter` base class to handle common Android data types.

#### Value Decoding
The method `getValueAsString(Value value)` determines how to represent a resource value based on its `ValueType`:
- **Strings:** Returns the direct string from the pool [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:95-97]().
- **References:** Prefixes with `@0x` for resource IDs [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:105-107]().
- **Attributes:** Prefixes with `?0x` for theme attributes [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:102-104]().
- **Generic:** Uses `ValueCoder.decode()` for booleans, integers, and dimensions [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:98-101]().

#### DEX and Signature Info
- **DEX Info:** Iterates through `DexLayout` sections (StringId, TypeId, ProtoId, etc.) and markers (e.g., R8/D8 version info) [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml:124-175]().
- **Certificates:** Prints certificate details and optionally appends Base64 encoded raw bytes using `toBase64(byte[] bytes)` [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:110-112]().

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:93-112](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:124-148]()

---

# Page: JSON Output

# JSON Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java](src/main/java/com/reandroid/apkeditor/info/InfoWriter.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java)

</details>



The `InfoWriterJson` class provides a structured JSON representation of APK components, including the resource table, manifest (XML), DEX file metadata, and security certificates. This format is designed for programmatic consumption and detailed inspection of APK internals.

## Overview

JSON output is triggered by the `info` command or by selecting `TYPE_JSON` in the `DecompileOptions` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:49-49](). The implementation relies on the `com.reandroid.json` package to stream or buffer JSON data.

### Data Flow: Code to JSON

The following diagram illustrates how various APK components are mapped to JSON structures through the `InfoWriterJson` implementation.

**Component Serialization Flow**
```mermaid
graph TD
    subgraph "Input Code Entities"
        PB["PackageBlock"]
        XDoc["ResXmlDocument"]
        DF["DexFile"]
        SP["StringPool"]
    end

    subgraph "InfoWriterJson Logic"
        IWJ["InfoWriterJson"]
        JW["JSONWriter"]
        JO["JSONObject"]
    end

    subgraph "JSON Output Structure"
        J_Res["'types': [] / 'entries': []"]
        J_Xml["'document': {}"]
        J_Dex["'markers': []"]
        J_SP["'strings': []"]
    end

    PB -- "writeResources()" --> IWJ
    XDoc -- "writeXmlDocument()" --> IWJ
    DF -- "writeDexInfo()" --> IWJ
    SP -- "writeStringPool()" --> IWJ

    IWJ -- "mJsonWriter.key().value()" --> JW
    IWJ -- "mJsonObject.put()" --> JO

    JW --> J_Res
    JW --> J_Xml
    JW --> J_Dex
    JO --> J_SP
```
**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:41-52](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:55-101]()

## Resource Table Serialization

The resource table is serialized by traversing `PackageBlock`, `SpecTypePair`, and `ResourceEntry` entities.

### Package and Type Structure
`InfoWriterJson` sorts resource types before writing [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:102-102](). Each package is represented by its ID and name, containing an array of types. Each type contains an array of resource entries.

### Entry and Configuration Detail
Each `ResourceEntry` includes:
*   **ID**: The full 32-bit resource ID [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:136-136]().
*   **Type**: The resource type name (e.g., `string`, `drawable`) [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:137-137]().
*   **Name**: The entry name [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:138-138]().
*   **Configs**: An array of configurations (qualifiers) and their values [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:140-142]().

The writer distinguishes between simple and complex (bag) entries:
*   **Simple Entries**: Written via `writeResEntry`, capturing the qualifier and the decoded string value [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:160-169]().
*   **Complex Entries**: Written via `writeBagEntry`, including the parent ID and an array of items (map entries) [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:170-176]().

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:101-176](), [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:93-109]()

## DEX and Manifest Information

### DEX Section Info
The `writeDexInfo` method extracts metadata from `DexFile` objects. It includes:
*   **Header Info**: File name and DEX version [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:91-92]().
*   **Markers**: An array of `Marker` objects (e.g., R8, D8, Proguard info) converted to JSON objects [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:93-97]().

### Manifest and XML
`ResXmlDocument` objects (used for `AndroidManifest.xml` and layout files) are serialized into a `document` key using the internal `toJson()` method of the `ResXmlDocument` class [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:67-72]().

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:89-99](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:67-72]()

## Split-JSON Mode

Large resource tables can result in massive JSON files that are difficult to parse in memory. The `DecompileOptions` class provides a `-split-json` flag [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:57-58]().

When this mode is enabled during decompilation, the `Decompiler` partitions the resource table. Instead of a single monolithic JSON file, the output is distributed into a directory structure, typically separating resources by package or type, ensuring that each individual JSON file remains manageable.

**Decompile Option Mapping**
| Flag | Field | Description |
| :--- | :--- | :--- |
| `-t json` | `type` | Sets the output format to JSON. |
| `-split-json` | `splitJson` | Enables partitioning of large resource tables. |

**System Entity Association**
```mermaid
classDiagram
    class DecompileOptions {
        +String type
        +boolean splitJson
        +newCommandExecutor()
    }
    class InfoWriterJson {
        -JSONWriter mJsonWriter
        -JSONObject mJsonObject
        +writeResources(PackageBlock, List, boolean)
        +writeDexInfo(DexFile, boolean)
    }
    class InfoWriter {
        <<abstract>>
        +getValueAsString(Value)
        +toBase64(byte[])
    }

    DecompileOptions ..> InfoWriterJson : triggers via Decompiler
    InfoWriterJson --|> InfoWriter : extends
```
**Sources:** [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44-58](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:41-43](), [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:37-41]()

## String Pool Representation

The `writeStringPool` method provides metadata about the APK's string pools (either from `resources.arsc` or XML documents).

| Key | Description | Source |
| :--- | :--- | :--- |
| `source` | Origin of the pool (e.g., file path) | [InfoWriterJson.java:57]() |
| `count` | Total number of strings | [InfoWriterJson.java:58]() |
| `styles` | Number of spanned styles | [InfoWriterJson.java:59]() |
| `utf8` | Boolean indicating UTF-8 encoding | [InfoWriterJson.java:61]() |
| `strings` | Array of actual string values | [InfoWriterJson.java:63]() |

**Sources:** [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:55-65]()

---

# Page: Smali Compilation System

# Smali Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/smali.jar](libs/smali.jar)
- [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java](src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java](src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java](src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java](src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java)

</details>



The Smali Compilation System is a core component of APKEditor that handles the conversion between Dalvik bytecode (DEX files) and human-readable Smali assembly code. This system provides both compilation (Smali to DEX) and decompilation (DEX to Smali) capabilities, essential for APKEditor's ability to modify Android applications at the code level.

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:37-71](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:48-121]()

## System Architecture

The Smali Compilation System consists of two primary components that implement different interfaces in the APK module system. It features a dual-engine architecture, allowing users to choose between a native internal library or the industry-standard JesusFreke (smali/baksmali) tools.

### Code Entity Relationship
The following diagram maps the high-level system components to their specific class implementations and interfaces.

```mermaid
classDiagram
    class "DexEncoder" {
        <<interface>>
        +buildDexFiles(ApkModuleEncoder, File)
    }
    
    class "DexDecoder" {
        <<interface>>
        +decodeDex(DexFileInputSource, File)
        +decodeDex(ApkModule, File)
    }
    
    class "SmaliCompiler" {
        -BuildOptions buildOptions
        -APKLogger apkLogger
        -Integer minSdkVersion
        +buildDexFiles(ApkModuleEncoder, File)
        -buildWithJesusFreke(String, File, File)
        -buildWithInternalLib(String, File, File)
    }
    
    class "SmaliDecompiler" {
        -TableBlock tableBlock
        -DecompileOptions decompileOptions
        -ResourceComment mComment
        -APKLogger apkLogger
        +decodeDex(DexFileInputSource, File)
        -disassembleWithJesusFrekeLib(DexFileInputSource, File)
        -disassembleWithInternalDexLib(DexFileInputSource, File)
    }
    
    DexEncoder <|.. "SmaliCompiler"
    DexDecoder <|.. "SmaliDecompiler"
```

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:37-45](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:48-61]()

## Dual-Engine Integration

The system supports two implementation backends for both compilation and decompilation:

1.  **Internal DEX Library**: A native implementation within the REAndroid framework. It is often faster and better integrated with the `TableBlock` for resource resolution.
2.  **JesusFreke (JF)**: Utilizes the `smali.jar` [libs/smali.jar:1-58]() and `baksmali` libraries for maximum compatibility with standard Android development tools.

### Backend Selection Logic
The selection is driven by `DecompileOptions.dexLib` [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:65-69]() and `BuildOptions.dexLib` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:82-86]().

```mermaid
graph TD
    subgraph "Logic Flow"
        Start["Process Request"]
        CheckLib{"Is Internal?"}
        JF["JesusFreke Engine"]
        Internal["Internal Engine"]
    end
    
    subgraph "Code Entities"
        SmaliCompiler["SmaliCompiler"]
        SmaliDecompiler["SmaliDecompiler"]
        JF_Lib["org.jf.smali.Smali / Baksmali"]
        Internal_Lib["com.reandroid.dex.model.DexFile"]
    end
    
    Start --> CheckLib
    CheckLib -- "No" --> JF
    CheckLib -- "Yes" --> Internal
    
    JF --> JF_Lib
    Internal --> Internal_Lib
    
    SmaliCompiler -.-> CheckLib
    SmaliDecompiler -.-> CheckLib
```

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:82-86](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:64-70]()

## Smali Compilation

The `SmaliCompiler` converts Smali source files back into `classes.dex` files. It includes a caching mechanism that checks file modification times to skip unnecessary assembly steps. It also maps Android API levels to specific DEX versions (e.g., API 24 maps to DEX 037).

For details, see [Smali Compiler](#5.1).

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:125-149](), [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:184-208]()

## Smali Decompilation

The `SmaliDecompiler` disassembles DEX files into Smali code. A key feature is the `ResourceComment` class, which implements `CommentProvider` to annotate Smali code with human-readable resource names (e.g., `@string/app_name`) instead of raw hex IDs. It also supports memory optimization by loading minimal DEX structures when full decompilation isn't required.

For details, see [Smali Decompiler](#5.2).

Sources: [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:29-57](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:130-141]()

## Utility and Support Classes

*   **SmaliUtil**: Provides helper methods for identifying `classes.dex` naming patterns and sorting DEX files numerically. [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:22-70]()
*   **ResourceComment**: Bridges the gap between the `TableBlock` (resources) and the Smali output, allowing the decompiler to resolve resource IDs to their references and even their string values. [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:58-93]()

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:1-73](), [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:1-123]()

---

# Page: Smali Compiler

# Smali Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ARSCLib.jar](libs/ARSCLib.jar)
- [libs/smali.jar](libs/smali.jar)
- [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java](src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java](src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java](src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java)

</details>



The `SmaliCompiler` class is responsible for the assembly of Smali source files into Dalvik Executable (DEX) files. It serves as the bridge between the human-readable Smali directory structure and the binary DEX format required for APK building. It implements the `DexEncoder` interface, allowing it to integrate into the `ApkModuleEncoder` pipeline [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:37-37]().

## DEX Assembly Pipeline

The compilation process begins by scanning the "smali" directory within the project root [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:49-49](). The compiler identifies directories named `classes`, `classes2`, etc., and sorts them to ensure consistent DEX numbering [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:155-173]().

### Compilation Flow
1.  **Manifest Analysis**: The compiler retrieves the `minSdkVersion` from the `AndroidManifestBlock`. If not found, it defaults to API 24 [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:53-59]().
2.  **Directory Mapping**: It lists all valid Smali directories using `SmaliUtil.isClassesDir` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:61-61]().
3.  **Caching Check**: For each directory, it checks if a valid cached DEX file exists in the `.cache` folder [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:73-80]().
4.  **Engine Selection**: Based on `BuildOptions`, it routes the assembly to either the JesusFreke (standard smali.jar) or the Internal library [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:81-86]().

### Assembly Process Diagram
The following diagram illustrates the flow from Smali source directories to the final `InputSource` list.

**DEX Assembly Pipeline**
```mermaid
graph TD
    "SmaliCompiler:buildDexFiles()" -- "listClassesDirectories()" --> "SmaliDir[smali/]"
    "SmaliDir" --> "D1[smali/classes/]"
    "SmaliDir" --> "D2[smali/classes2/]"
    "D1" -- "toDexCache()" --> "CacheCheck{Is Modified?}"
    "CacheCheck" -- "No" --> "CachedFile[FileInputSource(.cache/classes.dex)]"
    "CacheCheck" -- "Yes" --> "EngineSelect{dexLib Option}"
    "EngineSelect" -- "INTERNAL" --> "InternalLib[DexFile.parseSmaliDirectory()]"
    "EngineSelect" -- "JESUS_FREKE" --> "JF[Smali.assemble()]"
    "InternalLib" --> "Output[FileInputSource]"
    "JF" --> "Output"
```
**Sources:** [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:48-86](), [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:46-51]()

## Dual-Engine Architecture

`SmaliCompiler` supports two distinct compilation paths. The choice is governed by the `BuildOptions.dexLib` flag [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:82-82]().

### JesusFreke (External)
This path uses the standard `org.jf.smali` library. It is the most compatible with existing Smali syntax and supports features like `DexMarker` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:87-107]().
*   **API Level**: Passed to `SmaliOptions.apiLevel` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:100-101]().
*   **Markers**: If a `marker.dat` file exists in the Smali directory, it is included via `smaliOptions.markersListFile` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:92-95]().

### Internal Library
This path uses the `com.reandroid.dex` package. It is optimized for speed and integration with the REAndroid ecosystem [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:108-123]().
*   **Process**: It creates a `DexFile` object, sets the version based on API level, and calls `parseSmaliDirectory` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:110-118]().
*   **DEX Versioning**: Automatically maps Android API levels to DEX magic versions (e.g., API <= 23 maps to DEX 035) [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:184-187]().

**Sources:** [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:87-123](), [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:184-190]()

## Caching Mechanism

To optimize build times, the compiler implements a file-based cache located in the `.cache` directory [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:72-72]().

| Feature | Implementation |
| :--- | :--- |
| **Cache Location** | ProjectRoot + `.cache/` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:151-153]() |
| **Invalidation** | Returns `true` if any file in the Smali directory has a `lastModified` timestamp newer than the cached DEX [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:132-149]() |
| **Bypass** | Can be forced to recompile using `buildOptions.noCache` [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:126-126]() |

**Sources:** [src/main/java/com/reandroid/apkeditor/smali/SmaliCompiler.java:125-154](), [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:72-72]()

## SmaliUtil and ResourceComment

### SmaliUtil Helpers
`SmaliUtil` provides static utility methods for managing DEX file naming and sorting:
*   **getDexNumber**: Extracts the integer from names like `classes2.dex` or `classes3` [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:52-70]().
*   **sortDexFiles**: Ensures `classes.dex` (index 0) comes before `classes2.dex` [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:24-39]().
*   **getDexFileName**: Converts an index back to a standard filename (e.g., `0 -> classes.dex`) [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:40-45]().

### ResourceComment
During disassembly (and utilized by the compiler's ecosystem), `ResourceComment` extends the JesusFreke `CommentProvider`. It annotates Smali code with human-readable resource names and values [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:29-29]().

*   **Resolution**: It takes a resource ID (e.g., `0x7f010001`) and looks it up in the `TableBlock` [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:59-59]().
*   **Value Preview**: If the resource is a string or scalar value, it appends a truncated preview of the value to the Smali comment [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:85-92]().

**Code Entity Relationship**
```mermaid
classDiagram
    class SmaliCompiler {
        +buildDexFiles(encoder, mainDir)
        -buildWithJesusFreke()
        -buildWithInternalLib()
    }
    class SmaliUtil {
        +getDexNumber(String)
        +sortDexFiles(List)
    }
    class ResourceComment {
        +getComment(int resourceId)
        -buildComment(int)
    }
    SmaliCompiler ..> SmaliUtil : uses
    ResourceComment ..> "com.reandroid.arsc.chunk.TableBlock" : resolves IDs
```

**Sources:** [src/main/java/com/reandroid/apkeditor/smali/SmaliUtil.java:22-73](), [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:29-57](), [src/main/java/com/reandroid/apkeditor/smali/ResourceComment.java:58-93]()

---

# Page: Smali Decompiler

# Smali Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java](src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java)

</details>



The `SmaliDecompiler` class is the central component for converting DEX binary files into human-readable Smali disassembly. It supports two distinct disassembly engines: an internal high-performance engine and the industry-standard JesusFreke (baksmali) engine [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:64-70]().

## Overview and Disassembly Pipeline

The decompiler implements the `DexDecoder` interface, allowing it to be plugged into the general APK decompilation workflow [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:48-48](). It manages resource ID resolution, debug information stripping, and annotation removal during the disassembly process.

### Disassembly Engine Selection
Users can toggle between engines via `DecompileOptions.dexLib` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:84-91]():
*   **Internal Engine (`internal`)**: Uses the REAndroid DEX library for optimized memory usage and faster processing [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:156-173]().
*   **JesusFreke Engine (`jf`)**: Uses the standard `baksmali` library for maximum compatibility [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:142-155]().

### Smali Disassembly Data Flow
The following diagram illustrates how `SmaliDecompiler` processes an `ApkModule` into Smali source files.

**Smali Disassembly Pipeline**
```mermaid
graph TD
    "ApkModule" -- "listDexFiles()" --> "DexFileInputSource"
    "DexFileInputSource" -- "openStream()" --> "SmaliDecompiler"
    
    subgraph "SmaliDecompiler::decodeDex"
        "SmaliDecompiler" -- "Check dexLib" --> "EngineBranch{Engine?}"
        "EngineBranch" -- "internal" --> "disassembleWithInternalDexLib"
        "EngineBranch" -- "jf" --> "disassembleWithJesusFrekeLib"
        
        "disassembleWithInternalDexLib" --> "DexFile::read"
        "DexFile::read" --> "removeAnnotations"
        "removeAnnotations" --> "isDebugRemoved"
        "isDebugRemoved" --> "DexFile::writeSmali"
        
        "disassembleWithJesusFrekeLib" --> "BaksmaliOptions"
        "BaksmaliOptions" --> "Baksmali::disassembleDexFile"
    end
    
    "DexFile::writeSmali" --> "SmaliFiles[.smali]"
    "Baksmali::disassembleDexFile" --> "SmaliFiles[.smali]"
```
Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:63-121](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:142-173]()

## Memory Optimization: Minimal DEX Loading

To handle APKs with a large number of DEX files without exhausting heap memory, the `SmaliDecompiler` employs a "minimal loading" strategy. When the number of DEX files exceeds the `loadDex` threshold (default is 3), the system avoids loading full DEX structures into memory [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:80-92]().

If detailed comments are required but memory is constrained, the decompiler uses `SectionType.minimal()` to load only the essential structures (like String and Type IDs) necessary for generating resource ID comments, without loading method bodies or bytecode [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:130-141]().

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:78-92](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:130-141](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:81-82]()

## Feature Set

### Resource ID Comments
The decompiler integrates with the APK's `TableBlock` to resolve hex constants (e.g., `0x7f010001`) back to their resource names (e.g., `@string/app_name`). This is managed by the `ResourceComment` class and applied via `SmaliWriterSetting` [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:58-61](), [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:109-110]().

### Comment Levels
Disassembly verbosity is controlled via `commentLevel` in `DecompileOptions` [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:96-106]():

| Level | Description |
| :--- | :--- |
| `off` | No comments generated. |
| `basic` | Basic resource ID resolution. |
| `detail` | Includes class and field information. |
| `full` | Maximum verbosity, including all available metadata. |

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:133-160](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:167-171]()

### Debug and Annotation Stripping
The decompiler can modify the DEX content on-the-fly before disassembly:
*   **Debug Stripping**: If `noDexDebug` is enabled, the `SectionType.DEBUG_INFO` is filtered out during the read process [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:157-163]().
*   **Annotation Removal**: Specific annotations can be removed by passing a list of type descriptors to `removeAnnotations()` [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:170-170]().

## Key Implementation Components

**Component Interaction Diagram**
```mermaid
classDiagram
    class DexDecoder {
        <<interface>>
        +decodeDex(inputSource, mainDir)
    }
    class SmaliDecompiler {
        -TableBlock tableBlock
        -DecompileOptions decompileOptions
        -SmaliWriterSetting smaliWriterSetting
        +decodeDex(apkModule, mainDirectory)
        -disassembleWithInternalDexLib(inputSource, mainDir)
        -loadMinimalDexForComment(apkModule)
    }
    class DecompileOptions {
        +String dexLib
        +int loadDex
        +String commentLevel
        +boolean noDexDebug
        +List~String~ removeAnnotations
    }
    class ResourceComment {
        +getComment(int resourceId)
    }

    DexDecoder <|.. SmaliDecompiler
    SmaliDecompiler --> DecompileOptions : uses
    SmaliDecompiler --> ResourceComment : provides comments
    SmaliDecompiler --> SmaliWriterSetting : configures
```
Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:48-61](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:44-115]()

### Function Reference

| Function | Purpose |
| :--- | :--- |
| `decodeDex(ApkModule, File)` | Orchestrates the disassembly of all DEX files within an APK module [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:72-121](). |
| `loadMinimalDexForComment()` | Loads only the `MapList` and essential identifiers to save memory while still allowing resource resolution [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:130-141](). |
| `getSmaliWriterSetting()` | Configures the internal Smali writer with register formatting and comment providers [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:236-251](). |
| `writeDexCache()` | Saves a copy of the raw DEX file in the output directory for later re-assembly [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:191-205](). |

Sources: [src/main/java/com/reandroid/apkeditor/smali/SmaliDecompiler.java:72-251]()

---

# Page: Glossary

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