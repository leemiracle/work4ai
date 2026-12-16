<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 2 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)

</details>



This document provides a high-level overview of the Apktool Command Line Interface (CLI), centered around the `brut.apktool.Main` entry point [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48](). The CLI parses shell arguments, configures execution parameters via the `Config` object [brut.androlib/Config.java:22-84](), and routes requests to core library components such as `ApkDecoder` [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-60]() and `ApkBuilder` [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-60]().

---

## Purpose and Scope

This page serves as the parent overview for Apktool's command-line processing. It outlines command routing, execution flow, and how commands interface with the underlying library. 

For detailed technical implementations of option parsing, argument validation, and flag mappings, see [Command Options and Argument Parsing](#2.1). For details on framework installation, storage directories, and tag management, see [Framework Management Commands](#2.2).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48]()
- [brut.androlib/Config.java:22-84]()
- [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-60]()
- [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-60]()

---

## System Overview and Entry Point

The CLI execution begins in `brut.apktool.Main.main(String[] args)`. The main method inspects the command-line arguments, sets up logging levels, and dispatches execution to specific command handlers. Parameters are encapsulated within a `Config` instance that governs options across decoding, building, and framework operations.

### Diagram: CLI System Context

```mermaid
flowchart TB
    subgraph "CLI Layer"
        User["User"]
        apktool_script["apktool shell/bat script"]
        Main_java["brut.apktool.Main"]
    end

    subgraph "Core Library"
        ApkDecoder["brut.androlib.ApkDecoder"]
        ApkBuilder["brut.androlib.ApkBuilder"]
        Framework["brut.androlib.res.Framework"]
        Config["brut.androlib.Config"]
    end

    User --> apktool_script
    apktool_script --> Main_java
    Main_java -->|"cmdDecode"| ApkDecoder
    Main_java -->|"cmdBuild"| ApkBuilder
    Main_java -->|"cmdInstallFramework"| Framework
    Main_java --> Config
    Config -.-> ApkDecoder
    Config -.-> ApkBuilder
    Config -.-> Framework
```

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:312-354]()
- [brut.androlib/Config.java:22-84]()

---

## Command Routing and Available Commands

`Main.java` routes subcommands (such as `decode`, `build`, or `install-framework`) to their respective handler methods using Apache Commons CLI.

### Diagram: Command Routing in Main.java

```mermaid
flowchart TD
    Main_main["Main.main(String[] args)"]
    cmdDecode["cmdDecode(String[] args)"]
    cmdBuild["cmdBuild(String[] args)"]
    cmdInstallFramework["cmdInstallFramework(String[] args)"]
    cmdCleanFrameworks["cmdCleanFrameworks(String[] args)"]
    cmdListFrameworks["cmdListFrameworks(String[] args)"]
    cmdPublicizeResources["cmdPublicizeResources(String[] args)"]

    Main_main -->|"decode / d"| cmdDecode
    Main_main -->|"build / b"| cmdBuild
    Main_main -->|"if / install-framework"| cmdInstallFramework
    Main_main -->|"cf / clean-frameworks"| cmdCleanFrameworks
    Main_main -->|"lf / list-frameworks"| cmdListFrameworks
    Main_main -->|"pr / publicize-resources"| cmdPublicizeResources
```

### Supported Commands Overview

| Command | Aliases | Description | Handler Method |
| :--- | :--- | :--- | :--- |
| `decode` | `d` | Disassemble an APK into sources, resources, and metadata | `cmdDecode` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:391-450]() |
| `build` | `b` | Reassemble a decoded project directory back into an APK | `cmdBuild` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:451-500]() |
| `install-framework` | `if` | Install framework resources for reference resolution | `cmdInstallFramework` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-588]() |
| `clean-frameworks` | `cf` | Clear cached framework files | `cmdCleanFrameworks` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:589-610]() |
| `list-frameworks` | `lf` | List installed framework files | `cmdListFrameworks` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:611-630]() |
| `publicize-resources` | `pr` | Make all resources inside an APK public | `cmdPublicizeResources` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:631-655]() |

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:312-354]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:391-450]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:451-500]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-655]()

---

## Command Options and Argument Parsing (Child Page Link)

Command option definitions use Apache Commons CLI `Option` builders [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48-213](). Flags specify operational controls such as output paths (`-o`), forcing directory deletion (`-f`), job concurrency (`-j`), and raw attribute handling. 

For full details on option definitions, validation conflicts, error handling, and how CLI flags map directly onto fields inside the `Config` object, see [Command Options and Argument Parsing](#2.1).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48-213]()
- [brut.androlib/Config.java:22-84]()

---

## Framework Management Commands (Child Page Link)

Framework management commands (`install-framework`, `list-frameworks`, `clean-frameworks`, and `publicize-resources`) interact directly with the `Framework` class to manage resources necessary for compiling and decoding vendor-specific APKs (such as `framework-res.apk`).

For details on directory storage, framework tags, bundled `android-framework.jar` resources, and invocation flows, see [Framework Management Commands](#2.2).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-655]()
- [brut.androlib/res/Framework.java:27-50]()

---

