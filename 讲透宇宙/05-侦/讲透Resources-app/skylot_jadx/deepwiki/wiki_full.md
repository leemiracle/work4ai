# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)

</details>



## Purpose and Scope

JADX is a Dex to Java decompiler designed to convert Android APK files, DEX bytecode, and Java bytecode back into readable Java source code. It serves as both a high-performance engine for automated analysis and an interactive tool for reverse engineering.

For detailed information about specific subsystems:
- Installation, basic usage, and common command-line options: see [Getting Started](#1.1)
- High-level architecture, orchestration, and visitor pipeline: see [Architecture Overview](#1.2)

**Sources:** [README.md:14-26](), [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:60-86]()

## What JADX Does

JADX transforms compiled Android and Java applications back into source code through a multi-stage decompilation pipeline. It accepts various input formats including APK, DEX, JAR, AAR, AAB, ZIP, and individual `.class` or `.smali` files [README.md:23-24]().

The system provides two primary interfaces:
- **jadx-gui**: A graphical interface featuring syntax highlighting, jump-to-declaration, find usage, full-text search, and a smali debugger [README.md:29-33]().
- **jadx-cli**: A command-line tool for batch decompilation, resource decoding, and automated scripting [README.md:16-16]().

Beyond Java source code, JADX decodes `AndroidManifest.xml` and other resources from `resources.arsc` [README.md:25-25](), and includes a deobfuscator to rename cryptic identifiers [README.md:26-26]().

**Sources:** [README.md:14-33](), [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:51-52]()

## System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["JadxCLI"]
        GUI["MainWindow"]
    end
    
    subgraph "Configuration Layer"
        JadxArgs["JadxArgs"]
        CLIArgs["JadxCLIArgs"]
    end
    
    subgraph "Core API"
        JadxDecompiler["JadxDecompiler"]
    end
    
    subgraph "Core Engine"
        RootNode["RootNode"]
        ClassNode["ClassNode"]
        MethodNode["MethodNode"]
        ProcessClass["ProcessClass"]
    end
    
    subgraph "Plugin Infrastructure"
        PluginManager["JadxPluginManager"]
        InputPlugins["JadxCodeInput"]
    end
    
    subgraph "Output Layer"
        JavaClass["JavaClass"]
        JavaMethod["JavaMethod"]
        JavaField["JavaField"]
        ICodeInfo["ICodeInfo"]
    end
    
    CLI --> CLIArgs
    CLIArgs --> JadxArgs
    
    JadxArgs --> JadxDecompiler
    
    JadxDecompiler --> PluginManager
    JadxDecompiler --> RootNode
    PluginManager --> InputPlugins
    
    RootNode --> ClassNode
    ClassNode --> MethodNode
    ClassNode --> ProcessClass
    ProcessClass --> ICodeInfo
    
    ClassNode --> JavaClass
    MethodNode --> JavaMethod
    JavaClass --> ICodeInfo
```

**JADX System Architecture Diagram**

This diagram shows the layered organization of JADX bridging natural concepts to code entities:

1.  **Entry Points**: `JadxCLI` and `MainWindow` parse user input [README.md:16-48]().
2.  **Configuration**: `JadxArgs` centralizes all decompilation options [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-68]().
3.  **Core API**: `JadxDecompiler` orchestrates the process [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-118]().
4.  **Core Engine**: `RootNode` and `ClassNode` hold the intermediate representation [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:95-135]().
5.  **Plugin Infrastructure**: Discovers and loads external input formats via `JadxPluginManager` [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:90-115]().
6.  **Output Layer**: Exposes decompiled code through stable `JavaClass` interfaces [jadx-core/src/main/java/jadx/api/JavaClass.java:27-42]().

**Sources:** [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-140](), [jadx-core/src/main/java/jadx/api/JavaClass.java:27-42](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-68]()

## Key Components

### JadxDecompiler
The main orchestrator for the library. It manages the lifecycle of a decompilation session, from `load()` [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:120-140]() (which initializes plugins and loads inputs) to generating the final code. It provides high-level access to decompiled classes via internal APIs.

### RootNode
The central repository for a decompilation session. It stores the global class map, manages the visitor pipeline via `ProcessClass`, and provides utility services like `TypeUtils` and `InfoStorage` [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:128-138]().

### ClassNode
Represents a single class within the JADX internal representation. It contains all structural information including methods, fields, and inner classes. `ClassNode` tracks its own state to ensure it passes through the decompilation pipeline correctly [jadx-core/src/main/java/jadx/api/JavaClass.java:28-35]().

### JavaClass, JavaMethod, JavaField
These classes constitute the stable API layer [jadx-core/src/main/java/jadx/api/JavaClass.java:27-37](). They wrap the internal node types to provide a read-only, stable interface for external tools and the GUI, abstracting away the complexities of internal transformation passes [jadx-core/src/main/java/jadx/api/JavaClass.java:122-125]().

**Sources:** [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-140](), [jadx-core/src/main/java/jadx/api/JavaClass.java:27-37]()

## Decompilation Pipeline Overview

```mermaid
flowchart LR
    Input["Input Files"] --> Load["ICodeLoader"]
    Load --> PreDecompile["RootNode.runPreDecompileStage"]
    PreDecompile --> VisitorPipeline["ProcessClass"]
    VisitorPipeline --> CodeGen["CodeGen.generate"]
    CodeGen --> Output["ICodeInfo"]
```

**Decompilation Pipeline Flow**

1.  **Loading**: `JadxDecompiler.loadInputFiles()` uses plugins to resolve input paths into `ICodeLoader` instances [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:159-183]().
2.  **Initialization**: `RootNode` populates its class map and initializes the visitor passes [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:128-138]().
3.  **Transformation**: `ProcessClass` executes a sequence of transformation passes. These visitors perform tasks like SSA transformation, type inference, and control flow reconstruction [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:135-139]().
4.  **Generation**: The final IR is converted to Java source text via code generators. Classes can be triggered for decompilation via `JavaClass.getCode()` [jadx-core/src/main/java/jadx/api/JavaClass.java:53-55]().

For details on the transformation stages and component interactions, see [Architecture Overview](#1.2).

**Sources:** [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:120-183](), [jadx-core/src/main/java/jadx/api/JavaClass.java:53-55]()

## Entry Points and Interfaces

### Command-Line Interface (jadx-cli)
The CLI entry point uses `JadxCLIArgs` [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-52]() to parse options like output directories (`-d`), thread counts (`-j`), and decompilation modes (`-m`) [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:55-110](). It supports exporting projects to Gradle format for immediate compilation [README.md:90-95]().

### Graphical Interface (jadx-gui)
The GUI provides an interactive environment. It manages user preferences via settings classes and bridges the UI with the `JadxDecompiler`. It provides rich navigation features like "Jump to Declaration" and "Find Usage" [README.md:29-33]().

### Plugin System
JADX is highly extensible through its plugin architecture. Plugins can provide new `ICodeLoader` implementations for novel input formats or inject custom `JadxPass` transformations into the visitor pipeline [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:164-178]().

**Sources:** [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-110](), [README.md:29-35](), [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:164-178]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



This page guides users through installing and running JADX for the first time. It covers system requirements, installation options (prebuilt releases, package managers, and building from source), basic usage of both CLI and GUI applications, common command-line options, and advanced configuration parameters.

Sources: [README.md:14-17]()

## System Requirements

JADX requires **Java 11 or later (64-bit)** to execute. Both the CLI and GUI applications are distributed as platform-independent JAR files or native bundles that run on any operating system equipped with a compatible Java Runtime Environment (JRE).

- **Runtime:** Java 11+ (64-bit) [README.md:11-11](), [README.md:53-53]()
- **Build time:** JDK 11+ required for compiling core and CLI modules [README.md:11-11]()

Sources: [README.md:11-11](), [README.md:53-53]()

## Installation and Distribution Options

Users can obtain JADX through prebuilt GitHub releases, system package managers, or by building directly from the source repository using Gradle.

Title: JADX Installation Paths
```mermaid
graph TB
    User["UserInstallationPath"]
    
    PreBuilt["PrebuiltRelease<br/>GitHubReleases"]
    PkgMgr["PackageManager"]
    Source["BuildFromSource"]
    
    GHReleases["DownloadZip<br/>github.com/skylot/jadx/releases"]
    
    Arch["ArchLinux<br/>pacman -S jadx"]
    Mac["macOS<br/>brew install jadx"]
    Flat["Flathub<br/>flatpak install"]
    
    Clone["git clone"]
    Gradle["./gradlew dist"]
    
    Extract["ExtractDirectory"]
    BinDir["binDirectory"]
    
    Scripts["jadxAndJadxGui<br/>ShellScripts"]
    
    User --> PreBuilt
    User --> PkgMgr
    User --> Source
    
    PreBuilt --> GHReleases
    GHReleases --> Extract
    
    PkgMgr --> Arch
    PkgMgr --> Mac
    PkgMgr --> Flat
    
    Source --> Clone
    Clone --> Gradle
    Gradle --> BinDir
    
    Extract --> BinDir
    BinDir --> Scripts
    
    Scripts --> CLI["jadx.cli.JadxCLI"]
    Scripts --> GUI["jadx.gui.JadxGUI"]
```
Sources: [README.md:41-72]()

### Prebuilt Releases
Stable and unstable builds are distributed via GitHub. After downloading `jadx-<version>.zip`, unpack the archive and enter the `bin` directory [README.md:41-48]():
- **Linux/macOS:** Execute `jadx` (CLI) or `jadx-gui` (GUI) [README.md:46-48]().
- **Windows:** Execute `jadx.bat` or `jadx-gui.bat`, or use the Windows bundle executable `jadx-gui-<version>.exe` [README.md:50-51]().

Sources: [README.md:41-51]()

### Package Managers
Package managers provide native installation paths for various operating systems:
- **Arch Linux:** `sudo pacman -S jadx` [README.md:60-62]()
- **macOS:** `brew install jadx` [README.md:65-67]()
- **Flathub:** `flatpak install flathub com.github.skylot.jadx` [README.md:70-72]()

Sources: [README.md:57-72]()

### Building from Source
To assemble JADX from the source tree using the Gradle wrapper:
```bash
git clone https://github.com/skylot/jadx.git
cd jadx
./gradlew dist
```
Distribution bundles are generated under the distribution tasks [README.md:74-76]().

Sources: [README.md:74-76]()

## Core Execution Entry Points

JADX provides two primary user interfaces that interface directly with the core decompilation engine (`jadx.api.JadxDecompiler`).

Title: Entry Point to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_Cmd["jadx [options] file"]
        GUI_App["jadx-gui application"]
    end

    subgraph "Code Entity Space"
        CLI_Class["jadx.cli.JadxCLI"]
        GUI_Class["jadx.gui.JadxGUI"]
        CLI_Args["jadx.cli.JadxCLIArgs"]
        Core["jadx.api.JadxDecompiler"]
        Args["jadx.api.JadxArgs"]
        Wrapper["jadx.gui.JadxWrapper"]
    end

    CLI_Cmd --> CLI_Class
    GUI_App --> GUI_Class
    CLI_Class --> CLI_Args
    CLI_Args --> Args
    GUI_Class --> Wrapper
    Wrapper --> Core
    Wrapper --> Args
    Args --> Core
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:26-36](), [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-52](), [jadx-core/src/main/java/jadx/api.JadxDecompiler.java:109-118](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:52-62]()

## Command Line Interface (CLI)

The CLI tool (`jadx.cli.JadxCLI`) parses arguments and configures `jadx.api.JadxArgs` to execute headless decompilation [README.md:76-79](), [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-54]().

**Supported Input Formats:** `.apk`, `.dex`, `.jar`, `.class`, `.smali`, `.zip`, `.aar`, `.arsc`, `.aab`, `.xapk`, `.apkm`, `.apks`, `.jadx.kts` [README.md:76-76]().

Sources: [README.md:76-79](), [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-54]()

## Graphical User Interface (GUI)

The GUI application initializes a Swing-based desktop interface via `jadx.gui.JadxWrapper`, which bridges user actions to `jadx.api.JadxDecompiler` instances [README.md:28-33](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:52-88]().

Sources: [README.md:28-33](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:52-88]()

## Basic Usage Examples

### Decompile an APK
```bash
jadx -d out_dir app.apk
```
This decompiles source code into `out_dir/sources` and decodes resources into `out_dir/resources` [README.md:81-83](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:57-60]().

Sources: [README.md:81-83](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:57-60]()

### Decompile a Single Class
```bash
jadx --single-class com.package.MyClass app.apk
```
Decompiles a single target class, accepting full names, raw names, or aliases [README.md:87-88](), [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:76-77]().

Sources: [README.md:87-88](), [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:76-77]()

### Control Parallelism
```bash
jadx -j 4 app.apk
```
Sets the processing thread count explicitly [README.md:86-86](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:52-52]().

Sources: [README.md:86-86](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:52-52]()

## Common Command-Line Options

Configuration options mapped in `JadxCLIArgs` translate directly into execution properties in `JadxArgs` [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-162](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-203]().

| Option | Description | Class Reference |
|--------|-------------|-----------------|
| `-d`, `--output-dir` | Set primary output directory | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:55-56]() |
| `-r`, `--no-res` | Skip resource decoding | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:66-67]() |
| `-s`, `--no-src` | Skip source code decompilation | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:69-70]() |
| `-m`, `--decompilation-mode` | Select mode: `auto`, `restructure`, `simple`, `fallback` | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:101-109]() |
| `--show-bad-code` | Include inconsistent or failed decompilations | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:111-112]() |
| `--mappings-path` | Specify deobfuscation mappings file or directory | [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:153-157]() |

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:55-157](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-203]()

## Advanced Configuration and Environment Variables

JADX supports runtime customization via configuration adapters and environment variables applied during CLI initialization and GUI startup [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-54](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:64-75]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-54](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:64-75]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-commons/jadx-app-commons/README.md](jadx-commons/jadx-app-commons/README.md)
- [jadx-commons/jadx-app-commons/build.gradle.kts](jadx-commons/jadx-app-commons/build.gradle.kts)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java)
- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java](jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java](jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)
- [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java](jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java)
- [jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java](jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java)
- [jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java](jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java)

</details>



## Purpose and Scope

This document details the high-level architecture of the JADX decompiler system, covering `jadx-core`, `jadx-gui`, `jadx-cli`, shared modules (`jadx-commons`, `jadx-gui-api`), and the plugin subsystem. It explains how `JadxDecompiler` orchestrates decompilation, how the visitor pipeline transforms intermediate representations (IR), how code generation emits Java source, and how GUI and CLI frontends interface with the engine.

For related details, see:
- [API and Orchestration]() (`2.1`)
- [Decompilation Pipeline]() (`2.2`)
- [Main Window and Core Architecture]() (`3.1`)
- [Plugin Architecture and Interfaces]() (`6.1`)

---

## System Layers and Shared Modules

JADX is structured into modular layers separating user interfaces, public APIs, core transformation engines, shared utilities, and plugin extensions.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["JadxCLI.java<br/>jadx.cli.JadxCLI"]
        GUI["MainWindow.java<br/>jadx.gui.ui.MainWindow"]
    end
    
    subgraph "Shared and API Layer"
        GuiApi["JadxGuiContext.java<br/>jadx.gui.api.JadxGuiContext"]
        Commons["JadxCommonFiles.java<br/>jadx.commons.app.JadxCommonFiles"]
    end

    subgraph "Decompilation Engine Layer"
        JD["JadxDecompiler.java<br/>jadx.api.JadxDecompiler"]
        Root["RootNode.java<br/>jadx.core.dex.nodes.RootNode"]
        Pipeline["Jadx.java<br/>IDexTreeVisitor Pipeline"]
        CodeGen["ClassGen.java / MethodGen.java<br/>jadx.core.codegen"]
    end
    
    subgraph "Plugin Layer"
        PluginMgr["JadxPluginManager.java<br/>jadx.core.plugins.JadxPluginManager"]
        CodeInput["JadxCodeInput<br/>jadx.api.plugins.input.JadxCodeInput"]
    end
    
    CLI -->|"uses"| JD
    GUI -->|"uses"| JD
    GUI -->|"uses"| GuiApi
    GUI -->|"uses"| Commons
    CLI -->|"uses"| Commons
    JD -->|"initializes"| Root
    Root -->|"runs"| Pipeline
    Pipeline -->|"generates code via"| CodeGen
    Root -->|"manages"| PluginMgr
    PluginMgr -->|"loads"| CodeInput
```

### Shared Modules (`jadx-commons` and `jadx-gui-api`)
- **`jadx-commons`**: Provides platform-agnostic utilities across subpackages such as ZIP/APK parsing (`jadx-zip`), environment and configuration path management (`jadx-app-commons` via `JadxCommonFiles`, `JadxSystemInfo`) `[jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:1-50]()`, and graph analysis (`jadx-analysis`).
- **`jadx-gui-api`**: Exposes SPI interfaces like `JadxGuiContext` allowing plugins and external extensions to interact with menus, toolbars, and window panes without coupling directly to GUI internals.

Sources: `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:86-118]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-130]()`, `[jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:1-50]()`

---

## Core API Entry Points and Orchestration

Decompilation requests from both GUI (`jadx-gui`) and CLI (`jadx-cli`) converge on `JadxDecompiler` and `RootNode`.

```mermaid
graph TB
    subgraph "Frontend Execution"
        CLI["JadxCLIArgs.java<br/>jadx.cli.JadxCLIArgs"]
        Wrapper["JadxWrapper.java<br/>jadx.gui.utils.JadxWrapper"]
    end

    subgraph "Orchestration & Root Management"
        JD["JadxDecompiler.java<br/>jadx.api.JadxDecompiler"]
        RN["RootNode.java<br/>jadx.core.dex.nodes.RootNode"]
        PC["ProcessClass.java<br/>jadx.core.ProcessClass"]
    end

    CLI -->|"instantiates"| JD
    Wrapper -->|"instantiates"| JD
    JD -->|"load()"| RN
    RN -->|"loadClasses()"| PC
    JD -->|"getClasses()"| JavaClass["JavaClass.java<br/>jadx.api.JavaClass"]
```

### Key Orchestration Classes

| Class Name | Package / Location | Role |
|------------|--------------------|------|
| `JadxDecompiler` | `jadx.api` `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87]()` | Main public API facade managing lifecycle (`load()`, `save()`, `close()`) |
| `RootNode` | `jadx.core.dex.nodes` `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70]()` | Global symbol table, class registry, and pass orchestrator |
| `ProcessClass` | `jadx.core` `[jadx-core/src/main/java/jadx/core/ProcessClass.java:1-40]()` | Coordinates class-level traversal and visitor execution |

Sources: `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:86-140]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:69-130]`, `[jadx-core/src/main/java/jadx/core/ProcessClass.java:1-40]()`

---

## Core Data Structures

JADX represents programs as a hierarchical tree of nodes attached to `RootNode`:

```mermaid
graph TB
    Root["RootNode.java<br/>jadx.core.dex.nodes.RootNode"]
    Class["ClassNode.java<br/>jadx.core.dex.nodes.ClassNode"]
    Method["MethodNode.java<br/>jadx.core.dex.nodes.MethodNode"]
    Field["FieldNode.java<br/>jadx.core.dex.nodes.FieldNode"]
    Block["BlockNode.java<br/>jadx.core.dex.nodes.BlockNode"]
    Insn["InsnNode.java<br/>jadx.core.dex.nodes.InsnNode"]

    Root -->|"classes list"| Class
    Class -->|"methods list"| Method
    Class -->|"fields list"| Field
    Method -->|"blocks"| Block
    Block -->|"instructions"| Insn
```

- **`ClassNode`**: Represents a loaded class, storing `ClassInfo`, access flags (`AccessInfo`), methods, fields, and inner classes `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-124]()`.
- **`MethodNode`**: Represents a method, holding its `MethodInfo`, instructions (`InsnNode[]`), basic blocks (`BlockNode`), and control flow regions `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-122]()`.
- **`InsnNode`**: The base class for intermediate representation instructions, storing `InsnType`, result arguments (`RegisterArg`), and operands (`InsnArg`) `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-124]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-122]`, `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]()`

---

## Decompilation Pipeline and Visitor Subsystem

Once input classes are loaded into `RootNode`, transformation passes (`IDexTreeVisitor`) process them sequentially in `Jadx.java` `[jadx-core/src/main/java/jadx/core/Jadx.java:88-120]()`.

```mermaid
graph LR
    Load["RootNode.loadClasses()"] --> Pre["Jadx.getPreDecompilePassesList()<br/>SignatureProcessor / RenameVisitor"]
    Pre --> Blocks["BlockSplitter / BlockProcessor"]
    Blocks --> SSA["SSATransform / TypeInferenceVisitor"]
    SSA --> Opt["ModVisitor / CodeShrinkVisitor"]
    Opt --> CodeGen["ClassGen.makeClass() -> MethodGen -> InsnGen"]
```

- **Visitor Registration**: `Jadx.getPassesList(JadxArgs)` returns the ordered list of `IDexTreeVisitor` passes depending on the decompilation mode (`AUTO`, `RESTRUCTURE`, `SIMPLE`, `FALLBACK`) `[jadx-core/src/main/java/jadx/core/Jadx.java:88-100]()`.
- **Code Generation**: `ClassGen.makeClass()` delegates to `MethodGen` and `InsnGen` to emit text via `ICodeWriter` instances `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]()`.

Sources: `[jadx-core/src/main/java/jadx/core/Jadx.java:88-120]`, `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]()`

---

## GUI Subsystem and API Integration

The Swing-based GUI (`jadx-gui`) interacts with the core decompilation engine via `JadxWrapper` and renders syntax trees using `jadx-gui-api`.

```mermaid
graph TB
    subgraph "jadx-gui UI Subsystem"
        MW["MainWindow.java<br/>jadx.gui.ui.MainWindow"]
        JW["JadxWrapper.java<br/>jadx.gui.utils.JadxWrapper"]
        CA["CodeArea.java<br/>jadx.gui.ui.codearea.CodeArea"]
    end

    subgraph "jadx-gui-api"
        Context["JadxGuiContext.java<br/>jadx.gui.api.JadxGuiContext"]
    end

    subgraph "jadx-core Engine"
        Decompiler["JadxDecompiler.java<br/>jadx.api.JadxDecompiler"]
        JavaClass["JavaClass.java<br/>jadx.api.JavaClass"]
    end

    MW -->|"creates"| JW
    JW -->|"wraps"| Decompiler
    Decompiler -->|"returns"| JavaClass
    MW -->|"supplies"| Context
    CA -->|"queries"| Context
```

- **`JadxWrapper`**: Acts as a bridge between Swing UI actions (like opening files or refreshing nodes) and `JadxDecompiler`.
- **`JadxGuiContext`**: Implemented by the GUI application layer to provide plugins access to UI states, active tabs, and navigation hooks.

Sources: `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:86-118]()`

---

## Plugin System

JADX supports input and processing plugins managed through `JadxPluginManager`.

```mermaid
graph TB
    Manager["JadxPluginManager.java<br/>jadx.core.plugins.JadxPluginManager"]
    Context["PluginContext.java<br/>jadx.core.plugins.PluginContext"]
    CodeLoader["JadxCodeInput<br/>jadx.api.plugins.input.JadxCodeInput"]
    Pass["JadxPass<br/>jadx.api.plugins.pass.JadxPass"]

    Manager -->|"loads"| Context
    Context -->|"registers"| CodeLoader
    Context -->|"registers"| Pass
    CodeLoader -->|"loads files into"| Root["RootNode.java<br/>jadx.core.dex.nodes.RootNode"]
    Pass -->|"transforms IR"| Method["MethodNode.java<br/>jadx.core.dex.nodes.MethodNode"]
```

- **`JadxPluginManager`**: Discovers, loads, and initializes plugins defined via service loaders or command-line arguments `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:113-118]()`.
- **Extension Points**: Plugins can implement `JadxCodeInput` for custom input file formats or `JadxPass` for custom IR transformation passes.

Sources: `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:113-179]()`

---

# Page: Core Decompilation Engine

# Core Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)

</details>



The Core Decompilation Engine is the subsystem responsible for transforming DEX and Java bytecode into readable Java source code. It orchestrates a multi-stage pipeline [jadx-core/src/main/java/jadx/core/Jadx.java:87-99]() that parses bytecode, constructs control flow graphs, applies SSA transformations, forms hierarchical control flow regions, optimizes instructions, and generates clean Java source code [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]().

As a parent overview, this page introduces the core architecture and pipeline stages. For deep technical details, refer to the child pages linked throughout this document.

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-99](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]()

---

## Architecture and Data Flow

The decompilation engine organizes its state around `RootNode`, which acts as the global registry for classes (`ClassNode`), methods (`MethodNode`), basic blocks (`BlockNode`), and instructions (`InsnNode`) [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-85]().

### Diagram: Natural Language Space to Code Entity Space (Architecture)
This diagram bridges high-level decompilation phases to the underlying codebase classes and visitor structures.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:BytecodeLoading"
        Input["InputFiles"] --> Loader["InputPluginsAndReaders"]
    end

    subgraph "CodeEntitySpace:CoreNodes"
        Loader --> Root["RootNode"]
        Root --> Cls["ClassNode"]
        Cls --> Mth["MethodNode"]
    end

    subgraph "NaturalLanguageSpace:AnalysisPipeline"
        Mth --> CFG["BlockSplitterAndBlockProcessor"]
        CFG --> SSA["SSATransform"]
        SSA --> Types["TypeInferenceVisitor"]
        Types --> Regions["RegionMakerVisitor"]
    end

    subgraph "CodeEntitySpace:CodeGeneration"
        Regions --> CGen["ClassGen"]
        CGen --> MGen["MethodGen"]
        MGen --> RGen["RegionGen"]
        RGen --> IGen["InsnGen"]
    end

    IGen --> Output["ICodeInfoOrJavaSource"]
```

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-85](), [jadx-core/src/main/java/jadx/core/Jadx.java:101-190]()

---

## Subsystem Components and Child Pages

The core decompilation engine is organized into several distinct functional areas, detailed in the following child pages:

### 2.1 API and Orchestration
Documents `JadxDecompiler` as the primary orchestration entry point, `RootNode` as the central registry, and the public API layer (`JavaClass`, `JavaMethod`, `JavaField`, `JavaVariable`, `JavaPackage`) providing stable interfaces to decompiled entities.
- For details, see [API and Orchestration](#2.1).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-70]()

### 2.2 Decompilation Pipeline
Explains the visitor pattern-based pipeline (`IDexTreeVisitor`), detailing transformation passes from pre-decompile through SSA conversion, optimization, region building, and final code generation [jadx-core/src/main/java/jadx/core/Jadx.java:87-190]().
- For details, see [Decompilation Pipeline](#2.2).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-190]()

### 2.3 Control Flow Analysis
Covers Control Flow Graph (CFG) construction via `BlockSplitter`, basic block analysis (`BlockNode`), dominator tree computation, and path utilities [jadx-core/src/main/java/jadx/core/Jadx.java:134-140]().
- For details, see [Control Flow Analysis](#2.3).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:134-140]()

### 2.4 Region Formation
Details how `RegionMakerVisitor` transforms flat basic blocks into hierarchical control flow constructs such as `IfRegion`, `LoopRegion`, `SwitchRegion`, and `TryCatchRegion` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-85]().
- For details, see [Region Formation](#2.4).

Sources: [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-85]()

### 2.5 Instruction Simplification
Explains optimization and modification passes including `SimplifyVisitor`, `CodeShrinkVisitor`, `ConstInlineVisitor`, `DeboxingVisitor`, `InlineMethods`, and `PrepareForCodeGen` [jadx-core/src/main/java/jadx/core/Jadx.java:140-180]().
- For details, see [Instruction Simplification](#2.5).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:140-180]()

### 2.6 Code Generation
Describes the hierarchical code generation subsystem (`ClassGen` → `MethodGen` → `RegionGen` → `InsnGen`), alongside `NameGen`, `TypeGen`, and metadata annotation systems [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]().
- For details, see [Code Generation](#2.6).

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]()

### 2.7 Type System and Inference
Covers the `ArgType` type hierarchy, SSA variables, generic signature parsing, `TypeCompare`, and `TypeInferenceVisitor` bound collection and resolution passes [jadx-core/src/main/java/jadx/core/Jadx.java:145-156]().
- For details, see [Type System and Inference](#2.7).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:145-156]()

### 2.8 Deobfuscation and Renaming
Documents deobfuscation utilities including `NameMapper`, `RenameVisitor`, user-defined renames, and aliasing systems in `ClassInfo`, `MethodInfo`, and `FieldInfo` [jadx-core/src/main/java/jadx/core/Jadx.java:107-112]().
- For details, see [Deobfuscation and Renaming](#2.8).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:107-112]()

---

## Diagram: Decompilation Generation Flow
This diagram illustrates how generators correspond to core AST/IR nodes during the final emission phase, linking natural language/AST concepts directly to code generator classes.

```mermaid
graph LR
    subgraph "GeneratorClasses"
        CG["ClassGen"]
        MG["MethodGen"]
        RG["RegionGen"]
        IG["InsnGen"]
    end

    subgraph "TargetNodes"
        CN["ClassNode"]
        MN["MethodNode"]
        CT["IContainerOrRegion"]
        IN["InsnNode"]
    end

    CG -->|uses| CN
    MG -->|uses| MN
    RG -->|uses| CT
    IG -->|uses| IN

    CG --> MG
    MG --> RG
    RG --> IG
```

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-67]()

---

# Page: API and Orchestration

# API and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/JadxCommentsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/JadxCommentsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/DecompilerScheduler.java](jadx-core/src/main/java/jadx/core/utils/DecompilerScheduler.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)

</details>



This page documents the orchestration layer of JADx's core decompilation engine, focusing on how `JadxDecompiler` coordinates the decompilation process, how `RootNode` serves as the central registry, how `ProcessClass` manages execution states, and how the public API layer (`JavaClass`, `JavaMethod`, `JavaField`, `JavaVariable`, `JavaPackage`) provides a stable interface to decompiled code.

**Scope:** This page covers top-level orchestration and the public API components. For details on the decompilation pipeline itself (visitor passes, transformations), see [Decompilation Pipeline](2.2). For internal node representations and control flow, see [Control Flow Analysis](2.3) and subsequent sections.

---

## JadxDecompiler: Main Orchestrator

`JadxDecompiler` is the primary entry point and orchestrator for all decompilation operations. It manages the complete lifecycle from loading input files through plugin initialization to generating decompiled output.

### Component Architecture

Title: "JadxDecompiler Core Components"
```mermaid
graph TB
    JadxDecompiler["jadx.api.JadxDecompiler"] --> JadxArgs["jadx.api.JadxArgs"]
    JadxDecompiler --> JadxPluginManager["jadx.core.plugins.JadxPluginManager"]
    JadxDecompiler --> RootNode["jadx.core.dex.nodes.RootNode"]
    JadxDecompiler --> ResourcesLoader["jadx.api.ResourcesLoader"]
    JadxDecompiler --> ZipReader["jadx.zip.ZipReader"]
    
    JadxPluginManager --> ICodeLoader["jadx.api.plugins.input.ICodeLoader"]
    RootNode --> JadxDecompiler
```
Sources: [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-118]()

### Initialization Lifecycle

The decompiler follows a strict initialization sequence managed by the `load()` method:

Title: "JadxDecompiler Initialization Sequence"
```mermaid
sequenceDiagram
    participant Client
    participant JadxDecompiler as "jadx.api.JadxDecompiler"
    participant JadxPluginManager as "jadx.core.plugins.JadxPluginManager"
    participant RootNode as "jadx.core.dex.nodes.RootNode"
    
    Client->>JadxDecompiler: "new JadxDecompiler(args)"
    Client->>JadxDecompiler: "load()"
    JadxDecompiler->>JadxDecompiler: "reset()"
    JadxDecompiler->>JadxPluginManager: "loadPlugins()"
    JadxDecompiler->>JadxDecompiler: "loadInputFiles()"
    JadxDecompiler->>RootNode: "new RootNode(this)"
    JadxDecompiler->>RootNode: "init()"
    JadxDecompiler->>RootNode: "loadClasses(loadedInputs)"
    JadxDecompiler->>RootNode: "loadResources(resourcesLoader)"
    JadxDecompiler->>RootNode: "finishClassLoad()"
    JadxDecompiler->>RootNode: "initClassPath()"
    JadxDecompiler->>RootNode: "mergePasses(customPasses)"
    JadxDecompiler->>RootNode: "runPreDecompileStage()"
    JadxDecompiler->>RootNode: "initPasses()"
```
Sources: [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:119-140]()

**Key Initialization Steps:**

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `loadPlugins()` | Discover and initialize plugins via `JadxPluginManager` [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:219-227]() |
| 2 | `loadInputFiles()` | Use input plugins to load DEX/JAR/CLASS files into `loadedInputs` [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:159-179]() |
| 3 | `new RootNode(this)` | Create central registry [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:127-128]() |
| 4 | `root.loadClasses()` | Convert input data to `ClassNode` instances via `ICodeLoader.visitClasses` [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:141-152]() |
| 5 | `root.loadResources()` | Parse Android resources (ARSC, manifest) [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:132-132]() |
| 6 | `root.finishClassLoad()` | Resolve duplicates, sort classes, and initialize inner classes [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:154-175]() |
| 7 | `root.initClassPath()` | Build classpath graph (`ClspGraph`) [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:134-134]() |
| 8 | `root.mergePasses()` | Integrate custom passes from plugins [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:136-136]() |
| 9 | `root.runPreDecompileStage()` | Execute preparation visitor passes [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:137-137]() |
| 10 | `root.initPasses()` | Initialize decompilation visitor passes [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:138-138]() |

Sources: [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:119-140](), [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:141-175]()

---

## RootNode: Central Registry

`RootNode` serves as the central registry and coordination point for all decompilation state. It stores all loaded classes, manages packages, and provides utility components for type resolution and instruction analysis.

### RootNode Architecture

Title: "RootNode Internal Subsystems"
```mermaid
graph TB
    RootNode["jadx.core.dex.nodes.RootNode"] --> clsMap["clsMap: Map<ClassInfo, ClassNode>"]
    RootNode --> rawClsMap["rawClsMap: Map<String, ClassNode>"]
    RootNode --> pkgMap["pkgMap: Map<String, PackageNode>"]
    
    subgraph "Core Utilities"
        RootNode --> InfoStorage["jadx.core.dex.info.InfoStorage"]
        RootNode --> TypeUpdate["jadx.core.dex.visitors.typeinference.TypeUpdate"]
        RootNode --> MethodUtils["jadx.core.dex.nodes.utils.MethodUtils"]
        RootNode --> TypeUtils["jadx.core.dex.nodes.utils.TypeUtils"]
    end
    
    subgraph "Processing"
        RootNode --> ProcessClass["jadx.core.ProcessClass"]
        RootNode --> ClspGraph["jadx.core.clsp.ClspGraph"]
    end
```
Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-106]()

### Class Storage and Resolution

`RootNode` maintains multiple indices for efficient class lookup:

**Storage Maps:**

| Map | Key Type | Purpose |
|-----|----------|---------|
| `clsMap` | `ClassInfo` | Primary class lookup by type info [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:87-87]() |
| `rawClsMap` | `String` (raw name) | Direct lookup by raw bytecode name [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:88-88]() |
| `classes` | - | Sorted list of all classes used for iteration [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:89-89]() |

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:87-90]()

---

## ProcessClass: Pipeline Execution & State Management

`ProcessClass` is responsible for driving individual `ClassNode` instances through the pipeline of visitor passes and managing code generation [jadx-core/src/main/java/jadx/core/ProcessClass.java:35-44]().

### State Transitions and Processing Flow

Title: "ProcessClass Pipeline Flow"
```mermaid
graph TD
    Start["ClassNode.getState() == NOT_LOADED"] --> Load["cls.load()"]
    Load --> Loaded["State: LOADED"]
    Loaded --> ProcessStarted["State: PROCESS_STARTED"]
    ProcessStarted --> Visitors["Execute IDexTreeVisitor passes via DepthTraversal"]
    Visitors --> ProcessComplete["State: PROCESS_COMPLETE"]
    ProcessComplete --> Codegen["CodeGen.generate(cls)"]
    Codegen --> Unload["cls.unload() / GENERATED_AND_UNLOADED"]
```
Sources: [jadx-core/src/main/java/jadx/core/ProcessClass.java:47-96]()

`ProcessClass` handles dependencies before code generation, ensuring that all referenced classes and dependencies are processed appropriately [jadx-core/src/main/java/jadx/core/ProcessClass.java:114-126]().

Sources: [jadx-core/src/main/java/jadx/core/ProcessClass.java:35-135]()

---

## API Layer: Stable Public Interface

The API layer provides a stable interface for accessing decompiled code through `JavaClass`, `JavaMethod`, `JavaField`, `JavaVariable`, and `JavaPackage`. These classes implement `JavaNode` and wrap internal core node representations (`ClassNode`, `MethodNode`, `FieldNode`, `VarNode`, `PackageNode`).

### API to Core Entity Mapping

Title: "API Layer to Core Entity Mapping"
```mermaid
graph LR
    JavaClass["jadx.api.JavaClass"] -->|wraps| ClassNode["jadx.core.dex.nodes.ClassNode"]
    JavaMethod["jadx.api.JavaMethod"] -->|wraps| MethodNode["jadx.core.dex.nodes.MethodNode"]
    JavaField["jadx.api.JavaField"] -->|wraps| FieldNode["jadx.core.dex.nodes.FieldNode"]
    JavaVariable["jadx.api.JavaVariable"] -->|wraps| VarNode["jadx.api.metadata.annotations.VarNode"]
    JavaPackage["jadx.api.JavaPackage"] -->|wraps| PackageNode["jadx.core.dex.nodes.PackageNode"]

    JadxDecompiler["jadx.api.JadxDecompiler"] -->|manages| JavaClass
```
Sources: [jadx-core/src/main/java/jadx/api/JavaClass.java:21-42](), [jadx-core/src/main/java/jadx/api/JavaMethod.java:19-26](), [jadx-core/src/main/java/jadx/api/JavaField.java:13-21](), [jadx-core/src/main/java/jadx/api/JavaVariable.java:15-22]()

### JavaClass: Class API Wrapper

`JavaClass` provides the public interface to a decompiled class:

**Key Features:**

| Feature | Method | Description |
|---------|--------|-------------|
| Code Access | `getCode()` | Retrieve decompiled Java source [jadx-core/src/main/java/jadx/api/JavaClass.java:53-55]() |
| Lazy Loading | `load()` | Decompile and load class internals (fields, methods) [jadx-core/src/main/java/jadx/api/JavaClass.java:133-146]() |
| Reload Support | `reload()` | Force redecompilation [jadx-core/src/main/java/jadx/api/JavaClass.java:84-87]() |
| Unload Support | `unload()` | Free memory by unloading code [jadx-core/src/main/java/jadx/api/JavaClass.java:89-92]() |
| Inner Classes | `getInnerClasses()` | Access nested classes [jadx-core/src/main/java/jadx/api/JavaClass.java:151-161]() |

**Code Access Pattern:**
When `getCode()` is called, it triggers `load()`. If the class is not yet processed, it calls `cls.decompile()` [jadx-core/src/main/java/jadx/api/JavaClass.java:62-62](), which eventually enters the `ProcessClass` pipeline to generate the `ICodeInfo` [jadx-core/src/main/java/jadx/core/ProcessClass.java:108-135]().

Sources: [jadx-core/src/main/java/jadx/api/JavaClass.java:53-146](), [jadx-core/src/main/java/jadx/core/ProcessClass.java:108-135]()

### JavaMethod, JavaField, and JavaVariable

- **JavaMethod:** Wraps `MethodNode`, exposing method name (`getName()`), return type (`getReturnType()`), arguments (`getArguments()`), and override relationships (`getOverrideRelatedMethods()`) [jadx-core/src/main/java/jadx/api/JavaMethod.java:19-94]().
- **JavaField:** Wraps `FieldNode`, providing field name, raw name, declaring class, and type information (`getType()`) [jadx-core/src/main/java/jadx/api/JavaField.java:13-53]().
- **JavaVariable:** Wraps `VarNode`, tracking SSA variables by register number (`getReg()`) and SSA version (`getSsa()`), along with variable name and type [jadx-core/src/main/java/jadx/api/JavaVariable.java:15-58]().

Sources: [jadx-core/src/main/java/jadx/api/JavaMethod.java:19-51](), [jadx-core/src/main/java/jadx/api/JavaField.java:13-53](), [jadx-core/src/main/java/jadx/api/JavaVariable.java:15-58]()

### Reference Resolution and Metadata

`JavaClass` allows mapping character offsets in the decompiled source code back to `JavaNode` instances via `getUsageMap()` [jadx-core/src/main/java/jadx/api/JavaClass.java:209-226](). This metadata is derived from `ICodeMetadata` generated during code generation.

**Decompilation Scheduling:**
To optimize performance and avoid thread locking, JADX uses `DecompilerScheduler` to build batches of classes for parallel decompilation, ensuring dependencies are processed appropriately [jadx-core/src/main/java/jadx/core/utils/DecompilerScheduler.java:26-44]().

Sources: [jadx-core/src/main/java/jadx/api/JavaClass.java:209-226](), [jadx-core/src/main/java/jadx/core/utils/DecompilerScheduler.java:19-44]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java](jadx-core/src/main/java/jadx/core/dex/attributes/AType.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/CodeFeaturesAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/CodeFeaturesAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/EnumClassAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/EnumClassAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodThrowsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodThrowsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/SkipMethodArgsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/SkipMethodArgsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ExtractFieldInit.java](jadx-core/src/main/java/jadx/core/dex/visitors/ExtractFieldInit.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/MethodThrowsVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/MethodThrowsVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/InsnUtils.java](jadx-core/src/main/java/jadx/core/utils/InsnUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/arrays/TestArrayInitField.java](jadx-core/src/test/java/jadx/tests/integration/arrays/TestArrayInitField.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumObfuscated.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumObfuscated.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums11.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums11.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitDifferentArguments.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitDifferentArguments.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitDifferentValues.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitDifferentValues.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitInTryCatch.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitInTryCatch.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitOrder.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitOrder.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitOrderStatic.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitOrderStatic.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitSameThis.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldInitSameThis.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestInvalidExceptions.java](jadx-core/src/test/java/jadx/tests/integration/others/TestInvalidExceptions.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestInvalidExceptions2.java](jadx-core/src/test/java/jadx/tests/integration/others/TestInvalidExceptions2.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestMissingExceptions.java](jadx-core/src/test/java/jadx/tests/integration/others/TestMissingExceptions.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestThrows.java](jadx-core/src/test/java/jadx/tests/integration/others/TestThrows.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestThrowsUnprocessedCallee.java](jadx-core/src/test/java/jadx/tests/integration/others/TestThrowsUnprocessedCallee.java)
- [jadx-core/src/test/java/jadx/tests/integration/rename/TestUserRenamesMemberOrder.java](jadx-core/src/test/java/jadx/tests/integration/rename/TestUserRenamesMemberOrder.java)
- [jadx-core/src/test/raung/enums/TestEnums11.raung](jadx-core/src/test/raung/enums/TestEnums11.raung)
- [jadx-core/src/test/smali/enums/TestEnumObfuscated.smali](jadx-core/src/test/smali/enums/TestEnumObfuscated.smali)
- [jadx-core/src/test/smali/others/TestThrowsUnprocessedCallee/A.smali](jadx-core/src/test/smali/others/TestThrowsUnprocessedCallee/A.smali)
- [jadx-core/src/test/smali/others/TestThrowsUnprocessedCallee/B.smali](jadx-core/src/test/smali/others/TestThrowsUnprocessedCallee/B.smali)

</details>



The Decompilation Pipeline is the core processing system that transforms bytecode (DEX or Java class files) into readable Java source code. This multi-stage pipeline applies a series of visitor-based transformation passes to convert low-level instructions into high-level control flow structures and finally into formatted Java code.

**Scope:** This page covers the visitor-based transformation pipeline, decompilation modes, and code generation stages. For information about the orchestration layer, see [API and Orchestration](2.1). For details on specific transformation passes like control flow analysis and region formation, see [Control Flow Analysis](2.3) and [Region Formation](2.4).

## Pipeline Overview

The decompilation pipeline processes each class through sequential stages controlled by `ProcessClass` and configured via `jadx.core.Jadx` [jadx-core/src/main/java/jadx/core/Jadx.java:87-195]().

### Decompilation Pipeline Flow
```mermaid
graph TD
    Input["Input Files<br/>(APK/DEX/JAR/CLASS)"] --> LoadPhase["Input Loading<br/>jadx.core.dex.nodes.ClassNode.load()"]
    LoadPhase --> ClassNode["ClassNode.java<br/>registered in RootNode"]
    
    ClassNode --> PreDecompile["Pre-Decompile Passes<br/>jadx.core.dex.visitors.SignatureProcessor<br/>jadx.core.deobf.DeobfuscatorVisitor<br/>jadx.core.dex.visitors.usage.UsageInfoVisitor"]
    
    PreDecompile --> ModeCheck{Decompilation Mode}
    
    ModeCheck -->|RESTRUCTURE| SSA["SSA Phase<br/>jadx.core.dex.visitors.blocks.BlockSplitter<br/>jadx.core.dex.visitors.ssa.SSATransform<br/>jadx.core.dex.visitors.typeinference.TypeInferenceVisitor"]
    ModeCheck -->|SIMPLE| Simple["Simple Mode<br/>Basic processing"]
    ModeCheck -->|FALLBACK| Fallback["Fallback Mode<br/>jadx.core.dex.visitors.FallbackModeVisitor"]
    
    SSA --> Optimize["Optimization Passes<br/>jadx.core.dex.visitors.ModVisitor<br/>jadx.core.dex.visitors.ClassModifier<br/>jadx.core.dex.visitors.EnumVisitor"]
    
    Optimize --> Regions["Region Formation<br/>jadx.core.dex.visitors.regions.RegionMakerVisitor<br/>IfRegionVisitor<br/>LoopRegionVisitor"]
    
    Regions --> Finalize["Finalization<br/>jadx.core.ProcessClass<br/>PrepareForCodeGen"]
    
    Simple --> Finalize
    Fallback --> Finalize
    
    Finalize --> CodeGen["Code Generation<br/>jadx.core.codegen.ClassGen<br/>MethodGen<br/>InsnGen"]
    
    CodeGen --> Output["Java Source Code<br/>jadx.api.ICodeInfo"]
```
Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-195](), [jadx-core/src/main/java/jadx/core/ProcessClass.java:47-105]()

## Visitor Pattern Architecture

The pipeline is built on the Visitor pattern using the `IDexTreeVisitor` interface. Each pass implements this interface to transform the intermediate representation (IR) stored in `ClassNode` and `MethodNode`.

### Visitor Framework Code Association
```mermaid
graph TB
    subgraph "Visitor Framework"
        IDexTreeVisitor["IDexTreeVisitor<br/>jadx.core.dex.visitors.IDexTreeVisitor"]
        AbstractVisitor["AbstractVisitor<br/>jadx.core.dex.visitors.AbstractVisitor"]
        JadxVisitor["@JadxVisitor<br/>jadx.core.dex.visitors.JadxVisitor"]
    end
    
    subgraph "Concrete Visitors"
        ModVisitor["ModVisitor.java<br/>jadx.core.dex.visitors.ModVisitor"]
        ClassModifier["ClassModifier.java<br/>jadx.core.dex.visitors.ClassModifier"]
        EnumVisitor["EnumVisitor.java<br/>jadx.core.dex.visitors.EnumVisitor"]
    end
    
    subgraph "Execution Engine"
        DepthTraversal["DepthTraversal.java<br/>jadx.core.dex.visitors.DepthTraversal"]
        ProcessClass["ProcessClass.java<br/>jadx.core.ProcessClass"]
    end
    
    IDexTreeVisitor -.implements.-> AbstractVisitor
    AbstractVisitor -.extends.-> ModVisitor
    AbstractVisitor -.extends.-> ClassModifier
    AbstractVisitor -.extends.-> EnumVisitor
    
    ProcessClass --> DepthTraversal
    DepthTraversal --> IDexTreeVisitor
```
Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java:70-78](), [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:41-51]()

The `@JadxVisitor` annotation provides metadata for each pass:
- `name`: Display name for the pass.
- `desc`: Description of what the pass does.
- `runAfter`: Dependencies (passes that must run before).
- `runBefore`: Ordering constraints (passes that must run after).

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java:70-77](), [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:41-50]()

## Decompilation Modes

JADX supports three decompilation modes selected via `JadxArgs.getDecompilationMode()`:

| Mode | Description | Use Case | Pipeline |
|------|-------------|----------|----------|
| **AUTO** / **RESTRUCTURE** | Full decompilation with SSA and region formation | Default mode for production | Complete pass list (40+ passes) |
| **SIMPLE** | Basic decompilation without advanced transformations | Faster processing, simpler output | Minimal passes, no region formation |
| **FALLBACK** | Raw instruction dump when decompilation fails | Error recovery | `FallbackModeVisitor` only |

Methods can override the mode using the `DecompileModeOverrideAttr` attribute, allowing per-method fallback even when the class uses `RESTRUCTURE` mode.

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-99](), [jadx-core/src/main/java/jadx/core/ProcessClass.java:166-181](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:50-53]()

## SSA Transformation and Optimization Phase

For `RESTRUCTURE` mode, the pipeline transforms bytecode into Static Single Assignment (SSA) form via `SSATransform` [jadx-core/src/main/java/jadx/core/Jadx.java:142](), followed by iterative optimization passes:

- **ModVisitor**: Modifies or replaces specific instruction patterns, such as anonymous constructor calls, constant keys in switches, and array filling [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java:101-169]().
- **ClassModifier**: Removes synthetic classes, methods, and fields to clean up the output [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:54-69](). It specifically targets synthetic bridge methods [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:152-180]() and synthetic fields in inner classes [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:81-111]().
- **EnumVisitor**: Restores enum classes by matching static initializer patterns and rebuilding enum fields and value arrays [jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java:98-187]().

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:123-176](), [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java:78-170](), [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java:41-69](), [jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java:61-192]()

## Code Generation Stage

Code generation transforms the final IR into Java source code using a hierarchical generator system starting from `ClassGen.java` and `MethodGen.java`.

### Code Generation Hierarchy
```mermaid
graph TD
    ClassNode["ClassNode.java<br/>jadx.core.dex.nodes.ClassNode"] --> ClassGen["ClassGen.java<br/>jadx.core.codegen.ClassGen.makeClass()"]
    
    ClassGen --> Methods["Methods Loop"]
    
    Methods --> MethodGen["MethodGen.java<br/>jadx.core.codegen.MethodGen.addDefinition()"]
    
    MethodGen --> RegionGen["RegionGen.java<br/>jadx.core.codegen.RegionGen.makeRegion()"]
    
    RegionGen --> InsnGen["InsnGen.java<br/>jadx.core.codegen.InsnGen.makeInsn()"]
    
    InsnGen --> NameGen["NameGen.java<br/>jadx.core.codegen.NameGen.assignArg()"]
    
    InsnGen --> Output["ICodeWriter<br/>jadx.api.ICodeWriter"]
```
Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-67](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-127](), [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:19-32]()

### Core Generators
- **ClassGen**: Handles class declarations, imports, and member orchestration [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](). It manages package info [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:144-153]() and imports [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:125-142]().
- **MethodGen**: Manages method signatures [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:81-164]() and delegates body generation. It also handles `@Override` annotations [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:174-191]() and uses `NameGen` for variable naming [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:66]().
- **InsnGen**: Translates individual `InsnNode` and `InsnArg` objects into Java syntax [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-127](). It handles variable assignment [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:149-156]() and declaration [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:158-169]().
- **RegionGen**: Generates high-level control structures like `if` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:102-147]() and `loop` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:163-205](). It also handles variable declarations within regions [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:68-78]().
- **NameGen**: Ensures unique variable names within a method scope, avoiding collisions with fields and keywords [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:52-115]().

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-169](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-78](), [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:19-115]()

## Pipeline Orchestration

The pipeline is orchestrated by `ProcessClass.java`, which manages loading states, executes the visitor chain sequentially via `DepthTraversal`, and handles code generation flags.

Sources: [jadx-core/src/main/java/jadx/core/ProcessClass.java:35-136]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java](jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java](jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockSplitter.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockSplitter.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java)
- [jadx-core/src/main/java/jadx/core/utils/BlockUtils.java](jadx-core/src/main/java/jadx/core/utils/BlockUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugUtils.java](jadx-core/src/main/java/jadx/core/utils/DebugUtils.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernary4.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernary4.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatch10.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatch10.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver3.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver3.java)
- [jadx-core/src/test/smali/conditions/TestTernary4.smali](jadx-core/src/test/smali/conditions/TestTernary4.smali)
- [jadx-core/src/test/smali/trycatch/TestTryCatch10.smali](jadx-core/src/test/smali/trycatch/TestTryCatch10.smali)
- [jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali](jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali)

</details>



Control flow analysis transforms the flat sequence of basic blocks into a structured representation with dominator relationships, loop information, and exception handling boundaries. This phase builds the Control Flow Graph (CFG), computes dominance relationships, and identifies loops and exception handlers.

For instruction-level transformations and SSA construction, see [Decompilation Pipeline](#2.2). For conversion of the CFG into hierarchical region structures, see [Region Formation](#2.4).

---

## Block Representation and Splitting

Each basic block is represented by a `BlockNode` object (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:20-282]()`) containing instructions, control flow edges, and computed analysis data. The `BlockSplitter` visitor (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockSplitter.java:29-84]()`) performs the initial breakdown of instructions into basic blocks based on jump targets, return/throw instructions, and exception edges.

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
        BS["BlockSplitter.splitBasicBlocks()"] --> EB["Enter Block (AFlag.MTH_ENTER_BLOCK)"]
        BS --> XB["Exit Block (AFlag.MTH_EXIT_BLOCK)"]
        BS --> NB["BlockNode (cid, pos, startOffset)"]
        BS --> CN["BlockSplitter.connect()"]
    end
    subNatLangSpace ["Natural Language Space"]
        NL1["Initialize Method Entry/Exit"] -.-> EB
        NL2["Break Bytecode into Basic Blocks"] -.-> NB
        NL3["Link Control Flow Edges"] -.-> CN
    end
```
**Sources:** `[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:20-77]()`, `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockSplitter.java:29-128]()`

### Key Block Properties

| Property | Type | Description |
|----------|------|-------------|
| `cid` | `int` | Constant identifier, immutable (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:25-25]()`) |
| `pos` | `int` | Position in blocks list for `BitSet` indexing (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:30-30]()`) |
| `startOffset` | `int` | Bytecode offset of first instruction (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:35-35]()`) |
| `instructions` | `List<InsnNode>` | Instructions contained in this block (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:37-37]()`) |
| `predecessors` | `List<BlockNode>` | Incoming control flow edges (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:39-39]()`) |
| `successors` | `List<BlockNode>` | Outgoing control flow edges (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:40-40]()`) |
| `cleanSuccessors` | `List<BlockNode>` | Successors excluding exception handlers and back edges (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:41-41]()`) |
| `doms` | `BitSet` | All dominators excluding self (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:46-46]()`) |
| `idom` | `BlockNode` | Immediate dominator (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:61-61]()`) |
| `domFrontier` | `BitSet` | Dominance frontier blocks (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:56-56]()`) |

Clean successors omit exception handler paths and loop back edges to simplify forward analysis (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:140-163]()`).

**Sources:** `[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:20-71]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:140-163]()`

---

## Control Flow Graph Pipeline

The `BlockProcessor` class (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java:40-96]()`) orchestrates control flow analysis through a multi-stage pipeline, ensuring that dominators, dominance frontiers, and loop bounds are correctly identified and updated after graph transformations.

### Processing Stages

```mermaid
graph TB
    Start["BlockProcessor.visit(MethodNode mth)"] --> RemoveUnreach["removeUnreachableBlocks"]
    RemoveUnreach --> ComputeDom1["DominatorTree.compute"]
    ComputeDom1 --> IndepMods["independentBlockTreeMod"]
    IndepMods --> FixLoops["FixMultiEntryLoops.process"]
    FixLoops --> ComputeDom2["DominatorTree.compute"]
    ComputeDom2 --> UpdateClean["updateCleanSuccessors"]
    UpdateClean --> ModLoop{"modifyBlocksTree loop"}
    ModLoop --> ComputeDomN["DominatorTree.compute (final)"]
    ComputeDomN --> DomFront["DominatorTree.computeDominanceFrontier"]
    DomFront --> RegisterLoops["registerLoops"]
    RegisterLoops --> NestedLoops["processNestedLoops"]
    NestedLoops --> PostDom["PostDominatorTree.compute"]
```
**Sources:** `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java:53-96]()`

If the block tree is modified by custom passes, `updateBlocksData(MethodNode mth)` (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java:111-123]()`) recalculates all graph properties.

**Sources:** `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java:53-123]()`

---

## Dominator Tree and Dominance Frontiers

Dominator trees are computed iteratively to establish hierarchical dominance relationships between basic blocks. 

- **Immediate Dominator (`idom`)**: The unique node that strictly dominates a block without dominating any other strict dominator of that block (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:59-61]()`).
- **Dominance Frontier (`domFrontier`)**: The set of all CFG nodes where a dominator's dominance stops, critical for placing `Phi` instructions (`[jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java:20-35]()`) during SSA conversion (`[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:54-56]()`).
- **Post-Dominator Tree**: Computed by reversing CFG edges and running the dominator algorithm starting from the exit block (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/PostDominatorTree.java:15-49]()`). This is utilized for identifying convergence points after conditional branches and exception regions.

**Sources:** `[jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:46-67]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/PostDominatorTree.java:15-49]()`, `[jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java:20-35]()`

---

## Exception Flow Analysis

Exception handling modifies the CFG by introducing edges from potentially throwing instructions to exception handlers (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:48-75]()`).

### Exception Handling Integration

The `BlockExceptionHandler` class (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:48-75]()`) processes `CatchAttr` attributes, wraps try blocks with top and bottom splitter blocks, and links handler blocks (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:82-98]()`).

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
        BEH["BlockExceptionHandler.process()"] --> PCA["processCatchAttr()"]
        BEH --> IEH["initExcHandlers()"]
        BEH --> PTB["prepareTryBlocks()"]
        BEH --> CEH["connectExcHandlers()"]
        CEH --> WTC["wrapBlocksWithTryCatch()"]
    end
    subNatLangSpace ["Natural Language Space"]
        NL1["Detect Catch Attributes"] -.-> PCA
        NL2["Initialize Exception Handlers"] -.-> IEH
        NL3["Prepare Try-Catch Blocks"] -.-> PTB
        NL4["Connect Splitters to Handlers"] -.-> CEH
    end
```
**Sources:** `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:48-98]()`

| Attribute / Flag | Purpose |
|------------------|---------|
| `AFlag.EXC_BOTTOM_SPLITTER` | Marks the block where control flow returns following an exception handler (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:93-93]()`) |
| `AType.EXC_HANDLER` | Identifies a block as the target entry point of an exception handler (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:92-92]()`) |
| `AType.TRY_BLOCKS_LIST` | Stores the complete list of `TryCatchBlockAttr` for the method (`[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:63-63]()`) |

**Sources:** `[jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java:48-75]`, `[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:91-102]()`

---

## Path Analysis and Utilities

The `BlockUtils` utility class (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:46-235]()`) provides core helper functions for path inspection, block lookups, and graph traversals.

| Function | Description |
|----------|-------------|
| `getBlockByOffset(int offset, Iterable<BlockNode> casesBlocks)` | Retrieves a block starting at a specific bytecode offset (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:51-60]()`) |
| `isExceptionHandlerPath(BlockNode b)` | Checks if a block is part of an exception handling flow (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:91-102]()`) |
| `isBackEdge(BlockNode from, BlockNode to)` | Determines if an edge is a loop back-edge (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:129-137]()`) |
| `cleanBitSet(MethodNode mth, BitSet bs)` | Cleans exception handler blocks out of a bitset of basic blocks (`[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:120-127]()`) |

**Sources:** `[jadx-core/src/main/java/jadx/core/utils/BlockUtils.java:46-235]()`

---

## CFG Visualization and Debugging

JADX supports exporting CFG data to Graphviz DOT format via `DotGraphVisitor` (`[jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java:11-81]()`) and debugging utilities via `DebugUtils` (`[jadx-core/src/main/java/jadx/core/utils/DebugUtils.java:49-106]()`) to assist with debugging control flow transformations.

- **`DotGraphVisitor.dump()`**: Standard CFG with basic blocks (`[jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java:24-26]()`).
- **`DotGraphVisitor.dumpRaw()`**: CFG showing raw un-simplified instructions (`[jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java:28-30]()`).
- **`DotGraphVisitor.dumpRegions()`**: CFG showing structured regions (`[jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java:32-34]()`).

**Sources:** `[jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java:11-81]`, `[jadx-core/src/main/java/jadx/core/utils/DebugUtils.java:49-106]()`

---

# Page: Region Formation

# Region Formation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/ForceReturnAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/ForceReturnAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LoopInfo.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LoopInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/RegionRefAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/RegionRefAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/RegisterArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/RegisterArg.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/InsnContainer.java](jadx-core/src/main/java/jadx/core/dex/nodes/InsnContainer.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ProcessState.java](jadx-core/src/main/java/jadx/core/dex/nodes/ProcessState.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/conditions/ConditionRegion.java](jadx-core/src/main/java/jadx/core/dex/regions/conditions/ConditionRegion.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfInfo.java](jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/loops/LoopRegion.java](jadx-core/src/main/java/jadx/core/dex/regions/loops/LoopRegion.java)
- [jadx-core/src/main/java/jadx/core/dex/trycatch/CatchAttr.java](jadx-core/src/main/java/jadx/core/dex/trycatch/CatchAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/AttachTryCatchVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/AttachTryCatchVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/PostDominatorTree.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/PostDominatorTree.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/finaly/MarkFinallyVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/finaly/MarkFinallyVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/AbstractRegionVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/AbstractRegionVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/PostProcessRegions.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/PostProcessRegions.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/IfRegionMaker.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/IfRegionMaker.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/LoopRegionMaker.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/LoopRegionMaker.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionMaker.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionMaker.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionStack.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionStack.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/SwitchRegionMaker.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/SwitchRegionMaker.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ssa/LiveVarAnalysis.java](jadx-core/src/main/java/jadx/core/dex/visitors/ssa/LiveVarAnalysis.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ssa/RenameState.java](jadx-core/src/main/java/jadx/core/dex/visitors/ssa/RenameState.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ssa/SSATransform.java](jadx-core/src/main/java/jadx/core/dex/visitors/ssa/SSATransform.java)
- [jadx-core/src/main/java/jadx/core/utils/RegionUtils.java](jadx-core/src/main/java/jadx/core/utils/RegionUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/blocks/BlockPair.java](jadx-core/src/main/java/jadx/core/utils/blocks/BlockPair.java)
- [jadx-core/src/main/java/jadx/core/utils/blocks/BlockSet.java](jadx-core/src/main/java/jadx/core/utils/blocks/BlockSet.java)
- [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java](jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestOutBlock.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestOutBlock.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums2.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums2.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumsInterface.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumsInterface.java)
- [jadx-core/src/test/java/jadx/tests/integration/loops/TestBreakWithLabel.java](jadx-core/src/test/java/jadx/tests/integration/loops/TestBreakWithLabel.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestClassReGen.java](jadx-core/src/test/java/jadx/tests/integration/others/TestClassReGen.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitch3.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitch3.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitch4.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitch4.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchInLoop5.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchInLoop5.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings2.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings2.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings4.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings4.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings5.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings5.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestLoopInTryCatch2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestLoopInTryCatch2.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestNestedTryCatch2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestNestedTryCatch2.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchFinally12.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchFinally12.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchFinally8.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchFinally8.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchMultiException.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchMultiException.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchMultiException2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestTryCatchMultiException2.java)
- [jadx-core/src/test/smali/conditions/TestOutBlock.smali](jadx-core/src/test/smali/conditions/TestOutBlock.smali)
- [jadx-core/src/test/smali/switches/TestSwitchOverStrings4.smali](jadx-core/src/test/smali/switches/TestSwitchOverStrings4.smali)
- [jadx-core/src/test/smali/switches/TestSwitchOverStrings5.smali](jadx-core/src/test/smali/switches/TestSwitchOverStrings5.smali)
- [jadx-core/src/test/smali/trycatch/TestTryCatchMultiException2.smali](jadx-core/src/test/smali/trycatch/TestTryCatchMultiException2.smali)

</details>



## Overview and Purpose

Region formation is the process of transforming a flat Control Flow Graph (CFG) composed of `BlockNode` objects into a hierarchical tree of `IRegion` objects. This transformation is critical for generating structured Java code from low-level bytecode jumps, mapping control flow into `if-else` conditionals, loops, `switch` statements, and `try-catch-finally` blocks.

- **Input**: A CFG with calculated dominance trees and loop info structures from control flow analysis.
- **Output**: A hierarchical `IRegion` tree attached to `MethodNode.region` via `RegionMakerVisitor` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:20-25]().
- **Next Stage**: Instruction simplification passes and code generation.

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:13-36]()

---

## Transformation Pipeline

The region formation subsystem is orchestrated by `RegionMakerVisitor`, which invokes `RegionMaker` to build initial regions, followed by specialized exception handling, loop restructuring, condition optimization, and validation passes [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:20-36]().

Diagram: Region Formation Pipeline to Code Entities
```mermaid
flowchart TD
    CFG["BlockNode CFG<br/>jadx.core.dex.nodes.BlockNode"]
    RMV["RegionMakerVisitor<br/>jadx.core.dex.visitors.regions.RegionMakerVisitor"]
    RM["RegionMaker<br/>jadx.core.dex.visitors.regions.maker.RegionMaker"]
    PTR["ProcessTryCatchRegions<br/>jadx.core.dex.visitors.regions.ProcessTryCatchRegions"]
    MFV["MarkFinallyVisitor<br/>jadx.core.dex.visitors.finaly.MarkFinallyVisitor"]
    IRV["IfRegionVisitor<br/>jadx.core.dex.visitors.regions.IfRegionVisitor"]
    CR["CheckRegions<br/>jadx.core.dex.visitors.regions.CheckRegions"]
    Regions["IRegion Tree Root<br/>jadx.core.dex.nodes.IRegion"]
    CodeGen["Code Generation Pass"]
    
    CFG --> RMV
    RMV --> RM
    RM --> PTR
    PTR --> MFV
    MFV --> IRV
    IRV --> CR
    CR --> Regions
    Regions --> CodeGen
```
Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:17-36](), [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:25-39]()

**Key Components in the Pipeline**:
- `RegionMakerVisitor`: Implements `AbstractVisitor` and executes `RegionMaker`, exception handler packing, `ProcessTryCatchRegions`, post-processing, cleanup, and synchronized block removal [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:17-36]().
- `RegionMaker`: Recursively traverses basic blocks to construct nested regions [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionMaker.java]() (see also `LoopRegionMaker`, `IfRegionMaker`, `SwitchRegionMaker`).
- `DepthRegionTraversal`: Provides helper methods (`traverse`, `traverseIterative`, `traverseIncludingExcHandlers`) to navigate the region hierarchy during optimization passes.

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/RegionMakerVisitor.java:17-36](), [jadx-core/src/main/java/jadx/core/dex/visitors/regions/maker/RegionMaker.java]()

---

## Region Types and Hierarchy

All structural blocks in JADX implement `IContainer`. Structural containers with internal blocks implement `IRegion`.

| Region Type | Class | Purpose | Key Fields / Methods |
|-------------|-------|---------|----------------------|
| Sequential | `Region` | Linear sequence of blocks/sub-regions | `subBlocks` list |
| Conditional | `IfRegion` | Branching `if-then-else` constructs | `condition`, `thenRegion`, `elseRegion` |
| Loop | `LoopRegion` | Iteration structures (`while`, `for`, etc.) | `condition`, `body`, `LoopType` [jadx-core/src/main/java/jadx/core/dex/regions/loops/LoopRegion.java]() |
| Try-Catch | `TryCatchRegion` | Exception handling regions | `tryRegion`, `tryCatchBlock` |
| Switch | `SwitchRegion` | Multi-way switch branching | `header`, `cases` |

Diagram: Region Class Hierarchy
```mermaid
classDiagram
    class IContainer {
        <<interface>>
        +generate(RegionGen, ICodeWriter)
    }
    class IRegion {
        <<interface>>
        +getSubBlocks() List~IContainer~
    }
    class Region {
        -List~IContainer~ subBlocks
    }
    class IfRegion {
        -IfCondition condition
        -IContainer thenRegion
        -IContainer elseRegion
    }
    class LoopRegion {
        -IfCondition condition
        -IRegion body
        -LoopType type
    }
    class TryCatchRegion {
        -IContainer tryRegion
        -TryCatchBlockAttr tryCatchBlock
    }
    class SwitchRegion {
        -BlockNode header
        -List~CaseInfo~ cases
    }
    
    IContainer <|-- IRegion
    IRegion <|.. Region
    IRegion <|.. IfRegion
    IRegion <|.. LoopRegion
    IRegion <|.. TryCatchRegion
    IRegion <|.. SwitchRegion
```
Sources: [jadx-core/src/main/java/jadx/core/dex/regions/loops/LoopRegion.java]()

---

## Try-Catch and Finally Region Extraction

Exception handling structures are managed via `ProcessTryCatchRegions` and `MarkFinallyVisitor`.

### ProcessTryCatchRegions
`ProcessTryCatchRegions` wraps basic blocks into `TryCatchRegion` nodes based on `TryCatchBlockAttr` metadata attached to the method [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:25-39]().
1. Collects `TryCatchBlockAttr` entries, sorting them to ensure outer try blocks are processed before inner ones [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:41-49]().
2. Traverses regions using `DepthRegionTraversal.traverseIncludingExcHandlers` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:35-38]().
3. Identifies the top splitter block (`tb.getTopSplitter()`), determines valid try sub-blocks excluding exception handler paths (`isHandlerPath`), and wraps them in a `TryCatchRegion` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:51-130]().

Diagram: Try-Catch Region Extraction Mapping
```mermaid
flowchart LR
    MethodNode["MethodNode<br/>jadx.core.dex.nodes.MethodNode"] -->|collects| TryCatchBlockAttr["TryCatchBlockAttr<br/>jadx.core.dex.trycatch.TryCatchBlockAttr"]
    TryCatchBlockAttr -->|getTopSplitter()| BlockNode["topSplitter BlockNode<br/>jadx.core.dex.nodes.BlockNode"]
    BlockNode -->|wrapBlocks()| TryCatchRegion["TryCatchRegion<br/>jadx.core.dex.regions.TryCatchRegion"]
```
Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ProcessTryCatchRegions.java:25-131]()

### MarkFinallyVisitor
`MarkFinallyVisitor` detects and groups duplicate bytecode blocks across normal and exceptional exit edges, marking them with attributes so that structured `try-finally` clauses can be generated correctly [jadx-core/src/main/java/jadx/core/dex/visitors/finaly/MarkFinallyVisitor.java:61-67]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/finaly/MarkFinallyVisitor.java:61-146]()

---

## Loop and If-Region Optimizations

### LoopRegionVisitor
`LoopRegionVisitor` converts generic `while` loops into specialized `for` loops (indexed or for-each) by inspecting phi nodes, loop end increments, and comparison conditions [jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java:45-144]().
- Checks for indexed loops via `checkForIndexedLoop` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java:87-144]().
- Inspects array-based for-each loops via `checkArrayForEach` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java:146-204]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/LoopRegionVisitor.java:45-204]()

### IfRegionVisitor
`IfRegionVisitor` processes `IfRegion` nodes to order branches and optimize code readability [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java:21-47]().
- **Branch Ordering**: `orderBranches` compares block sizes and exit paths, inverting conditions when necessary to form `else-if` chains or streamline returns/throws [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java:62-131]().
- **Redundant Else Removal**: `RemoveRedundantElseVisitor` strips redundant `else` blocks when the `then` branch terminates with `return` or `throw` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java:161-207]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IfRegionVisitor.java:21-207]()

---

## Switch Regions and String Switches

`SwitchRegion` represents multi-way branching constructs generated from bytecode `tableswitch` or `lookupswitch` instructions.
- Contains a `header` basic block and a list of case structures mapping key lists to sub-containers.
- `SwitchOverStringVisitor` restores high-level string switches from low-level bytecode hash-based switch cascades or `if-else` chains [jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java:52-120]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java:52-120]()

---

## Validation and Coverage

`CheckRegions` ensures region formation successfully covered all basic blocks in a method [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java:26-36]().
- Traverses the region tree to collect all processed `BlockNode` instances and compares the count against `mth.getBasicBlocks()` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java:38-60]().
- If basic blocks are missing due to irreducible control flow, a warning is added: `"Code restructure failed: missing block..."` along with fallback instruction disassembly [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java:60-71]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CheckRegions.java:26-87]()

---

# Page: Instruction Simplification

# Instruction Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java](jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/AdjustForIfMergeVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/AdjustForIfMergeVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java](jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/ArgsInfo.java](jadx-core/src/main/java/jadx/core/dex/visitors/shrink/ArgsInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugChecks.java](jadx-core/src/main/java/jadx/core/utils/DebugChecks.java)
- [jadx-core/src/main/java/jadx/core/utils/InsnRemover.java](jadx-core/src/main/java/jadx/core/utils/InsnRemover.java)
- [jadx-core/src/test/java/jadx/tests/api/RaungTest.java](jadx-core/src/test/java/jadx/tests/api/RaungTest.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java](jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java)
- [jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java](jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java)
- [jadx-core/src/test/java/jadx/tests/integration/code/TestArrayAccessReorder.java](jadx-core/src/test/java/jadx/tests/integration/code/TestArrayAccessReorder.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions14.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions14.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions18.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions18.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions21.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions21.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions22.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions22.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernaryInIf.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernaryInIf.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernaryInIf2.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestTernaryInIf2.java)
- [jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedInvoke2.java](jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedInvoke2.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing2.java](jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing2.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing3.java](jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing3.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing4.java](jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing4.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing5.java](jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing5.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing6.java](jadx-core/src/test/java/jadx/tests/integration/others/TestDeboxing6.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestFieldAccessReorder.java](jadx-core/src/test/java/jadx/tests/integration/others/TestFieldAccessReorder.java)
- [jadx-core/src/test/java/jadx/tests/integration/special/TestPackageInfoSupport.java](jadx-core/src/test/java/jadx/tests/integration/special/TestPackageInfoSupport.java)
- [jadx-core/src/test/smali/conditions/TestConditions18.smali](jadx-core/src/test/smali/conditions/TestConditions18.smali)
- [jadx-core/src/test/smali/conditions/TestConditions21.smali](jadx-core/src/test/smali/conditions/TestConditions21.smali)
- [jadx-core/src/test/smali/conditions/TestTernaryInIf2.smali](jadx-core/src/test/smali/conditions/TestTernaryInIf2.smali)
- [jadx-core/src/test/smali/invoke/TestCastInOverloadedInvoke2.smali](jadx-core/src/test/smali/invoke/TestCastInOverloadedInvoke2.smali)
- [jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg1.smali](jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg1.smali)
- [jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg2.smali](jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg2.smali)
- [jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg3.smali](jadx-core/src/test/smali/special/TestPackageInfoSupport/pkg3.smali)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliWriter.java](jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliWriter.java)

</details>



This page documents the instruction simplification subsystem in JADX's decompilation pipeline. Simplification optimizes and transforms intermediate representation (IR) instructions to produce more readable Java code. This occurs after region formation (see [Region Formation](2.4)) and before code generation (see [Code Generation](2.6)).

The simplification process consists of several key passes:
1. **SimplifyVisitor**: Performs semantic optimizations, pattern-based transformations (like `StringBuilder` conversion), and field arithmetic merging [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:48-78]().
2. **ConstInlineVisitor**: Inlines constant values and strings into their usage sites [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:31-40]().
3. **CodeShrinkVisitor**: Inlines variables and removes dead code to make the IR more compact [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:30-35]().
4. **MoveInlineVisitor**: Inlines redundant `MOVE` instructions [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:18-24]().
5. **DeboxingVisitor**: Handles boxing/unboxing conversions and optimizations [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:31-39]().
6. **MarkMethodsForInline** (InlineMethods): Marks synthetic and simple methods for inlining.
7. **PrepareForCodeGen**: Final cleanup and preparation immediately before code generation [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:50-60]().

## Simplification Pipeline and Code Mapping

Title: "Simplification Pipeline Component Mapping"

```mermaid
graph TB
    subgraph "Natural Language Space"
        SemanticOpt["Semantic & Pattern Optimization"]
        ConstProp["Constant Inlining"]
        VarInline["Variable Shrinking & Inlining"]
        MoveInline["Redundant Move Inlining"]
        BoxOpt["Deboxing Optimization"]
        MethodInline["Method Inlining"]
        CodeGenPrep["Code Generation Preparation"]
    end

    subgraph "Code Entity Space"
        SV["SimplifyVisitor<br/>jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java"]
        CIV["ConstInlineVisitor<br/>jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java"]
        CSV["CodeShrinkVisitor<br/>jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java"]
        MIV["MoveInlineVisitor<br/>jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java"]
        DV["DeboxingVisitor<br/>jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java"]
        MFI["MarkMethodsForInline<br/>jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java"]
        PFCG["PrepareForCodeGen<br/>jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java"]
    end

    SemanticOpt --> SV
    ConstProp --> CIV
    VarInline --> CSV
    MoveInline --> MIV
    BoxOpt --> DV
    MethodInline --> MFI
    CodeGenPrep --> PFCG
```

**Pipeline Flow**: `SimplifyVisitor` processes instructions iteratively [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:80-108](). When transformations are made or the `AFlag.REQUEST_CODE_SHRINK` flag is set, `CodeShrinkVisitor.shrinkMethod()` runs to remove dead code and inline variables [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:75-77](). `PrepareForCodeGen` executes as the final pass after variable processing is complete [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:55-59]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:48-78](), [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:30-42](), [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:31-48](), [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:18-24](), [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:31-39](), [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:50-60]()

## SimplifyVisitor

`SimplifyVisitor` is the primary optimization pass that performs semantic transformations on instructions. It operates on a per-method basis, processing each `BlockNode`'s instructions [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:65-74]().

### Visitor Entry Point

The visitor iterates through all basic blocks in a method, applying simplifications until convergence:

Title: "SimplifyVisitor Iterative Processing Flow"

```mermaid
graph TB
    visit["SimplifyVisitor.visit(MethodNode)"]
    simplifyBlock["SimplifyVisitor.simplifyBlock(BlockNode)"]
    simplifyInsn["SimplifyVisitor.simplifyInsn(InsnNode)"]
    simplifyArgs["SimplifyVisitor.simplifyArgs(InsnNode)"]
    changed{"Changed?"}
    shrink["CodeShrinkVisitor.shrinkMethod()"]
    
    visit --> simplifyBlock
    simplifyBlock --> simplifyInsn
    simplifyInsn --> simplifyArgs
    simplifyArgs -.recursive.-> simplifyInsn
    simplifyInsn --> changed
    changed -->|Yes| shrink
    changed -->|Restart| simplifyBlock
```

**Iterative Processing**: The visitor processes instructions in a block via `simplifyBlock`. If an instruction is modified, it rebinds arguments and may restart block processing if instructions were removed to catch new simplification opportunities [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:80-108]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:64-107]()

### Instruction Type Dispatch

`SimplifyVisitor.simplifyInsn()` dispatches to specialized handlers based on `InsnType` [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:128-173]():

| Instruction Type | Handler Method | Transformation |
|-----------------|----------------|----------------|
| `ARITH` | `simplifyArith()` | Arithmetic optimizations (e.g., XOR, negative addition) |
| `IF` | `simplifyIf()` | Condition simplification (e.g., comparison to zero) |
| `TERNARY` | `simplifyTernary()` | Ternary condition simplification |
| `INVOKE` | `convertInvoke()` | StringBuilder chain conversion |
| `IPUT`, `SPUT` | `convertFieldArith()` | Field arithmetic to compound assignment (`+=`, etc.) |
| `CAST`, `CHECK_CAST` | `processCast()` | Unnecessary cast removal |
| `MOVE` | inline | Convert `MOVE` with literal to `CONST` [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:155-164]() |
| `CONSTRUCTOR` | `simplifyStringConstructor()` | String constructor optimization from byte/char arrays |

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:128-173]()

## ConstInlineVisitor

`ConstInlineVisitor` runs after SSA transformation and before type inference to inline constant registers (`CONST`, `CONST_STR`, `CONST_CLASS`) into their respective usage sites [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:31-40]().

- **Null Inlining Checks**: Forbids inlining null literals into instruction arguments where null references would trigger runtime exceptions or invalid semantics (e.g., instance method calls, array length operations) [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:121-167]().
- **String and Class Constants**: Inlines string constants and class literals, converting them into wrapped instructions (`InsnWrapArg`) [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:83-104]().
- **Cleanup**: Removes redundant constant assignment instructions once all references are successfully inlined [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:50-59]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:31-189]()

## CodeShrinkVisitor

`CodeShrinkVisitor` is responsible for variable inlining to reduce the number of temporary registers and produce cleaner code [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:30-35]().

### Inlining Logic
The visitor checks if an `SSAVar` can be safely inlined into its usage site.
- **Single Use**: Generally inlines if the variable is used only once [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:99-113]().
- **Forced Inline**: Inlines if `AFlag.FORCE_ASSIGN_INLINE` is present [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:95]().
- **Constraints**: It forbids inlining lambda expressions as instance arguments (e.g., `(() -> {}).run()`) to maintain valid Java syntax [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:153-167]().
- **Metadata Inheritance**: When inlining, the parent instruction inherits metadata from the inlined instruction [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:207-218]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:78-147](), [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:207-220]()

## MoveInlineVisitor

`MoveInlineVisitor` inspects basic blocks for redundant `MOVE` instructions (`InsnType.MOVE`) and propagates their arguments directly into usage sites [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:18-47]().
- **Safety Checks**: Verifies that the variable is not assigned in a `PhiInsn` and that usage instructions can safely receive the duplicated argument or register reference [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:55-85]().
- **Unbinding**: Once arguments are successfully replaced across all usages, the original `MOVE` instruction is unbound and removed via `InsnRemover` [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:41-43]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java:18-141]()

## DeboxingVisitor

`DeboxingVisitor` identifies and optimizes primitive boxing and unboxing patterns (e.g., `Integer.valueOf()` calls) to restore direct primitive expressions where possible [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:27-39]().
- **Method Matching**: Tracks static `valueOf` methods for primitive wrapper classes (`java.lang.Integer`, `java.lang.Boolean`, etc.) [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:41-58]().
- **Type Transformation**: Rewrites boxing `INVOKE` nodes into primitive `CONST` instructions with explicit primitive type flags when usage safety checks permit [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:85-119]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/DeboxingVisitor.java:31-189]()

## MarkMethodsForInline (InlineMethods)

`MarkMethodsForInline` inspects methods marked as candidate for inlining (`AFlag.METHOD_CANDIDATE_FOR_INLINE`) and generates `MethodInlineAttr` for synthetic accessors, simple field getters/setters, and short forwarder methods [jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java:26-64]().

- **Synthetic Access Patterns**: Recognizes getter and setter patterns on fields and converts them into direct field accesses during code generation [jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java:99-130]().
- **Visibility Adjustment**: Automatically adjusts accessibility modifiers when necessary to allow inlining across package boundaries [jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java:133-184]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java:26-185]()

## Ternary Operation Modification and Condition Simplification

`TernaryMod` transforms `IfRegion` structures into `TernaryInsn` nodes [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:26-68]().

### Transformation Conditions
1. **Branch Content**: Both "then" and "else" branches must contain valid ternary assignment blocks [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:84-91]().
2. **Phi Integration**: The results of both branches must feed into the same `PhiInsn` [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:108-112]().
3. **Return Pattern**: It also handles ternary returns, where an `if-else` returns two different values [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:148-180]().

`IfCondition.simplify()` normalizes complex boolean expressions, such as inverting `!(a != b)` to `a == b` or merging nested logical operations [jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfCondition.java:152-204]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:29-181](), [jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfCondition.java:152-204]()

## Preparation for Code Generation

`PrepareForCodeGen` performs final cleanup before the code generator runs. This pass breaks register dependencies, so it must execute immediately before `CodeGen` [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:50-59]().

### Key Transformations
- **Instruction Removal**: Removes `NOP`, `MONITOR_ENTER/EXIT`, and redundant `MOVE` instructions (e.g., `a = a`) [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:96-128]().
- **Arithmetic Shortening**: Replaces arithmetic operations with short forms like `a += 2` [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:88]().
- **Parenthesis Removal**: Removes unnecessary parentheses for wrapped arithmetic instructions (e.g., `(a + b) + c` -> `a + b + c`) [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:187-202]().
- **Explicit Type Hints**: Adds `AFlag.EXPLICIT_PRIMITIVE_TYPE` to literals that are not `INT` to ensure correct literal suffixes in generated code [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:148-161]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java:50-161]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/AnnotationGen.java](jadx-core/src/main/java/jadx/core/codegen/AnnotationGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/ConditionGen.java](jadx-core/src/main/java/jadx/core/codegen/ConditionGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/TypeGen.java](jadx-core/src/main/java/jadx/core/codegen/TypeGen.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodInlineAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodInlineAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/LiteralArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/LiteralArg.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/mods/TernaryInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/mods/TernaryInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfCondition.java](jadx-core/src/main/java/jadx/core/dex/regions/conditions/IfCondition.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/InlineMethods.java](jadx-core/src/main/java/jadx/core/dex/visitors/InlineMethods.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java](jadx-core/src/main/java/jadx/core/dex/visitors/MarkMethodsForInline.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/SaveCode.java](jadx-core/src/main/java/jadx/core/dex/visitors/SaveCode.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestNumbersFormat.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestNumbersFormat.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestSpecialValues.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestSpecialValues.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestSpecialValues2.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestSpecialValues2.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestBitwiseAnd.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestBitwiseAnd.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestBitwiseOr.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestBitwiseOr.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestCast.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestCast.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions17.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions17.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestFloatCompareNaN.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestFloatCompareNaN.java)
- [jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedAccessor.java](jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedAccessor.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver9.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver9.java)

</details>



## Purpose and Scope

The Code Generation subsystem transforms JADX's intermediate representation (IR) into human-readable Java source code. This is the final stage of the decompilation pipeline, occurring after all analysis, optimization, and region formation passes have completed. The system produces syntactically correct Java code with proper formatting, imports, annotations, and metadata annotations for IDE integration.

For information about preceding IR transformation stages, see [Decompilation Pipeline](), [Control Flow Analysis](), [Region Formation](), and [Instruction Simplification](). For type-related IR processing, see [Type System and Inference]().

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-96](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-76](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-89](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-62]()

## Hierarchical Generator Architecture

The code generation system follows a hierarchical, top-down architecture where each generator is responsible for a specific scope level. Generators delegate to lower-level generators to produce complete code.

Title: Generator Architecture and Code Entity Mapping
```mermaid
graph TD
    ClassGenNode["ClassGen (jadx.core.codegen.ClassGen)"] --> MethodGenNode["MethodGen (jadx.core.codegen.MethodGen)"]
    ClassGenNode --> AnnotationGenNode["AnnotationGen (jadx.core.codegen.AnnotationGen)"]
    MethodGenNode --> RegionGenNode["RegionGen (jadx.core.codegen.RegionGen)"]
    MethodGenNode --> InsnGenNode["InsnGen (jadx.core.codegen.InsnGen)"]
    RegionGenNode --> InsnGenNode
    MethodGenNode --> NameGenNode["NameGen (jadx.core.codegen.NameGen)"]
    InsnGenNode --> NameGenNode
    InsnGenNode --> TypeGenNode["TypeGen (jadx.core.codegen.TypeGen)"]
    RegionGenNode --> ConditionGenNode["ConditionGen (jadx.core.codegen.ConditionGen)"]
    ConditionGenNode --> InsnGenNode
    ClassGenNode --> CodeWriter["ICodeWriter (jadx.api.ICodeWriter)"]
    MethodGenNode --> CodeWriter
    InsnGenNode --> CodeWriter
    RegionGenNode --> CodeWriter
    
    ClassGenNode -.-> ClassNodeRef["ClassNode (jadx.core.dex.nodes.ClassNode)"]
    MethodGenNode -.-> MethodNodeRef["MethodNode (jadx.core.dex.nodes.MethodNode)"]
    RegionGenNode -.-> RegionRef["IContainer (jadx.core.dex.nodes.IContainer)"]
    InsnGenNode -.-> InsnNodeRef["InsnNode (jadx.core.dex.nodes.InsnNode)"]
```
Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-93](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-89](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:57-62]()

### Generator Instantiation and Delegation

Each generator maintains references to its parent generator and the core IR node it operates on:

| Generator | Parent | Core IR Node | Primary Responsibility |
|-----------|--------|--------------|------------------------|
| `ClassGen` [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-59]() | `ClassGen` (inner) or `null` | `ClassNode` [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-57]() | Package, imports, class declaration, fields, methods |
| `MethodGen` [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-54]() | `ClassGen` | `MethodNode` [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-51]() | Method signature, argument list, body generation mode |
| `InsnGen` [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-70]() | `MethodGen` | N/A (`InsnNode` collection) | Individual instruction code generation |
| `RegionGen` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-56]() | `MethodGen` | N/A (`IContainer` structures) | Control flow structures (if/loop/switch/try-catch) |
| `NameGen` [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:19-19]() | `ClassGen` | `MethodNode` | Variable naming and collision avoidance |

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:77-96](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:62-67](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:84-89](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:59-62]()

## Class Code Generation (ClassGen)

`ClassGen` [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-59]() is the top-level generator responsible for producing complete class source files.

### Class Generation Flow

Title: Class Generation Pipeline and Code Entity Flow
```mermaid
flowchart TD
    Start["ClassGen.makeClass (jadx.core.codegen.ClassGen)"] --> CheckPackageInfo{"Is Package Info Class"}
    CheckPackageInfo -->|Yes| MakePackageInfo["ClassGen.makePackageInfo"]
    CheckPackageInfo -->|No| CreateWriters["ICodeWriter creation"]
    
    CreateWriters --> AddClassCode["ClassGen.addClassCode"]
    AddClassCode --> AddPackage["ClassGen.addPackage"]
    AddPackage --> CollectImports["Collect imports"]
    CollectImports --> AddImports["ClassGen.addImports"]
    AddImports --> CombineCode["Combine package + imports + class"]
    
    AddClassCode --> AddClassDecl["ClassGen.addClassDeclaration"]
    AddClassDecl --> AddGenericParams["ClassGen.addGenericTypeParameters"]
    AddGenericParams --> AddSuperClass["extends clause"]
    
    AddClassCode --> AddClassBody["ClassGen.addClassBody"]
    AddClassBody --> AddFields["addFields"]
    AddFields --> AddInnerMethods["addInnerClsAndMethods"]
    
    MakePackageInfo --> Finish["Return ICodeInfo"]
    CombineCode --> Finish
```
Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:117-142](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:155-164](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:166-209]()

### Import Management

`ClassGen` tracks referenced classes via the `imports` set and automatically generates sorted `import` statements [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:69-70](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:125-141](). The system uses short class names when possible and full names when conflicts arise.

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:69-70](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:125-141]()

## Method Code Generation (MethodGen)

`MethodGen` [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-54]() handles method signatures and coordinates body generation.

### Method Signature Generation

```mermaid
flowchart TD
    AddDef["MethodGen.addDefinition"] --> CheckType{"Method Type"}
    
    CheckType -->|"Class Init"| StaticBlock["static block"]
    CheckType -->|"Anonymous Constructor"| SkipSig["Skip signature"]
    CheckType -->|Normal| AddAnnotations["Add annotations"]
    
    AddAnnotations --> CalcModifiers["Calculate access flags"]
    CalcModifiers --> AddModifiers["Add modifiers"]
    AddModifiers --> AddGenericParams["Add generic type parameters"]
    AddGenericParams --> CheckConstructor{"Is Constructor"}
    
    CheckConstructor -->|Yes| AddClassName["Add class short name"]
    CheckConstructor -->|No| AddReturnType["Add return type + alias"]
    
    AddClassName --> AddArgs["Add method arguments"]
    AddReturnType --> AddArgs
    
    AddArgs --> AddMethodArgs["addMethodArguments"]
```
Sources: [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:81-164](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:193-210]()

Sources: [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:62-164]()

## Instruction Code Generation (InsnGen)

`InsnGen` [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-70]() generates source expressions for individual instruction nodes, handling literal arguments, registers, wrapped instructions, and assignments.

### Instruction Generation Flags

`InsnGen` uses a set of `Flags` to govern how expressions are rendered:
- `Flags.BODY_ONLY`: Renders the instruction body without variable assignment [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:78-79]().
- `Flags.BODY_ONLY_NOWRAP`: Renders the body without wrapping negative literals in parentheses [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:80]().
- `Flags.INLINE`: Renders the instruction without emitting a newline or semicolon [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:81]().

Sources: [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:78-82](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:107-147]()

Sources: [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-185]()

## Region Code Generation (RegionGen)

`RegionGen` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-56]() extends `InsnGen` and translates hierarchical control flow regions (`IContainer`) into Java code blocks, such as `if`, `while`, `for`, `switch`, and `try-catch`.

### Loop and Condition Handling

`RegionGen` collaborates with `ConditionGen` to emit complex boolean conditions and checks loop structures (`ForLoop`, `ForEachLoop`, `LoopRegion`) [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:163-205]().

Sources: [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-210]()

## Name Generation (NameGen)

`NameGen` manages local variable and argument names within a method, ensuring uniqueness and preventing collisions with class fields, inner classes, or package names.

### Name Assignment and Uniqueness

```mermaid
flowchart TD
    AssignArg["NameGen.assignArg"] --> CheckFallback{"Fallback mode"}
    CheckFallback -->|Yes| GetFallback["getFallbackName"]
    CheckFallback -->|No| CheckThis{"Is this"}
    
    CheckThis -->|Yes| ReturnThis["Return 'this'"]
    CheckThis -->|No| MakeName["makeArgName"]
    
    MakeName --> GetUnique["getUniqueVarName"]
    GetUnique --> CheckCollision["Check varNames set"]
    CheckCollision --> AppendNum["Append incremental number"]
```
Sources: [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:52-62](), [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:91-115]()

Sources: [jadx-core/src/main/java/jadx/core/codegen/NameGen.java:19-136]()

## Metadata and Annotations

The generation subsystem leverages `ICodeWriter` [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:106-106]() to embed metadata annotations, linking generated code constructs back to their IR representations:
- `code.attachDefinition()`: Marks declarations of classes, methods, and variables [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-195](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:146-146](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:177-177]().
- `code.attachAnnotation()`: Links usages of nodes to enable IDE navigation [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:114-117]().
- `InsnCodeOffset.attach()`: Maps instruction offsets for debugging and source mapping [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:121-121]().

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-195](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:146-146](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:114-117](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:176-178](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:121-121]()

---

# Page: Type System and Inference

# Type System and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java](jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java)
- [jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java](jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClsSet.java](jadx-core/src/main/java/jadx/core/clsp/ClsSet.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspClass.java](jadx-core/src/main/java/jadx/core/clsp/ClspClass.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspClassSource.java](jadx-core/src/main/java/jadx/core/clsp/ClspClassSource.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java](jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspMethod.java](jadx-core/src/main/java/jadx/core/clsp/ClspMethod.java)
- [jadx-core/src/main/java/jadx/core/clsp/SimpleMethodDetails.java](jadx-core/src/main/java/jadx/core/clsp/SimpleMethodDetails.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/ClassTypeVarsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/ClassTypeVarsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/JadxError.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/JadxError.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LocalVarsDebugInfoAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LocalVarsDebugInfoAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodOverrideAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodOverrideAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodTypeVarsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodTypeVarsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/PhiListAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/PhiListAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/InsnDecoder.java](jadx-core/src/main/java/jadx/core/dex/instructions/InsnDecoder.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/parser/SignatureParser.java](jadx-core/src/main/java/jadx/core/dex/nodes/parser/SignatureParser.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/utils/MethodUtils.java](jadx-core/src/main/java/jadx/core/dex/nodes/utils/MethodUtils.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/utils/TypeUtils.java](jadx-core/src/main/java/jadx/core/dex/nodes/utils/TypeUtils.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/InitCodeVariables.java](jadx-core/src/main/java/jadx/core/dex/visitors/InitCodeVariables.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/MethodInvokeVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/MethodInvokeVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/SignatureProcessor.java](jadx-core/src/main/java/jadx/core/dex/visitors/SignatureProcessor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/debuginfo/DebugInfoApplyVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/debuginfo/DebugInfoApplyVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/methods/MutableMethodDetails.java](jadx-core/src/main/java/jadx/core/dex/visitors/methods/MutableMethodDetails.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeBoundInvokeAssign.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeBoundInvokeAssign.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeCompare.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeCompare.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeCompareEnum.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeCompareEnum.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeSearch.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeSearch.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdateFlags.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdateFlags.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdateInfo.java](jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdateInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java](jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/input/InsnDataUtils.java](jadx-core/src/main/java/jadx/core/utils/input/InsnDataUtils.java)
- [jadx-core/src/main/resources/clst/core.jcst](jadx-core/src/main/resources/clst/core.jcst)
- [jadx-core/src/test/java/jadx/core/dex/instructions/args/ArgTypeTest.java](jadx-core/src/test/java/jadx/core/dex/instructions/args/ArgTypeTest.java)
- [jadx-core/src/test/java/jadx/core/dex/nodes/utils/TypeUtilsTest.java](jadx-core/src/test/java/jadx/core/dex/nodes/utils/TypeUtilsTest.java)
- [jadx-core/src/test/java/jadx/core/dex/visitors/typeinference/PrimitiveConversionsTests.java](jadx-core/src/test/java/jadx/core/dex/visitors/typeinference/PrimitiveConversionsTests.java)
- [jadx-core/src/test/java/jadx/core/dex/visitors/typeinference/TypeCompareTest.java](jadx-core/src/test/java/jadx/core/dex/visitors/typeinference/TypeCompareTest.java)
- [jadx-core/src/test/java/jadx/tests/functional/SignatureParserTest.java](jadx-core/src/test/java/jadx/tests/functional/SignatureParserTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/android/TestResConstReplace2.java](jadx-core/src/test/java/jadx/tests/integration/android/TestResConstReplace2.java)
- [jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsUsage.java](jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsUsage.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums9.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums9.java)
- [jadx-core/src/test/java/jadx/tests/integration/generics/TestMethodOverride.java](jadx-core/src/test/java/jadx/tests/integration/generics/TestMethodOverride.java)
- [jadx-core/src/test/java/jadx/tests/integration/generics/TestMissingGenericsTypes2.java](jadx-core/src/test/java/jadx/tests/integration/generics/TestMissingGenericsTypes2.java)
- [jadx-core/src/test/java/jadx/tests/integration/generics/TestTypeVarsFromOuterClass.java](jadx-core/src/test/java/jadx/tests/integration/generics/TestTypeVarsFromOuterClass.java)
- [jadx-core/src/test/java/jadx/tests/integration/generics/TestUsageInGenerics.java](jadx-core/src/test/java/jadx/tests/integration/generics/TestUsageInGenerics.java)
- [jadx-core/src/test/java/jadx/tests/integration/invoke/TestOverloadedMethodInvoke2.java](jadx-core/src/test/java/jadx/tests/integration/invoke/TestOverloadedMethodInvoke2.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestClassImplementsSignature.java](jadx-core/src/test/java/jadx/tests/integration/others/TestClassImplementsSignature.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestCodeMetadata3.java](jadx-core/src/test/java/jadx/tests/integration/others/TestCodeMetadata3.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestIncorrectFieldSignature.java](jadx-core/src/test/java/jadx/tests/integration/others/TestIncorrectFieldSignature.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestPrimitiveCasts2.java](jadx-core/src/test/java/jadx/tests/integration/others/TestPrimitiveCasts2.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestNestedTryCatch3.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestNestedTryCatch3.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver11.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver11.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver12.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver12.java)
- [jadx-core/src/test/java/jadx/tests/integration/variables/TestVariablesDeclAnnotation.java](jadx-core/src/test/java/jadx/tests/integration/variables/TestVariablesDeclAnnotation.java)
- [jadx-core/src/test/java/jadx/tests/integration/variables/TestVariablesInLoop.java](jadx-core/src/test/java/jadx/tests/integration/variables/TestVariablesInLoop.java)
- [jadx-core/src/test/raung/others/TestClassImplementsSignature.raung](jadx-core/src/test/raung/others/TestClassImplementsSignature.raung)
- [jadx-core/src/test/smali/generics/TestMethodOverride.smali](jadx-core/src/test/smali/generics/TestMethodOverride.smali)
- [jadx-core/src/test/smali/generics/TestMissingGenericsTypes2.smali](jadx-core/src/test/smali/generics/TestMissingGenericsTypes2.smali)
- [jadx-core/src/test/smali/others/TestIncorrectFieldSignature.smali](jadx-core/src/test/smali/others/TestIncorrectFieldSignature.smali)
- [jadx-core/src/test/smali/variables/TestVariablesInLoop.smali](jadx-core/src/test/smali/variables/TestVariablesInLoop.smali)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/SourceLineFormatter.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/SourceLineFormatter.java)

</details>



## Purpose and Scope

This document describes JADX's type system and type inference mechanism, which determines the most accurate Java types for variables, expressions, and method signatures in decompiled bytecode. Type inference is essential because DEX bytecode uses a simplified type system (primarily primitives and object references), while Java source code requires precise generic types, array dimensions, and proper type hierarchies.

The primary entry point for this subsystem is `TypeInferenceVisitor`, which runs after SSA transformation and constant inlining `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:43-51]()`. It coordinates with `TypeUpdate` `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java:40-54]()`, `TypeCompare`, and the classpath graph (`ClspGraph` / `ClsSet`) `[jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java:28-41]()` to propagate and resolve types across all methods and variables.

For information about SSA transformation that prepares variables for type inference, see [SSA Transform](). For code generation that uses the inferred types, see [Code Generation]().

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:43-51]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java:40-54]`, `[jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java:28-41]()`

---

## Type Representation (ArgType Hierarchy)

JADX represents all types through the abstract `ArgType` class (`[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:24]`), which defines a sophisticated type hierarchy supporting primitives, objects, arrays, generics, wildcards, and unknown types (`[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:24-176]()`).

### ArgType Class Structure

Title: ArgType Class Hierarchy and Code Entities

```mermaid
classDiagram
    class ArgType {
        <<abstract>>
        +boolean isTypeKnown()
        +boolean isPrimitive()
        +boolean isObject()
        +boolean isArray()
        +boolean isGeneric()
        +boolean isGenericType()
        +boolean isWildcard()
        +ArgType getArrayElement()
        +List~ArgType~ getGenericTypes()
        +boolean containsTypeVariable()
    }
    
    class KnownType {
        <<abstract>>
        +boolean isTypeKnown() true
    }
    
    class PrimitiveArg {
        -PrimitiveType type
        +getPrimitiveType()
    }
    
    class ObjectType {
        -String objName
        +getObject()
    }
    
    class GenericType {
        -List~ArgType~ extendTypes
        +isGenericType() true
    }
    
    class GenericObject {
        -List~ArgType~ generics
        +getGenericTypes()
    }
    
    class WildcardType {
        -ArgType type
        -WildcardBound bound
        +getWildcardType()
        +getWildcardBound()
    }
    
    class ArrayArg {
        -ArgType arrayElement
        +getArrayElement()
        +getArrayDimension()
    }
    
    class UnknownArg {
        -PrimitiveType[] possibleTypes
        +isTypeKnown() false
        +getPossibleTypes()
        +selectFirst()
    }
    
    ArgType <|-- KnownType
    ArgType <|-- UnknownArg
    KnownType <|-- PrimitiveArg
    KnownType <|-- ObjectType
    KnownType <|-- ArrayArg
    ObjectType <|-- GenericType
    ObjectType <|-- GenericObject
    ObjectType <|-- WildcardType
```

Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:24-176]()`

### Key Type Categories

* **Primitive Types**: Fixed set of Java primitives (`INT`, `BOOLEAN`, `BYTE`, `SHORT`, `CHAR`, `FLOAT`, `DOUBLE`, `LONG`, `VOID`) represented by `PrimitiveArg` `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:25-34]()`.
* **Object Types**: Reference types with class names. The `ObjectType` class stores the fully qualified class name as a string `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:88-110]()`.
* **Generic Types**: Type variables (`T`, `E`, etc.) represented by `GenericType` with optional extend bounds `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:111-121]()`.
* **Generic Objects**: Parameterized types (`List<String>`) represented by `GenericObject` with concrete generic arguments `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:131-157]()`.
* **Wildcard Types**: Bounded wildcards (`? extends T`, `? super T`, `?`) represented by `WildcardType` `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:123-129]()`.
* **Array Types**: Multi-dimensional arrays represented recursively by `ArrayArg` wrapping element types `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:159-172]()`.
* **Unknown Types**: Special placeholder types with a set of possible primitive types, used during inference `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:46-80]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/ArgType.java:24-176]()`

---

## SSA Variables and Type Information

### SSAVar Structure

Each SSA variable (`SSAVar`) represents a single assignment of a register and maintains type information through a `TypeInfo` object (`[jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java:28-45]`).

Title: SSAVar and TypeInfo Code Relationships

```mermaid
classDiagram
    class SSAVar {
        -int regNum
        -int version
        -RegisterArg assign
        -List~RegisterArg~ useList
        -List~PhiInsn~ usedInPhi
        -TypeInfo typeInfo
        -CodeVar codeVar
        +getImmutableType()
        +isTypeImmutable()
        +setType(ArgType)
        +markAsImmutable(ArgType)
    }
    
    class TypeInfo {
        -ArgType type
        -Set~ITypeBound~ bounds
        +getType()
        +setType(ArgType)
        +getBounds()
    }
    
    class RegisterArg {
        -SSAVar sVar
        -ArgType initType
        +getSVar()
        +getType()
        +isTypeImmutable()
    }
    
    class CodeVar {
        -String name
        -ArgType type
        -Set~SSAVar~ ssaVars
        +getName()
        +setType(ArgType)
    }
    
    SSAVar --> TypeInfo
    SSAVar --> RegisterArg : assign
    SSAVar --> RegisterArg : useList *
    SSAVar --> CodeVar
    RegisterArg --> SSAVar
```

Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java:28-261]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInfo.java:1-30]()`

### Type Mutability

SSA variables can have **immutable types** when the type is definitively known and cannot change:
* Constants with known types (e.g., `CONST_STRING` results in `ArgType.STRING`) `[jadx-core/src/main/java/jadx/core/dex/instructions/InsnDecoder.java:85-88]()`.
* Method arguments with explicit types.
* Variables marked with `AFlag.IMMUTABLE_TYPE` `[jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java:96-98]()`.

Immutable types are set early and prevent later type updates from changing the type `[jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java:111-117]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java:89-109]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:107-121]()`

---

## Type Bounds System and Comparison

Type inference collects **type bounds** (constraints) from variable assignments and usages, then resolves these bounds to determine the best type (`[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:84-94]()`).

### Bound Types and Comparison

`TypeCompare` compares types to establish dominance, compatibility, or widen/narrow relationships during inference.

Title: Type Bound Hierarchy and Code Integration

```mermaid
classDiagram
    class ITypeBound {
        <<interface>>
        +BoundEnum getBound()
        +ArgType getType()
    }
    
    class TypeBoundConst {
        -BoundEnum bound
        -ArgType type
    }
    
    class ITypeBoundDynamic {
        <<interface>>
    }
    
    class TypeBoundInvokeAssign {
        -BaseInvokeNode invoke
        -int argIndex
    }
    
    class TypeCompare {
        -RootNode root
        +TypeCompareEnum compareTypes(ArgType a, ArgType b)
        +Comparator~ArgType~ getComparator()
    }
    
    ITypeBound <|-- TypeBoundConst
    ITypeBound <|-- ITypeBoundDynamic
    ITypeBoundDynamic <|-- TypeBoundInvokeAssign
    TypeInferenceVisitor --> ITypeBound : collects
    TypeInferenceVisitor --> TypeCompare : uses
```

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:185-198]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeCompare.java:1-50]()`

---

## Type Inference Pipeline and TypeUpdate

The type inference process runs via `TypeInferenceVisitor` (`[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:52]`) after SSA transformation and consists of three main stages (`[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:43-81]()`).

### Type Inference Flow

Title: TypeInferenceVisitor Pipeline Execution

```mermaid
flowchart TD
    Start["TypeInferenceVisitor.visit(MethodNode mth)"]
    AssignImmutable["assignImmutableTypes(mth)<br/>Mark constants and fixed types"]
    InitBounds["initTypeBounds(mth)<br/>Collect bounds from assigns/uses"]
    MergePhiBounds["mergePhiBounds(SSAVar ssaVar)<br/>Share bounds across PHI nodes"]
    RunPropagation["runTypePropagation(mth)<br/>Resolve and apply types"]
    SetImmutable["setImmutableType(mth, ssaVar)<br/>Apply immutable types first"]
    SetBest["setBestType(mth, ssaVar)<br/>Calculate from bounds"]
    SelectBest["selectBestTypeFromBounds<br/>Pick best type via TypeCompare.getComparator()"]
    TypeUpdateApply["TypeUpdate.apply<br/>Propagate to connected vars"]
    Done["Type inference complete"]
    
    Start --> AssignImmutable
    AssignImmutable --> InitBounds
    InitBounds --> MergePhiBounds
    MergePhiBounds --> RunPropagation
    RunPropagation --> SetImmutable
    SetImmutable --> SetBest
    SetBest --> SelectBest
    SelectBest --> TypeUpdateApply
    TypeUpdateApply --> Done
```

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:65-106]()`

### TypeUpdate Propagation

The `TypeUpdate` class (`[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java:40]`) orchestrates recursive type propagation and verification across connected variables and instructions (`[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java:40-54]()`).

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeUpdate.java:40-111]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/typeinference/TypeInferenceVisitor.java:65-106]()`

---

## Class-Path Graph (ClsSet and ClspGraph)

JADX maintains an external and internal classpath hierarchy graph using `ClsSet` (`[jadx-core/src/main/java/jadx/core/clsp/ClsSet.java:38]`) and `ClspGraph` (`[jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java:28]`). This graph is essential for determining supertypes, interfaces, method overrides, and common ancestors during type comparison and type inference.

### Class-Path Graph Architecture

Title: ClspGraph and ClsSet Integration

```mermaid
classDiagram
    class RootNode {
        -ClspGraph clsp
        +getClsp()
        +resolveClass(ArgType)
    }
    
    class ClspGraph {
        -RootNode root
        -Map~String, ClspClass~ nameMap
        -Map~String, Set~String~ superTypesCache
        +loadClsSetFile()
        +addClasspath(ClsSet set)
        +addApp(List~ClassNode~ classes)
        +isImplements(String clsName, String implClsName)
        +getCommonAncestor(String clsName, String implClsName)
        +getMethodDetails(MethodInfo methodInfo)
    }
    
    class ClsSet {
        -RootNode root
        -ClspClass[] classes
        +loadFromClstFile()
        +loadFrom(RootNode root)
        +save(Path path)
    }
    
    class ClspClass {
        -ArgType type
        -ArgType[] parents
        -Map~String, ClspMethod~ methodsMap
        +getParents()
        +getMethodsMap()
    }
    
    RootNode --> ClspGraph
    ClspGraph --> ClspClass : nameMap
    ClsSet --> ClspClass : loads/saves
```

Sources: `[jadx-core/src/main/java/jadx/core/clsp/ClsSet.java:38-88]`, `[jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java:28-114]()`

---

## Generic Signature Parsing and Processing

Generic signatures in class files, fields, and methods are parsed by `SignatureParser` (`[jadx-core/src/main/java/jadx/core/dex/nodes/parser/SignatureParser.java:17-32]`) and applied via `SignatureProcessor`. `TypeUtils` (`[jadx-core/src/main/java/jadx/core/dex/nodes/utils/TypeUtils.java:31]`) handles generic type variable expansion, mapping, and substitutions across class and method boundaries (`[jadx-core/src/main/java/jadx/core/dex/nodes/utils/TypeUtils.java:31-77]()`).

Override methods and type erasure reversion are managed by `OverrideMethodVisitor` (`[jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java:39]`), which inspects base methods from `ClspGraph` and adjusts return types and parameter types accordingly (`[jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java:60-80]()`).

Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/parser/SignatureParser.java:17-32]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/utils/TypeUtils.java:31-77]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java:39-80]()`

---

# Page: Deobfuscation and Renaming

# Deobfuscation and Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/test/resources/samples/small.apk](jadx-cli/src/test/resources/samples/small.apk)
- [jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java](jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java)
- [jadx-core/src/main/java/jadx/api/data/CommentStyle.java](jadx-core/src/main/java/jadx/api/data/CommentStyle.java)
- [jadx-core/src/main/java/jadx/core/codegen/utils/CodeComment.java](jadx-core/src/main/java/jadx/core/codegen/utils/CodeComment.java)
- [jadx-core/src/main/java/jadx/core/codegen/utils/CodeGenUtils.java](jadx-core/src/main/java/jadx/core/codegen/utils/CodeGenUtils.java)
- [jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java](jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java)
- [jadx-core/src/main/java/jadx/core/deobf/NameMapper.java](jadx-core/src/main/java/jadx/core/deobf/NameMapper.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/NotificationAttrNode.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/NotificationAttrNode.java)
- [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java](jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java](jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/InvokeNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/InvokeNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/mods/ConstructorInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/mods/ConstructorInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/rename/SourceFileRename.java](jadx-core/src/main/java/jadx/core/dex/visitors/rename/SourceFileRename.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/rename/UserRenames.java](jadx-core/src/main/java/jadx/core/dex/visitors/rename/UserRenames.java)
- [jadx-core/src/main/java/jadx/core/utils/BetterName.java](jadx-core/src/main/java/jadx/core/utils/BetterName.java)
- [jadx-core/src/main/java/jadx/core/utils/StringUtils.java](jadx-core/src/main/java/jadx/core/utils/StringUtils.java)
- [jadx-core/src/test/java/jadx/core/utils/TestBetterName.java](jadx-core/src/test/java/jadx/core/utils/TestBetterName.java)
- [jadx-core/src/test/java/jadx/core/utils/TestGetBetterClassName.java](jadx-core/src/test/java/jadx/core/utils/TestGetBetterClassName.java)
- [jadx-core/src/test/java/jadx/core/utils/TestGetBetterResourceName.java](jadx-core/src/test/java/jadx/core/utils/TestGetBetterResourceName.java)
- [jadx-core/src/test/java/jadx/tests/functional/StringUtilsTest.java](jadx-core/src/test/java/jadx/tests/functional/StringUtilsTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/deobf/TestRenameOverriddenMethod.java](jadx-core/src/test/java/jadx/tests/integration/deobf/TestRenameOverriddenMethod.java)
- [jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedInvoke4.java](jadx-core/src/test/java/jadx/tests/integration/invoke/TestCastInOverloadedInvoke4.java)
- [jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveClassInPkgChecks.java](jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveClassInPkgChecks.java)
- [jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitivePkgChecks.java](jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitivePkgChecks.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestStringConstructor.java](jadx-core/src/test/java/jadx/tests/integration/others/TestStringConstructor.java)
- [jadx-core/src/test/java/jadx/tests/integration/rename/TestFieldRenameFormat.java](jadx-core/src/test/java/jadx/tests/integration/rename/TestFieldRenameFormat.java)
- [jadx-core/src/test/java/jadx/tests/integration/rename/TestUsingSourceFileName.java](jadx-core/src/test/java/jadx/tests/integration/rename/TestUsingSourceFileName.java)
- [jadx-core/src/test/smali/names/TestCaseSensitiveClassInPkgChecks/1.smali](jadx-core/src/test/smali/names/TestCaseSensitiveClassInPkgChecks/1.smali)
- [jadx-core/src/test/smali/names/TestCaseSensitiveClassInPkgChecks/2.smali](jadx-core/src/test/smali/names/TestCaseSensitiveClassInPkgChecks/2.smali)
- [jadx-core/src/test/smali/names/TestCaseSensitivePkgChecks/1.smali](jadx-core/src/test/smali/names/TestCaseSensitivePkgChecks/1.smali)
- [jadx-core/src/test/smali/names/TestCaseSensitivePkgChecks/2.smali](jadx-core/src/test/smali/names/TestCaseSensitivePkgChecks/2.smali)

</details>



## Purpose and Scope

This document covers JADX's deobfuscation and renaming subsystem, which transforms obfuscated identifiers (packages, classes, methods, fields) into readable names. The system validates identifier legality, manages name aliases, handles user-defined renames, source file name restoration (`SourceFileRename`), and persists renaming mappings for reuse (`DeobfPresets`).

For information about the overall visitor pipeline where deobfuscation occurs, see [Decompilation Pipeline](2.2). For details on the Info classes that store metadata, see [Info Classes and Metadata](8.2).

---

## System Overview

The deobfuscation system operates during the pre-decompile phase ofzuat the visitor pipeline. It consists of key components: identifier validation (`NameMapper`), aliasing systems embedded in info classes (`ClassInfo`, `MethodInfo`, `FieldInfo`), user rename layers (`UserRenames`), source file rename visitors (`SourceFileRename`), and preset management (`DeobfPresets`).

Title: "Deobfuscation System Architecture"
```mermaid
graph TB
    subgraph "DeobfuscationComponents"
        NameMapper["NameMapper"]
        DeobfPresets["DeobfPresets"]
        RenameVisitor["RenameVisitor"]
        SourceFileRename["SourceFileRename"]
        UserRenames["UserRenames"]
    end
    
    subgraph "InfoClassesWithAliasing"
        ClassInfo["ClassInfo"]
        MethodInfo["MethodInfo"]
        FieldInfo["FieldInfo"]
        PackageNode["PackageNode"]
    end
    
    subgraph "ExternalMappings"
        JobfFile["JobfFile"]
    end
    
    subgraph "PipelineIntegration"
        PreDecompile["PreDecompilePhase"]
        RootNode["RootNode"]
    end
    
    JobfFile --> DeobfPresets
    UserRenames --> RenameVisitor
    
    DeobfPresets --> RenameVisitor
    NameMapper --> RenameVisitor
    SourceFileRename --> RenameVisitor
    
    RenameVisitor --> ClassInfo
    RenameVisitor --> MethodInfo
    RenameVisitor --> FieldInfo
    RenameVisitor --> PackageNode
    
    PreDecompile --> RenameVisitor
    RootNode --> DeobfPresets
    
    ClassInfo --> RootNode
    MethodInfo --> RootNode
    FieldInfo --> RootNode
    PackageNode --> RootNode
```

Sources: `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:12-199]()`, `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:34-203]()`, `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:15-204]()`, `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-111]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:30-100]()`

---

## Identifier Validation (`NameMapper`)

The `NameMapper` class provides static utilities for validating Java identifiers and sanitizing invalid names. It enforces Java language rules for identifier legality.

### Reserved Words and Patterns

`NameMapper` maintains a set of reserved Java keywords that cannot be used as identifiers:

- **RESERVED_NAMES**: Set containing keywords like `class`, `interface`, `package`, `private`, `protected`, etc `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:20-75]()`.
- **VALID_JAVA_IDENTIFIER**: Regex pattern matching valid Java identifiers (start with `javaJavaIdentifierStart`, continue with `javaJavaIdentifierPart`) `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:14-15]()`.
- **VALID_JAVA_FULL_IDENTIFIER**: Pattern for dotted identifiers like `com.example.MyClass` `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:17-18]()`.

### Validation Methods

| Method | Purpose | Source Citation |
|--------|---------|-----------------|
| `isReserved(String)` | Checks if name is a Java reserved word. | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:77-79]()` |
| `isValidIdentifier(String)` | Validates single identifier (non-empty, not reserved, matches pattern). | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:81-85]()` |
| `isValidFullIdentifier(String)` | Validates dotted identifier like package names. | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:87-91]()` |
| `isValidAndPrintable(String)` | Combines identifier validation with printability check. | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:93-95]()` |
| `isAllCharsPrintable(String)` | Verifies all characters are printable ASCII (32-126). | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:132-143]()` |
| `isPrintableCodePoint(int)` | Checks if a code point is printable, excluding control characters and specific whitespaces. | `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:113-130]()` |

### Character Sanitization

`NameMapper` provides methods to remove invalid characters from obfuscated names:

- **removeInvalidCharsMiddle(String)**: Removes non-printable and non-identifier characters, but allows numbers that would be invalid at the start `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:157-169]()`.
- **removeInvalidChars(String, String)**: Sanitizes a name and prepends a prefix if the result starts with an invalid character (e.g., a number) `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:176-185]()`.
- **removeNonPrintableCharacters(String)**: Removes only non-printable characters, preserving valid identifier characters even if they're numbers `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:187-195]()`.

Sources: `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:12-199]()`, `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:83-84]()`

---

## Aliasing System

JADX uses an aliasing system where Info classes (`ClassInfo`, `MethodInfo`, `FieldInfo`) store both the original name and a renamed alias. This allows the decompiler to preserve original metadata while displaying deobfuscated names in generated code.

### MethodInfo Aliasing

`MethodInfo` stores method metadata including the original name and an optional alias:

Title: "MethodInfoAliasingStructure"
```mermaid
classDiagram
    class MethodInfo {
        -String name
        -String alias
        -ArgType retType
        -List~ArgType~ argTypes
        -ClassInfo declClass
        -String shortId
        -String rawFullId
        +getAlias() String
        +setAlias(String)
        +removeAlias()
        +hasAlias() boolean
        +getFullId() String
        +getRawFullId() String
        +makeSignature(boolean, boolean) String
    }
    
    class ClassInfo {
        <<InfoClass>>
    }
    
    MethodInfo --> ClassInfo : declClass
```

- **name**: Original method name from bytecode (e.g., `"<init>"` or `"a"`) `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:17]()`.
- **alias**: Deobfuscated name (e.g., `"getUserName"`), initialized to equal `name` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:25]()`, `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:29]()`.
- **setAlias(String)**: Updates the alias `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:156-158]()`.
- **hasAlias()**: Returns true if alias differs from original name `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:164-166]()`.

**ID Generation**: `MethodInfo` generates multiple identifier formats:
- **shortId**: Method signature without class: `name(argTypes)retType` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:33]()`, `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:81-93]()`.
- **rawFullId**: Full path using raw class name: `declClass.rawFullName.shortId` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:34]()`, `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:117-119]()`.
- **getAliasFullName()**: Full name using alias: `declClass.getAliasFullName() + '.' + alias` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:109-111]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:15-204]()`

### FieldInfo and FieldNode Aliasing

`FieldInfo` manages field-level aliasing, tracking the original name, type, and declaring class `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-16]()`. `FieldNode` wraps `FieldInfo` and delegates renaming operations `[jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:15-18]()`.

- **alias**: Initialized to the original `name` `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:22]()`.
- **setAlias(String)**: Updates the field alias for deobfuscation `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:52-54]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:81-83]()`.
- **getRawFullId()**: Returns a unique identifier using the raw (non-aliased) class name and field name/type `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:72-74]()`.
- **hasAlias()**: Checks if the field has been renamed `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:60-62]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-111]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:15-163]()`

---

## Deobfuscation Mappings (`DeobfPresets`)

`DeobfPresets` manages persistent deobfuscation mappings stored in `.jobf` (JADX Obfuscation File) format `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:34-34]()`.

### Preset Storage Structure

Title: "DeobfPresetsStorageMaps"
```mermaid
graph LR
    DeobfPresets["DeobfPresets"]
    
    subgraph "InMemoryMaps"
        pkgPresetMap["pkgPresetMap"]
        clsPresetMap["clsPresetMap"]
        fldPresetMap["fldPresetMap"]
        mthPresetMap["mthPresetMap"]
    end
    
    JobfFile["JobfFile"]
    
    DeobfPresets --> pkgPresetMap
    DeobfPresets --> clsPresetMap
    DeobfPresets --> fldPresetMap
    DeobfPresets --> mthPresetMap
    
    JobfFile -.-> DeobfPresets
    DeobfPresets -.-> JobfFile
```

- **load()**: Reads `.jobf` and populates maps. It parses type prefixes (`p`, `c`, `f`, `m`) and splits on `=` `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:72-113]()`.
- **save()**: Persists current aliases back to the file, sorting entries alphabetically `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:123-147]()`.
- **fill(RootNode)**: Scans the `RootNode` to extract all current aliases into the preset maps `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:149-177]()`.
- **apply(RootNode)**: Triggers the `DeobfuscatorVisitor` to apply these presets to the code nodes `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:179-203]()`.

Sources: `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:34-231]()`

---

## Rename Visitor, Source File Rename, and User Renames

The `RenameVisitor` is responsible for identifying identifiers that require renaming due to invalidity, collisions, or case-sensitivity issues `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:30-30]()`.

### Renaming Rules and Passes

1. **User Renames (`UserRenames`)**: Applied first during `RenameVisitor` initialization or code data update listener execution to honor user-supplied rename configurations `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:34-44]()`.
2. **Source File Rename (`SourceFileRename`)**: Restores or derives class names based on debug source file attributes when available and enabled `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/SourceFileRename.java:24-67]()`.
3. **Class Names**: Checks for non-printable characters, anonymous class patterns (`^\\d+$`), and collisions with inner classes `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:102-132]()`, `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:150-178]()`.
4. **Package Names**: Validates identifiers and ensures the default package is named properly `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:134-147]()`.
5. **Case Sensitivity**: On case-insensitive filesystems, it detects collisions (e.g., `com.A` and `com.a`) and forces a rename using an `IAliasProvider` `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:66-98]()`.
6. **Field/Method Collisions**: Ensures renamed fields/methods within a class do not collide with existing names in the same scope `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:180-196]()`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/RenameVisitor.java:30-200]()`, `[jadx-core/src/main/java/jadx/core/dex/visitors/rename/SourceFileRename.java:24-146]()`

---

## Code Generation Integration and String Utilities

During code generation, JADX uses aliases to produce readable output while providing comments about original names and literals via `CodeGenUtils` and `StringUtils`.

### Literal and String Escaping (`StringUtils`)
The `StringUtils` class provides sophisticated escaping for characters and strings to ensure output is valid Java source code `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:17-17]()`.

- **unescapeString(String)**: Wraps a string in quotes and processes every code point to escape non-printable or special characters `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:48-58]()`.
- **unescapeChar(char)**: Handles single character escaping, prioritizing readable representations (like `'\n'`) or Unicode escapes (`'\uXXXX'`) when printability is low or `escapeUnicode` is enabled `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:89-105]()`.
- **isEscapeNeededForCodePoint(int)**: Determines if a code point requires escaping based on ASCII range, Unicode settings, and `NameMapper.isPrintableCodePoint` `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:73-84]()`.

Sources: `[jadx-core/src/main/java/jadx/core/utils/StringUtils.java:17-134]()`, `[jadx-core/src/main/java/jadx/core/deobf/NameMapper.java:113-130]()`, `[jadx-core/src/main/java/jadx/core/codegen/utils/CodeGenUtils.java:140-155]()`

---

# Page: GUI Application

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-gui/src/main/java/jadx/gui/JadxGUI.java](jadx-gui/src/main/java/jadx/gui/JadxGUI.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java](jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java)
- [jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java](jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java)
- [jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java](jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java](jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java](jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java](jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java)
- [jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java](jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java)
- [jadx-gui/src/main/java/jadx/gui/utils/NLS.java](jadx-gui/src/main/java/jadx/gui/utils/NLS.java)
- [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties](jadx-gui/src/main/resources/i18n/Messages_de_DE.properties)
- [jadx-gui/src/main/resources/i18n/Messages_en_US.properties](jadx-gui/src/main/resources/i18n/Messages_en_US.properties)
- [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties](jadx-gui/src/main/resources/i18n/Messages_es_ES.properties)
- [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties](jadx-gui/src/main/resources/i18n/Messages_id_ID.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties](jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties](jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties](jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties](jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties](jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties)
- [jadx-gui/src/test/java/jadx/gui/TestI18n.java](jadx-gui/src/test/java/jadx/gui/TestI18n.java)
- [jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java](jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java)
- [jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java](jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java)

</details>



This wiki page introduces the JADX GUI application (`jadx-gui`), a Swing-based graphical interface for decompiling and analyzing Android applications and Java bytecode [jadx-gui/src/main/java/jadx/gui/JadxGUI.java:40-46](). It serves as a parent page providing a high-level overview of the GUI architecture, its major subsystems, and its integration with the core decompilation engine.

For details on the command-line interface, see [Command Line Interface](#4). For information about the underlying decompilation engine, see [Core Decompilation Engine](#2).

## Overview

The GUI application uses a modular hub-and-spoke architecture where `MainWindow` orchestrates various loosely coupled subsystems [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](). It manages file loading, project files, background workers, code display, user configuration, and navigation states.

**Key Architectural Patterns:**
- **Hub-and-Spoke**: `MainWindow` connects all panels, menus, and actions.
- **Facade Pattern**: `JadxWrapper` and `JadxSettings` provide simplified abstractions over the core decompiler engine and configuration storage [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62]().
- **Event-Driven**: Event dispatching via `JadxGuiEventsImpl` coordinates updates across components [jadx-gui/src/main/java/jadx/gui/events/types/JadxGuiEventsImpl.java:1-30]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62]()

## Main Window and Core Architecture

`MainWindow` acts as the root container and central coordinator [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](). It sets up the menu structure (`JadxMenuBar`), project tree views (`JTree`), tabbed editors (`TabbedPane`), and background tasks, bridging user interactions directly to the decompiler through `JadxWrapper`.

Title: "MainWindow and Core Architecture Bridge"
```mermaid
graph TB
    subgraph code["Code Entity Space"]
        MW["MainWindow.java"] --> JW["JadxWrapper.java"]
        MW --> MB["JadxMenuBar.java"]
        MW --> TP["TabbedPane.java"]
        MW --> BE["BackgroundExecutor.java"]
        JW --> JD["JadxDecompiler.java"]
    end
```
Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50]()

For details, see [Main Window and Core Architecture](#3.1).

## Settings and Configuration

User configuration is managed by `JadxSettings` and structured via `JadxSettingsData`, persisting preferences across sessions using `JadxConfigAdapter` [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-68](). The `JadxSettingsWindow` provides a graphical tree-based options panel for customizing fonts, decompilation modes, deobfuscation rules, and themes [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:84-156]().

Title: "Settings Flow Code Bridge"
```mermaid
graph LR
    subgraph code["Code Entity Space"]
        JSW["JadxSettingsWindow.java"] -->|updates| JS["JadxSettings.java"]
        JS -->|reads/writes| JSD["JadxSettingsData.java"]
        JSD -->|persists via| JCA["JadxConfigAdapter.java"]
        JS -->|converts to| JA["JadxArgs.java"]
    end
```
Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-141](), [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:84-156]()

For details, see [Settings and Configuration](#3.2).

## Code Display and Navigation

Decompiled source code, bytecode, and resources are rendered inside `TabbedPane`, which embeds `ContentPanel` and specialized text editor components like `AbstractCodeArea` [jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:161](), [jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java:134](). `NavigationController` tracks history to allow quick back and forward jumps between references [jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java:59]().

For details, see [Code Display and Navigation](#3.3).

Sources: [jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:161](), [jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java:134](), [jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java:59]()

## Background Processing and Caching

Heavy operations like asynchronous class loading (`DecompileTask`) and project exports (`ExportTask`) run on `BackgroundExecutor` to maintain UI responsiveness [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:105-110](). Memory and performance are optimized by a multi-tier code cache managed through `CacheManager` [jadx-gui/src/main/java/jadx/gui/cache/manager/CacheManager.java:101]().

For details, see [Background Processing and Caching](#3.4).

Sources: [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:105-110](), [jadx-gui/src/main/java/jadx/gui/cache/manager/CacheManager.java:101]()

## Internationalization

Multi-language support in the GUI is powered by the `NLS` utility class, which reads localized resource bundles (`Messages_*.properties`) from the `i18n` package [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](). Supported locales include English, Chinese, German, Spanish, Korean, and Portuguese [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-10](), [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1-5](), [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:1-5]().

For details, see [Internationalization](#3.5).

Sources: [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-10]()

## Search and Dialogs

The search subsystem (`SearchDialog`, `CommonSearchDialog`) indexes code tokens, text, and comments via `TextSearchIndex` for rapid queries [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:143](). Specialized helper dialogs manage refactoring services (`RenameService`) and connection setups (`ADBDialog`) [jadx-gui/src/main/java/jadx/gui/events/services/RenameService.java:103](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:138]().

For details, see [Search and Dialogs](#3.6).

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:143](), [jadx-gui/src/main/java/jadx/gui/events/services/RenameService.java:103](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:138]()

## Android Device Debugger

The integrated Android Device Debugger connects to real devices or emulators using ADB protocols, coordinating live inspection via `DebugController`, `SmaliDebugger`, and `BreakpointManager` [jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:1-40](). UI components such as `JDebuggerPanel` and `LogcatPanel` present real-time execution states and device logs.

For details, see [Android Device Debugger](#3.7).

Sources: [jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:1-40]()

---

# Page: Main Window and Core Architecture

# Main Window and Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java](jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java](jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java](jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java](jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java)
- [jadx-gui/src/main/java/jadx/gui/report/ExceptionData.java](jadx-gui/src/main/java/jadx/gui/report/ExceptionData.java)
- [jadx-gui/src/main/java/jadx/gui/report/ExceptionDialog.java](jadx-gui/src/main/java/jadx/gui/report/ExceptionDialog.java)
- [jadx-gui/src/main/java/jadx/gui/report/IOExceptionMessageBox.java](jadx-gui/src/main/java/jadx/gui/report/IOExceptionMessageBox.java)
- [jadx-gui/src/main/java/jadx/gui/report/JadxExceptionHandler.java](jadx-gui/src/main/java/jadx/gui/report/JadxExceptionHandler.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java](jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java](jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java](jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java)
- [jadx-gui/src/main/java/jadx/gui/ui/action/ActionModel.java](jadx-gui/src/main/java/jadx/gui/ui/action/ActionModel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java)
- [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java](jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java](jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java](jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java)
- [jadx-gui/src/main/java/jadx/gui/utils/ui/ActionMessageBox.java](jadx-gui/src/main/java/jadx/gui/utils/ui/ActionMessageBox.java)
- [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties](jadx-gui/src/main/resources/i18n/Messages_de_DE.properties)
- [jadx-gui/src/main/resources/i18n/Messages_en_US.properties](jadx-gui/src/main/resources/i18n/Messages_en_US.properties)
- [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties](jadx-gui/src/main/resources/i18n/Messages_es_ES.properties)
- [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties](jadx-gui/src/main/resources/i18n/Messages_id_ID.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties](jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties](jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties](jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties](jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties](jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties)

</details>



## Purpose and Scope

This document describes the `MainWindow` class and its role as the central orchestrator of the JADX GUI application (`jadx-gui`). It covers the initialization sequence, core component relationships, menus, toolbars, actions, shortcuts, utility methods via `UiUtils`, and the integration with the core decompilation engine via `JadxWrapper`.

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:1-183]()

---

## MainWindow: The Application Orchestrator

`MainWindow` extends `JFrame` and serves as the primary window and coordination hub for the entire JADX GUI application. It is responsible for:

- Initializing and coordinating all major subsystems (decompiler bridge, UI components, caching, background execution) [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:255-283]()
- Managing the application lifecycle (opening/closing projects, saving state, handling user actions) [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:489-620]()
- Orchestrating communication between the core decompilation engine and UI components [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:302-316]()
- Maintaining application state through `JadxProject` and `JadxSettings` objects [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-70]()

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-283]()

---

## Core Component Architecture

### Diagram: MainWindow Code Entity Architecture

```mermaid
graph TB
    subgraph "GUI Package (jadx.gui.ui)"
        MW["MainWindow"]
        MB["JadxMenuBar"]
        TR["JTree"]
        TP["TabbedPane"]
        PP["ProgressPanel"]
    end

    subgraph "Bridge and Cache (jadx.gui)"
        JW["JadxWrapper"]
        CO["CacheObject"]
    end

    subgraph "Settings and State (jadx.gui.settings)"
        JS["JadxSettings"]
        JP["JadxProject"]
    end

    subgraph "Jobs and Services (jadx.gui.jobs)"
        BE["BackgroundExecutor"]
        DT["DecompileTask"]
        ET["ExportTask"]
    end

    MW -->|"uses"| JW
    MW -->|"uses"| CO
    MW -->|"uses"| JS
    MW -->|"uses"| JP
    MW -->|"creates"| BE
    MW -->|"contains"| MB
    MW -->|"contains"| TR
    MW -->|"contains"| TP
    MW -->|"contains"| PP
    BE -->|"runs"| DT
    BE -->|"runs"| ET
    JW -->|"wraps"| JD["JadxDecompiler"]
```

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:191-253](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:53-118]()

---

## Key Components and Their Responsibilities

### Backend Integration Layer

| Component | Class / File | Responsibility |
|-----------|-------------|---------------|
| `JadxWrapper` | `jadx.gui.JadxWrapper` | Wraps `JadxDecompiler` and exposes decompilation API to GUI; manages decompiler lifecycle [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:53-118]() |
| `BackgroundExecutor` | `jadx.gui.jobs.BackgroundExecutor` | Executes long-running tasks asynchronously with progress tracking [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:1-50]() |
| `CacheObject` | `jadx.gui.utils.CacheObject` | Provides unified access to node caches for converting between API objects and tree nodes [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java:1-30]() |

### Settings and State Management

| Component | Class / File | Responsibility |
|-----------|-------------|---------------|
| `JadxSettings` | `jadx.gui.settings.JadxSettings` | Persists user preferences (deobfuscation, themes, fonts, shortcuts) to disk via `JadxConfigAdapter` [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-119]() |
| `JadxSettingsWindow` | `jadx.gui.settings.ui.JadxSettingsWindow` | Provides the preferences dialog interface for modifying `JadxSettings` [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:83-121]() |
| `JadxProject` | `jadx.gui.settings.JadxProject` | Maintains project-specific state (file paths, open tabs, tree expansions) [jadx-gui/src/main/java/jadx/gui/settings/JadxProject.java:1-100]() |

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:191-253](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-70](), [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:83-121]()

---

## Initialization Sequence

### Diagram: MainWindow Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "JadxGUI"
    participant MW as "MainWindow"
    participant JS as "JadxSettings"
    participant JW as "JadxWrapper"
    participant UI as "MainWindow.initUI"
    
    Main->>MW: "new MainWindow(settings)"
    MW->>JS: "bind settings data"
    MW->>JW: "new JadxWrapper(this)"
    MW->>MW: "initialize CacheObject, Controllers"
    MW->>UI: "initUI()"
    Note over UI: "Constructs JTree, TabbedPane, JadxMenuBar, JToolBar"
    MW->>MW: "initEvents()"
    MW->>MW: "init()"
    Note over MW: "packs frame, restores window bounds, sets visible, loads CLI args"
```

The initialization follows a strict order:
1. **Settings and State Setup**: Core configuration objects (`JadxSettings`, `JadxProject`) are initialized [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:256-263]()
2. **Backend Services**: Decompiler wrapper and cache infrastructure are created [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:258-262]()
3. **UI Framework**: Base UI components (tree, tabs, panels) are constructed via `initUI()` [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:271]()
4. **Integration Layer**: Services connecting UI to backend are initialized [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:272-274]()
5. **Post-Init Tasks**: UI refresh, event registration, and argument processing [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:275-292]()

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:255-292]()

---

## Menus, Toolbars, Actions, and Shortcuts

`MainWindow` coordinates user interactions through `JadxMenuBar`, context menus, toolbar buttons, and keyboard shortcuts:
- **`JadxMenuBar`**: Structures top-level application menus including File, View, Navigation, Tools, Plugins, and Help [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:160]()
- **Actions and Keybindings**: User actions are modeled centrally using standard Swing `Action` implementations and bound to keyboard accelerators (`KeyStroke`) managed through `JadxSettings` and `ActionModel`.
- **Toolbars**: Quick-access toolbars provide shortcuts for opening files, saving projects, navigating back/forward, and triggering global searches.

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:141-161]()

---

## UiUtils: GUI Helper Subsystem

`UiUtils` (`jadx.gui.utils.UiUtils`) provides common utility functions used across `MainWindow` and other UI dialogs:
- Managing icon scaling and loading via `Icons`.
- Handling font metrics and UI defaults configuration.
- Providing helper wrappers for thread-safe Swing event queue dispatches and error dialog presentations.

Sources: [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java:1-50]()

---

## JadxWrapper: Bridge to Decompilation Engine

`JadxWrapper` acts as the primary adapter layer between the GUI and the core `JadxDecompiler` engine. It handles:
- **Decompiler Lifecycle**: Instantiating and resetting `JadxDecompiler` instances [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:66-88]()
- **API Translation**: Providing access to `JavaClass`, `JavaMethod`, and `JavaField` structures [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:197-220]()
- **Search Operations**: Executing text and class searches across the loaded codebase [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:230-250]()

Sources: [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:53-118]()

---

## Settings Integration

`JadxSettings` uses `JadxConfigAdapter` to serialize and deserialize user preferences to JSON format [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:52-68](). The `JadxSettingsWindow` exposes these settings through hierarchical settings groups in a Swing dialog [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:143-156]().

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-70](), [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:83-147]()

---

## Internationalization Support

The GUI supports multiple languages using resource bundles (`Messages_*.properties`):
- English: `Messages_en_US.properties` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1]()
- Chinese (Simplified): `Messages_zh_CN.properties` [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1]()

Sources: [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-100](), [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1-100]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass15.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass15.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java](jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/WindowLocation.java](jadx-gui/src/main/java/jadx/gui/settings/WindowLocation.java)
- [jadx-gui/src/main/java/jadx/gui/settings/font/FontAdapter.java](jadx-gui/src/main/java/jadx/gui/settings/font/FontAdapter.java)
- [jadx-gui/src/main/java/jadx/gui/settings/font/FontSettings.java](jadx-gui/src/main/java/jadx/gui/settings/font/FontSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java](jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/font/JadxFontDialog.java](jadx-gui/src/main/java/jadx/gui/settings/ui/font/JadxFontDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java](jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java)
- [jadx-gui/src/main/java/jadx/gui/ui/panel/HtmlPanel.java](jadx-gui/src/main/java/jadx/gui/ui/panel/HtmlPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/panel/UndisplayedStringsPanel.java](jadx-gui/src/main/java/jadx/gui/ui/panel/UndisplayedStringsPanel.java)
- [jadx-gui/src/main/java/jadx/gui/utils/FontUtils.java](jadx-gui/src/main/java/jadx/gui/utils/FontUtils.java)
- [jadx-gui/src/main/java/jadx/gui/utils/LangLocale.java](jadx-gui/src/main/java/jadx/gui/utils/LangLocale.java)
- [jadx-gui/src/main/java/jadx/gui/utils/RectangleTypeAdapter.java](jadx-gui/src/main/java/jadx/gui/utils/RectangleTypeAdapter.java)
- [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties](jadx-gui/src/main/resources/i18n/Messages_de_DE.properties)
- [jadx-gui/src/main/resources/i18n/Messages_en_US.properties](jadx-gui/src/main/resources/i18n/Messages_en_US.properties)
- [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties](jadx-gui/src/main/resources/i18n/Messages_es_ES.properties)
- [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties](jadx-gui/src/main/resources/i18n/Messages_id_ID.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties](jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties](jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties](jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties](jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties](jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties)

</details>



The Settings System manages user preferences for the `jadx-gui` application, providing configuration for decompilation behavior, UI appearance, plugins, fonts, window state persistence, and project files (`.jadx`). It implements a multi-layer architecture featuring a facade pattern for accessing settings, serializable data models, and JSON-based persistence via custom GSON adapters.

---

## 1. Architecture Overview and Configuration Flow

The Settings System separates presentation, business logic, data modeling, and persistence across distinct layers. At the center is the `JadxSettings` facade [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62](), which coordinates interactions between UI components, core decompilation arguments (`JadxArgs`), and storage adapters.

Title: Settings System Architecture to Code Entities
```mermaid
graph TB
    subgraph "UI_Layer"
        JSW["JadxSettingsWindow"]
        Tree["SettingsTree"]
        Groups["ISettingsGroup"]
    end
    
    subgraph "Facade_Layer"
        JS["JadxSettings"]
        Font["FontSettings"]
        Shortcuts["ShortcutsWrapper"]
    end
    
    subgraph "Data_Model_Layer"
        JSD["JadxSettingsData"]
        WindowLoc["WindowLocation"]
    end
    
    subgraph "Persistence_Layer"
        JCA["JadxConfigAdapter"]
        ConfigFile["jadx-gui.json"]
    end
    
    JSW --> JS
    Tree --> Groups
    JSW --> Tree
    Groups --> JS
    
    JS --> JSD
    JS --> Font
    JS --> Shortcuts
    
    JSD --> JCA
    JCA --> ConfigFile
```

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-69](), [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:83-106]()

---

## 2. Core Classes and Facade Pattern

`JadxSettings` serves as the primary coordination point for configuration state. It wraps `JadxSettingsData` and handles thread-safe disk synchronization (`sync()`), setting upgrades (`upgradeSettings()`), and conversion to decompiler arguments (`toJadxArgs()`).

| Class / Method | Code Entity / Role |
|----------------|--------------------|
| `JadxSettings` | Main settings manager facade [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62]() |
| `buildConfigAdapter()` | Configures GSON with `PathTypeAdapter` and `RectangleTypeAdapter` [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:64-69]() |
| `sync()` | Synchronously saves current settings to disk under `dataWriteSync` lock [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:115-119]() |
| `toJadxArgs()` | Translates GUI settings into core `JadxArgs` options [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:139-141]() |
| `upgradeSettings()` | Handles schema version migrations [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:88-101]() |

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-141]()

---

## 3. UI Integration and JadxSettingsWindow

The `JadxSettingsWindow` provides a tree-based navigation dialog allowing users to modify preferences interactively. 

Title: Settings Window Component Flow and Code Binding
```mermaid
graph LR
    subgraph "UI_Component_Space"
        JSW_Tree["SettingsTree"]
        JSW_Panel["wrapGroupPanel"]
    end

    subgraph "Code_Entity_Space"
        Decomp["makeDecompilationGroup"]
        Deobf["makeDeobfuscationGroup"]
        Cache["CacheSettingsGroup"]
        Shortcuts["ShortcutsSettingsGroup"]
        Plugins["PluginSettings"]
    end

    JSW_Tree -->|Selection Change| JSW_Panel
    Decomp -.->|Registers to| JSW_Tree
    Deobf -.->|Registers to| JSW_Tree
    Cache -.->|Registers to| JSW_Tree
    Shortcuts -.->|Registers to| JSW_Tree
    Plugins -.->|Registers to| JSW_Tree
```

When settings modifying the decompilation pipeline are altered, the window flags a reload requirement, prompting `MainWindow` to re-trigger project processing on close.

Sources: [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:83-172]()

---

## 4. Project Files and Session Persistence

While `JadxSettings` governs global preferences, `JadxProject` manages workspace-specific state for loaded files, including file paths, open editor tabs, tree expansion states, code renames, and user comments.

Title: Project Serialization Data Flow
```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant JP as JadxProject
    participant PD as ProjectData
    participant FS as FileSystem

    MW->>JP: saveOpenTabs(tabs)
    JP->>PD: setOpenTabs(tabStates)
    MW->>JP: saveProject(file)
    JP->>PD: Serialize via Gson
    PD->>FS: Write JSON project file
```

### Key Project Features
*   **Recent Projects**: Bounded list of `Path` objects capped at 30 entries [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:51-212]().
*   **Window Positions**: Stored via `WindowLocation` objects, ensuring windows restore to exact screen bounds and coordinates [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:223-256]().
*   **Project Serialization**: Managed by `JadxProject` and `ProjectData`, persisting state to `.jadx` files [jadx-gui/src/main/java/jadx/gui/settings/JadxProject.java:53-196]().

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:200-256](), [jadx-gui/src/main/java/jadx/gui/settings/JadxProject.java:53-196]()

---

## 5. Typography, Appearance and Internationalization (i18n)

*   **Font Configuration**: `FontSettings` and `FontAdapter` manage custom fonts for the user interface, source code editors, and Smali text areas [jadx-gui/src/main/java/jadx/gui/settings/font/FontSettings.java:39]().
*   **Localization**: Labels and messages are loaded dynamically through the `NLS` resource bundle system using `Messages_*.properties` files [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:174](). Supported locales include English (`Messages_en_US.properties`), Simplified Chinese (`Messages_zh_CN.properties`), Traditional Chinese (`Messages_zh_TW.properties`), German (`Messages_de_DE.properties`), Russian (`Messages_ru_RU.properties`), Spanish (`Messages_es_ES.properties`), Korean (`Messages_ko_KR.properties`), Brazilian Portuguese (`Messages_pt_BR.properties`), and Indonesian (`Messages_id_ID.properties`).

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:174](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-10]()

---

# Page: Code Display and Navigation

# Code Display and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/deobf/DeobfAliasProvider.java](jadx-core/src/main/java/jadx/core/deobf/DeobfAliasProvider.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/PackageNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/PackageNode.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestImports.java](jadx-core/src/test/java/jadx/tests/integration/others/TestImports.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/LoadTask.java](jadx-gui/src/main/java/jadx/gui/jobs/LoadTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/SilentTask.java](jadx-gui/src/main/java/jadx/gui/jobs/SilentTask.java)
- [jadx-gui/src/main/java/jadx/gui/settings/TabStateViewAdapter.java](jadx-gui/src/main/java/jadx/gui/settings/TabStateViewAdapter.java)
- [jadx-gui/src/main/java/jadx/gui/settings/data/TabViewState.java](jadx-gui/src/main/java/jadx/gui/settings/data/TabViewState.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JClass.java](jadx-gui/src/main/java/jadx/gui/treemodel/JClass.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JField.java](jadx-gui/src/main/java/jadx/gui/treemodel/JField.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JLoadableNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/JLoadableNode.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JMethod.java](jadx-gui/src/main/java/jadx/gui/treemodel/JMethod.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/JNode.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JPackage.java](jadx-gui/src/main/java/jadx/gui/treemodel/JPackage.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JSources.java](jadx-gui/src/main/java/jadx/gui/treemodel/JSources.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/ClassCodeContentPanel.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/ClassCodeContentPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeContentPanel.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeContentPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/CodePanel.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/CodePanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/EditorViewState.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/EditorViewState.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/JadxTokenMaker.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/JadxTokenMaker.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/MouseHoverHighlighter.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/MouseHoverHighlighter.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/SearchBar.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/SearchBar.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dock/DockingManager.java](jadx-gui/src/main/java/jadx/gui/ui/dock/DockingManager.java)
- [jadx-gui/src/main/java/jadx/gui/ui/panel/ContentPanel.java](jadx-gui/src/main/java/jadx/gui/ui/panel/ContentPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/ITabStatesListener.java](jadx-gui/src/main/java/jadx/gui/ui/tab/ITabStatesListener.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/LogTabStates.java](jadx-gui/src/main/java/jadx/gui/ui/tab/LogTabStates.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java](jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/QuickTabsTree.java](jadx-gui/src/main/java/jadx/gui/ui/tab/QuickTabsTree.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/TabBlueprint.java](jadx-gui/src/main/java/jadx/gui/ui/tab/TabBlueprint.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java](jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java)
- [jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java](jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JumpManager.java](jadx-gui/src/main/java/jadx/gui/utils/JumpManager.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JumpPosition.java](jadx-gui/src/main/java/jadx/gui/utils/JumpPosition.java)
- [jadx-gui/src/main/java/jadx/gui/utils/Link.java](jadx-gui/src/main/java/jadx/gui/utils/Link.java)
- [jadx-gui/src/main/java/jadx/gui/utils/dbg/UIWatchDog.java](jadx-gui/src/main/java/jadx/gui/utils/dbg/UIWatchDog.java)
- [jadx-gui/src/main/java/jadx/gui/utils/pkgs/JRenamePackage.java](jadx-gui/src/main/java/jadx/gui/utils/pkgs/JRenamePackage.java)
- [jadx-gui/src/main/java/jadx/gui/utils/pkgs/PackageHelper.java](jadx-gui/src/main/java/jadx/gui/utils/pkgs/PackageHelper.java)
- [jadx-gui/src/test/java/jadx/gui/ui/codearea/JadxTokenMakerTest.java](jadx-gui/src/test/java/jadx/gui/ui/codearea/JadxTokenMakerTest.java)
- [jadx-gui/src/test/java/jadx/gui/utils/pkgs/TestJRenamePackage.java](jadx-gui/src/test/java/jadx/gui/utils/pkgs/TestJRenamePackage.java)

</details>



This page documents the code display system and navigation infrastructure in the JADX GUI. It covers the hierarchical panel structure, the specialized code area implementations for Java and Smali, the tree model hierarchy, tabs, and navigation controllers.

## Display Hierarchy

The display system follows a strictly hierarchical structure from the top-level `TabbedPane` down to individual text tokens.

```mermaid
graph TD
    TP["TabbedPane<br/>(JTabbedPane)"]
    CP["ContentPanel<br/>(JPanel)"]
    ACCP["AbstractCodeContentPanel"]
    CCCP["ClassCodeContentPanel"]
    CoCP["CodeContentPanel"]
    CodeP["CodePanel<br/>(JPanel)"]
    RSP["RTextScrollPane"]
    ACA["AbstractCodeArea<br/>(RSyntaxTextArea)"]
    CA["CodeArea<br/>(Java/Resources)"]
    SA["SmaliArea<br/>(Smali/Bytecode)"]

    TP --> CP
    CP --> ACCP
    ACCP --> CCCP
    ACCP --> CoCP
    CCCP --> CodeP
    CoCP --> CodeP
    CodeP --> RSP
    CodeP --> SB["SearchBar"]
    RSP --> ACA
    ACA --> CA
    ACA --> SA
```

### ContentPanel and CodePanel
`ContentPanel` is the base class for all components placed inside a tab `[jadx-gui/src/main/java/jadx/gui/ui/panel/ContentPanel.java:1-50]`.
- **ClassCodeContentPanel**: Specialized for classes; supports a "Split view" showing Java and Smali side-by-side `[jadx-gui/src/main/java/jadx/gui/ui/codearea/ClassCodeContentPanel.java:33-67]`. It manages synchronization between views using `CodeAreaSyncer` `[jadx-gui/src/main/java/jadx/gui/ui/codearea/ClassCodeContentPanel.java:101-116]`.
- **CodePanel**: A wrapper combining a `SearchBar`, an `RTextScrollPane`, and an `AbstractCodeArea` `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodePanel.java:44-63]`. It handles line number formatting, switching between physical and source lines (debug mode) via `applyLineFormatter()` `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodePanel.java:149-154]`.

Sources: `[jadx-gui/src/main/java/jadx/gui/ui/panel/ContentPanel.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/ClassCodeContentPanel.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodePanel.java]`

---

## Code Area Implementations

All code displays inherit from `AbstractCodeArea`, which extends `RSyntaxTextArea` and provides common features like line wrapping, zooming, and folding `[jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java:64-113]`.

### CodeArea (Java & Resources)
The primary implementation for Java source and text-based resources like `AndroidManifest.xml` or JSON `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java:67-78]`.
- **Syntax Highlighting**: Uses `JadxTokenMaker` for Java code to associate text tokens with internal `ICodeAnnotation` metadata `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java:83-87]`.
- **Hyperlinks**: Implements `CodeLinkGenerator` to allow `Ctrl+Click` navigation to class/method declarations `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java:92-97]`.
- **Context Actions**: Provides a rich popup menu via `JNodePopupBuilder` including "Find Usage", "Go To Declaration", and "View Control Flow Graph" `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java:185-203]`.

### SmaliArea
Displays Dalvik bytecode in Smali syntax `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java:51-71]`.
- **Models**: Uses `NormalModel` for standard Smali `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java:147-166]` or `DebugModel` for an enhanced view including hex offsets and Dalvik opcodes `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java:168-185]`.
- **Debugger Integration**: Supports breakpoint icons (`ICON_BREAKPOINT`) in the gutter `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java:56-57]` and highlighting the currently executing line during a debug session using `runningHighlightTag` `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java:171-172]`.

Sources: `[jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SmaliArea.java]`

---

## Tree Model Hierarchy

The tree model represents the project structure in the sidebar and acts as the bridge between UI nodes and core decompiler entities (`JavaClass`, `JavaMethod`, `JavaField`, `JavaPackage`, `ResourceFile`).

```mermaid
graph TD
    JR["JRoot"]
    JI["JInputs"]
    JS["JSources"]
    JP["JPackage"]
    JC["JClass"]
    JF["JField"]
    JM["JMethod"]
    JRes["JResource"]

    JR --> JI
    JR --> JS
    JR --> JRes
    JS --> JP
    JP --> JP
    JP --> JC
    JC --> JC
    JC --> JF
    JC --> JM
```

- **JNode**: The base class for all tree nodes extending `DefaultMutableTreeNode` and implementing `ITreeNode` `[jadx-gui/src/main/java/jadx/gui/treemodel/JNode.java:26-55]`.
- **JClass**: Wraps `JavaClass`, managing inner classes, fields, methods, decompilation execution, and renaming `[jadx-gui/src/main/java/jadx/gui/treemodel/JClass.java:38-63]`.
- **JMethod / JField**: Wraps `JavaMethod` and `JavaField`, providing UI metadata, signatures, and context actions `[jadx-gui/src/main/java/jadx/gui/treemodel/JMethod.java:27-40]`.
- **JPackage**: Wraps `JavaPackage`, aggregating classes and sub-packages `[jadx-gui/src/main/java/jadx/gui/treemodel/JPackage.java:20-47]`.

Sources: `[jadx-gui/src/main/java/jadx/gui/treemodel/JNode.java]`, `[jadx-gui/src/main/java/jadx/gui/treemodel/JClass.java]`, `[jadx-gui/src/main/java/jadx/gui/treemodel/JMethod.java]`, `[jadx-gui/src/main/java/jadx/gui/treemodel/JPackage.java]`

---

## Navigation Infrastructure

Navigation is managed by `TabsController` (logical state) and `TabbedPane` (visual state).

### TabsController
Manages the lifecycle of `TabBlueprint` objects, which represent the data behind a tab `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java:27-36]`.
- **Code Jumping**: `codeJump(JNode node)` handles complex navigation, such as loading a parent class and searching for the offset of an inner class or method declaration using metadata `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java:120-152]`.
- **Preview Tabs**: If enabled in settings, opening a node from the tree uses a single "Preview" tab that is replaced by the next node unless pinned or double-clicked `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java:88-94]`.

### TabbedPane
The visual container managing `ContentPanel` instances and tab-related events `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:64-97]`.
- **Key Bindings**: Intercepts `Ctrl+Tab` for switching between the last two active tabs and `Ctrl+W` for closing tabs `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:122-187]`.
- **Navigation History**: Uses `NavigationController` to track and traverse the history of visited nodes.

### Code Entity Navigation Flow
The following diagram bridges the GUI components to the underlying code entities during a navigation event.

```mermaid
sequenceDiagram
    participant U as "User (GUI)"
    participant CA as "CodeArea (UI)"
    participant TC as "TabsController (Logic)"
    participant JM as "JumpManager (History)"
    participant TP as "TabbedPane (Container)"
    participant JN as "JNode (Entity)"

    U->>CA: "Ctrl + Click on Token"
    CA->>TC: "codeJump(JNode)"
    TC->>JN: "getRootClass()"
    TC->>JM: "addPosition(JumpPosition)"
    TC->>TC: "openTab(JNode)"
    TC->>TP: "onTabOpen(TabBlueprint)"
    TP->>TP: "selectTab(ContentPanel)"
    TC->>TP: "onTabCodeJump(JumpPosition)"
    TP->>CA: "scrollToPos(offset)"
```

Sources: `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java]`, `[jadx-gui/src/main/java/jadx/gui/utils/JumpManager.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java]`

---

## Search and Interaction

### SearchBar
An inline toolbar for searching text within the current `CodeArea` `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SearchBar.java]`.
- **Engine**: Uses `SearchEngine.find()` from the RSyntaxTextArea library.
- **Modes**: Supports Match Case, Whole Word, and Regular Expressions.

### MouseHoverHighlighter
When hovering over an identifier in `CodeArea`, this component highlights all occurrences of that identifier within the visible area `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java:107-110]`. It uses `CodeLinkGenerator` to identify the `JavaNode` at the current mouse offset.

### System-to-Code Mapping
The following table maps GUI interaction concepts to their primary implementation classes.

| Feature | Primary Class | Role |
| --- | --- | --- |
| Code Highlighting | `JadxTokenMaker` | Maps source tokens to JADX metadata `[jadx-gui/src/main/java/jadx/gui/ui/codearea/JadxTokenMaker.java:22-29]` |
| Jump History | `JumpManager` | Stores navigation stack of `JumpPosition` |
| Search UI | `SearchBar` | Handles local text search and "Mark All" `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SearchBar.java]` |
| Tab Logic | `TabsController` | Orchestrates tab opening/closing/selection `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java:27-42]` |

Sources: `[jadx-gui/src/main/java/jadx/gui/ui/codearea/SearchBar.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/CodeArea.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/codearea/JadxTokenMaker.java]`, `[jadx-gui/src/main/java/jadx/gui/ui/tab/TabsController.java]`

---

# Page: Background Processing and Caching

# Background Processing and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-commons/jadx-app-commons/README.md](jadx-commons/jadx-app-commons/README.md)
- [jadx-commons/jadx-app-commons/build.gradle.kts](jadx-commons/jadx-app-commons/build.gradle.kts)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java](jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java](jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java](jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java](jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java](jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java](jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java](jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java)
- [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java](jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java](jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java](jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java)
- [jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java](jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java)
- [jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java](jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java)

</details>



## Purpose and Scope

This document describes JADX GUI's asynchronous task execution system, background processing infrastructure (`BackgroundExecutor`, `DecompileTask`, `ExportTask`) [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:34-48](), [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:22-36](), and the multi-tier code cache and memory management architecture [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java:63-74](). It details how long-running operations are scheduled, executed, cached, and safely terminated under resource constraints.

Sources: [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:34-48](), [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:22-36](), [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java:63-74]()

---

## Background Processing Architecture

JADX GUI manages asynchronous operations through `BackgroundExecutor` [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:34-48](), ensuring that intensive tasks such as full application decompilation, exports, usages collection, and analysis execute without blocking the Swing Event Dispatch Thread (EDT).

### BackgroundExecutor and Task Management

The `BackgroundExecutor` class accepts tasks implementing `IBackgroundTask` and schedules them via an internal single-threaded task queue (`taskQueueExecutor`), while parallelizing internal sub-jobs across multiple worker threads using `ITaskExecutor` [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:40-48](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:112-116]().

Title: "Background Execution Subsystem Architecture and Code Entities"
```mermaid
graph TB
    MainWindow["MainWindow"] --> BackgroundExecutor["BackgroundExecutor.java"]
    ProgressPanel["ProgressPanel"] --> ProgressUpdater["ProgressUpdater"]
    BackgroundExecutor --> ProgressUpdater
    JadxSettings["JadxSettings"] --> BackgroundExecutor
    
    subgraph "Task Implementations"
        DecompileTask["DecompileTask.java"]
        ExportTask["ExportTask.java"]
        SimpleTask["SimpleTask"]
        QuarkManager["QuarkManager.java"]
    end
    
    BackgroundExecutor -->|"buildTask(IBackgroundTask)"| InternalTask["InternalTask"]
    InternalTask --> DecompileTask
    InternalTask --> ExportTask
    InternalTask --> SimpleTask
    InternalTask --> QuarkManager
    
    subgraph "Execution Methods"
        execute["execute(IBackgroundTask)"]
        runTask["runTask(InternalTask)"]
        taskComplete["taskComplete(InternalTask)"]
    end
    
    BackgroundExecutor --> execute
    execute --> runTask
    runTask --> taskComplete
```
Sources: [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:34-48](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:50-61]()

### Task Execution Workflow

When a background task is initiated, `BackgroundExecutor` wraps it in an `InternalTask`, queries the task for its `ITaskExecutor`, configures threads according to `JadxSettings`, and monitors progress and timeouts [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:118-149]().

Title: "Background Task Execution Sequence"
```mermaid
sequenceDiagram
    participant UI as MainWindow
    participant BE as BackgroundExecutor
    participant IT as InternalTask
    participant TE as ITaskExecutor
    participant BT as IBackgroundTask
    
    UI->>BE: "execute(task)"
    BE->>IT: "buildTask(task)"
    BE->>BT: "scheduleTasks()"
    BT-->>BE: "return ITaskExecutor"
    BE->>TE: "execute()"
    
    loop Task Monitoring
        BE->>BE: "buildCancelCheck()"
        Note over BE: "Evaluates timeouts and heap usage"
    end
    
    TE-->>BE: "awaitTermination()"
    BE->>BT: "onDone(internalTask)"
    BE->>UI: "UiUtils.uiRunAndWait(task.onFinish)"
    BE->>BE: "taskComplete(internalTask)"
```
Sources: [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:50-61](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:125-149](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:151-175]()

### Key Background Operations

| Operation | Entry Point | Task Class / Handler | Purpose |
|-----------|-------------|----------------------|---------|
| **Full Decompilation** | `MainWindow.requestFullDecompilation()` | `DecompileTask` | Decompile and index all included classes in parallel [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:38-54]() |
| **Project Export** | `MainWindow.exportProject()` | `ExportTask` | Export sources and resources to disk |
| **Usage Search** | `UsageDialog.openInit()` | `SimpleTask` | Collect references and usage sites for classes, methods, or fields [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:67-80]() |
| **Quark Analysis** | `QuarkManager.start()` | `BackgroundExecutor` | Run Python-based Quark engine analysis on APK files [jadx-gui/src/main/java/jadx/plugins/quark/QuarkManager.java:46-58]() |

Sources: [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:38-54](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:67-80](), [jadx-gui/src/main/java/jadx/plugins/quark/QuarkManager.java:46-58]()

---

## Multi-Tier Caching System

JADX employs caching mechanisms at multiple levels to balance memory consumption and UI responsiveness: source code caching via `ICodeCache` and GUI node caching via `JNodeCache`.

### Code Caching and Modes

The core decompilation engine uses `ICodeCache` implementations supporting multiple strategies. During background indexing (`DecompileTask`), classes check the code cache via `codeCache.contains(...)` before invoking full decompilation [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:74-96]().

Title: "Code Cache Data Flow and Verification"
```mermaid
graph LR
    subgraph "DecompileTask.java"
        batch["List<JavaClass> batch"]
        check["codeCache.contains(cls.getRawName())"]
        decompile["cls.decompile()"]
        increment["complete.incrementAndGet()"]
    end
    
    batch --> check
    check -- "No" --> decompile
    decompile --> increment
    check -- "Yes" --> increment
```
Sources: [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:74-96]()

### GUI Node Caching

To prevent redundant object allocation and track tree structures, `JNodeCache` maps core API node references (`ICodeNodeRef`) to GUI tree nodes (`JNode`) [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java:24-43]().
- **Storage**: Maintained via a thread-safe `ConcurrentHashMap` inside `JNodeCache` [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java:24-27]().
- **Global Context**: Managed alongside global application state within `CacheObject` [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java:13-30]().
- **Lifecycle Cleanup**: Supports selective removal or purging of entire class subtrees via `removeWholeClass(JavaClass)` when classes are unloaded without forcing unnecessary class loading [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java:83-99]().

Sources: [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java:24-43](), [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java:13-38](), [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java:83-99]()

---

## Memory Management and Strategies

Because decompilation and analysis of large APK or DEX files can consume significant memory, JADX integrates memory tracking and defensive unloading strategies.

### Memory Monitoring and Thresholds

`UiUtils` calculates a fixed minimum free memory threshold (`MIN_FREE_MEMORY`) upon startup, based on the maximum heap configured for the JVM instance [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java:63-74](). 
During background tasks (e.g., `DecompileTask`), if available heap drops below this safety margin, background executors trigger cancellation with `TaskStatus.CANCEL_BY_MEMORY`, displaying a low-memory warning and surfacing the heap usage bar [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:140-144]().

### Cancellation and Timeouts

Background tasks can be terminated due to user cancellation, memory depletion, or timeout rules [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:128-144]().
- **Time Limits**: `DecompileTask` computes dynamic time limits proportional to the class count (`classCount * CLS_LIMIT + 5000`, where `CLS_LIMIT` defaults to 50ms per class) [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:25-29]().
- **Thread Termination**: `BackgroundExecutor` handles task cancellation by interrupting running threads and forcefully shutting down the task executor via `taskQueueExecutor.shutdownNow()` if termination takes too long [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:63-81](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:181-208]().

### Node Unloading

Upon completion of heavy background passes like `DecompileTask`, JADX explicitly invokes `wrapper.unloadClasses()` and requests garbage collection (`System.gc()`) to release intermediate AST structures and free up heap memory [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:113-115]().

Sources: [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java:63-74](), [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:25-29](), [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java:113-115](), [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:63-81]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-gui/src/main/java/jadx/gui/JadxGUI.java](jadx-gui/src/main/java/jadx/gui/JadxGUI.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java](jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java)
- [jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java](jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java)
- [jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java](jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java](jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java](jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java](jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java)
- [jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java](jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java)
- [jadx-gui/src/main/java/jadx/gui/utils/NLS.java](jadx-gui/src/main/java/jadx/gui/utils/NLS.java)
- [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties](jadx-gui/src/main/resources/i18n/Messages_de_DE.properties)
- [jadx-gui/src/main/resources/i18n/Messages_en_US.properties](jadx-gui/src/main/resources/i18n/Messages_en_US.properties)
- [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties](jadx-gui/src/main/resources/i18n/Messages_es_ES.properties)
- [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties](jadx-gui/src/main/resources/i18n/Messages_id_ID.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties](jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties](jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties](jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties](jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties](jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties)
- [jadx-gui/src/test/java/jadx/gui/TestI18n.java](jadx-gui/src/test/java/jadx/gui/TestI18n.java)
- [jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java](jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java)
- [jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java](jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java)

</details>



This page documents the NLS (National Language Support) system that enables multi-language support across 9 languages in the JADX GUI. All user-facing text is externalized into properties files, enabling runtime language selection and localization maintenance.

---

## NLS System Architecture

The `NLS` class in `jadx.gui.utils.NLS` provides a centralized string localization mechanism using Java's `ResourceBundle` system. GUI components retrieve localized strings through static methods, with automatic fallback to English for missing translations.

### NLS Class Structure and Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        PropsDir["jadx-gui/src/main/resources/i18n/"]
        EnglishProps["Messages_en_US.properties"]
        ChineseProps["Messages_zh_CN.properties"]
        OtherProps["Messages_*.properties<br/>(7 more languages)"]
    end

    subgraph "Code Entity Space"
        NLS["NLS<br/>(jadx.gui.utils.NLS)"]
        LangLocale["LangLocale<br/>(jadx.gui.utils.LangLocale)"]
        JadxSettings["JadxSettings<br/>(jadx.gui.settings.JadxSettings)"]
        JadxSettingsData["JadxSettingsData<br/>(jadx.gui.settings.JadxSettingsData)"]
        
        MainWindow["MainWindow<br/>(jadx.gui.ui.MainWindow)"]
        SettingsUI["JadxSettingsWindow<br/>(jadx.gui.settings.ui.JadxSettingsWindow)"]
    end
    
    JadxSettingsData -->|"persists locale"| JadxSettings
    JadxSettings -->|"getLangLocale()"| LangLocale
    NLS -->|"loads based on"| LangLocale
    NLS -.->|"reads from"| PropsDir
    PropsDir --> EnglishProps
    PropsDir --> ChineseProps
    PropsDir --> OtherProps
    
    MainWindow -->|"NLS.str(key)"| NLS
    SettingsUI -->|"NLS.str(key)"| NLS
```

Sources: [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](), [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:174-175](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:42-43](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-2]()

### Supported Languages

JADX currently supports 9 languages through the `Messages_*.properties` system. Each file includes a `language.name` key for self-identification in the UI.

| Language | Locale Code | Properties File | Key Identification |
|----------|-------------|-----------------|--------------------|
| English | en_US | `Messages_en_US.properties` | `language.name=English` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1]() |
| Chinese (Simplified) | zh_CN | `Messages_zh_CN.properties` | `language.name=中文（简体）` [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1]() |
| Chinese (Traditional) | zh_TW | `Messages_zh_TW.properties` | `language.name=中文 (繁體)` [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties:1]() |
| German | de_DE | `Messages_de_DE.properties` | `language.name=Deutsch` [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:1]() |
| Spanish | es_ES | `Messages_es_ES.properties` | `language.name=Español` [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties:1]() |
| Korean | ko_KR | `Messages_ko_KR.properties` | `language.name=한국어` [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties:1]() |
| Portuguese (Brazil) | pt_BR | `Messages_pt_BR.properties` | `language.name=Português` [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties:1]() |
| Russian | ru_RU | `Messages_ru_RU.properties` | `language.name=Русский` [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties:1]() |
| Indonesian | id_ID | `Messages_id_ID.properties` | `language.name=Indonesian` [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties:1]() |

Sources: [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties:1](), [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties:1]()

---

## String Retrieval API

The `NLS` class provides static methods for retrieving localized strings. These methods are used throughout the GUI wherever user-facing text is displayed.

### Basic String Lookup
The primary method is `NLS.str(String key)`, which returns the localized string for the given key.

```java
// Examples of NLS usage in GUI components
setTitle(NLS.str("preferences.title"));
```

### Parameterized String Formatting
The NLS system supports parameterized strings using standard Java `String.format()` patterns.

| Key Example | Purpose | English Template |
|-------------|---------|------------------|
| `menu.update_label` | Version update | `New version %s available!` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:37]() |
| `message.load_errors` | Loading failure | `Load failed.\nErrors count: %d...` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:147]() |
| `heapUsage.text` | Memory status | `JADX memory usage: %.2f GB of %.2f GB...` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:172]() |

Sources: [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:37](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:147](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:172]()

---

## Properties File Structure

Each `Messages_*.properties` file follows a hierarchical key naming convention for organizational clarity, bridging natural language resource keys directly to code system categories.

### Property Key Organization

```mermaid
graph TB
    subgraph "Natural Language Resource"
        PropsFile["Messages_*.properties"]
    end
    
    subgraph "Code System Categories"
        Menu["menu.* (JadxMenuBar)"]
        File["file.* (MainWindow actions)"]
        Prefs["preferences.* (JadxSettingsWindow)"]
        Search["search_dialog.* (SearchDialog)"]
        Tabs["tabs.* (TabbedPane)"]
        Msg["message.* (JOptionPane / ProgressPanel)"]
    end
    
    PropsFile --> Menu
    PropsFile --> File
    PropsFile --> Prefs
    PropsFile --> Search
    PropsFile --> Tabs
    PropsFile --> Msg
```

Sources: [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-200]()

### Key Naming Convention Table

| Prefix | UI Location | Example Keys |
|--------|-------------|--------------|
| `menu.*` | Main menu bar | `menu.file`, `menu.view`, `menu.tools` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:3-28]() |
| `file.*` | File operations | `file.open_action`, `file.save_project`, `file.exit` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:40-58]() |
| `tree.*` | Project tree | `tree.sources_title`, `tree.resources_title`, `tree.loading` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:70-76]() |
| `search.*` | Search controls | `search.regex`, `search.match_case`, `search.find` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:103-109]() |
| `tabs.*` | Editor tabs | `tabs.close`, `tabs.pin`, `tabs.code`, `tabs.smali` [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:118-137]() |
| `preferences.*` | Settings dialog | `preferences.appearance`, `preferences.decompile`, `preferences.language` |

Sources: [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-200]()

---

## Language Selection and Configuration

The language setting is managed through the `LangLocale` class and persisted in `JadxSettings`.

### Language Change Sequence

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "JadxSettingsWindow"
    participant Settings as "JadxSettings"
    participant Data as "JadxSettingsData"
    
    User->>SettingsUI: Select Language in Dropdown
    SettingsUI->>Settings: Update LangLocale
    Settings->>Data: update langLocale field
    User->>SettingsUI: Click Save
    SettingsUI->>Settings: sync()
    Settings->>Settings: configAdapter.save(settingsData)
    
    Note over User, Data: On next startup
    Settings->>Settings: loadSettingsData()
    Settings->>NLS: Initialize with loaded Locale
```

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:114-118](), [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30]()

### Implementation Details
- **Persistence:** The locale is stored in `JadxSettingsData` and handled by `JadxSettings` during the `sync()` operation [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:114-118]().
- **UI Detection:** `JadxSettingsWindow` tracks language changes to determine if a restart notification or UI reload is necessary.
- **Default Locale:** If no setting exists, the system defaults to English (`en_US`).

Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:114-118](), [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30]()

---

## Translation Fallback and Maintenance

The NLS system uses Java's `ResourceBundle` fallback chain. If a key is missing in a specific locale (e.g., `Messages_de_DE.properties`), it defaults to the value in the base bundle (English).

**Maintenance Indicators:**
Incomplete translations are indicated in the properties files by commented-out keys prefixed with `#`. For example:
- In German: `#menu.enable_preview_tab=Enable Preview Tab` [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:10]()
- In Spanish: `#menu.recent_projects=Recent projects` [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties:5]()

This allows developers to identify missing translations while ensuring the application remains functional using the English fallback.

Sources: [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:10](), [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties:5](), [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30]()

---

# Page: Search and Dialogs

# Search and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java](jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java](jadx-gui/src/main/java/jadx/gui/jobs/DecompileTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java](jadx-gui/src/main/java/jadx/gui/jobs/ExportTask.java)
- [jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java](jadx-gui/src/main/java/jadx/gui/jobs/IBackgroundTask.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/CommentAction.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/CommentAction.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/mode/JCodeMode.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/mode/JCodeMode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommentDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/CommentDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java](jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java)
- [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileDialog.java](jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java](jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java)
- [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileNameMultiExtensionFilter.java](jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileNameMultiExtensionFilter.java)
- [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JClassExportType.java](jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JClassExportType.java)
- [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JClassPopupMenu.java](jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JClassPopupMenu.java)
- [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JPackagePopupMenu.java](jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JPackagePopupMenu.java)
- [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JResourcePopupMenu.java](jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JResourcePopupMenu.java)
- [jadx-gui/src/main/java/jadx/gui/ui/treenodes/SummaryNode.java](jadx-gui/src/main/java/jadx/gui/ui/treenodes/SummaryNode.java)
- [jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java](jadx-gui/src/main/java/jadx/gui/utils/CacheObject.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java](jadx-gui/src/main/java/jadx/gui/utils/JNodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java](jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java)
- [settings.gradle.kts](settings.gradle.kts)

</details>



## Purpose and Scope

This page documents the search infrastructure, usage analysis dialogs, renaming and commenting dialogs, file dialog wrappers, popup menus, and debugging integrations within JADX-GUI. These components bridge user actions in the natural language space to underlying decompilation, node caching, and file system operations.

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:98-150](), [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java:17-62]()

---

## Search Infrastructure

The search system is built around a hierarchy of dialogs and asynchronous background tasks that allow multi-threaded searches across classes, methods, fields, code, and resources.

### Search Dialog Hierarchy

The core templates and dialog implementations include:

*   **`CommonSearchDialog`**: An abstract `JFrame` serving as the base template for search results tables (`ResultsTable`), models (`ResultsModel`), and progress indicators [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java:70-86]().
*   **`SearchDialog`**: The primary search interface supporting options like `CLASS`, `METHOD`, `FIELD`, `CODE`, `RESOURCE`, and `COMMENT`, utilizing reactive streams via `RxJava` [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:98-150]().
*   **`UsageDialog`**: A specialized search dialog that queries references to a specific `JNode` [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:38-44]().

### Search Execution Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SearchDialog["SearchDialog"]
        searchField["searchField: JTextField"]
    end

    subgraph "CodeEntitySpace"
        SearchTask["SearchTask"]
        searchBackgroundExecutor["searchBackgroundExecutor: Executor"]
        MergedSearchProvider["MergedSearchProvider"]
        CodeSearchProvider["CodeSearchProvider"]
        ClassSearchProvider["ClassSearchProvider"]
        ResultsModel["ResultsModel"]
    end

    searchField -->|textChanged| SearchDialog
    SearchDialog -->|submit| searchBackgroundExecutor
    searchBackgroundExecutor -->|execute| SearchTask
    SearchTask -->|queries| MergedSearchProvider
    MergedSearchProvider --> CodeSearchProvider
    MergedSearchProvider --> ClassSearchProvider
    CodeSearchProvider -->|matches| ResultsModel
    ClassSearchProvider -->|matches| ResultsModel
    ResultsModel -->|fireTableDataChanged| SearchDialog
```
*Diagram 1: Search Execution Data Flow mapping natural language input to background search tasks and table results model.*

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:60-71](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:156-180]()

---

## Finding Usages

`UsageDialog` locates all references to a selected `JNode` across the entire project scope.

### Implementation Details

1.  **Query Building**: `buildUsageQuery()` maps the target `JNode` to underlying `JavaNode` instances and extracts their reference usages via `JavaNode.getUseIn()` [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:105-137]().
2.  **Constant Handling**: If constant replacement is enabled in settings, searching field usages may request full decompilation via `mainWindow.requestFullDecompilation()` [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:82-91]().
3.  **Data Extraction**: `processUsage()` locates precise character offsets and extracts surrounding lines using `topUseClass.getUsePlacesFor(codeInfo, searchNode)` [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:147-166]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:82-91](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java:105-166]()

---

## Rename and Comment Dialogs

### Rename Dialog

`RenameDialog` allows users to assign user-defined aliases to classes, packages, methods, and fields.

*   **Validation**: Validates input names using `node.isValidName(newName)` before enabling submission [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java:76-87]().
*   **Event Publishing**: Emits a `NodeRenamedByUser` event through the `MainWindow` event bus to propagate changes across code views and trees [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java:114-120]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java:35-49](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/RenameDialog.java:114-120]()

### Comment Dialog

`CommentDialog` enables adding and modifying annotations at specific source positions, persisting entries inside `JadxProject` metadata structures.

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommentDialog.java:1-50]()

---

## File Dialogs

JADX-GUI abstracts native file selection through `FileDialogWrapper`, supporting open, save, project, and export modes via either `CustomFileChooser` or alternative dialog backends [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java:17-62]().

### File Dialog Flow and Clipboard Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FileDialogWrapper["FileDialogWrapper"]
    end

    subgraph "CodeEntitySpace"
        CustomFileChooser["CustomFileChooser"]
        JFileChooser["JFileChooser"]
        installFileListPasteAction["installFileListPasteAction"]
        pasteFileListFromClipboard["pasteFileListFromClipboard"]
    end

    FileDialogWrapper -->|show| CustomFileChooser
    CustomFileChooser -->|extends| JFileChooser
    CustomFileChooser -->|isOpen| installFileListPasteAction
    installFileListPasteAction -->|pasteEvent| pasteFileListFromClipboard
```
*Diagram 2: File Dialog and Clipboard Paste Integration.*

Sources: [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java:56-62](), [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java:35-48](), [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java:124-146]()

*   **Clipboard Integration**: `CustomFileChooser` installs custom paste actions to support pasting file lists directly from the system clipboard into selection fields [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java:124-146]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/filedialog/FileDialogWrapper.java:17-62](), [jadx-gui/src/main/java/jadx/gui/ui/filedialog/CustomFileChooser.java:35-146]()

---

## Popup Menus

Context menus provide quick actions on tree nodes and code elements. For example, `JResourcePopupMenu` provides extraction and export operations for resource files and directories [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JResourcePopupMenu.java:25-38](). Similarly, `JPackagePopupMenu` coordinates package exclusions, sub-package renames via `RenameDialog`, and package-level text searches.

*   **Export Handling**: Depending on whether the node is a file, directory, or root, it routes through `getSaveFilePath()` or `getSaveDirPath()` and invokes `saveJResource()` [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JResourcePopupMenu.java:40-62]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/JResourcePopupMenu.java:25-152]()

---

## ADB and Debugger Integration

JADX-GUI includes an Android Debug Bridge (ADB) module enabling process attachment and smali-level debugging.

### Key Debugging Components

| Class | Responsibility |
| --- | --- |
| `ADBDevice` | Manages low-level ADB commands, port forwarding, and app launching |
| `DebugController` | Orchestrates debugging sessions and manages breakpoints |
| `JDebuggerPanel` | Displays stack frames, variable trees, and debugging logs |

Sources: [jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDevice.java:1-50]()

---

# Page: Android Device Debugger

# Android Device Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gradle.properties](gradle.properties)
- [jadx-core/src/main/java/jadx/core/dex/trycatch/TryEdge.java](jadx-core/src/main/java/jadx/core/dex/trycatch/TryEdge.java)
- [jadx-core/src/main/java/jadx/core/dex/trycatch/TryEdgeScopeGroupMap.java](jadx-core/src/main/java/jadx/core/dex/trycatch/TryEdgeScopeGroupMap.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/finaly/CentralityState.java](jadx-core/src/main/java/jadx/core/dex/visitors/finaly/CentralityState.java)
- [jadx-core/src/main/java/jadx/core/utils/log/LogUtils.java](jadx-core/src/main/java/jadx/core/utils/log/LogUtils.java)
- [jadx-core/src/test/java/jadx/core/utils/log/LogUtilsTest.java](jadx-core/src/test/java/jadx/core/utils/log/LogUtilsTest.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java](jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/DbgUtils.java](jadx-gui/src/main/java/jadx/gui/device/debugger/DbgUtils.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/DebugController.java](jadx-gui/src/main/java/jadx/gui/device/debugger/DebugController.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/EventListenerAdapter.java](jadx-gui/src/main/java/jadx/gui/device/debugger/EventListenerAdapter.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/LogcatController.java](jadx-gui/src/main/java/jadx/gui/device/debugger/LogcatController.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/RuntimeType.java](jadx-gui/src/main/java/jadx/gui/device/debugger/RuntimeType.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebugger.java](jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebugger.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebuggerException.java](jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebuggerException.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/SuspendInfo.java](jadx-gui/src/main/java/jadx/gui/device/debugger/SuspendInfo.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/smali/Smali.java](jadx-gui/src/main/java/jadx/gui/device/debugger/smali/Smali.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliMethodNode.java](jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliMethodNode.java)
- [jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliRegister.java](jadx-gui/src/main/java/jadx/gui/device/debugger/smali/SmaliRegister.java)
- [jadx-gui/src/main/java/jadx/gui/device/protocol/ADB.java](jadx-gui/src/main/java/jadx/gui/device/protocol/ADB.java)
- [jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDevice.java](jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDevice.java)
- [jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDeviceInfo.java](jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDeviceInfo.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/panel/JDebuggerPanel.java](jadx-gui/src/main/java/jadx/gui/ui/panel/JDebuggerPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/panel/LogcatPanel.java](jadx-gui/src/main/java/jadx/gui/ui/panel/LogcatPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/popupmenu/VarTreePopupMenu.java](jadx-gui/src/main/java/jadx/gui/ui/popupmenu/VarTreePopupMenu.java)
- [jadx-gui/src/main/java/jadx/gui/utils/IOUtils.java](jadx-gui/src/main/java/jadx/gui/utils/IOUtils.java)
- [jadx-gui/src/test/java/jadx/gui/device/debugger/smali/DbgSmaliTest.java](jadx-gui/src/test/java/jadx/gui/device/debugger/smali/DbgSmaliTest.java)
- [jadx-gui/src/test/smali/params.smali](jadx-gui/src/test/smali/params.smali)
- [jadx-gui/src/test/smali/switch.smali](jadx-gui/src/test/smali/switch.smali)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/debuginfo/DebugInfoParser.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/debuginfo/DebugInfoParser.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/debuginfo/DexLocalVar.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/debuginfo/DexLocalVar.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/attributes/debuginfo/JavaLocalVar.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/attributes/debuginfo/JavaLocalVar.java)

</details>



## Purpose and Scope
This document details JADX's Android Device Debugger integration (`jadx-gui`), which bridges static decompiled smali views with live Android application execution. It covers the ADB communication layer (`ADB`, `ADBDevice`), the JDWP-based smali debugger (`SmaliDebugger`, `DebugController`), breakpoint persistence (`BreakpointManager`), and the user interface components (`JDebuggerPanel`, `LogcatPanel`).

---

## 1. ADB Integration and Protocol
The ADB (Android Debug Bridge) subsystem enables JADX to communicate with connected Android devices or emulators, forward JDWP ports, launch applications in debug mode, and capture binary logcat output.

* **`ADB`**: Implements raw socket communication with the local ADB server daemon (default port `5037`), command execution, response validation via `isOkay`, and service protocol parsing `[jadx-gui/src/main/java/jadx/gui/device/protocol/ADB.java:29-117]()`.
* **`ADBDevice`**: Represents a physical or emulated device. It handles JDWP port forwarding (`forwardJDWP`), process launching (`launchApp`), property queries (`getProp`), and binary logcat extraction (`getBinaryLogcat`) `[jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDevice.java:25-122]()`.
* **`ADBDialog`**: Provides a Swing dialog allowing users to view connected devices, inspect running debuggable processes, select a process to debug, and automatically forward its JDWP port `[jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:54-187]()`.

### Diagram: ADB Subsystem Architecture
```mermaid
graph TD
    UI["ADBDialog"] -->|connects| ADBServer["ADB Server (Port 5037)"]
    ADBServer -->|manages| Dev["ADBDevice"]
    Dev -->|executes commands| Shell["Shell / am start"]
    Dev -->|forwards port| JDWP["JDWP Stream Socket"]
    JDWP -->|attaches| Debugger["SmaliDebugger"]
```
Sources: `[jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:54-187]()`, `[jadx-gui/src/main/java/jadx/gui/device/protocol/ADB.java:29-117](), [jadx-gui/src/main/java/jadx/gui/device/protocol/ADBDevice.java:25-122]()`

---

## 2. Smali Debugger and JDWP Client
Once JADX establishes a socket connection to a forwarded JDWP port on a target process, the debugging session is managed by `SmaliDebugger` and controlled via `DebugController`.

* **`SmaliDebugger`**: Acts as a high-level wrapper around the underlying JDWP protocol library (`io.github.skylot.jdwp.JDWP`). It manages virtual machine suspension, breakpoints, single-stepping, stack frames, and thread inspection `[jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebugger.java:83-135]()`.
* **`DebugController`**: Implements `SmaliDebugger.SuspendListener` and `IDebugController`. It coordinates debugger execution commands (`run`, `stepInto`, `stepOver`, `stepOut`, `pause`), automatically sets an initial breakpoint at `onCreate` of the main activity, and handles variable/register tree updates `[jadx-gui/src/main/java/jadx/gui/device/debugger/DebugController.java:46-206]()`.
* **`RuntimeType`**: Maps JDWP primitive and object type tags to internal representation types `[jadx-gui/src/main/java/jadx/gui/device/debugger/RuntimeType.java:5-80]()`.

### Diagram: Debugger Execution and Control Flow (Code Space Mapping)
```mermaid
graph TD
    JDP["JDebuggerPanel"] -->|invokes action| DC["DebugController"]
    DC -->|controls| SD["SmaliDebugger"]
    SD -->|JDWP Packets| VM["Target ART VM"]
    VM -->|Suspend / Event| SD
    SD -->|onSuspend| DC
    DC -->|updates UI model| JDP
```
Sources: `[jadx-gui/src/main/java/jadx/gui/device/debugger/DebugController.java:46-206](), [jadx-gui/src/main/java/jadx/gui/device/debugger/SmaliDebugger.java:83-135]()`

---

## 3. Breakpoint Management
Breakpoints in JADX are maintained across debugging sessions and mapped between high-level source/smali lines and runtime bytecode offsets.

* **`BreakpointManager`**: Stores, loads, and saves file breakpoints (`FileBreakpoint`) in JSON format. It translates between source line numbers and code offsets using `Smali` disassembly indices `[jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:33-142]()`.
* **`Smali`**: Provides method definition positions, instruction position mapping by code offset, and line-to-code-offset resolution `[jadx-gui/src/main/java/jadx/gui/device/debugger/smali/Smali.java:73-194]()`.

Sources: `[jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:33-142](), [jadx-gui/src/main/java/jadx/gui/device/debugger/smali/Smali.java:73-194]()`

---

## 4. GUI Panels: `JDebuggerPanel` and `LogcatPanel`
The debugging interface is integrated directly into the JADX GUI workspace through specialized panels.

* **`JDebuggerPanel`**: Provides the main debugging toolbar (run, pause, stop, step over/into/out), a thread selection combo box, a stack frame list, a variable/register tree (`ValueTreeNode`), and an integrated console logger `[jadx-gui/src/main/java/jadx/gui/ui/panel/JDebuggerPanel.java:58-171]()`.
* **`LogcatPanel`**: Embeds real-time Android logcat monitoring. It interfaces with `LogcatController` to retrieve binary logcat streams from `ADBDevice`, parses log levels with color-coded styling (`asetMap`), and allows filtering by process PID and severity level `[jadx-gui/src/main/java/jadx/gui/ui/panel/LogcatPanel.java:52-168]()`.

Sources: `[jadx-gui/src/main/java/jadx/gui/ui/panel/JDebuggerPanel.java:58-171](), [jadx-gui/src/main/java/jadx/gui/ui/panel/LogcatPanel.java:52-168]()`

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-cli/src/test/java/jadx/cli/TestInput.java](jadx-cli/src/test/java/jadx/cli/TestInput.java)
- [jadx-cli/src/test/resources/samples/HelloWorld.smali](jadx-cli/src/test/resources/samples/HelloWorld.smali)
- [jadx-cli/src/test/resources/samples/defpkg.smali](jadx-cli/src/test/resources/samples/defpkg.smali)
- [jadx-cli/src/test/resources/samples/hello.dex](jadx-cli/src/test/resources/samples/hello.dex)
- [jadx-cli/src/test/resources/samples/resources-only.apk](jadx-cli/src/test/resources/samples/resources-only.apk)
- [jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java](jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



## Purpose and Scope

This page introduces the JADX command-line interface (`jadx`), its command structure, argument processing, and how it provides scriptable access to decompilation functionality. The CLI serves as a terminal-based entry point to the core decompiler, accepting input files and configuration options to control decompilation behavior. 

For detailed information on specific subsystems, refer to the child pages:
- **[Argument Processing and Configuration](#4.1)** — Document `JadxCLIArgs`, `JCommanderWrapper` for argument parsing, the configuration override system (defaults → config file → CLI args), and conversion to `JadxArgs`.
- **[Commands and Plugins Management](#4.2)** — Explain the extensible command system (`JadxCLICommands`, `ICommand`), the `plugins` subcommand, and helper tools like `ConvertArscFile` and `ConvertToClsSet`.
- **[Configuration Files and Common Directories](#4.3)** — Document `jadx-commons/jadx-app-commons` (`JadxCommonFiles`, `JadxSystemInfo`, `JadxTempFiles`, `JadxCommonEnv`) for platform-appropriate config/cache directories and environment variable overrides.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:26-36]()

## Overview

The JADX CLI provides terminal-based access to the decompiler. It processes command-line arguments, loads configuration files, and invokes the core `JadxDecompiler` API to perform decompilation. The CLI is implemented in the `jadx-cli` module and is distributed as shell scripts that wrap the Java application.

The CLI supports:
- **Input file processing** — APK, DEX, JAR, CLASS, SMALI, and ZIP files [jadx-cli/src/test/java/jadx/cli/TestInput.java:13-58]().
- **Output control** — Separate directories for sources and resources, single-class extraction.
- **Decompilation modes** — `AUTO`, `RESTRUCTURE`, `SIMPLE`, `FALLBACK` [jadx-cli/src/test/java/jadx/cli/TestInput.java:53-66]().
- **Deobfuscation** — Name length constraints, mapping file support (ProGuard, Tiny, Enigma formats).
- **Code generation options** — Imports, debug info, inline settings, Unicode escaping.
- **Resource processing** — XML decoding, pretty printing, Gradle export.
- **Plugin configuration** — Dynamic plugin options via `-P` flags.
- **Extensible commands** — Subcommand system for plugin management and other utilities.
- **Analysis Exports** — Ability to generate and save call graphs in JSON or DOT formats via `JadxCallGraph` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:146-170]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:26-170](), [jadx-cli/src/test/java/jadx/cli/TestInput.java:13-84]()

## CLI Entry Points

The JADX CLI is invoked through platform-specific shell scripts that wrap the Java application. The main entry point is the `main()` method in the `JadxCLI` class [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:29-36]().

### Unix/Linux/macOS and Windows Scripts
The `jadx` and `jadx.bat` scripts in the `bin/` directory locate the Java runtime and execute the `jadx-cli` JAR, forwarding all command-line arguments.

### Direct JAR Execution
The CLI can also be invoked directly via Java:
```bash
java -jar jadx-cli-<version>.jar [options] <input-files>
```

The execution flow in `JadxCLI.execute()`:
1. Parses command-line arguments using `JadxCLIArgs` and `JCommanderWrapper` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-49]().
2. Converts CLI arguments to core `JadxArgs` via `buildArgs()` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:50-53]().
3. Creates a `JadxDecompiler` instance and invokes `load()` then `save()` (or `SingleClassMode.process()` if applicable) [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:75-84]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:28-94]()

## Command Structure

The CLI follows a hierarchical command structure:

```
jadx [options] <input-files>
jadx <command> [command-options]
```

### Main Command (Default)
When no subcommand is specified, the CLI performs decompilation on the provided input files [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:75-94]().

### Subcommands
The CLI supports extensible subcommands managed by `JadxCLICommands`:
- **`plugins`** — Manage JADX plugins (install, update, remove).

For details on command extensions and registration, see [Commands and Plugins Management](#4.2).

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:28-94]()

## High-Level Architecture

Title: "CLI Component Architecture and Data Flow"
```mermaid
graph TB
    subgraph "CLI Entry Point"
        Scripts["ShellScripts"]
        MainClass["JadxCLI.main"]
    end
    
    subgraph "Argument Processing Layer"
        JCLIArgs["JadxCLIArgs"]
        JCWrapper["JCommanderWrapper"]
        ProcessArgs["JadxCLI.execute"]
    end
    
    subgraph "Configuration System"
        ConfigAdapter["JadxConfigAdapter"]
        ConfigFile["JSONConfiguration"]
    end
    
    subgraph "Core Integration"
        ToJadxArgs["JadxCLI.buildArgs"]
        JArgs["JadxArgs"]
        JDecompiler["JadxDecompiler"]
    end
    
    Scripts --> MainClass
    MainClass --> ProcessArgs
    ProcessArgs --> JCWrapper
    JCWrapper --> JCLIArgs
    
    ProcessArgs --> ConfigAdapter
    ConfigAdapter --> ConfigFile
    
    JCLIArgs --> ToJadxArgs
    ToJadxArgs --> JArgs
    JArgs --> JDecompiler
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:38-73]()

## Processing Flow

Title: "From Command Line to Decompilation Execution"
```mermaid
flowchart TD
    Start["UserCommand"]
    
    subgraph "Argument Parsing"
        Parse["JadxCLI.execute"]
    end
    
    subgraph "Validation"
        ApplyLog["LogHelper.initLogLevel"]
    end
    
    subgraph "Transformation"
        Convert["JadxCLI.buildArgs"]
        CreateDecompiler["JadxDecompiler"]
    end
    
    subgraph "Execution"
        Load["JadxDecompiler.load"]
        Decompile["JadxCLI.runSave"]
    end
    
    Start --> Parse
    Parse --> ApplyLog
    ApplyLog --> Convert
    Convert --> CreateDecompiler
    CreateDecompiler --> Load
    Load --> Decompile
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:38-94](), [jadx-cli/src/main/java/jadx/cli/LogHelper.java:37-39]()

## Major Option Categories

The CLI provides numerous command-line options defined as fields in `JadxCLIArgs`.

| Category | Purpose | Key Options |
|----------|---------|-------------|
| **Input/Output** | Specify input files and output locations | `-d`, `--output-dir-src`, `--single-class` |
| **Decompilation Mode** | Control code generation strategy | `-m`, `--decompilation-mode`, `--show-bad-code` [jadx-cli/src/test/java/jadx/cli/TestInput.java:61-66]() |
| **Code Generation** | Control output code style | `--no-imports`, `--no-inline-methods`, `--escape-unicode` |
| **Deobfuscation** | Configure name deobfuscation | `--deobf`, `--mappings-path`, `--rename-flags` [jadx-cli/src/test/java/jadx/cli/TestInput.java:78-83]() |
| **Resource Processing** | Control resource decoding | `-r`, `--no-res`, `--export-gradle` |
| **Performance** | Threading and optimization | `-j`, `--threads-count` |
| **Output Control** | Logging and format | `--log-level`, `-v`, `-q`, `--output-format` [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32]() |
| **Plugins** | Plugin configuration | `-P<name>=<value>` |

For deep technical details on argument parsing and configuration precedence, see [Argument Processing and Configuration](#4.1).

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](), [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32](), [jadx-cli/src/test/java/jadx/cli/TestInput.java:61-83]()

## Core Components

- **`JadxCLIArgs`** — Primary argument model using JCommander annotations, converting CLI flags to core `JadxArgs`.
- **`LogHelper`** — Manages CLI logging levels (`QUIET`, `PROGRESS`, `ERROR`, `WARN`, `INFO`, `DEBUG`) [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32]() and fine-tunes logger outputs.

Sources: [jadx-cli/src/main/java/jadx/cli/LogHelper.java:12-32]()

## Plugin Options

Plugin-specific configuration is passed via the `-P` dynamic parameter flag:

```bash
-P<pluginId>.<option>=<value>
```

The `JadxCLIArgs` class collects these into a map, which is applied to the `JadxArgs` used to initialize the `JadxDecompiler`.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java]()

## Related Subsystems

- **[Argument Processing and Configuration](#4.1)** — Detailed documentation on `JadxCLIArgs`, `JCommanderWrapper`, configuration merging, and validation.
- **[Commands and Plugins Management](#4.2)** — Extensible command architecture (`JadxCLICommands`, `ICommand`), plugins subcommand, and utility tools.
- **[Configuration Files and Common Directories](#4.3)** — File storage utilities and environment variable overrides.

---

# Page: Argument Processing and Configuration

# Argument Processing and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/checkstyle/checkstyle.xml](config/checkstyle/checkstyle.xml)
- [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-cli/src/main/java/jadx/cli/config/JadxConfigAdapter.java](jadx-cli/src/main/java/jadx/cli/config/JadxConfigAdapter.java)
- [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/core/deobf/FileTypeDetector.java](jadx-core/src/main/java/jadx/core/deobf/FileTypeDetector.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ApplyVariableNames.java](jadx-core/src/main/java/jadx/core/dex/visitors/ApplyVariableNames.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](jadx-core/src/main/java/jadx/core/plugins/PluginContext.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java](jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java)
- [jadx-core/src/main/java/jadx/core/plugins/versions/VersionComparator.java](jadx-core/src/main/java/jadx/core/plugins/versions/VersionComparator.java)
- [jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java](jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveChecks.java](jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveChecks.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)

</details>



This page documents the CLI argument parsing system, configuration file management, and how command-line options are converted into the core `JadxArgs` configuration object. This system provides a flexible three-tier configuration hierarchy: default values, configuration files, and command-line overrides.

For information about the command execution system (including the `plugins` subcommand), see [Commands and Plugins Management](4.2). For details on configuration file storage locations and common directories, see [Configuration Files and Common Directories](4.3).

## System Overview and Architecture

The argument processing system transforms command-line input into structured configuration through a multi-stage pipeline. The natural language concepts of user input and saved configuration are mapped directly to concrete code entities such as `JadxCLIArgs`, `JCommanderWrapper`, `JadxConfigAdapter`, and `JadxArgs`.

```mermaid
flowchart TD
    CLI["Command Line Input<br/>String[] args"] --> JCW["JCommanderWrapper.parse()<br/>jadx.cli.JCommanderWrapper"]
    JCW --> JCA["JadxCLIArgs<br/>jadx.cli.JadxCLIArgs"]
    ConfigFile["Configuration File<br/>.json in config dir"] --> Adapter["JadxConfigAdapter<br/>jadx.cli.config.JadxConfigAdapter"]
    Adapter --> Override["overrideProvided()<br/>jadx.cli.JCommanderWrapper"]
    JCA --> Override
    Override --> JCA
    JCA --> Convert["toJadxArgs()<br/>jadx.cli.JadxCLIArgs"]
    Convert --> JA["JadxArgs<br/>jadx.api.JadxArgs"]
    JA --> Decompiler["JadxDecompiler<br/>jadx.api.JadxDecompiler"]
```

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-162](), [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:30-70](), [jadx-core/src/main/java/jadx/api/JadxDecompiler.java:113-118]()

## JadxCLIArgs Structure and Parameters

`JadxCLIArgs` is the primary container for command-line arguments, implementing `IJadxConfig` and utilizing JCommander annotations to declare parameters. The class serves dual purposes: capturing CLI input and persisting/loading configuration files.

### Parameter Annotations

The class categorizes parameters using specific annotations:

| Annotation | Purpose | Code Entity / Usage Example |
|------------|---------|-----------------------------|
| `@Parameter` | Standard CLI option | `@Parameter(names = {"-d", "--output-dir"})` [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:55-56]() |
| `@DynamicParameter` | Key-value pairs | `@DynamicParameter(names = "-P")` for plugin options [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java]() |
| `@JadxConfigExclude` | Exclude from config files | Applied to transient fields like `files`, `outDir` [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:50-54]() |

```mermaid
classDiagram
    class JadxCLIArgs {
        +List~String~ files
        +String outDir
        +int threadsCount
        +DecompilationMode decompilationMode
        +Map~String,String~ pluginOptions
        +toJadxArgs() JadxArgs
    }
    
    class JCommanderWrapper {
        +parse(String[] args) boolean
        +overrideProvided(JadxCLIArgs obj)
        +processCommands() boolean
        +printUsage()
    }
    
    class JadxArgs {
        +List~File~ inputFiles
        +File outDir
        +int threadsCount
        +DecompilationMode decompilationMode
    }
    
    JCommanderWrapper --> JadxCLIArgs : "parses and updates"
    JadxCLIArgs --> JadxArgs : "converts via toJadxArgs()"
```

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-162](), [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:30-90](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-145]()

## Argument Parsing with JCommanderWrapper

`JCommanderWrapper` encapsulates JCommander functionality and adds JADX-specific parsing logic [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:30-40]().

```mermaid
sequenceDiagram
    participant Main as JadxCLI
    participant JCW as JCommanderWrapper
    participant JC as JCommander
    participant Args as JadxCLIArgs
    
    Main->>JCW: "new JCommanderWrapper(argsObj)"
    JCW->>JC: "JCommander.newBuilder()"
    JCW->>JC: "addObject(argsObj)"
    JCW->>JC: "acceptUnknownOptions(true)"
    
    Main->>JCW: "parse(String[] args)"
    JCW->>JCW: "fixArgsForEmptySaveConfig(args)"
    JCW->>JC: "parse(fixedArgs)"
    JCW->>JCW: "applyFiles(argsObj)"
    JCW-->>Main: "boolean success"
```

Sources: [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:30-76]()

### Special Parsing Logic

- **Unknown Options Handling:** JCommander uses `acceptUnknownOptions(true)` to capture positional input files into `files` [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:35-76]().
- **Empty `--save-config` Fix:** `fixArgsForEmptySaveConfig()` ensures zero-arity flags are parsed correctly [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:103-122]().
- **Map Merging:** `overrideProperty()` merges maps like `pluginOptions` rather than replacing them [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:81-97]().

Sources: [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:30-132]()

## Configuration Hierarchy and Override Mechanism

The system implements a three-tier configuration hierarchy combining defaults, config files, and CLI overrides via `overrideProvided()` [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:54-61]().

```mermaid
flowchart TD
    Parse["Parse CLI Args<br/>into JadxCLIArgs"] --> LoadConfig["Load Config File<br/>into JadxCLIArgs"]
    LoadConfig --> CheckAssigned{"Parameter.isAssigned()?"}
    CheckAssigned -->|Yes| Override["overrideProperty(obj, parameter)<br/>jadx.cli.JCommanderWrapper"]
    CheckAssigned -->|No| Keep["Keep Config Value"]
    Override --> CheckAssigned
    Keep --> CheckAssigned
    CheckAssigned -->|Done| Result["Final JadxCLIArgs Configuration"]
```

Sources: [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:54-61](), [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:47-162](), [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java:48-62]()

## Conversion to JadxArgs

`toJadxArgs()` transforms `JadxCLIArgs` into `JadxArgs` for the core engine [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:450-530]().

```mermaid
flowchart LR
    JCA["JadxCLIArgs<br/>CLI Configuration"] --> Convert["toJadxArgs()"]
    Convert --> FileConv["FileUtils.toFiles()"]
    Convert --> EnumConv["Enum.valueOf()"]
    Convert --> Special["Special Handling<br/>exportAsGradleProject<br/>fallbackMode"]
    FileConv --> JA["JadxArgs<br/>Core Configuration"]
    EnumConv --> JA
    Special --> JA
```

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:450-530](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:49-203]()

## Plugin Options and Dynamic Parameter Handling

Plugin options use dynamic parameters `-P` mapped to `pluginOptions` in `JadxCLIArgs`, which are merged and validated across loaded plugins [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](), [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:142-171]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](), [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:142-171](), [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java:65-96]()

---

# Page: Commands and Plugins Management

# Commands and Plugins Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java](jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java)
- [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java](jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java)
- [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java](jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java)
- [jadx-cli/src/main/java/jadx/cli/commands/ICommand.java](jadx-cli/src/main/java/jadx/cli/commands/ICommand.java)
- [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java](jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClsSet.java](jadx-core/src/main/java/jadx/core/clsp/ClsSet.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspClass.java](jadx-core/src/main/java/jadx/core/clsp/ClspClass.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspClassSource.java](jadx-core/src/main/java/jadx/core/clsp/ClspClassSource.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java](jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/StringFormattedCheck.java](jadx-core/src/main/java/jadx/core/xmlgen/StringFormattedCheck.java)
- [jadx-core/src/main/resources/android/attrs.xml](jadx-core/src/main/resources/android/attrs.xml)
- [jadx-core/src/main/resources/android/attrs_manifest.xml](jadx-core/src/main/resources/android/attrs_manifest.xml)
- [jadx-core/src/main/resources/android/res-map.txt](jadx-core/src/main/resources/android/res-map.txt)
- [jadx-core/src/main/resources/clst/core.jcst](jadx-core/src/main/resources/clst/core.jcst)
- [jadx-core/src/test/java/jadx/core/xmlgen/ResXmlGenTest.java](jadx-core/src/test/java/jadx/core/xmlgen/ResXmlGenTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/android/TestResConstReplace2.java](jadx-core/src/test/java/jadx/tests/integration/android/TestResConstReplace2.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/AvailablePluginNode.java](jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/AvailablePluginNode.java)
- [jadx-gui/src/main/java/jadx/gui/update/JadxUpdate.kt](jadx-gui/src/main/java/jadx/gui/update/JadxUpdate.kt)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListCache.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListCache.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListEntry.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListEntry.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/LocationInfo.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/LocationInfo.java)
- [jadx-plugins-tools/src/test/java/jadx/plugins/tools/resolvers/github/GithubToolsTest.java](jadx-plugins-tools/src/test/java/jadx/plugins/tools/resolvers/github/GithubToolsTest.java)
- [jadx-plugins-tools/src/test/resources/github/plugins-list-good.json](jadx-plugins-tools/src/test/resources/github/plugins-list-good.json)

</details>



## Purpose and Scope

This document details the extensible command-line interface (CLI) subsystem in JADX, focusing on the subcommand architecture defined by `ICommand` [jadx-cli/src/main/java/jadx/cli/commands/ICommand.java:1-11]() and `JadxCLICommands` [jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java:1-37](), the comprehensive plugin management capabilities provided by `CommandPlugins` [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-145]() and `JadxPluginsList` [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:33-153](), and supporting helper tools such as `ConvertArscFile` [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:30-88]() and `ConvertToClsSet` [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:23-73]().

---

## 1. Command System Architecture

The JADX CLI uses an extensible subcommand pattern. Instead of processing all arguments as a monolithic decompilation job, the entry point checks for positional subcommand tokens. If a matching subcommand is registered, execution is delegated to that specific command handler implementing `ICommand` [jadx-cli/src/main/java/jadx/cli/commands/ICommand.java:1-11]().

### Natural Language to Code Entity Mapping (Commands)

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Command Interface** | `ICommand` | [jadx-cli/src/main/java/jadx/cli/commands/ICommand.java:1-11]() |
| **Command Registry** | `JadxCLICommands` | [jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java:1-37]() |
| **Plugin Management Subcommand** | `CommandPlugins` | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-145]() |
| **Command Dispatcher** | `JCommanderWrapper` | [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:29-68]() |

### CLI Command Dispatch Pipeline

Title: "CLI Command Dispatch Pipeline"
```mermaid
graph TB
    subgraph "User Invocation"
        UserCmd[""jadx plugins --list""]
    end
    
    subgraph "CLI Entry Point"
        Main[""JadxCLI.main()""]
        ProcessArgs[""JadxCLIArgs.processArgs()""]
    end
    
    subgraph "Command Parsing Layer"
        JCW[""JCommanderWrapper""]
        JCommander[""JCommander library""]
    end
    
    subgraph "Command Registry"
        Registry[""JadxCLICommands.COMMANDS_MAP""]
        Append[""append(builder)""]
    end
    
    subgraph "Concrete Commands"
        PluginsCmd[""CommandPlugins""]
    end
    
    UserCmd --> Main
    Main --> ProcessArgs
    ProcessArgs --> JCW
    JCW --> JCommander
    
    Registry --> Append
    Append --> JCommander
    
    Registry --> PluginsCmd
    JCW --> Registry
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java:1-37](), [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:29-68]()

---

## 2. The 'plugins' Subcommand & Marketplace Integration

The `plugins` subcommand is implemented by `CommandPlugins` [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-145]() and interacts directly with `JadxPluginsTools` to install, remove, enable, disable, and update plugins from local files or remote locations.

### Supported Operations

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `-i`, `--install` | Install via `locationId` (e.g., `github:user/repo`) | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:25-26]() |
| `-j`, `--install-jar` | Install from a local `.jar` file | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:28-29]() |
| `-l`, `--list` | List installed plugins | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:31-32]() |
| `-a`, `--available` | Fetch marketplace list from `jadx-plugins-list` repo | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:34-35]() |
| `-u`, `--update` | Update all installed plugins | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:37-38]() |
| `--uninstall` | Remove a plugin by its ID | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:40-41]() |
| `--disable` / `--enable` | Toggle plugin loading status | [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:43-47]() |

### Natural Language to Code Entity Mapping (Plugin Management)

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Plugin List Manager** | `JadxPluginsList` | [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:33-153]() |
| **GitHub Release Fetcher** | `GithubTools` | [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java:22-126]() |
| **Repository Location Info** | `LocationInfo` | [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/LocationInfo.java:5-37]() |

### Marketplace Discovery and Caching Flow

Title: "Marketplace Discovery and Caching Flow"
```mermaid
sequenceDiagram
    participant CLI as "CommandPlugins"
    participant List as "JadxPluginsList"
    participant Cache as "PLUGINS_LIST_CACHE"
    participant GH as "GithubTools"

    CLI->>List: get()
    List->>Cache: loadCache()
    Cache-->>List: JadxPluginListCache (cached entries)
    List->>GH: fetchLatestRelease(LocationInfo)
    GH-->>List: Release (latest bundle asset)
    Note over List: Compares cached version with remote release
    List->>GH: Download & Extract ZIP bundle
    List->>Cache: saveCache(updatedList)
    List-->>CLI: List<JadxPluginListEntry>
```
Sources: [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:62-153](), [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java:30-36]()

---

## 3. Helper Tools: `ConvertArscFile` and `ConvertToClsSet`

JADX includes command-line helper utilities to assist with resource engineering, mapping generation, and classpath precompilation.

### 3.1 `ConvertArscFile`
`ConvertArscFile` parses Android binary resource tables (`resources.arsc` or Android framework `android.jar` files) and compiles or updates mapping files that associate integer resource IDs with readable names (e.g., `01010000=attr/theme`) [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:27-88]().

*   **Input Handling**: Accepts a destination resource mapping file as the first argument, followed by `.arsc` files, directories, or `.jar` archives [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:41-47]().
*   **Merging & Rewrites**: Existing mapping entries are loaded via `TextResMapFile.read()`, merged with newly parsed entries, and conflict rewrites are tracked and logged [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:49-81]().
*   **Output**: Writes out the updated ID-to-resource-name associations using `TextResMapFile.write()` [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:85]().

Sources: [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:30-88]()

### 3.2 `ConvertToClsSet`
`ConvertToClsSet` converts raw DEX or JAR input files into JADX's internal binary classpath set format (`.jcst`) [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:20-73](). This utility is primarily used to regenerate `core.jcst`, the pre-compiled Android framework API definition bundled with JADX [jadx-core/src/main/java/jadx/core/clsp/ClsSet.java:38-44]().

*   **Configuration**: Initializes a `JadxArgs` object with input files and disables unnecessary optimization or deobfuscation passes (such as renaming, inner class moving, and method inlining) to keep the classpath index pure [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:45-55]().
*   **Compilation Flow**: Instantiates a `JadxDecompiler`, loads the root node (`RootNode`), populates a `ClsSet` instance via `ClsSet.loadFrom(root)`, and serializes the result to disk [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:59-66]().

Sources: [jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:23-73](), [jadx-core/src/main/java/jadx/core/clsp/ClsSet.java:38-60]()

---

# Page: Configuration Files and Common Directories

# Configuration Files and Common Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-commons/jadx-app-commons/README.md](jadx-commons/jadx-app-commons/README.md)
- [jadx-commons/jadx-app-commons/build.gradle.kts](jadx-commons/jadx-app-commons/build.gradle.kts)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java](jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java](jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java)
- [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java](jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java)
- [jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java](jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java)
- [jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java](jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java)

</details>



This page documents JADX's configuration file system, cache management, environment variable overrides, and platform-appropriate directory structures implemented in `jadx-commons/jadx-app-commons` (`JadxCommonFiles`, `JadxSystemInfo`, `JadxTempFiles`, `JadxCommonEnv`).

## Directory Structure Overview

JADX uses a systematic approach to manage configuration, cache, and application files across different platforms. The directory locations follow platform conventions (Windows, macOS, Linux) and can be overridden via environment variables.

### Common Directories Architecture

The following diagram maps the natural language directory concepts to the code entities in `JadxCommonFiles`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ConfigDir["Configuration Directory"]
        CacheDir["Cache Directory"]
        EnvVars["Environment Variables"]
    end

    subgraph "Code Entity Space"
        JCF["JadxCommonFiles"]
        DL["DirsLoader"]
        JCE["JadxCommonEnv"]
        PD["ProjectDirectories"]
        
        JCF_getConf["JadxCommonFiles.getConfigDir()"]
        JCF_getCache["JadxCommonFiles.getCacheDir()"]
        
        JCF_static_conf["CONFIG_DIR"]
        JCF_static_cache["CACHE_DIR"]
    end

    ConfigDir --- JCF_getConf
    CacheDir --- JCF_getCache
    EnvVars --- JCE

    JCF_getConf --> JCF_static_conf
    JCF_getCache --> JCF_static_cache
    
    JCF_static_conf --> DL
    JCF_static_cache --> DL
    DL --> JCE
    DL --> PD
```

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:18-36](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java:1-10]()

## Platform-Specific Directories

The `JadxCommonFiles` class provides platform-appropriate directory locations using the `directories-jni` project integration [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:73](). This ensures JADX respects OS-level standards for where application data and caches should reside.

### Default Locations by Platform

| Platform | Config Directory | Cache Directory |
|----------|------------------|-----------------|
| **Windows** | `%APPDATA%\io.github\skylot\jadx\config` | `%LOCALAPPDATA%\io.github\skylot\jadx\cache` |
| **macOS** | `~/Library/Application Support/io.github.skylot.jadx` | `~/Library/Caches/io.github.skylot.jadx` |
| **Linux/Unix** | `~/.config/jadx` (XDG_CONFIG_HOME) | `~/.cache/jadx` (XDG_CACHE_HOME) |

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:73]()

### Implementation Details

The `JadxCommonFiles` class initializes directories statically via an internal `DirsLoader` class [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:32-36](). It uses an `AtomicReference` to cache the `ProjectDirectories` instance once loaded [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:44-46]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant JCF as "JadxCommonFiles"
    participant DL as "DirsLoader"
    participant JCE as "JadxCommonEnv"
    participant PD as "ProjectDirectories"
    
    App->>JCF: getConfigDir()
    Note right of JCF: Static init triggers
    JCF->>DL: new DirsLoader()
    DL->>DL: loadEnvDir("JADX_CONFIG_DIR")
    DL->>JCE: get("JADX_CONFIG_DIR")
    
    alt Env Var Present
        JCE-->>DL: path string
    else Env Var Missing
        DL->>DL: loadDirs(pdRef)
        DL->>PD: from("io.github", "skylot", "jadx")
        PD-->>DL: System paths
    end
    
    DL-->>JCF: Path object
    JCF-->>App: CONFIG_DIR
```

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:42-81](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java:1-30]()

### Windows Implementation Selection

On Windows, JADX selects the directory resolution strategy based on the system architecture. The `getWinDirs()` method determines which implementation of the `Windows` interface to use [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:86-96]():

1. **JNI (`WindowsJni`)**: Used if the architecture is `amd64` (x86-64), as the JNI library is compiled specifically for this architecture [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:89-92]().
2. **PowerShell (`WindowsPowerShell`)**: Used as a fallback for other architectures or if JNI fails [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:88-89]().

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:86-96](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java:15-22]()

## Environment Variables

JADX supports environment variables for overriding default directory paths. The `JadxCommonEnv` utility class provides helper methods to retrieve these values securely [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:53]().

### Core Environment Variables

| Variable | Purpose | Code Reference |
|----------|---------|----------------|
| `JADX_CONFIG_DIR` | Override the platform-default configuration directory. | [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:45]() |
| `JADX_CACHE_DIR` | Override the platform-default cache directory. | [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:46]() |

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:42-63](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java:1-30]()

## System Information and OS Utilities

The `JadxSystemInfo` class acts as a central registry for JVM and OS properties, which are used to determine directory logic and UI behavior [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java:7-22]().

### OS Detection and Architecture
- **OS Flags**: `IS_WINDOWS`, `IS_MAC`, `IS_LINUX`, `IS_UNIX` are derived from `os.name` [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java:15-18]().
- **Architecture Flags**: `IS_AMD64` and `IS_ARM64` are derived from `os.arch` [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java:20-22]().

### OS-Specific Logic Examples
- **Linux Scrolling**: `JadxEventQueue` uses `IS_LINUX` and `XToolkit` checks to map mouse wheel events for horizontal scrolling on certain X11 configurations [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java:14-21]().
- **macOS Shortcuts**: The `Shortcut` class uses `IS_MAC` to determine if `KeyStroke` should use specific modifiers [jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java:88-92]().

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java:6-26](), [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java:14-15]()

## External Plugin and Component Directories

Several internal modules and plugins maintain their own directory structures built on top of `JadxCommonFiles`.

### Plugin Files (`PluginFiles`)
The `PluginFiles` helper manages plugin registries and installation roots under the configuration and cache directories [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:11-16]():
- **Plugins Directory**: `JadxCommonFiles.getConfigDir().resolve("plugins")` [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:11]()
- **Installed Plugins**: `INSTALLED_DIR` (`plugins/installed`) [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:13]()
- **Drop-in Plugins**: `DROPINS_DIR` (`plugins/dropins`) [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:14]()
- **Plugin List Cache**: `JadxCommonFiles.getCacheDir().resolve("plugin-list.json")` [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:16]()

Sources: [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:11-21]()

### Quark Plugin Directory Structure
The `QuarkManager` manages a dedicated directory for the Quark engine and its Python virtual environment [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:30-31]():
- **Base Path**: `${user.home}/.quark-engine` [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:30]().
- **Virtual Env**: Located at `${QUARK_DIR_PATH}/quark_venv` [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:31]().
- **OS Path Resolution**: Executables within the venv are resolved via `getVenvPath`, which appends `Scripts` and `.exe` on Windows, or `bin` on other platforms [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:195-200]().

### Quark Manager Logic Flow
The following diagram illustrates how `QuarkManager` interacts with the filesystem and external commands.

```mermaid
graph TD
    subgraph "Filesystem"
        QDP["QUARK_DIR_PATH"]
        VP["VENV_PATH"]
    end

    subgraph "QuarkManager Entities"
        QM["QuarkManager"]
        GVP["getVenvPath()"]
        CVE["createVirtualEnv()"]
        IQ["installQuark()"]
        RC["runCommand()"]
    end

    QM --> CVE
    QM --> IQ
    CVE --> QDP
    CVE --> VP
    IQ --> RC
    RC --> GVP
    GVP --> VP
```

Sources: [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java:11-21](), [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:27-40](), [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:124-144](), [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java:195-200]()

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-java.gradle.kts](buildSrc/src/main/kotlin/jadx-java.gradle.kts)
- [jadx-cli/build.gradle.kts](jadx-cli/build.gradle.kts)
- [jadx-core/build.gradle.kts](jadx-core/build.gradle.kts)
- [jadx-gui/build.gradle.kts](jadx-gui/build.gradle.kts)
- [jadx-plugins/jadx-aab-input/build.gradle.kts](jadx-plugins/jadx-aab-input/build.gradle.kts)
- [jadx-plugins/jadx-dex-input/build.gradle.kts](jadx-plugins/jadx-dex-input/build.gradle.kts)
- [jadx-plugins/jadx-java-convert/build.gradle.kts](jadx-plugins/jadx-java-convert/build.gradle.kts)
- [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts](jadx-plugins/jadx-kotlin-metadata/build.gradle.kts)
- [jadx-plugins/jadx-smali-input/build.gradle.kts](jadx-plugins/jadx-smali-input/build.gradle.kts)

</details>



This document describes the Gradle-based build system used to compile JADX from source code into distributable artifacts. It covers the Gradle wrapper configuration, multi-module project structure, custom Gradle plugins, packaging tasks, and distribution formats. The build system produces three primary distribution bundles: a cross-platform ZIP, a Windows executable without a JRE, and a Windows executable with a bundled JRE.

---

## Purpose and Scope

The JADX build system orchestrates the compilation of various modules (core, GUI, CLI, and numerous plugins), enforces code quality standards, and produces platform-specific artifacts [build.gradle.kts:32-35](). It utilizes Gradle with Kotlin DSL and custom convention plugins defined in the `buildSrc` directory [buildSrc/build.gradle.kts:1-3]().

Key responsibilities include:
- **Compilation**: Building Java and Kotlin modules targeting Java bytecode [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-35]().
- **Code Quality**: Enforcing standards via Spotless and Checkstyle [build.gradle.kts:32-38]().
- **Testing**: Executing integration and unit tests with parallel execution [buildSrc/src/main/kotlin/jadx-java.gradle.kts:41-55]().
- **Packaging**: Generating shadow JARs (fat JARs), Windows executables via Launch4j, and custom JREs via jlink [jadx-gui/build.gradle.kts:8-10]().
- **Distribution**: Assembling final ZIP archives for various platforms [build.gradle.kts:147-192]().

Sources: [build.gradle.kts:32-35](), [buildSrc/build.gradle.kts:1-3](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-55](), [jadx-gui/build.gradle.kts:8-10]()

---

## Build System Architecture

The build system is structured as a hierarchical Gradle project where the root script coordinates global tasks and distribution, while `buildSrc` provides reusable logic.

### Build System Component Architecture
```mermaid
graph TB
    subgraph "Build_Configuration_Logic_(buildSrc)"
        BS["buildSrc/build.gradle.kts"]
        JP["jadx-java.gradle.kts"]
    end
    
    subgraph "Main_Application_Modules"
        CORE["jadx-core/build.gradle.kts"]
        GUI["jadx-gui/build.gradle.kts"]
        CLI["jadx-cli/build.gradle.kts"]
    end
    
    subgraph "Input_Plugins"
        DEX["jadx-dex-input/build.gradle.kts"]
        AAB["jadx-aab-input/build.gradle.kts"]
        KOT["jadx-kotlin-metadata/build.gradle.kts"]
    end

    BS --> JP
    
    JP --> CORE
    JP --> GUI
    JP --> CLI
    
    CORE --> GUI
    CORE --> CLI
    DEX --> CORE
```

Sources: [buildSrc/build.gradle.kts:1-3](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:3-6](), [jadx-core/build.gradle.kts:1-3](), [jadx-gui/build.gradle.kts:3-6](), [jadx-cli/build.gradle.kts:1-5]()

---

## Gradle Wrapper System

The Gradle Wrapper ensures reproducible builds by using a specific Gradle version across all development and CI environments.

- **Properties**: Defines the distribution URL and properties for verification.
- **Scripts**: `gradlew` (Unix) and `gradlew.bat` (Windows) handle the bootstrapping of the Gradle environment.
- **JVM Configuration**: The build can be customized via environment variables like `JADX_BUILD_JAVA_VERSION` [build.gradle.kts:19-30]() and `JADX_TEST_JAVA_VERSION` [jadx-core/build.gradle.kts:24-36]().

For details, see [Gradle Wrapper System](#5.1).

Sources: [build.gradle.kts:19-30](), [jadx-core/build.gradle.kts:24-36]()

---

## Build Configuration and Modules

JADX uses a multi-module structure where functionality is isolated into specific projects (e.g., `jadx-core`, `jadx-gui`, `jadx-plugins`).

### Convention Plugins (buildSrc)
Common build logic is encapsulated in `buildSrc`:
- **`jadx-java`**: Sets Java compatibility and configures testing with JUnit 5 [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-47]().
- **`jadx-library`**: Handles common library configurations for shared modules.

### Dependency Management
Dependencies are managed per-module. `jadx-gui` depends on `jadx-core`, `jadx-cli`, and various UI libraries like `flatlaf` and `rsyntaxtextarea` [jadx-gui/build.gradle.kts:13-50](). `jadx-core` serves as the base for most plugins [jadx-core/build.gradle.kts:5-7]().

For details, see [Build Configuration and Modules](#5.2).

Sources: [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-47](), [jadx-core/build.gradle.kts:5-7](), [jadx-gui/build.gradle.kts:13-50]()

---

## Distribution and Packaging

JADX produces several distribution formats to support different user needs and platforms.

### Packaging Pipeline Architecture
```mermaid
graph LR
    subgraph "Compilation"
        SRC["Source Code"] --> JAR["Standard JARs"]
    end
    
    subgraph "Packaging_Tasks"
        JAR --> SJ["shadowJar"]
        SJ --> L4J["launch4j"]
        SJ --> JLK["runtime (jlink)"]
    end
    
    subgraph "Distribution_Artifacts"
        SJ --> PACK["pack (Universal ZIP)"]
        L4J --> DWIN["distWin (Windows ZIP)"]
        JLK --> DJRE["distWinWithJre (Win+JRE ZIP)"]
    end
```

- **Shadow JAR**: The shadow plugin creates "fat" JARs containing all dependencies for the GUI [jadx-gui/build.gradle.kts:8]().
- **Launch4j**: Generates native Windows `.exe` wrappers that point to the shadow JAR [jadx-gui/build.gradle.kts:9]().
- **jlink (Runtime)**: The `beryx.runtime` plugin creates a stripped-down, custom JRE for the "with-JRE" distribution [jadx-gui/build.gradle.kts:10]().

### Distribution Formats
| Format | Task | Description |
|--------|------|-------------|
| **Cross-platform** | `pack` | ZIP containing shell/batch scripts and universal shadow JARs [build.gradle.kts:147-159](). |
| **Windows** | `distWin` | ZIP containing a Launch4j `.exe` and the GUI shadow JAR [build.gradle.kts:161-171](). |
| **Windows + JRE** | `distWinWithJre` | ZIP containing the `.exe`, JAR, and a bundled custom JRE [build.gradle.kts:173-182](). |

For details, see [Distribution and Packaging](#5.3).

Sources: [jadx-gui/build.gradle.kts:8-10](), [build.gradle.kts:147-182]()

---

## CI/CD and Quality Tools

JADX employs various quality tools to maintain code health, managed primarily through the root build script.

- **Spotless**: Enforces code formatting for Java (Eclipse formatter), Kotlin (ktlint), and Gradle scripts [build.gradle.kts:37-58]().
- **Checkstyle**: Validates Java code against predefined style rules [buildSrc/src/main/kotlin/jadx-java.gradle.kts:5]().

For details, see [CI/CD and Quality Tools](#5.4).

Sources: [build.gradle.kts:37-58](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:5]()

---

# Page: Gradle Wrapper System

# Gradle Wrapper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



## Purpose and Scope

This document details JADX's Gradle Wrapper system, which establishes reproducible builds by pinning Gradle version **9.8.2** and automating distribution downloading, checksum verification, and JVM configuration. The wrapper removes manual installation overhead and guarantees uniform build execution across all development environments.

For information about general module structure and build setup, see [Build Configuration and Modules](). For packaging and distribution formats, see [Distribution and Packaging]().

Sources: [gradle/wrapper/gradle-wrapper.properties:1-10]()

## Wrapper Components Overview

The Gradle Wrapper relies on configuration metadata, bootstrap archives, and platform-specific shell scripts to initialize the build environment.

Title: "Wrapper Execution Flow and Code Mapping"
```mermaid
graph TB
    subgraph "FileEntitySpace"
        PropsFile["gradle-wrapper.properties"]
        JarFile["gradle-wrapper.jar"]
        UnixScript["gradlew"]
        WinScript["gradlew.bat"]
    end
    
    subgraph "ExecutionFlow"
        Developer["UserInvocation"]
        ScriptExec["ShellScriptInitialization"]
        JarExec["GradleWrapperMain"]
        Download["DownloadAndVerify"]
        GradleExec["GradleRuntime"]
    end
    
    Developer --> UnixScript
    Developer --> WinScript
    UnixScript --> ScriptExec
    WinScript --> ScriptExec
    ScriptExec --> JarExec
    JarExec --> PropsFile
    JarExec --> Download
    Download --> GradleExec
    
    PropsFile -.-> JarExec
```

Sources: [gradle/wrapper/gradle-wrapper.properties:1-10](), [gradlew:1-192](), [gradlew.bat:1-82]()

## Wrapper Configuration

The `gradle/wrapper/gradle-wrapper.properties` file defines distribution endpoints, verification parameters, and storage paths:

| Property | Value | Purpose |
|----------|-------|---------|
| `distributionUrl` | `https://services.gradle.org/distributions/gradle-9.8.2-bin.zip` | Remote URL for Gradle distribution archive |
| `distributionSha256Sum` | `21bd5da2de49b642904077f38c0efdc7778e92b3ed0889392dca61b97e389607` | Cryptographic SHA-256 verification checksum |
| `distributionBase` | `GRADLE_USER_HOME` | Base directory reference for unpacked distributions |
| `distributionPath` | `wrapper/dists` | Subdirectory path under base |
| `zipStoreBase` | `GRADLE_USER_HOME` | Base directory reference for downloaded ZIP archives |
| `zipStorePath` | `wrapper/dists` | Subdirectory path for ZIP storage |
| `networkTimeout` | `10000` | HTTP connection timeout in milliseconds |
| `validateDistributionUrl` | `true` | Enforces URL validation and security policies |

The `distributionSha256Sum` parameter ensures cryptographic validation before extraction [gradle/wrapper/gradle-wrapper.properties:3]().

Sources: [gradle/wrapper/gradle-wrapper.properties:1-10]()

## Wrapper JAR Architecture

The `gradle/wrapper/gradle-wrapper.jar` archive bundles bootstrap classes responsible for parsing arguments, executing network transfers, managing file locks, and launching the Gradle runtime.

Title: "Gradle Wrapper JAR Internal Classes"
```mermaid
graph TB
    subgraph "Entry_Point"
        Main["GradleWrapperMain"]
    end
    
    subgraph "Execution_Control"
        Executor["WrapperExecutor"]
        Config["WrapperConfiguration"]
    end
    
    subgraph "Installation_Logic"
        Install["Install"]
        Download["Download"]
        PathAssem["PathAssembler"]
    end
    
    subgraph "CLI_Parsing"
        CLIOption["CommandLineOption"]
        CLIParser["CommandLineParser"]
        CLIExc["CommandLineArgumentException"]
    end
    
    subgraph "Security_and_Safety"
        FileLock["ExclusiveFileAccessManager"]
    end
    
    Main --> Executor
    Executor --> Config
    Executor --> Install
    Install --> Download
    Install --> PathAssem
    Main --> CLIParser
    CLIParser --> CLIOption
    CLIParser --> CLIExc
    Install --> FileLock
    Download --> FileLock
```

Sources: [gradle/wrapper/gradle-wrapper.jar:1-30]()

### Core Wrapper Classes

The wrapper bytecode package implements distinct modular units:

* **Execution Orchestration:** `GradleWrapperMain` serves as the entry point; `WrapperExecutor` coordinates state validation and installation.
* **Distribution Management:** `Install` handles caching checks, `Download` manages HTTP stream retrieval, and `PathAssembler` constructs filesystem targets.
* **CLI Handling:** `CommandLineParser`, `CommandLineOption`, and `CommandLineArgumentException` handle invocation flags [gradle/wrapper/gradle-wrapper.jar:14-28]().
* **Concurrency Control:** `ExclusiveFileAccessManager` provides multi-process file locking during archive extraction.

Sources: [gradle/wrapper/gradle-wrapper.jar:1-30]()

## Launch Scripts

### Unix/Linux Script (gradlew)

The `gradlew` POSIX shell script implements startup initialization:
1. Resolves absolute application paths, following symlinks recursively [gradlew:70-89]().
2. Detects host operating systems (Cygwin, MSYS, Darwin, NonStop) [gradlew:105-115]().
3. Resolves Java executables using `$JAVA_HOME` or scanning system `PATH` [gradlew:119-142]().
4. Configures system resource limits (`ulimit`) [gradlew:144-161]().
5. Normalizes paths for Cygwin/MSYS translation environments [gradlew:172-192]().
6. Executes `gradle-wrapper.jar` via `java` [gradlew:1-248]().

Sources: [gradlew:1-192]()

### Windows Script (gradlew.bat)

The `gradlew.bat` batch file provides equivalent Windows bootstrap logic, executing inside a restricted local environment scope (`setlocal`) [gradlew.bat:27](), locating `java.exe` via `%JAVA_HOME%` or `PATH` [gradlew.bat:69-98](), and forwarding arguments to `gradle-wrapper.jar` while preserving process exit codes [gradlew.bat:107-112]().

Sources: [gradlew.bat:1-112]()

## Distribution Download and Verification

When an uncached Gradle distribution is requested, the wrapper executes a secure download and extraction pipeline.

Title: "Distribution Download Sequence"
```mermaid
sequenceDiagram
    participant User
    participant WrapperExecutor
    participant Install
    participant Download
    participant FileSystem
    participant GradleServer
    
    User->>WrapperExecutor: execute(args, install)
    WrapperExecutor->>Install: createDist(config)
    
    Install->>FileSystem: Check GRADLE_USER_HOME/wrapper/dists/gradle-9.8.2-bin
    
    alt Distribution exists
        Install->>Install: Verify installation complete
        Install-->>WrapperExecutor: Return path to Gradle
    else Distribution missing
        Install->>Download: download(uri, sha256, destination)
        Download->>GradleServer: GET https://services.gradle.org/distributions/gradle-9.8.2-bin.zip
        GradleServer-->>Download: ZIP stream
        Download->>Download: Compute SHA-256 while downloading
        Download->>FileSystem: Write to temp file
        Download->>Download: Verify checksum matches 21bd5da2de49b642...
        alt Checksum valid
            Download->>FileSystem: Move to final location
            Download->>FileSystem: Extract ZIP
            Download-->>Install: Success
            Install-->>WrapperExecutor: Return path to Gradle
        else Checksum mismatch
            Download->>FileSystem: Delete temp file
            Download-->>Install: Throw exception
        end
    end
    
    WrapperExecutor->>WrapperExecutor: Launch Gradle from extracted distribution
```

Sources: [gradle/wrapper/gradle-wrapper.properties:3-4]()

### Download Implementation Details

The download handler enforces security and reliability configurations:
* Computes real-time streaming SHA-256 hashes against `21bd5da2de49b642904077f38c0efdc7778e92b3ed0889392dca61b97e389607` [gradle/wrapper/gradle-wrapper.properties:3]().
* Enforces network timeout rules specified by `networkTimeout` (10,000 ms) [gradle/wrapper/gradle-wrapper.properties:5]().
* Validates distribution URLs against security policies (`validateDistributionUrl=true`) [gradle/wrapper/gradle-wrapper.properties:8]().

Sources: [gradle/wrapper/gradle-wrapper.properties:1-10]()

## JVM Configuration

### Wrapper JVM Options

The bootstrap JVM runs with fixed minimal heap allocations to reduce overhead prior to daemon handoff:

```
DEFAULT_JVM_OPTS="-Xmx64m" "-Xms64m"
```

Sources: [gradlew.bat:66]()

### Environment Variables

Bootstrap scripts inspect and aggregate environment variables:
* `JAVA_HOME`: Overrides default Java discovery paths [gradlew:120](), [gradlew.bat:69]().
* `JAVA_OPTS`: Passes custom JVM arguments to the wrapper process [gradlew:169](), [gradlew.bat:65]().
* `GRADLE_OPTS`: Configures Gradle-specific runtime settings [gradlew:169](), [gradlew.bat:65]().
* `GRADLE_USER_HOME`: Redirects default cache locations (`~/.gradle`) [gradle/wrapper/gradle-wrapper.properties:1]().

Sources: [gradlew:1-248](), [gradlew.bat:1-112]()

## Reproducible Builds Guarantee

The wrapper ensures deterministic builds through strict version pinning (`9.8.2`), cryptographic hash verification of fetched archives, isolated distribution storage paths, and HTTPS validation.

Sources: [gradle/wrapper/gradle-wrapper.properties:3-8]()

---

# Page: Build Configuration and Modules

# Build Configuration and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-java.gradle.kts](buildSrc/src/main/kotlin/jadx-java.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-library.gradle.kts](buildSrc/src/main/kotlin/jadx-library.gradle.kts)
- [jadx-cli/build.gradle.kts](jadx-cli/build.gradle.kts)
- [jadx-core/build.gradle.kts](jadx-core/build.gradle.kts)
- [jadx-gui/build.gradle.kts](jadx-gui/build.gradle.kts)
- [jadx-plugins-tools/build.gradle.kts](jadx-plugins-tools/build.gradle.kts)
- [jadx-plugins/jadx-aab-input/build.gradle.kts](jadx-plugins/jadx-aab-input/build.gradle.kts)
- [jadx-plugins/jadx-dex-input/build.gradle.kts](jadx-plugins/jadx-dex-input/build.gradle.kts)
- [jadx-plugins/jadx-java-convert/build.gradle.kts](jadx-plugins/jadx-java-convert/build.gradle.kts)
- [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts](jadx-plugins/jadx-kotlin-metadata/build.gradle.kts)
- [jadx-plugins/jadx-rename-mappings/build.gradle.kts](jadx-plugins/jadx-rename-mappings/build.gradle.kts)
- [jadx-plugins/jadx-smali-input/build.gradle.kts](jadx-plugins/jadx-smali-input/build.gradle.kts)
- [jadx-plugins/jadx-xapk-input/build.gradle.kts](jadx-plugins/jadx-xapk-input/build.gradle.kts)

</details>



## Purpose and Scope

This document details the Gradle build configuration system used by the JADX project. It covers the multi-module project structure defined in `settings.gradle.kts`, custom Gradle convention plugins in `buildSrc`, dependency management strategies, test configuration, and code quality controls. It explains how the build system maintains Java 11 target compatibility while supporting newer JDK toolchains and coordinates the relationships between the core decompilation engine, GUI, CLI, and plugin subsystems.

For details on the Gradle Wrapper, see [5.1 Gradle Wrapper System](). For packaging and distribution tasks, see [5.3 Distribution and Packaging]().

Sources: [build.gradle.kts:12-30](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-35]()

## Build Configuration Overview

The JADX build system is structured as a multi-module project using Gradle with Kotlin DSL. Global project configurations, environment loading via `.env` files (`loadEnv`), Java toolchain setup (`getBuildJavaVersion`), Spotless formatting rules, and root distribution packaging tasks are declared in the root build script `build.gradle.kts`, while module-specific configurations are modularized via custom convention plugins located in `buildSrc`.

### System Build Hierarchy

The following diagram maps the core build configuration entry points to the convention plugins and module build scripts using specific code entities.

```mermaid
graph TD
    title "System Build Hierarchy"
    Root["build.gradle.kts"]
    BuildSrc["buildSrc/src/main/kotlin/jadx-java.gradle.kts"]
    
    subgraph "Core Modules"
        Core["jadx-core/build.gradle.kts"]
        Zip["jadx-commons/jadx-zip/build.gradle.kts"]
    end

    subgraph "Application Modules"
        GUI["jadx-gui/build.gradle.kts"]
        CLI["jadx-cli/build.gradle.kts"]
    end

    Root --> BuildSrc
    BuildSrc -- "applies to" --> Core
    
    Core --> Zip
    GUI -- "implementation(project(':jadx-core'))" --> Core
    CLI -- "implementation(project(':jadx-core'))" --> Core
```
**Sources:** [build.gradle.kts:32-58](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:1-6](), [jadx-core/build.gradle.kts:1-8](), [jadx-gui/build.gradle.kts:13-16]()

## buildSrc Custom Convention Plugins

The `buildSrc` directory implements shared build logic using Kotlin DSL [buildSrc/build.gradle.kts:1-3](). By packaging common configurations into convention plugins, JADX ensures uniform compiler flags, dependency versions, and testing setups across all modules.

### jadx-java Plugin
The `jadx-java` plugin located at `buildSrc/src/main/kotlin/jadx-java.gradle.kts` configures standard Java compilation parameters, enforcing Java 11 compatibility while permitting compilation under newer JDK toolchains via toolchain declarations. It also integrates Checkstyle and JUnit Platform testing [buildSrc/src/main/kotlin/jadx-java.gradle.kts:1-55]().

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Java Compatibility** | `sourceCompatibility = JavaVersion.VERSION_11`, `targetCompatibility = JavaVersion.VERSION_11` | [buildSrc/src/main/kotlin/jadx-java.gradle.kts:33-34]() |
| **Toolchain** | Configured via `jadxBuildJavaVersion` extra property | [buildSrc/src/main/kotlin/jadx-java.gradle.kts:8-10]() |
| **Encoding** | `options.encoding = "UTF-8"` | [buildSrc/src/main/kotlin/jadx-java.gradle.kts:42-44]() |
| **Testing** | `useJUnitPlatform()` with parallel forks based on available processors | [buildSrc/src/main/kotlin/jadx-java.gradle.kts:46-54]() |
| **Checkstyle** | Integrated using version from version catalog | [buildSrc/src/main/kotlin/jadx-java.gradle.kts:37-39]() |

Sources: [buildSrc/src/main/kotlin/jadx-java.gradle.kts:1-55]()

## Multi-Module Project Structure and Dependencies

The project layout establishes repository management rules and includes subprojects for core decompilation, CLI, GUI, and various input plugins.

### Module Structure Code Entity Map

This diagram maps the primary modules and their architectural interactions to their actual Gradle project files and dependencies.

```mermaid
graph BT
    title "Module Structure Code Entity Map"
    subgraph "Application Modules"
        JadxGUI["jadx-gui/build.gradle.kts"]
        JadxCLI["jadx-cli/build.gradle.kts"]
    end

    subgraph "Core Engine Module"
        Core["jadx-core/build.gradle.kts"]
        Zip["jadx-commons/jadx-zip"]
        CoreApi["jadx-plugins/jadx-input-api"]
    end

    subgraph "Input Plugin Modules"
        DexInput["jadx-plugins/jadx-dex-input/build.gradle.kts"]
        JavaInput["jadx-plugins/jadx-java-input/build.gradle.kts"]
        SmaliInput["jadx-plugins/jadx-smali-input/build.gradle.kts"]
    end

    JadxGUI -- "project(':jadx-core')" --> Core
    JadxGUI -- "project(':jadx-cli')" --> JadxCLI
    JadxCLI -- "project(':jadx-core')" --> Core
    Core -- "api" --> CoreApi
    Core -- "api" --> Zip
    
    JadxCLI -. "runtimeOnly" .-> DexInput
    JadxCLI -. "runtimeOnly" .-> JavaInput
    JadxCLI -. "runtimeOnly" .-> SmaliInput
```
Sources: [jadx-core/build.gradle.kts:5-7](), [jadx-cli/build.gradle.kts:10-27](), [jadx-gui/build.gradle.kts:13-18]()

### Key Module Breakdown

*   **`jadx-core`**: The central decompilation engine. It exposes API dependencies on `jadx-input-api` and `jadx-zip` [jadx-core/build.gradle.kts:6-7]().
*   **`jadx-cli`**: Command-line interface application (`jadx.cli.JadxCLI`). It declares `runtimeOnly` dependencies on all standard input plugins (DEX, Java, Smali, AAB, APKM, etc.) so they are bundled for execution [jadx-cli/build.gradle.kts:10-27](), [jadx-cli/build.gradle.kts:33-36]().
*   **`jadx-gui`**: Graphical interface application (`jadx.gui.JadxGUI`). It integrates `jadx-core`, `jadx-cli`, `jadx-gui-api`, UI libraries (`flatlaf`, `rsyntaxtextarea`, `bined`), shadow jar packaging, launch4j configuration, and native runtime modules [jadx-gui/build.gradle.kts:13-60](), [jadx-gui/build.gradle.kts:66-70]().
*   **Input Plugins**: Specialized modules (`jadx-dex-input`, `jadx-aab-input`, `jadx-java-convert`, etc.) that wrap parsing libraries (`smali.baksmali`, `bundletool`, `dx`, `r8`, `asm`) to supply class nodes to `jadx-core` [jadx-plugins/jadx-dex-input/build.gradle.kts:5-12](), [jadx-plugins/jadx-aab-input/build.gradle.kts:5-11](), [jadx-plugins/jadx-java-convert/build.gradle.kts:5-13]().

Sources: [jadx-core/build.gradle.kts:1-20](), [jadx-cli/build.gradle.kts:1-31](), [jadx-gui/build.gradle.kts:1-58](), [jadx-plugins/jadx-java-convert/build.gradle.kts:1-13]()

## Test Configuration

Jadx features an extensive integration test suite managed within `jadx-core` and convention plugins.

### Test Java Toolchain Integration
Tests can be executed under a specific JDK version by setting the `JADX_TEST_JAVA_VERSION` environment variable, which resolves a custom Java launcher via toolchains if defined [jadx-core/build.gradle.kts:24-45]().

```kotlin
val jadxTestJavaVersion = getTestJavaVersion()
tasks.named<Test>("test") {
	jadxTestJavaVersion?.let { testJavaVer ->
		javaLauncher =
			javaToolchains.launcherFor {
				languageVersion = JavaLanguageVersion.of(testJavaVer)
			}
	}
	outputs.cacheIf { false }
	exclude("**/tmp/*")
}
```
Sources: [jadx-core/build.gradle.kts:22-54]()

### Integration Test Dependencies
To support integration testing of various bytecode formats, `jadx-core` declares test implementations for multiple input parsers:
*   `jadx-dex-input`, `jadx-smali-input`, `jadx-java-input`, `jadx-java-convert`, and `jadx-raung-input` [jadx-core/build.gradle.kts:11-16]().

Sources: [jadx-core/build.gradle.kts:1-54](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:14-25]()

## Code Quality and Formatting

The root build script applies **Spotless** globally across all projects to enforce code style consistency [build.gradle.kts:32-58]().

### Spotless Code Formatting Rules
*   **Java Files**: Formatted using the Eclipse formatter configuration (`config/code-formatter/eclipse.xml`), with import ordering defined in `eclipse.importorder` and automatic removal of unused imports [build.gradle.kts:38-43]().
*   **Kotlin Files**: Formatted using `ktlint` with tab indentation enforced [build.gradle.kts:44-47]().
*   **General Assets**: Enforces Unix line endings (`LineEnding.UNIX`) and UTF-8 encoding across XML, Gradle, and property files [build.gradle.kts:60-65]().

Sources: [build.gradle.kts:32-65]()

---

# Page: Distribution and Packaging

# Distribution and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-java.gradle.kts](buildSrc/src/main/kotlin/jadx-java.gradle.kts)
- [jadx-cli/build.gradle.kts](jadx-cli/build.gradle.kts)
- [jadx-core/build.gradle.kts](jadx-core/build.gradle.kts)
- [jadx-gui/build.gradle.kts](jadx-gui/build.gradle.kts)
- [jadx-gui/dist/windows/jadx-logo.ico](jadx-gui/dist/windows/jadx-logo.ico)
- [jadx-plugins/jadx-aab-input/build.gradle.kts](jadx-plugins/jadx-aab-input/build.gradle.kts)
- [jadx-plugins/jadx-dex-input/build.gradle.kts](jadx-plugins/jadx-dex-input/build.gradle.kts)
- [jadx-plugins/jadx-java-convert/build.gradle.kts](jadx-plugins/jadx-java-convert/build.gradle.kts)
- [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts](jadx-plugins/jadx-kotlin-metadata/build.gradle.kts)
- [jadx-plugins/jadx-smali-input/build.gradle.kts](jadx-plugins/jadx-smali-input/build.gradle.kts)

</details>



## Purpose and Scope

This document describes the distribution and packaging system for JADX, which transforms compiled Java and Kotlin bytecode into distributable artifacts for end users. The system utilizes a multi-module Gradle build to create shadow JARs (fat JARs), Windows native executables via Launch4j, custom Java Runtime Environment (JRE) bundles using `jlink` via the runtime plugin, and macOS DMG installers via `jpackage`.

---

## Overview of Packaging Pipeline

The distribution system consists of three main packaging stages: fat JAR creation with `shadowJar`, Windows executable generation with `launch4j`, and custom JRE bundling with the `runtime` plugin. These components work together to produce cross-platform, Windows-specific, and macOS-specific distribution artifacts.

### Packaging Data Flow

```mermaid
graph TB
    subgraph "Source Artifacts"
        CLI_Jar["jadx-cli.jar"]
        GUI_Jar["jadx-gui.jar"]
        Resources["README/LICENSE"]
    end
    
    subgraph "Shadow Processing"
        ShadowGUI["shadowJar Task<br/>(jadx-gui)"]
        MergeServices["mergeServiceFiles()"]
    end
    
    subgraph "Windows Native"
        Launch4j["launch4j Task<br/>(createExe)"]
        ExeOutput["jadx-gui-VERSION.exe"]
        CopyDistWin["copyDistWin Task"]
    end
    
    subgraph "JRE & Platform Bundling"
        RuntimeTask["runtime Task<br/>(jlink)"]
        JRE_Dir["Custom JRE Image"]
        JPackage["jpackage Task<br/>(macOS DMG)"]
        CopyDistWinJRE["copyDistWinWithJre Task"]
    end
    
    subgraph "Final Distributions"
        UniversalZip["jadx-VERSION.zip<br/>(Cross-platform)"]
        WinZip["jadx-gui-VERSION-win.zip<br/>(Windows Native)"]
        WinJREZip["jadx-gui-VERSION-with-jre-win.zip<br/>(Windows + JRE)"]
        MacDMG["jadx-gui.dmg<br/>(macOS Bundle)"]
    end
    
    GUI_Jar --> ShadowGUI
    ShadowGUI --> MergeServices
    
    MergeServices --> UniversalZip
    MergeServices --> Launch4j
    
    Launch4j --> ExeOutput
    ExeOutput --> CopyDistWin
    CopyDistWin --> WinZip
    
    ShadowGUI --> RuntimeTask
    RuntimeTask --> JRE_Dir
    JRE_Dir --> CopyDistWinJRE
    JRE_Dir --> JPackage
    ExeOutput --> CopyDistWinJRE
    CopyDistWinJRE --> WinJREZip
    JPackage --> MacDMG
    
    Resources --> UniversalZip
    Resources --> WinZip
    Resources --> WinJREZip
```

Sources: [jadx-gui/build.gradle.kts:105-132](), [build.gradle.kts:117-212]()

---

## Fat JAR Creation with shadowJar

The `shadowJar` plugin creates "uber" JARs containing all dependencies bundled into a single executable. This is primarily used for the GUI and as the basis for native launchers.

### Plugin Configuration

JADX uses the `com.gradleup.shadow` plugin in both `jadx-gui` and `jadx-cli` modules [jadx-gui/build.gradle.kts:8](), [jadx-cli/build.gradle.kts:7]().

**jadx-gui Configuration:**
```kotlin
tasks.shadowJar {
	isZip64 = true
	duplicatesStrategy = DuplicatesStrategy.FAIL
	mergeServiceFiles()
	manifest {
		attributes(mapOf("Main-Class" to application.mainClass.get()))
	}
}
```
[jadx-gui/build.gradle.kts:105-132]()

### Key shadowJar Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `isZip64` | `true` | Supports large archives exceeding standard ZIP limits [jadx-gui/build.gradle.kts:106]() |
| `mergeServiceFiles()` | N/A | Combines `META-INF/services` files from dependencies (crucial for SPI) [jadx-gui/build.gradle.kts:116]() |
| `manifest` | App `Main-Class` | Preserves `Main-Class` attribute (`jadx.gui.JadxGUI`) [jadx-gui/build.gradle.kts:129-131]() |

In `jadx-cli`, the `shadowJar` task is explicitly emptied (`configurations = listOf()`) because CLI artifacts are aggregated from install distributions rather than standalone shadow construction [jadx-cli/build.gradle.kts:54-57]().

Sources: [jadx-gui/build.gradle.kts:105-132](), [jadx-cli/build.gradle.kts:54-57]()

---

## Windows Executable Generation with Launch4j

The `launch4j` plugin wraps the GUI fat JAR in a Windows native executable to provide a standard desktop application experience.

### launch4j Configuration Mapping

```mermaid
graph LR
    subgraph "Code Entity Space (jadx-gui/build.gradle.kts)"
        MainClass["mainClassName: application.mainClass.get()"]
        LogoIcon["icon: jadx-logo.ico"]
        MinJRE["jreMinVersion: 11"]
        EscapedJVM["jvmOptions: escapeJVMOptions()"]
        ShadowOut["classpath: shadowJar outputs"]
        BundleProp["bundledJrePath: bundleJRE property"]
    end
    
    subgraph "System Artifact Space"
        ExeFile["jadx-gui-VERSION.exe"]
        RuntimeConfig["Embedded Manifest"]
    end
    
    MainClass -.-> RuntimeConfig
    LogoIcon -.-> ExeFile
    MinJRE -.-> RuntimeConfig
    EscapedJVM -.-> RuntimeConfig
    ShadowOut -.-> RuntimeConfig
    BundleProp -.-> RuntimeConfig
```

Sources: [jadx-gui/build.gradle.kts:161-189]()

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `mainClassName` | `jadx.gui.JadxGUI` | Entry point for the Windows process [jadx-gui/build.gradle.kts:162]() |
| `icon` | `jadx-logo.ico` | Sets the application icon in Windows Explorer [jadx-gui/build.gradle.kts:165]() |
| `jreMinVersion` | `11` | Minimum Java version check on launch [jadx-gui/build.gradle.kts:171]() |
| `bundledJrePath` | `%EXEDIR%/jre` | Path to look for bundled JRE if `bundleJRE` property is set [jadx-gui/build.gradle.kts:177]() |

The `escapeJVMOptions()` helper function ensures JVM arguments starting with `-D` are correctly quoted for the Windows shell [jadx-gui/build.gradle.kts:191-195]().

Sources: [jadx-gui/build.gradle.kts:161-189]()

---

## JRE Bundling and Platform Packages

The `org.beryx.runtime` plugin creates custom, stripped-down JRE bundles using `jlink` and manages `jpackage` for native installers [jadx-gui/build.gradle.kts:10](), [jadx-gui/build.gradle.kts:196-226]().

### Custom JRE Composition

The JRE is minimized by including only specific modules required for JADX operations [jadx-gui/build.gradle.kts:198-205]():

| Module | Purpose |
|--------|---------|
| `java.desktop` | Swing/AWT UI and font management [jadx-gui/build.gradle.kts:199]() |
| `java.naming` | Required for internal dependency resolution [jadx-gui/build.gradle.kts:200]() |
| `java.xml` | XML processing for Android resources [jadx-gui/build.gradle.kts:201]() |
| `jdk.crypto.cryptoki` | Essential for HTTPS connections (plugin downloads/updates) [jadx-gui/build.gradle.kts:203]() |
| `jdk.accessibility` | UI accessibility support [jadx-gui/build.gradle.kts:204]() |

The bundle is optimized using `--strip-debug`, `--no-header-files`, and `--no-man-pages` [jadx-gui/build.gradle.kts:197]().

### macOS jpackage Integration

On macOS, the build system uses `jpackage` to build a `.dmg` installer. This includes file associations parsed from `dist/macos/jpackage-file-associations/*.properties` for formats like `.apk`, `.dex`, `.smali`, `.aab`, and `.arsc` [jadx-gui/build.gradle.kts:206-226]().

Sources: [jadx-gui/build.gradle.kts:196-226]()

---

## Distribution Formats

The root `build.gradle.kts` defines tasks to aggregate module outputs into final distribution ZIP files and platform installers.

### Artifact Descriptions

1. **Universal Cross-Platform ZIP**: Produced by the `pack` task. It packages CLI and GUI installation scripts, shell scripts with appropriate permissions (`rwxr-xr-x`), and documentation [build.gradle.kts:147-159]().
2. **Windows Native Bundle**: Produced by the `distWin` task, combining artifacts from `distWinConfiguration` [build.gradle.kts:161-171]().
3. **Windows Bundle with JRE**: Produced by the `distWinWithJre` task, bundling the Windows executable with the `runtime` JRE image [build.gradle.kts:173-182]().
4. **macOS DMG**: Produced by the `distMac` task, copying the `jpackage` DMG bundle [build.gradle.kts:184-192]().

Sources: [build.gradle.kts:99-212]()

---

## Build Configuration and Quality

The build system enforces strict code quality standards across all subprojects:

| Tool | Role | Configuration |
|------|------|---------------|
| **Spotless** | Code Formatting | Enforces Eclipse XML formatting for Java and ktlint rules for Kotlin [build.gradle.kts:37-57]() |
| **Checkstyle** | Style Enforcement | Validates code style against project profiles [buildSrc/src/main/kotlin/jadx-java.gradle.kts:37-39]() |

Sources: [build.gradle.kts:32-58](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:1-55]()

---

# Page: CI/CD and Quality Tools

# CI/CD and Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.run/jadx-gui.run.xml](.run/jadx-gui.run.xml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [buildSrc/src/main/kotlin/jadx-library.gradle.kts](buildSrc/src/main/kotlin/jadx-library.gradle.kts)
- [config/checkstyle/checkstyle.xml](config/checkstyle/checkstyle.xml)
- [jadx-cli/src/main/java/jadx/cli/config/JadxConfigAdapter.java](jadx-cli/src/main/java/jadx/cli/config/JadxConfigAdapter.java)
- [jadx-core/src/main/java/jadx/core/deobf/FileTypeDetector.java](jadx-core/src/main/java/jadx/core/deobf/FileTypeDetector.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ApplyVariableNames.java](jadx-core/src/main/java/jadx/core/dex/visitors/ApplyVariableNames.java)
- [jadx-core/src/main/java/jadx/core/plugins/versions/VersionComparator.java](jadx-core/src/main/java/jadx/core/plugins/versions/VersionComparator.java)
- [jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveChecks.java](jadx-core/src/test/java/jadx/tests/integration/names/TestCaseSensitiveChecks.java)
- [jadx-gui/dist/windows/jadx-logo.ico](jadx-gui/dist/windows/jadx-logo.ico)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputLoader.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputLoader.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputPlugin.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputPlugin.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaLoadResult.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaLoadResult.java)
- [jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/CustomLoadTest.java](jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/CustomLoadTest.java)
- [jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld$HelloInner.class](jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld$HelloInner.class)
- [jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld.class](jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld.class)
- [jadx-plugins/jadx-raung-input/src/main/java/jadx/plugins/input/raung/RaungInputPlugin.java](jadx-plugins/jadx-raung-input/src/main/java/jadx/plugins/input/raung/RaungInputPlugin.java)

</details>



This page documents the continuous integration, continuous delivery, and automated quality assurance infrastructure used in JADX. It covers the GitHub Actions workflows, GitLab CI pipelines, static analysis and quality tools configuration (`config/checkstyle/checkstyle.xml`), build publishing mechanisms via Gradle convention plugins (`jadx-library.gradle.kts`), and contribution guidelines.

---

## CI/CD Pipelines

### GitHub Actions (Primary)

JADX utilizes three primary GitHub Actions workflows to manage the lifecycle of the application from testing to building and release.

#### 1. Build Test Workflow (`build-test.yml`)
The `Build Test` workflow runs on every push and pull request to the `master` branch [.github/workflows/build-test.yml:3-7](). It ensures cross-platform compatibility by running matrix builds across `ubuntu-latest` and `windows-latest` [.github/workflows/build-test.yml:11-15]().

* **Environment Setup:** Configures Temurin JDK 25 [.github/workflows/build-test.yml:19-23]().
* **Build Execution:** Executes `./gradlew build dist distWin` [.github/workflows/build-test.yml:29]().
* **Java Targeting:** Sets `JADX_BUILD_JAVA_VERSION` to `11` to ensure bytecode compatibility with Java 11 runtimes [.github/workflows/build-test.yml:30-31]().

Sources: [.github/workflows/build-test.yml:1-31]()

#### 2. Build Artifacts Workflow (`build-artifacts.yml`)
Triggered on pushes to specific branches (`master`, `build-test`, `build-artifacts`) [.github/workflows/build-artifacts.yml:3-5](), this workflow generates development snapshot bundles with a custom versioning scheme derived from git commit counts and short SHAs [.github/workflows/build-artifacts.yml:21-25]().

* **App Bundle:** Linux/cross-platform distribution built using `./gradlew dist -PjadxBundleType=app` [.github/workflows/build-artifacts.yml:30-31]().
* **Windows Bundles:** Builds both no-JRE bundles (`distWin`) and JRE-bundled packages (`-PbundleJRE=true`) [.github/workflows/build-artifacts.yml:70-83](), plus MSI installers using WiX Toolset [.github/workflows/build-artifacts.yml:95-108]().
* **macOS Bundles:** Matrix-executed across `macos-latest` and `macos-15-intel` to build DMG packages via `distMac` [.github/workflows/build-artifacts.yml:120-146]().

Sources: [.github/workflows/build-artifacts.yml:1-156]()

#### 3. Release Workflow (`release.yml`)
Triggered by version tags matching `v*.*.*` or test branches `release-test/v*.*.*` [.github/workflows/release.yml:3-8](). It coordinates parallel builds for Windows and macOS before aggregating all artifacts on a Linux runner for final publishing to GitHub Releases via `softprops/action-gh-release` [.github/workflows/release.yml:117-182]().

Sources: [.github/workflows/release.yml:1-182]()

### GitLab CI (Secondary)
A parallel pipeline is configured in `.gitlab-ci.yml`, using an `eclipse-temurin:21` Docker image [.gitlab-ci.yml:13](). It enforces strict Java 11 compliance for both compilation and test phases via environment variables [.gitlab-ci.yml:14]().

Sources: [.gitlab-ci.yml:1-14]()

---

## Quality Tools and Code Style Configuration

Static analysis and code style rules are centrally maintained inside the `config/` directory. Checkstyle is configured via `config/checkstyle/checkstyle.xml` to enforce formatting rules and structural constraints across all source files.

### Key Checkstyle Rules (`checkstyle.xml`)
* **Indentation & Whitespace:** Enforces tab-based indentation via regex matchers (`^\t* `) [config/checkstyle/checkstyle.xml:13-17]() and single space separation [config/checkstyle/checkstyle.xml:34]().
* **Forbidden APIs & Imports:** Prohibits the use of `Throwable.printStackTrace()` in favor of logging [config/checkstyle/checkstyle.xml:133-139](), forbids direct imports of debug utilities like `jadx.core.utils.DebugUtils` [config/checkstyle/checkstyle.xml:127-128](), and restricts specific collection types (e.g., `java.util.ArrayList`, `java.util.HashMap`) to encourage appropriate abstractions [config/checkstyle/checkstyle.xml:123-126]().
* **String Case Conversion:** Mandates `Locale.ROOT` as an argument for `.toLowerCase()` or `.toUpperCase()` calls [config/checkstyle/checkstyle.xml:140-146]().
* **Naming and Annotations:** Validates package names, type parameters, constant names, local variable names, and ensures the presence of `@Override` annotations [config/checkstyle/checkstyle.xml:63-86]().

Sources: [config/checkstyle/checkstyle.xml:1-151]()

---

## Publishing and Library Configuration

### Library Publication (`jadx-library.gradle.kts`)
Library modules apply `jadx-library.gradle.kts`, which configures Maven publishing (`maven-publish`) and artifact signing (`signing`) [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:1-6](). 

* **Coordinates:** Publishes under `io.github.skylot` with the version defined by `rootProject.extra["jadxVersion"]` [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:8-11]().
* **Artifacts:** Generates standard jar components alongside sources and javadoc jars [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:13-16]().
* **Repositories:** Dynamically selects Sonatype OSSRH staging or snapshot repositories based on version suffix [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:57-67]().

Sources: [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:1-82]()

---

## Contribution Guidelines and Policies

* **Contribution Rules (`CONTRIBUTING.md`):** Contributors must verify issues against troubleshooting guides, provide full stack traces and sample APKs (renamed with `.zip`), avoid submitting code style-only fixes or dependency bumps, and restrict API usage to Java 11 or below [CONTRIBUTING.md:1-27]().
* **Security Policy (`SECURITY.md`):** Vulnerabilities are managed via GitHub Security Advisories with a target response window of 3 working days [SECURITY.md:1-8]().

Sources: [CONTRIBUTING.md:1-27](), [SECURITY.md:1-8]()

---

## System Architecture: CI/CD Flow and Code Mapping

The following diagrams illustrate the bridge between natural language workflow descriptions and concrete code entities within the JADX repository.

### Workflow and Task Execution Mapping
This diagram maps workflow files and Gradle tasks to the resulting artifact outputs.

```mermaid
graph TD
    subgraph "Workflows"
        WF_TEST[".github/workflows/build-test.yml"]
        WF_ART[".github/workflows/build-artifacts.yml"]
        WF_REL[".github/workflows/release.yml"]
        GL_CI[".gitlab-ci.yml"]
    end

    subgraph "Gradle_Tasks"
        T_BUILD["build"]
        T_DIST["dist"]
        T_DISTWIN["distWin"]
        T_DISTMAC["distMac"]
        T_JPACKAGE[":jadx-gui:jpackage"]
    end

    subgraph "Artifacts"
        ZIP_DIST["build/jadx-*.zip"]
        WIN_MSI["jadx-gui-*.msi"]
        MAC_DMG["build/distMac/*.dmg"]
    end

    WF_TEST --> T_BUILD
    WF_TEST --> T_DIST
    WF_ART --> T_DIST
    WF_ART --> T_DISTWIN
    WF_ART --> T_JPACKAGE
    WF_ART --> T_DISTMAC
    WF_REL --> T_DIST
    GL_CI --> T_BUILD
    
    T_DIST --> ZIP_DIST
    T_JPACKAGE --> WIN_MSI
    T_DISTMAC --> MAC_DMG
```
Sources: [.github/workflows/build-test.yml:29](), [.github/workflows/build-artifacts.yml:31](), [.github/workflows/build-artifacts.yml:108](), [.github/workflows/build-artifacts.yml:146](), [.gitlab-ci.yml:14]()

### Quality & Publishing Pipeline Flow
This diagram illustrates how quality configurations (`checkstyle.xml`) and library publishers (`jadx-library.gradle.kts`) structure the build and release validation process.

```mermaid
graph LR
    subgraph "Quality_Config"
        CS["config/checkstyle/checkstyle.xml"]
        RULES["Tab Indentation & Forbidden Imports"]
    end

    subgraph "Build_System"
        GRADLE_LIB["jadx-library.gradle.kts"]
        POM["MavenPublication (mavenJava)"]
    end

    subgraph "Publish_Targets"
        SONATYPE_STAGING["Sonatype Staging Repository"]
        SONATYPE_SNAPSHOT["Sonatype Snapshot Repository"]
    end

    CS --> RULES
    RULES --> GRADLE_LIB
    GRADLE_LIB --> POM
    POM -->|Release Version| SONATYPE_STAGING
    POM -->|SNAPSHOT Version| SONATYPE_SNAPSHOT
```
Sources: [config/checkstyle/checkstyle.xml:1-151](), [.buildSrc/src/main/kotlin/jadx-library.gradle.kts:1-68]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java](jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java)
- [jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java](jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](jadx-core/src/main/java/jadx/core/plugins/PluginContext.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java](jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java)
- [jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java](jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt](jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java)

</details>



This document describes the plugin system in JADX, including its architecture, plugin loading mechanism, configuration, and available plugin types. The focus is on how JADX discovers, loads, and interacts with plugins, and how plugins extend JADX to support additional input formats and processing features.

## Purpose and Scope

The plugin system in JADX provides a modular and extensible architecture for supporting multiple input formats (such as DEX, Java classes, Smali, AAB, XAPK, APKM, etc.) and additional processing features (such as deobfuscation mappings, Kotlin metadata, and bytecode conversion). 

This is a **parent page** providing a high-level overview. For detailed technical documentation, please refer to the following child pages:
- **[Plugin Architecture and Interfaces](#6.1)** — Details on `JadxPluginManager`, `JadxPlugin`, `JadxPluginContext`, options API, GUI plugin context (`jadx-gui-api`), discovery, and lifecycle.
- **[Input Plugins](#6.2)** — Technical details on DEX, Java, Smali, AAB, and conversion plugins, `jadx-input-api` (`JadxCodeInput`, `ICodeLoader`), and loading into `ClassNode`.
- **[Processing Plugins](#6.3)** — Information on Kotlin metadata, rename mappings, source debug extensions, and how `JadxPass` implementations inject transformations.
- **[Plugin Tools and External Plugin Management](#6.4)** — Managing external plugins via `JadxPluginsTools`, registries (`plugins.json`), local/GitHub release resolvers, and analysis integrations.

---

## High-Level Architecture

The plugin system is orchestrated by `JadxPluginManager` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42](), which manages a collection of `PluginContext` wrappers [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-58]() around concrete `JadxPlugin` implementations.

### Diagram: Plugin Infrastructure and Context

```mermaid
graph TD
    subgraph "CoreOrchestration"
        JadxPluginManager["JadxPluginManager"]
        JadxDecompiler["JadxDecompiler"]
    end

    subgraph "PluginLifecycle"
        PluginContext["PluginContext"]
        JadxPlugin["JadxPlugin"]
        AppContext["AppContext"]
    end

    subgraph "RegistryAndData"
        JadxPluginsData["JadxPluginsData"]
    end

    JadxDecompiler -->|"owns"| JadxPluginManager
    JadxPluginManager -->|"resolves to"| PluginContext
    PluginContext -->|"wraps"| JadxPlugin
    PluginContext -->|"provides"| AppContext
    JadxPluginManager -->|"manages"| JadxPluginsData
```

Sources:
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42]()
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-58]()

---

## Plugin Discovery and Loading

Plugins are discovered using a `JadxPluginLoader` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-65](). During the loading phase, the manager verifies version compatibility via `VerifyRequiredVersion` and resolves conflicts where multiple plugins provide the same feature capabilities [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:60-96]().

### Diagram: Initialization Sequence

```mermaid
sequenceDiagram
    participant JadxPluginManager as "JadxPluginManager"
    participant JadxPluginLoader as "JadxPluginLoader"
    participant PluginContext as "PluginContext"
    participant JadxPlugin as "JadxPlugin"

    JadxPluginManager->>JadxPluginLoader: "load()"
    JadxPluginLoader-->>JadxPluginManager: "List<JadxPlugin>"
    loop For each Plugin
        JadxPluginManager->>PluginContext: "new PluginContext()"
        JadxPluginManager->>JadxPluginManager: "resolve()"
    end
    JadxPluginManager->>PluginContext: "init()"
    PluginContext->>JadxPlugin: "init(JadxPluginContext)"
    JadxPlugin->>PluginContext: "addPass() / addCodeInput()"
```

Sources:
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-69]()
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-73]()

---

## Plugin Configuration and Options

Plugins define configuration parameters by implementing `JadxPluginOptions` and registering them through `context.registerOptions(options)` [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:81-84](). These options are parsed and checked against expected options descriptions during initialization [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-171]().

For details on how these options are surfaced in the UI or CLI, see [Plugin Architecture and Interfaces](#6.1).

Sources:
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:81-84]()
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-171]()

---

## Extension Points

Plugins extend JADX primarily through the `JadxPluginContext` interface, which provides registration hooks for loaders, passes, and event listeners:

| Extension Point | Interface / Class | Purpose |
| --- | --- | --- |
| **Input Loading** | `JadxCodeInput` | Register new file loaders (e.g., DEX, Java classes, archives) [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:71-78]() |
| **Code Processing** | `JadxPass` | Inject custom visitor passes into the core decompilation pipeline [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:66-68]() |
| **GUI Integration** | `JadxGuiContext` | Add UI actions, menus, and context integrations [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:128-131]() |
| **Resource Loading** | `IResourcesLoader` | Customize binary or text Android resource loading [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:123-126]() |

For details on input formats, see [Input Plugins](#6.2). For pipeline transformations, see [Processing Plugins](#6.3).

Sources:
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:66-131]()

---

## External Plugin Management

External plugins can be installed, updated, or removed dynamically using external tool wrappers. Helper tools allow fetching plugin metadata and artifacts from remote registries or GitHub releases.

For details on the external management system, registries, and installer tools, see [Plugin Tools and External Plugin Management](#6.4).

---

# Page: Plugin Architecture and Interfaces

# Plugin Architecture and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiContext.java](jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiContext.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](jadx-core/src/main/java/jadx/core/plugins/PluginContext.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java](jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java)
- [jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java](jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/GuiPluginsManager.java](jadx-gui/src/main/java/jadx/gui/plugins/GuiPluginsManager.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiCategory.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiCategory.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanNode.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanNode.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanResult.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanResult.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanner.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiScanner.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiUsage.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/ApiUsage.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/apiscan/PluginApiScan.java](jadx-gui/src/main/java/jadx/gui/plugins/apiscan/PluginApiScan.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/context/CommonGuiPluginsContext.java](jadx-gui/src/main/java/jadx/gui/plugins/context/CommonGuiPluginsContext.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java](jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/SettingsGroup.java](jadx-gui/src/main/java/jadx/gui/settings/ui/SettingsGroup.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/LoadedPluginNode.java](jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/LoadedPluginNode.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettings.java](jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettingsGroup.java](jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettingsGroup.java)
- [jadx-gui/src/main/java/jadx/gui/utils/IconsCache.java](jadx-gui/src/main/java/jadx/gui/utils/IconsCache.java)
- [jadx-gui/src/main/java/jadx/gui/utils/plugins/CollectPlugins.java](jadx-gui/src/main/java/jadx/gui/utils/plugins/CollectPlugins.java)
- [jadx-gui/src/test/java/jadx/gui/plugins/GlobalGuiPluginLifecycleTest.java](jadx-gui/src/test/java/jadx/gui/plugins/GlobalGuiPluginLifecycleTest.java)
- [jadx-gui/src/test/java/jadx/gui/plugins/GuiPluginsManagerTest.java](jadx-gui/src/test/java/jadx/gui/plugins/GuiPluginsManagerTest.java)
- [jadx-gui/src/test/java/jadx/gui/plugins/apiscan/PluginApiScanTest.java](jadx-gui/src/test/java/jadx/gui/plugins/apiscan/PluginApiScanTest.java)
- [jadx-gui/src/test/java/jadx/gui/plugins/context/GuiPluginsScopeTest.java](jadx-gui/src/test/java/jadx/gui/plugins/context/GuiPluginsScopeTest.java)
- [jadx-gui/src/test/java/jadx/gui/plugins/context/TestMainWindowShim.java](jadx-gui/src/test/java/jadx/gui/plugins/context/TestMainWindowShim.java)
- [jadx-gui/src/test/java/jadx/gui/utils/plugins/CollectPluginsTest.java](jadx-gui/src/test/java/jadx/gui/utils/plugins/CollectPluginsTest.java)

</details>



The purpose and scope of this section is to document JADX's plugin architecture, covering how extensions hook into input loading, intermediate representation processing (`JadxPass`), configuration management (`JadxPluginOptions`), and the graphical user interface (`jadx-gui-api`). It details the key coordination classes (`JadxPluginManager`, `PluginContext`, `GuiPluginContext`) and their lifecycle phases.

## Overview and System Architecture

The JADX plugin subsystem is centralized around `JadxPluginManager` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42](), which handles discovery, verification, conflict resolution, and initialization of plugins. Plugins interact with the decompiler core via `JadxPlugin` and receive operational services through `PluginContext` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:150-171]().

Below is a system architecture diagram bridging natural language concepts to the precise code entities responsible for plugin orchestration:

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        JadxDecompiler["JadxDecompiler.java"] --> JadxPluginManager["JadxPluginManager.java"]
        JadxPluginManager --> JadxPlugin["JadxPlugin.java"]
        JadxPluginManager --> PluginContext["PluginContext.java"]
        PluginContext --> AppContext["AppContext.java"]
        AppContext --> GuiPluginContext["GuiPluginContext.java"]
        
        JadxPlugin --> JadxCodeInput["JadxCodeInput"]
        JadxPlugin --> JadxPass["JadxPass"]
        GuiPluginContext --> JadxGuiContextExt["JadxGuiContextExt.java"]
    end

    subgraph NaturalLanguageSpace["Orchestration Concepts"]
        DecompilerEngine["Decompiler Core"] -.-> JadxDecompiler
        Manager["Lifecycle Manager"] -.-> JadxPluginManager
        Interface["Plugin Interface"] -.-> JadxPlugin
        GUIContext["GUI Context Bridge"] -.-> GuiPluginContext
    end
```

**Sources:** [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42](), [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](), [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java:47-60]()

## Core Plugin Interfaces

### JadxPlugin

The `JadxPlugin` interface serves as the mandatory entry point for all extensions:
* `getPluginInfo()`: Returns plugin metadata (`JadxPluginInfo`) including identifier, name, and dependencies.
* `init(JadxPluginContext context)`: Called by `JadxPluginManager` during initialization [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:150-171]() to register passes, inputs, or options.
* `unload()`: Invoked when cleaning up or reloading plugins [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:181-189]().

### JadxPluginContext

Implemented by `PluginContext` [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](), `JadxPluginContext` supplies runtime hooks:
* `addPass(JadxPass pass)`: Injects custom transformation passes into the visitor pipeline.
* `addCodeInput(JadxCodeInput codeInput)`: Registers custom format input loaders.
* `registerOptions(JadxPluginOptions options)`: Submits plugin configuration parameters.
* `files()`: Provides sandboxed file access via `IJadxFiles`.

**Sources:** [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](), [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:150-189]()

## Plugin Discovery, Lifecycle, and Conflict Resolution

`JadxPluginManager` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42]() controls the plugin lifecycle from discovery to execution. It loads plugins via `JadxPluginLoader` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-65](), performs requirement verification [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:84-89](), and resolves conflicting providers using suggestions [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:118-140]().

```mermaid
sequenceDiagram
    participant JadxDecompiler as "JadxDecompiler.java"
    participant JadxPluginManager as "JadxPluginManager.java"
    participant JadxPluginLoader as "JadxPluginLoader"
    participant PluginContext as "PluginContext.java"
    participant JadxPlugin as "JadxPlugin.java"

    JadxDecompiler->>JadxPluginManager: "load(JadxPluginLoader)"
    JadxPluginManager->>JadxPluginLoader: "load()"
    JadxPluginLoader-->>JadxPluginManager: "List<JadxPlugin>"
    loop For each plugin instance
        JadxPluginManager->>PluginContext: "new PluginContext(...)"
    end
    JadxPluginManager->>JadxPluginManager: "resolve()"
    JadxDecompiler->>JadxPluginManager: "initResolved(JadxDecompiler)"
    loop For resolved plugin contexts
        JadxPluginManager->>PluginContext: "init()"
        PluginContext->>JadxPlugin: "init(JadxPluginContext)"
    end
```

**Sources:** [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-171]()

## GUI Plugin Context and Extensions (`jadx-gui-api`)

In `jadx-gui`, plugins interact with the user interface through `JadxGuiContext` and `JadxGuiContextExt`, implemented by `GuiPluginContext` [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java:47-60](). `GuiPluginsManager` coordinates global and project-scoped GUI plugins [jadx-gui/src/main/java/jadx/gui/plugins/GuiPluginsManager.java:38-57]().

### Extension Points and GUI Architecture

```mermaid
graph TB
    subgraph CodeSpace["jadx-gui Code Entities"]
        GuiPluginsManager["GuiPluginsManager.java"] --> CommonGuiPluginsContext["CommonGuiPluginsContext.java"]
        CommonGuiPluginsContext --> GuiPluginContext["GuiPluginContext.java"]
        GuiPluginContext --> JadxGuiContextExt["JadxGuiContextExt.java"]
        GuiPluginContext --> MainWindow["MainWindow.java"]
        PluginSettings["PluginSettings.java"] --> CollectPlugins["CollectPlugins.java"]
        PluginSettingsGroup["PluginSettingsGroup.java"] --> PluginSettings
    end

    subgraph Actions["UI Registration Actions"]
        GuiPluginContext --> |"addMenuAction"| Menu["Plugins Menu"]
        GuiPluginContext --> |"addPopupMenuAction"| Popup["Code Area Popup"]
        GuiPluginContext --> |"addTreePopupMenuEntry"| TreePopup["Tree Node Popup"]
        GuiPluginContext --> |"registerGlobalKeyBinding"| Shortcuts["ShortcutsController"]
    end
```

**Sources:** [jadx-gui/src/main/java/jadx/gui/plugins/GuiPluginsManager.java:38-113](), [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java:47-155](), [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettings.java:47-68](), [jadx-gui/src/main/java/jadx/gui/utils/plugins/CollectPlugins.java:22-63]()

## Plugin Options and Settings API

Plugins define configuration parameters by implementing `JadxPluginOptions` and registering them via `context.registerOptions()` [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java:68-73](). 
* `JadxPluginManager` verifies option descriptions and constraints during initialization [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-170]().
* `PluginSettings` [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettings.java:47-68]() and `PluginSettingsGroup` [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettingsGroup.java:47-79]() inspect options using `CollectPlugins` [jadx-gui/src/main/java/jadx/gui/utils/plugins/CollectPlugins.java:30-62]() to dynamically build UI form controls in the preferences window.

**Sources:** [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-170](), [jadx-gui/src/main/java/jadx/gui/plugins/context/GuiPluginContext.java:68-73](), [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettings.java:47-68](), [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/PluginSettingsGroup.java:47-79](), [jadx-gui/src/main/java/jadx/gui/utils/plugins/CollectPlugins.java:30-62]()

## Filesystem Access and Runtime Data

Plugins obtain sandboxed file system references via `IJadxFiles` exposed through `PluginContext` [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java]() and implemented by `TempFilesGetter`. This supplies isolated configuration (`getConfigDir()`), cache (`getCacheDir()`), and temporary working directories (`getTempDir()`).

**Sources:** [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java]()

---

# Page: Input Plugins

# Input Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.run/jadx-gui.run.xml](.run/jadx-gui.run.xml)
- [jadx-core/src/main/java/jadx/api/JadxArgsValidator.java](jadx-core/src/main/java/jadx/api/JadxArgsValidator.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/BasePluginOptionsBuilder.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/BasePluginOptionsBuilder.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/FillArrayData.java](jadx-core/src/main/java/jadx/core/dex/instructions/FillArrayData.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/java/JsrNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/java/JsrNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ProcessInstructionsVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ProcessInstructionsVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/ResolveJavaJSR.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/ResolveJavaJSR.java)
- [jadx-core/src/test/java/jadx/tests/integration/arrays/TestArrayFill4.java](jadx-core/src/test/java/jadx/tests/integration/arrays/TestArrayFill4.java)
- [jadx-core/src/test/java/jadx/tests/integration/arrays/TestNewArrayOfArrays.java](jadx-core/src/test/java/jadx/tests/integration/arrays/TestNewArrayOfArrays.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestIfCodeStyle.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestIfCodeStyle.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestInnerAssign3.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestInnerAssign3.java)
- [jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInstance3.java](jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInstance3.java)
- [jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaResugar.java](jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaResugar.java)
- [jadx-core/src/test/java/jadx/tests/integration/jbc/TestDup2x1.java](jadx-core/src/test/java/jadx/tests/integration/jbc/TestDup2x1.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestStringConcatJava11.java](jadx-core/src/test/java/jadx/tests/integration/others/TestStringConcatJava11.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver22.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver22.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver23.java](jadx-core/src/test/java/jadx/tests/integration/types/TestTypeResolver23.java)
- [jadx-core/src/test/raung/java8/TestLambdaInstance3.raung](jadx-core/src/test/raung/java8/TestLambdaInstance3.raung)
- [jadx-core/src/test/resources/test-samples/hello.dex](jadx-core/src/test/resources/test-samples/hello.dex)
- [jadx-core/src/test/smali/conditions/TestInnerAssign3.smali](jadx-core/src/test/smali/conditions/TestInnerAssign3.smali)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputPlugin.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputPlugin.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexLoadResult.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexLoadResult.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexReader.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexReader.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/insns/DexInsnFormat.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/insns/DexInsnFormat.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexConsts.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexConsts.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexHeaderV41.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexHeaderV41.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DataReader.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DataReader.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DexCheckSum.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DexCheckSum.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/IDexData.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/IDexData.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/SimpleDexData.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/SimpleDexData.java)
- [jadx-plugins/jadx-dex-input/src/test/java/jadx/plugins/input/dex/DexInputPluginTest.java](jadx-plugins/jadx-dex-input/src/test/java/jadx/plugins/input/dex/DexInputPluginTest.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/D8Converter.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/D8Converter.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputLoader.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputLoader.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputPlugin.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaInputPlugin.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaLoadResult.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/JavaLoadResult.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/ConstPoolReader.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/ConstPoolReader.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/JavaClassData.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/JavaClassData.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/JavaMethodRef.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/JavaMethodRef.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/code/JavaInsnsRegister.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/code/JavaInsnsRegister.java)
- [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/utils/ModifiedUTF8Decoder.java](jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/utils/ModifiedUTF8Decoder.java)
- [jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/CustomLoadTest.java](jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/CustomLoadTest.java)
- [jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/utils/ModifiedUTF8DecoderTest.java](jadx-plugins/jadx-java-input/src/test/java/jadx/plugins/input/java/utils/ModifiedUTF8DecoderTest.java)
- [jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld$HelloInner.class](jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld$HelloInner.class)
- [jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld.class](jadx-plugins/jadx-java-input/src/test/resources/samples/HelloWorld.class)
- [jadx-plugins/jadx-raung-input/src/main/java/jadx/plugins/input/raung/RaungInputPlugin.java](jadx-plugins/jadx-raung-input/src/main/java/jadx/plugins/input/raung/RaungInputPlugin.java)
- [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java](jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java)
- [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliInputOptions.java](jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliInputOptions.java)
- [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliInputPlugin.java](jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliInputPlugin.java)
- [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliUtils.java](jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliUtils.java)
- [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java](jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java)
- [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkInputPlugin.java](jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkInputPlugin.java)
- [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkLoader.java](jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkLoader.java)

</details>



**Purpose and Scope**: Input plugins enable JADX to load and parse different bytecode and source formats (DEX, Java bytecode, Smali, Raung, AAB, XAPK, APKM, APKS, java-convert) into the internal `ClassNode` representation used by the decompilation pipeline. This document details the input plugin architecture, available format-specific plugins, the `jadx-input-api`, and the class loading lifecycle.

For information about processing plugins that transform code after loading, see [6.3 Processing Plugins](). For the overall plugin system architecture, see [6.1 Plugin Architecture and Interfaces]().

---

## Architecture Overview

Input plugins act as format adapters converting diverse binary and text containers into JADX's internal structures. The orchestration is managed by `JadxPluginManager`, which discovers available plugins and invokes their `JadxCodeInput.loadFiles()` methods to obtain `ICodeLoader` instances.

The following diagram illustrates how file inputs map to code loader classes and core nodes, bridging natural language input descriptions to exact code entities:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space: File Input"]
        InputFiles["Input Files<br/>(APK/DEX/JAR/CLASS/AAB/XAPK)"]
    end

    subgraph CodeEntitySpace1["Plugin Orchestration"]
        PluginMgr["JadxPluginManager"]
        CodeInput["JadxCodeInput<br/>(e.g. DexInputPlugin, JavaInputPlugin)"]
        Loader["ICodeLoader<br/>(e.g. DexLoadResult, JavaLoadResult)"]
        FileLoader["DexFileLoader / JavaInputLoader"]
    end

    subgraph CodeEntitySpace2["IR and Registry"]
        ClassData["IClassData / ClassReader"]
        ClassNode["jadx.core.dex.nodes.ClassNode"]
        RootNode["jadx.core.dex.nodes.RootNode"]
    end

    InputFiles -->|"passes paths"| PluginMgr
    PluginMgr -->|"invokes loadFiles()"| CodeInput
    CodeInput -->|"returns"| Loader
    Loader -->|"collects via"| FileLoader
    FileLoader -->|"yields entries"| ClassData
    ClassData -->|"constructs"| ClassNode
    ClassNode -->|"registers into"| RootNode
```

Sources: [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:48-56](), [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java:31-44]()

---

## Core Plugin Interfaces (`jadx-input-api`)

Input plugins implement interfaces defined in the core API packages, separating plugin lifecycle management, file loading, and bytecode reading.

```mermaid
classDiagram
    class JadxPlugin {
        <<interface>>
        +getPluginInfo() JadxPluginInfo
        +init(JadxPluginContext)
    }
    
    class JadxCodeInput {
        <<interface>>
        +loadFiles(List~Path~) ICodeLoader
    }
    
    class ICodeLoader {
        <<interface>>
        +visitClasses(Consumer~IClassData~)
        +isEmpty() boolean
        +close()
    }
    
    class CustomResourcesLoader {
        <<interface>>
        +load(ResourcesLoader, List~ResourceFile~, File) boolean
    }
    
    JadxPlugin <|-- JadxCodeInput
    JadxCodeInput ..> ICodeLoader : returns
    JadxPlugin <|-- CustomResourcesLoader
```

Sources: [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java:21-44]()

---

## Available Input Plugins

JADX provides several built-in input modules configured via the root project structure. Each plugin handles a specific class of files:

| Plugin Module | Supported Formats | Key Components | Purpose |
|---------------|-------------------|----------------|---------|
| **jadx-dex-input** | `.dex`, `.apk`, `.zip` | `DexFileLoader`, `DexReader`, `DexLoadResult` | Primary Android DEX bytecode loader |
| **jadx-java-input** | `.class`, `.jar` | `JavaInputLoader`, `JavaClassReader`, `ConstPoolReader` | Java bytecode loading via ASM-style parsing |
| **jadx-java-convert** | `.jar`, `.class`, `.aar` | `JavaConvertLoader`, `D8Converter`, `DxConverter` | Converts Java bytecode into DEX via D8/DX |
| **jadx-smali-input** | `.smali` | `SmaliConvert`, `SmaliUtils` | Assembles Smali text files into DEX in memory |
| **jadx-xapk-input** | `.xapk` | `XApkLoader`, `XApkCustomInput` | Unpacks XAPK bundles into split APKs and resources |
| **jadx-raung-input** | `.raung` | `RaungInputPlugin` | Alternative DEX assembly format |
| **jadx-aab-input** | `.aab` | `AabInputPlugin` | Android App Bundle format container |
| **jadx-apkm-input** | `.apkm` | `ApkmInputPlugin` | APKMirror bundle format |
| **jadx-apks-input** | `.apks` | `ApksInputPlugin` | Split APKs deployment bundle format |

Sources: [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:30-56](), [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java:38-44](), [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java:28-39](), [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkLoader.java:42-76]()

### DEX Input Plugin (`jadx-dex-input`)
`DexFileLoader` scans input paths, detects DEX magic bytes, and extracts `classes.dex` or container formats [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:48-93]().
- **DEX v41 Containers**: Supports newer DEX container files containing multiple sub-DEX structures via `DexHeaderV41.readSubDexOffsets()` [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:103-109]().
- **Checksum Validation**: Verifies Adler32 headers when enabled using `DexCheckSum.verify()` [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DexCheckSum.java:9-25]().

Sources: [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:30-155](), [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/utils/DexCheckSum.java:9-25]()

### Java Convert Plugin (`jadx-java-convert`)
Bridges Java class files and JARs into the DEX-based decompilation engine by compiling them on-the-fly.
- **Processing Modes**: Dispatches conversion to either `D8Converter` or `DxConverter` depending on configuration options (`JavaConvertOptions.Mode`) [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java:187-215]().
- **Repackaging**: Handles Spring Boot nested JARs and excludes module files (`module-info.class`) via `repackAndConvertJar()` [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java:117-175]().

Sources: [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertLoader.java:25-185]()

### Smali Input Plugin (`jadx-smali-input`)
Compiles `.smali` files into in-memory DEX representations.
- **Parallel Assembly**: `SmaliConvert.compile()` uses an `ExecutorService` thread pool to assemble files concurrently when multiple inputs are present [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java:42-73]().
- **Data Encapsulation**: Produces `SimpleDexData` objects containing raw DEX byte arrays [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java:75-83]().

Sources: [jadx-plugins/jadx-smali-input/src/main/java/jadx/plugins/input/smali/SmaliConvert.java:23-95]()

### XAPK / Bundle Input Plugins (`jadx-xapk-input`)
Unpacks complex app distribution formats into constituent APK files and resources.
- **Manifest Parsing**: `XApkLoader` reads `manifest.json` using `GsonUtils` to identify split APK declarations [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkLoader.java:57-65]().
- **Code Delegation**: `XApkCustomInput.loadFiles()` delegates the extracted split APK paths to `DexInputPlugin` [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java:31-44]().
- **Resource Integration**: Implements `CustomResourcesLoader` to register non-code assets and split APK manifests into the main resource loading subsystem [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java:47-70]().

Sources: [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkLoader.java:32-129](), [jadx-plugins/jadx-xapk-input/src/main/java/jadx/plugins/input/xapk/XApkCustomInput.java:21-75]()

---

## Loading Pipeline into `ClassNode` Structures

The transformation of raw files into the internal IR (`ClassNode`) follows a structured pipeline managed by `JadxDecompiler` and individual code readers.

Diagram: Loading Pipeline Data Flow
```mermaid
flowchart LR
    File["java.io.File / Path"]
    Loader["DexFileLoader / JavaInputLoader"]
    Reader["DexReader / JavaClassReader"]
    ConstPool["ConstPoolReader"]
    CNode["ClassNode"]

    File -->|"collectDexFiles()"| Loader
    Loader -->|"instantiates"| Reader
    Reader -->|"reads pool via"| ConstPool
    Reader -->|"visitClasses()"| CNode
```

Sources: [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexFileLoader.java:48-56](), [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/ConstPoolReader.java:27-38]()

### Sequence of Loading Steps
1. **Validation**: `JadxArgsValidator.checkInputFiles()` verifies that input paths exist or custom code loaders are registered [jadx-core/src/main/java/jadx/api/JadxArgsValidator.java:26-34]().
2. **Discovery**: `JadxPluginManager` iterates over registered input plugins and queries `loadFiles(List<Path>)`.
3. **Parsing**: Loaders parse file headers, constant pools (`ConstPoolReader`), and method bodies into format-agnostic `IClassData` abstractions.
4. **IR Construction**: The core decompiler consumes `IClassData` via `ICodeLoader.visitClasses()`, instantiating `ClassNode` objects and registering them in `RootNode`.

Sources: [jadx-core/src/main/java/jadx/api/JadxArgsValidator.java:26-34](), [jadx-plugins/jadx-java-input/src/main/java/jadx/plugins/input/java/data/ConstPoolReader.java:27-38]()

---

# Page: Processing Plugins

# Processing Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java](jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java)
- [jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java](jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java)
- [jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java](jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugChecksPass.java](jadx-core/src/main/java/jadx/core/utils/DebugChecksPass.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/mappings/JInputMapping.java](jadx-gui/src/main/java/jadx/gui/plugins/mappings/JInputMapping.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/mappings/RenameMappingsGui.java](jadx-gui/src/main/java/jadx/gui/plugins/mappings/RenameMappingsGui.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmClassWrapper.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmClassWrapper.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmExt.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmExt.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataExt.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataExt.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataUtils.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataUtils.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinUtils.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinUtils.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/LogExt.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/LogExt.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/ToStringParser.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/ToStringParser.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestJavaParser.kt](jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestJavaParser.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt](jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/test/resources/samples/MainKt.class](jadx-plugins/jadx-kotlin-metadata/src/test/resources/samples/MainKt.class)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsData.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsData.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsPlugin.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsPlugin.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/ApplyMappingsPass.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/ApplyMappingsPass.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/CodeMappingsPass.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/CodeMappingsPass.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/LoadMappingsPass.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/load/LoadMappingsPass.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/save/MappingExporter.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/save/MappingExporter.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/DalvikToJavaBytecodeUtils.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/DalvikToJavaBytecodeUtils.java)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/VariablesUtils.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/VariablesUtils.java)

</details>



Processing plugins extend JADX's decompilation capabilities by injecting custom transformation passes into the visitor pipeline. These plugins operate on the intermediate representation (IR) after classes have been loaded but during or after the decompilation process. Processing plugins differ from input plugins (see [Input Plugins](6.2)) which handle file loading, and from plugin management tools (see [Plugin Tools](6.4)) which handle installation and updates.

This document covers the architecture of processing plugins, how they integrate with the core visitor pipeline via `JadxPluginContext`, the available pass interfaces (`JadxPreparePass` and `JadxDecompilePass`), and concrete implementations such as the Kotlin Metadata and Rename Mappings plugins.

Sources: [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt:9-28](), [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsPlugin.java:1-30]()

---

## Processing Plugin Architecture and Pass Injection

Processing plugins implement the `JadxPlugin` interface and register custom passes and options via the `JadxPluginContext` interface during initialization [jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java:21-30](). Unlike input plugins that supply raw bytecode loaders, processing plugins modify the decompilation pipeline by injecting custom visitor passes that transform the intermediate representation during analysis.

### Processing Plugin Integration Flow

The following diagram illustrates how a plugin like `KotlinMetadataPlugin` registers its options and passes into the core engine via `JadxPluginContext`, bridging plugin registration concepts to core code entities.

```mermaid
graph TB
    subgraph "Plugin Registration Space (Natural Language Space)"
        KMP["KotlinMetadataPlugin"]
        KMO["KotlinMetadataOptions"]
        KMPContext["JadxPluginContext"]
    end

    subgraph "Code Entity Space"
        KMPP["KotlinMetadataPreparePass"]
        KMDP["KotlinMetadataDecompilePass"]
        JDP["JadxDecompilePass"]
        JPP["JadxPreparePass"]
    end

    subgraph "JADX Core Pipeline"
        RootNode["RootNode"]
        PreDecompile["preDecompilePasses"]
        ProcessClass["ProcessClass.passes"]
    end

    KMP -->|"init(context)"| KMPContext
    KMPContext -->|"registerOptions"| KMO
    KMPContext -->|"addPass"| KMPP
    KMPContext -->|"addPass"| KMDP

    KMPP -->|"implements"| JPP
    KMDP -->|"implements"| JDP

    JPP -->|"merged into"| PreDecompile
    JDP -->|"merged into"| ProcessClass
    RootNode -->|"orchestrates"| PreDecompile
    RootNode -->|"orchestrates"| ProcessClass
```

Sources: [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt:15-23](), [jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java:14-21](), [jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java:21-30]()

---

## Pass Types and Interfaces

Processing plugins provide passes that implement specific interfaces based on when they execute in the decompilation pipeline. JADX defines primary pass types that are wrapped into the internal visitor system via adapter classes.

### Primary Pass Interfaces

| Interface | Execution Stage | Purpose |
|-----------|----------------|---------|
| `JadxPreparePass` | Pre-decompile | Global analysis before main decompilation (e.g., loading metadata or class aliases). |
| `JadxDecompilePass` | Decompile stage | Main transformation during class and method decompilation (e.g., renaming arguments, fields, and companion objects). |

### Wrapper Mechanism

To integrate with the core `AbstractVisitor` system, plugin-facing passes are wrapped. For instance, `DecompilePassWrapper` wraps a `JadxDecompilePass` and exposes it as an internal visitor [jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java:14-21]().

**Pass Execution Logic**
The wrapper delegates `init`, `visit(ClassNode)`, and `visit(MethodNode)` calls to the underlying plugin pass implementation, catching any exceptions or stack overflow errors and recording them as errors on the target `ClassNode` or `MethodNode` [jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java:29-54]().

Sources: [jadx-core/src/main/java/jadx/api/impl/passes/DecompilePassWrapper.java:1-60](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt:17-24]()

---

## Kotlin Metadata Plugin Example

The `KotlinMetadataPlugin` is a primary example of a processing plugin. It parses the `kotlin.Metadata` binary annotation stored on compiled Kotlin classes to restore original parameter names, companion object structures, data class flags, property getters, and Kotlin source debug extensions.

### Data Flow: Metadata to Rename

This diagram shows how the plugin extracts metadata structures from IR annotations and applies transformations to code nodes, bridging natural language annotation elements to code transformation methods.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Anno["kotlin.Metadata Annotation"]
        K_Param["k (Kind)"]
        D1_Param["d1 (Data1)"]
        D2_Param["d2 (Data2)"]
    end

    subgraph "Code Entity Space"
        KM_Ext["KotlinMetadataExt.getMetadata()"]
        KM_Wrap["KmClassWrapper"]
        KMDP_Visit["KotlinMetadataDecompilePass.visit(ClassNode)"]
    end

    subgraph "Transformation Targets"
        MethodArgs["renameMethodArgs()"]
        Fields["renameFields()"]
        Companion["renameCompanion()"]
        DataClass["fixDataClass()"]
    end

    Anno --> KM_Ext
    KM_Ext -->|"Metadata Object"| KM_Wrap
    KM_Wrap --> KMDP_Visit
    KMDP_Visit --> MethodArgs
    KMDP_Visit --> Fields
    KMDP_Visit --> Companion
    KMDP_Visit --> DataClass
```

Sources: [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataExt.kt:1-68](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt:30-42](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmClassWrapper.kt:9-36]()

### Key Implementation Details
- **Extraction**: The plugin inspects annotations matching `kotlin.Metadata` on a `ClassNode`, parsing integer and string array parameters (`k`, `mv`, `d1`, `d2`) via helper extensions in `KotlinMetadataExt.kt` [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataExt.kt:13-35]().
- **Transformation**: `KotlinMetadataDecompilePass` invokes specific utility functions to rename method arguments, fields, companion objects, and fix data class flags [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt:33-41]().
- **Renaming Reason**: When renames are applied, `RenameReasonAttr` is attached to the modified nodes with descriptive strings such as `"from kotlin metadata"` or `"from getter"` [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt:134-138]().

Sources: [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KotlinMetadataExt.kt:1-68](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt:30-42](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/utils/KmClassWrapper.kt:9-36]()

---

## Rename Mappings Plugin

The `Rename Mappings` plugin enables loading and exporting external symbol mapping files (such as Proguard, Tiny, and Enigma formats) to persist class, method, field, and local variable renames across sessions.

### Mapping Export and Transformation

`MappingExporter` reads user renames and comments from JADX's `JadxCodeData` and writes them out into standard mapping formats using FabricMC's `mapping-io` library.

```mermaid
graph TD
    subgraph "GUI Interface"
        RMG["RenameMappingsGui"]
        MA["addMenuActions()"]
    end

    subgraph "Code Entity Space"
        ME["MappingExporter.exportMappings()"]
        CD["JadxCodeData"]
        MT["MemoryMappingTree"]
    end

    subgraph "Target Formats (Natural Language Space)"
        PG["Proguard File"]
        TNY["Tiny v2"]
        EN["Enigma"]
    end

    MA -->|"Triggers Save"| ME
    CD -->|"Input Renames"| ME
    ME -->|"Builds"| MT
    MT -->|"Writes to"| PG
    MT -->|"Writes to"| TNY
    MT -->|"Writes to"| EN
```

Sources: [jadx-gui/src/main/java/jadx/gui/plugins/mappings/RenameMappingsGui.java:56-89](), [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/save/MappingExporter.java:57-111](), [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/DalvikToJavaBytecodeUtils.java:19-78]()

### Implementation Highlights
- **GUI Integration**: `RenameMappingsGui` registers menu items under the main window to open, save, and close mapping files, and hooks into project load and rename listeners [jadx-gui/src/main/java/jadx/gui/plugins/mappings/RenameMappingsGui.java:56-89]().
- **Variable and LVT Indexing**: `DalvikToJavaBytecodeUtils` calculates local variable table (LVT) and local variable (LV) register indices from Dalvik bytecode SSA variables for precise variable mapping [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/DalvikToJavaBytecodeUtils.java:19-78]().
- **Export Logic**: `MappingExporter` traverses `ClassNode`, `FieldNode`, and `MethodNode` items in the `RootNode`, matches them against user renames in `JadxCodeData`, and populates a `MemoryMappingTree` [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/save/MappingExporter.java:57-111]().

Sources: [jadx-gui/src/main/java/jadx/gui/plugins/mappings/RenameMappingsGui.java:43-89](), [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/save/MappingExporter.java:57-130](), [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/utils/DalvikToJavaBytecodeUtils.java:1-151]()

---

## Plugin Configuration and Options

Processing plugins define options by extending `BasePluginOptionsBuilder` and registering boolean, string, or enum configurations with the plugin context. For example, `KotlinMetadataOptions` exposes flags controlling specific transformations:

- `kotlin-metadata.class-alias` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:7-27]()
- `kotlin-metadata.method-args` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:9-32]()
- `kotlin-metadata.fields` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:11-37]()
- `kotlin-metadata.companion` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:13-42]()
- `kotlin-metadata.data-class` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:15-47]()
- `kotlin-metadata.to-string` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:17-52]()
- `kotlin-metadata.getters` (default: `true`) [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:19-57]()

These option states determine whether preparation or decompilation passes are instantiated and added to the `JadxPluginContext` during plugin initialization [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt:15-23]().

Sources: [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt:6-72](), [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt:15-23]()

---

# Page: Plugin Tools and External Plugin Management

# Plugin Tools and External Plugin Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java](jadx-cli/src/main/java/jadx/cli/JadxCLICommands.java)
- [jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java](jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java)
- [jadx-cli/src/main/java/jadx/cli/commands/ICommand.java](jadx-cli/src/main/java/jadx/cli/commands/ICommand.java)
- [jadx-cli/src/test/java/jadx/plugins/tools/utils/PluginUtilsTest.java](jadx-cli/src/test/java/jadx/plugins/tools/utils/PluginUtilsTest.java)
- [jadx-core/src/main/java/jadx/api/plugins/JadxPluginInfo.java](jadx-core/src/main/java/jadx/api/plugins/JadxPluginInfo.java)
- [jadx-core/src/main/java/jadx/api/plugins/JadxPluginInfoBuilder.java](jadx-core/src/main/java/jadx/api/plugins/JadxPluginInfoBuilder.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportData.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportData.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportNode.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportNode.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportPanel.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportPanel.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/AvailablePluginNode.java](jadx-gui/src/main/java/jadx/gui/settings/ui/plugins/AvailablePluginNode.java)
- [jadx-gui/src/main/java/jadx/gui/update/JadxUpdate.kt](jadx-gui/src/main/java/jadx/gui/update/JadxUpdate.kt)
- [jadx-gui/src/main/resources/icons/ui/quark.svg](jadx-gui/src/main/resources/icons/ui/quark.svg)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxInstalledPlugins.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxInstalledPlugins.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListCache.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListCache.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListEntry.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginListEntry.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginMetadata.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginMetadata.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/IJadxPluginResolver.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/IJadxPluginResolver.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/ResolversRegistry.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/ResolversRegistry.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/file/LocalFileResolver.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/file/LocalFileResolver.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubTools.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/LocationInfo.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/LocationInfo.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginUtils.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginUtils.java)
- [jadx-plugins-tools/src/test/java/jadx/plugins/tools/resolvers/github/GithubToolsTest.java](jadx-plugins-tools/src/test/java/jadx/plugins/tools/resolvers/github/GithubToolsTest.java)
- [jadx-plugins-tools/src/test/resources/github/plugins-list-good.json](jadx-plugins-tools/src/test/resources/github/plugins-list-good.json)

</details>



The plugin management system in JADX provides the infrastructure for discovering, installing, updating, and removing external plugins. It bridges the gap between the core decompiler and external artifacts (JARs or ZIPs) hosted on GitHub or local filesystems, while also powering advanced code analysis and third-party security integrations like Quark.

## JadxPluginsTools Orchestrator

`JadxPluginsTools` is the central singleton orchestrator for managing the lifecycle of external plugins. It handles the high-level logic for installation, updates, and uninstallation by coordinating between resolvers and the local plugin registry `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:47-57]()`.

### Key Responsibilities
- **Installation**: Resolves a `locationId` (e.g., `github:owner/repo`) to a physical artifact, verifies compatibility with the current JADX version using `VerifyRequiredVersion`, and saves it to local storage `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:59-100]()`.
- **Update Management**: Iterates through installed plugins and uses the original resolvers to check for newer compatible versions via `updateAll()` and `update(String pluginId)` `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:119-162]()`.
- **Registry Maintenance**: Manages the `plugins.json` file which tracks installed plugin metadata, including IDs, versions, and local paths `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:146-177]()`.

### Implementation Details
The tool uses `VerifyRequiredVersion` to ensure that a plugin's `requiredJadxVersion` matches the running JADX instance before allowing installation `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:82-91]()`.

Title: Plugin Management Data Flow
```mermaid
graph TD
    subgraph "CLI/GUI Layer"
        CMD["CommandPlugins"]
        PSET["PluginSettings"]
    end

    subgraph "Tools Layer"
        JPT["JadxPluginsTools.getInstance()"]
        JPL["JadxPluginsList.getInstance()"]
        EPL["JadxExternalPluginsLoader"]
    end

    subgraph "Resolution Layer"
        RR["ResolversRegistry.getResolver()"]
        GR["GithubReleaseResolver.resolve()"]
        LR["LocalFileResolver.resolve()"]
    end

    CMD -->|"install()"| JPT
    PSET -->|"update()"| JPT
    JPT -->|"getResolver()"| RR
    RR --> GR
    RR --> LR
    JPT -->|"loadPluginsJson()"| PJ["plugins.json"]
    EPL -->|"loadInstalledPlugins()"| IDIR["installed/ directory"]
    JPL -->|"get()"| GHP["jadx-plugins-list (GitHub)"]
```
Sources: `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsTools.java:47-57]`, `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-69]`, `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:33-47]()`.

---

## Plugin Resolvers

Resolvers implement the `IJadxPluginResolver` interface to translate a `locationId` into `JadxPluginMetadata`.

### GitHub Release Resolver
The `GithubReleaseResolver` handles `locationId` strings starting with `github:`. It parses the owner, project, and optional version or artifact prefix `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java:67-91]()`.
- **Asset Discovery**: It searches for `.jar` or `.zip` files in GitHub Releases that match the project name and version `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java:93-116]()`.
- **Version Filtering**: It can fetch multiple releases to find one compatible with the current JADX version `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java:32-41]()`.

### Local File Resolver
The `LocalFileResolver` handles `file:` prefixed IDs. It allows installing plugins directly from a local JAR or ZIP file. It does not support updates as there is no remote source to poll `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/file/LocalFileResolver.java:12-58]`.

Sources: `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/github/GithubReleaseResolver.java:17-48]`, `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/resolvers/file/LocalFileResolver.java:12-58]()`.

---

## Plugin Discovery and Marketplace

`JadxPluginsList` manages the marketplace feature. It fetches a curated list of plugins from the `jadx-decompiler/jadx-plugins-list` repository on GitHub `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:108-117]()`.

- **Caching**: To improve performance and work offline, it caches the fetched list in `PLUGINS_LIST_CACHE` (usually `plugins-list.json`) `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:87-106]()`.
- **Update Logic**: When `get()` is called, it first provides cached data, then fetches the latest release info from GitHub in the background to update the cache if a new version is available `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:62-79]()`.

Sources: `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxPluginsList.java:33-47]()`.

---

## External Plugin Loading

The `JadxExternalPluginsLoader` is responsible for physically loading plugin classes into the JVM using `URLClassLoader`.

### Loading Process
1. **Scanning**: It scans paths provided by `JadxPluginsTools.getInstance().getEnabledPluginPaths()` for JAR files `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java:116-121]()`.
2. **Class Isolation**: Each plugin JAR is loaded into its own `URLClassLoader` with a name prefix `JADX_PLUGIN_CLASSLOADER_PREFIX` (`jadx-plugin:`) to prevent class conflicts `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java:27-153]()`.
3. **Service Discovery**: It uses `java.util.ServiceLoader` to find implementations of the `JadxPlugin` interface within the loaded JARs `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java:100-114]()`.

Title: External Plugin Loading Sequence
```mermaid
sequenceDiagram
    participant JPT as "JadxPluginsTools"
    participant EPL as "JadxExternalPluginsLoader"
    participant UCL as "URLClassLoader"
    participant SL as "ServiceLoader"

    JPT->>EPL: "load()"
    EPL->>JPT: "getEnabledPluginPaths()"
    loop "For each Path"
        EPL->>UCL: "new URLClassLoader(clsLoaderName, urls, thisClassLoader())"
        EPL->>SL: "ServiceLoader.load(JadxPlugin.class, pluginClsLoader)"
        SL-->>EPL: "Stream<Provider<JadxPlugin>>"
    end
    EPL-->>JPT: "List<JadxPlugin>"
```
Sources: `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/JadxExternalPluginsLoader.java:27-181]()`.

---

## Plugin Registry (plugins.json)

The `plugins.json` file (represented by the `JadxInstalledPlugins` class) acts as the source of truth for the plugin system's state. It contains a list of `JadxPluginMetadata` objects.

| Field | Description |
| --- | --- |
| `pluginId` | Unique identifier for the plugin (e.g., `dex-input`) |
| `version` | The currently installed version string |
| `locationId` | The source string used for updates (e.g., `github:owner/repo`) |
| `path` | Local filesystem path to the plugin JAR |
| `disabled` | Boolean flag to prevent the plugin from loading without uninstalling it |

Sources: `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxPluginMetadata.java:8-140]`, `[jadx-plugins-tools/src/main/java/jadx/plugins/tools/data/JadxInstalledPlugins.java]()`.

---

## CLI Integration

The `CommandPlugins` class implements the `plugins` subcommand in the JADX CLI, exposing `JadxPluginsTools` functionality `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-69]()`.

- **`--install <locationId>`**: Triggers `JadxPluginsTools.install()` `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:82-88]()`.
- **`--list`**: Displays metadata for all plugins in the registry `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:107-110]()`.
- **`--update`**: Runs the bulk update process and reports changes `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:95-105]()`.
- **`--available`**: Fetches and prints the marketplace list via `JadxPluginsList` `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:119-127]()`.

Sources: `[jadx-cli/src/main/java/jadx/cli/commands/CommandPlugins.java:23-145]()`.

---

## Call Graph and Usage Analysis (jadx-analysis)

The core analysis capabilities are extended by visitors that collect cross-reference (XREF) and usage data, heavily utilized by GUI features like Call Graphs.

### UsageInfoVisitor
`UsageInfoVisitor` is a pipeline visitor that scans classes and methods to build a dependency map `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:41-50]()`.
- **Instruction Scanning**: It visits every instruction in a method using `ICodeReader.visitInstructions` to identify `TYPE_REF`, `FIELD_REF`, and `METHOD_REF` opcodes `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:123-142]()`.
- **Resolution**: References are resolved to `MethodNode` or `FieldNode` entities to build the usage graph `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:151-174]()`.

### UsageInfo Data Structure
The `UsageInfo` class stores the resulting relationships `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java:29-42]()`:
- `mthUsage`: Maps a method to the set of methods that call it.
- `mthUses`: Maps a method to the set of methods it calls.
- `clsDeps`: Tracks class-level dependencies for generating inheritance or dependency graphs.

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:41-174]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java:29-58]()`.

---

## Quark Security Integration

JADX integrates with Quark (an open-source Android malware analysis scoring system) via specialized GUI components that parse and display external analysis reports.

### Key Components
- **`QuarkReportNode`**: Represents the Quark analysis report within the JADX GUI tree model (`JNode`). It reads report files from disk and handles parsing errors gracefully by generating HTML error content `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportNode.java:25-91]()`.
- **`QuarkReportData`**: Data transfer object model mapping the JSON structure produced by Quark, including crime descriptions, confidence ratings, threat levels, and native API invoke places `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportData.java:12-81]()`.
- **`QuarkReportPanel`**: A `ContentPanel` UI extension that renders the report summary header and an interactive `JTree` displaying potential malicious activities (`Crime` entries). Clicking on specific method nodes jumps directly to the decompiled code location `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportPanel.java:50-146]()`.

Sources: `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportNode.java:25-91]`, `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportData.java:12-81]`, `[jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkReportPanel.java:50-146]()`.

---

# Page: Android Resource Processing

# Android Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



The Android Resource Processing subsystem in JADX handles the conversion of Android's binary resource formats into human-readable representations. This system processes three primary resource types:

1.  **Binary XML files** — `AndroidManifest.xml` and other compiled XML layouts.
2.  **Resource tables** — `resources.arsc` (binary) or `resources.pb` (protobuf) containing resource definitions and values.
3.  **Other resources** — Images (including 9-patch decoding), fonts, native libraries, and raw files.

The resource processing system operates in parallel with code decompilation. While the decompilation pipeline processes DEX bytecode, resource processors decode binary formats into XML and other readable formats. 

This page provides a high-level overview. For detailed implementation details, see:
*   [Binary XML Parsing](#7.1) — Document `BinaryXMLParser`, `ParserStream` for binary I/O, `BinaryXMLStrings` string pools, `CommonBinaryParser`, and the chunk-based parsing process.
*   [Resource Value Decoding](#7.2) — Explain `ValuesParser`, `ResXmlGen`, `ManifestAttributes` and `attrs.xml` resources for Android-specific attribute interpretation and type-specific decoding logic.
*   [Resource Storage and Integration](#7.3) — Document `ResourcesLoader`, `ResourceFile`/`ResourceType`, `ResourceStorage`, `ResourcesSaver`, `AndroidManifestParser`/`ApplicationParams`, `R` class synthesis and resource name resolution.

## System Architecture

The following diagram illustrates the relationship between input loading, specialized parsers, and the final generation of readable resources, mapping architectural concepts directly to code entities.

**High-Level Component Overview**

```mermaid
graph TB
    subgraph "Input Loading"
        ResourcesLoader["ResourcesLoader"]
        InputFiles["APK/AAB Files"]
    end
    
    subgraph "Binary XML Processing"
        BinaryXMLParser["BinaryXMLParser"]
        BinaryXMLStrings["BinaryXMLStrings"]
    end
    
    subgraph "Resource Table Processing"
        ResTableBinaryParser["ResTableBinaryParser"]
        ResourceStorage["ResourceStorage"]
        ValuesParser["ValuesParser"]
    end
    
    subgraph "Resource Generation"
        ResXmlGen["ResXmlGen"]
    end
    
    subgraph "Data Containers"
        ResContainer["ResContainer"]
    end
    
    InputFiles --> ResourcesLoader
    ResourcesLoader --> BinaryXMLParser
    ResourcesLoader --> ResTableBinaryParser
    
    BinaryXMLParser --> BinaryXMLStrings
    BinaryXMLParser --> ResContainer
    
    ResTableBinaryParser --> ResourceStorage
    ResourceStorage --> ValuesParser
    ValuesParser --> ResXmlGen
    ResXmlGen --> ResContainer
    
    style BinaryXMLParser fill:none
    style ResTableBinaryParser fill:none
    style ResXmlGen fill:none
```

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:26-82]()
* [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:13-53]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:24-52]()

## Resource Table Processing

The resource table (`resources.arsc`) contains the mapping of resource IDs to values across different configurations (locale, screen density, etc.).

1.  **Parsing**: `ResTableBinaryParser` reads the binary table structure, including package chunks, type specs, and entry configs, utilizing `ParserStream` to handle little-endian binary I/O [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:37-52]().
2.  **Storage**: Parsed entries are stored as `ResourceEntry` objects and managed by `ResourceStorage`, which organizes resources by their full name and provides ID resolution.
3.  **Value Decoding**: `ValuesParser` converts raw data types defined in `ParserConstants` into human-readable strings.
4.  **Integration**: The `ResXmlGen` class uses the decoded values and storage to generate the final `values.xml` and related files.

For details, see [Resource Value Decoding](#7.2) and [Resource Storage and Integration](#7.3).

**Resource Entry Data Flow**

```mermaid
graph LR
    ResTableBinaryParser["ResTableBinaryParser"] -- "creates" --> RE["ResourceEntry"]
    RE -- "stores ID/Name" --> RS["ResourceStorage"]
    RS -- "getResourcesNames()" --> VP["ValuesParser"]
    VP -- "decodeValue()" --> FinalXML["Readable XML Value"]
    
    style ResTableBinaryParser fill:none
    style RE fill:none
    style RS fill:none
    style VP fill:none
```

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:37-52]()
* [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-25]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:208-223]()

## Binary XML Parsing

Android compiles XML files into a chunk-based binary format. `BinaryXMLParser` reverses this by iterating through chunks and reconstructing the XML tree, backed by `BinaryXMLStrings` for string pool resolution and `CommonBinaryParser` for shared chunk reading logic. It also coordinates with `ParserStream` for byte-level parsing operations [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:32-52]() and uses `ManifestAttributes` [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:174-206]() for attribute mapping.

For details, see [Binary XML Parsing](#7.1).

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:64-136]()
* [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:13-53]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:32-52]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:174-206]()

## Loading and Saving

The resource subsystem handles file I/O, resource file identification, and persistence through loaders and savers:
* **ResourcesLoader**: Identifies file types and extracts container files.
* **ResourcesSaver**: Writes `ResContainer` data to disk securely, leveraging utility methods from `FileUtils` [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:120-164]().

For details, see [Resource Storage and Integration](#7.3).

Sources:
* [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:120-164]()

---

# Page: Binary XML Parsing

# Binary XML Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/IResTableParser.java](jadx-core/src/main/java/jadx/core/xmlgen/IResTableParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResNameUtils.java](jadx-core/src/main/java/jadx/core/xmlgen/ResNameUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParserProvider.java](jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParserProvider.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java](jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java)
- [jadx-core/src/test/java/jadx/api/JadxArgsValidatorOutDirsTest.java](jadx-core/src/test/java/jadx/api/JadxArgsValidatorOutDirsTest.java)
- [jadx-core/src/test/java/jadx/api/JadxDecompilerTest.java](jadx-core/src/test/java/jadx/api/JadxDecompilerTest.java)
- [jadx-core/src/test/java/jadx/core/xmlgen/ResNameUtilsTest.java](jadx-core/src/test/java/jadx/core/xmlgen/ResNameUtilsTest.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/ResTableProtoParserProvider.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/ResTableProtoParserProvider.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/ResTableProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/ResTableProtoParser.java)

</details>



## Purpose and Scope

This document describes JADX's binary XML parsing subsystem, which decodes Android's compiled binary XML resources (such as `AndroidManifest.xml` and layout files) into human-readable XML format. The system relies on chunk-based parsing, string pool extraction via `CommonBinaryParser`, low-level stream management through `ParserStream`, and value decoding via `ValuesParser` and `ManifestAttributes`.

For resource value decoding (attributes, colors, dimensions), see [Resource Value Decoding](#7.2). For how parsed resources integrate with the decompiler, see [Resource Storage and Integration](#7.3).

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:26-62](), [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:8-53]()

## Binary XML Format Overview

Android's binary XML format is a compact, chunk-based representation defined by the Android Open Source Project (AOSP). The parser processes files sequentially by identifying 16-bit chunk types defined in `ParserConstants`:

- **File Header & Version**: Validates header size and version (`0x0008`) `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:84-94]()`.
- **String Pool Chunk (`RES_STRING_POOL_TYPE = 0x0001`)**: Contains all string constants referenced in the document `[jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:18]()`.
- **Resource Map Chunk (`RES_XML_RESOURCE_MAP_TYPE = 0x0180`)**: Maps attribute indices to resource IDs `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:108-110](), [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:29]()`.
- **Namespace and Element Chunks**: `RES_XML_START_NAMESPACE_TYPE`, `RES_XML_END_NAMESPACE_TYPE`, `RES_XML_START_ELEMENT_TYPE`, `RES_XML_END_ELEMENT_TYPE`, and `RES_XML_CDATA_TYPE` `[jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:22-27]()`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:96-136](), [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:15-38]()

## Core Components Architecture

```mermaid
graph TB
    subgraph "jadx.core.xmlgen"
        BinaryXMLParser["BinaryXMLParser.java"]
        CommonBinaryParser["CommonBinaryParser.java"]
        ParserStream["ParserStream.java"]
        BinaryXMLStrings["BinaryXMLStrings.java"]
        ManifestAttributes["ManifestAttributes.java"]
        ParserConstants["ParserConstants.java"]
    end
    
    subgraph "jadx.core.xmlgen.entry"
        ValuesParser["ValuesParser.java"]
    end
    
    subgraph "jadx.api"
        RootNode["RootNode.java"]
        ICodeWriter["ICodeWriter.java"]
        ICodeInfo["ICodeInfo.java"]
    end
    
    BinaryXMLParser -->|extends| CommonBinaryParser
    CommonBinaryParser -->|uses| ParserStream
    BinaryXMLParser -->|uses| BinaryXMLStrings
    BinaryXMLParser -->|uses| ValuesParser
    BinaryXMLParser -->|uses| ManifestAttributes
    CommonBinaryParser -->|extends| ParserConstants
    ValuesParser -->|extends| ParserConstants
    BinaryXMLParser -->|receives| RootNode
    BinaryXMLParser -->|writes to| ICodeWriter
    ICodeWriter -->|produces| ICodeInfo
```

**Diagram: Binary XML Parsing Component Architecture**

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:26-62](), [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:8-53](), [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:12-26]()

### BinaryXMLParser

`BinaryXMLParser` is the primary orchestrator for parsing binary XML documents. It extends `CommonBinaryParser` and uses `RootNode` to initialize manifest attributes and resource names.

**Key Fields and Methods:**
- `parse(InputStream inputStream)`: Main entry point that checks binary headers and triggers `decode()` `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:64-82]()`.
- `decode()`: Iterates through chunks based on 16-bit type specifiers (`RES_STRING_POOL_TYPE`, `RES_XML_START_ELEMENT_TYPE`, etc.) `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:96-136]()`.
- `parseResourceMap()`: Reads resource ID mappings into `resourceIds` array `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:138-148]()`.
- `parseNameSpace()` / `parseNameSpaceEnd()`: Tracks namespace depth and updates `nsMap` `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:150-201]()`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:26-136]()

### ParserStream and CommonBinaryParser

`ParserStream` extends `InputStream` to provide little-endian multi-byte integer reading and position tracking required by the Android binary format specification. `CommonBinaryParser` provides helper methods for parsing string pools.

**ParserStream Methods:**
- `readInt16()`: Reads a 16-bit little-endian integer `[jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:37-42]()`.
- `readInt32()`: Reads a 32-bit little-endian integer `[jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:44-52]()`.
- `readUInt32()`: Reads a 32-bit unsigned integer as a `long` `[jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:54-56]()`.
- `skipToPos(long expectedOffset, String error)`: Verifies and skips to a target stream position `[jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:133-143]()`.

**CommonBinaryParser Methods:**
- `parseStringPool()`: Validates `RES_STRING_POOL_TYPE` and invokes `parseStringPoolNoType()` `[jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:13-16]()`.
- `parseStringPoolNoSize(long start, long chunkEnd)`: Reads string and style counts, flags (UTF-8/UTF-16), and returns a `BinaryXMLStrings` instance `[jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:30-47]()`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:12-193](), [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:8-53]()

### ValuesParser and ManifestAttributes

`ValuesParser` decodes raw attributes and references using the string pool and resource name map `[jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-168]()`. `ManifestAttributes` loads standard Android and manifest attribute specifications from `/android/attrs.xml` and `/android/attrs_manifest.xml` to correctly decode enums and bitwise flags `[jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:28-83]()`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-168](), [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:28-83]()

## Parsing Process Flow

```mermaid
flowchart TD
    Start["BinaryXMLParser.parse(InputStream)"] --> CheckBinary["BinaryXMLParser.isBinaryXml()"]
    CheckBinary -->|Not Binary| PlainText["ResourcesLoader.loadToCodeWriter(is)"]
    CheckBinary -->|Is Binary| InitState["Initialize nsMap, definedNamespaces, ICodeWriter"]
    
    InitState --> DecodeLoop["BinaryXMLParser.decode()"]
    DecodeLoop --> ReadType["Read chunk type (16-bit)"]
    
    ReadType --> ChunkSwitch{"Chunk Type?"}
    ChunkSwitch -->|0x0001| ParseStrings["CommonBinaryParser.parseStringPoolNoType()"]
    ChunkSwitch -->|0x0180| ParseResMap["BinaryXMLParser.parseResourceMap()"]
    ChunkSwitch -->|0x0100| ParseNSStart["BinaryXMLParser.parseNameSpace()"]
    ChunkSwitch -->|0x0101| ParseNSEnd["BinaryXMLParser.parseNameSpaceEnd()"]
    ChunkSwitch -->|0x0102| ParseElement["BinaryXMLParser.parseElement()"]
    ChunkSwitch -->|0x0103| ParseElementEnd["BinaryXMLParser.parseElementEnd()"]
    ChunkSwitch -->|0x0104| ParseCData["BinaryXMLParser.parseCData()"]
    ChunkSwitch -->|0x0000| NullChunk["RES_NULL_TYPE (skip)"]
    
    ParseStrings --> CreateVP["Create ValuesParser"]
    CreateVP --> CheckMore
    ParseResMap --> CheckMore
    ParseNSStart --> CheckMore
    ParseNSEnd --> CheckMore
    ParseElement --> CheckMore
    ParseElementEnd --> CheckMore
    ParseCData --> CheckMore
    NullChunk --> CheckMore
    
    CheckMore{"More chunks?"} -->|Yes| ReadType
    CheckMore -->|No| Finish["writer.finish()"]
    Finish --> ReturnCode["Return ICodeInfo"]
```

**Diagram: Binary XML Parsing Flow**

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:64-136](), [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:18-47]()

---

# Page: Resource Value Decoding

# Resource Value Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java](jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/IResTableParser.java](jadx-core/src/main/java/jadx/core/xmlgen/IResTableParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResNameUtils.java](jadx-core/src/main/java/jadx/core/xmlgen/ResNameUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParserProvider.java](jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParserProvider.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java](jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java](jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/StringFormattedCheck.java](jadx-core/src/main/java/jadx/core/xmlgen/StringFormattedCheck.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java)
- [jadx-core/src/main/resources/android/attrs.xml](jadx-core/src/main/resources/android/attrs.xml)
- [jadx-core/src/main/resources/android/attrs_manifest.xml](jadx-core/src/main/resources/android/attrs_manifest.xml)
- [jadx-core/src/main/resources/android/res-map.txt](jadx-core/src/main/resources/android/res-map.txt)
- [jadx-core/src/test/java/jadx/api/JadxArgsValidatorOutDirsTest.java](jadx-core/src/test/java/jadx/api/JadxArgsValidatorOutDirsTest.java)
- [jadx-core/src/test/java/jadx/api/JadxDecompilerTest.java](jadx-core/src/test/java/jadx/api/JadxDecompilerTest.java)
- [jadx-core/src/test/java/jadx/core/xmlgen/ResNameUtilsTest.java](jadx-core/src/test/java/jadx/core/xmlgen/ResNameUtilsTest.java)
- [jadx-core/src/test/java/jadx/core/xmlgen/ResXmlGenTest.java](jadx-core/src/test/java/jadx/core/xmlgen/ResXmlGenTest.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/ResTableProtoParserProvider.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/ResTableProtoParserProvider.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/ResTableProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/ResTableProtoParser.java)

</details>



## Purpose and Scope

This document explains the resource value decoding subsystem in JADX, which transforms binary-encoded Android resource values into human-readable strings. The system handles various data types (integers, booleans, colors, dimensions, references), Android-specific attribute interpretation (enums and flags), 9-patch image extraction, and XML generation for resource values (`attrs.xml`, `styles.xml`, etc.).

The primary classes involved are `ValuesParser` for generic data type conversion, `ManifestAttributes` for specialized Android attribute interpretation, `ResXmlGen` for building resource XML files, and `Res9patchStreamDecoder` for 9-patch image decoding.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:1-25](), [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1-77](), [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:25-53]()

## Overview

Resource value decoding operates as a critical translation layer between binary resource data and human-readable output. When Android packages resources (in `resources.arsc` or binary XML files), it encodes values using type-tagged data structures. JADX's decoding subsystem reverses this process using several primary components:

1.  **`ValuesParser`**: Generic value decoder that handles all Android resource data types defined in `ParserConstants`.
2.  **`ManifestAttributes`**: Android-specific attribute interpreter for manifest and resource attributes, handling enums and flags.
3.  **`ResXmlGen`**: Generates resource XML representations (such as `res/values/attrs.xml`, `strings.xml`, `styles.xml`) from raw resource entries.
4.  **`Res9patchStreamDecoder`**: Decodes compiled 9-patch image resource chunks (`npTc`) back into valid PNG images with visual padding and stretch markers.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-25](), [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1-77](), [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:25-83]()

## Value Decoding Architecture

Title: "Resource Decoding System Components"
```mermaid
graph TB
    subgraph "Input Data Space"
        RE["ResourceEntry"]
        RV["RawValue<br/>{dataType, data}"]
        NV["RawNamedValue<br/>{nameRef, rawValue}"]
        PV["ProtoValue<br/>{value, namedValues}"]
    end
    
    subgraph "Code Entity Space: ValuesParser"
        VP["ValuesParser"]
        GVS["getValueString(ResourceEntry)"]
        DV["decodeValue(int, int)"]
        DNR["decodeNameRef(int)"]
    end
    
    subgraph "Code Entity Space: ManifestAttributes"
        MA["ManifestAttributes"]
        AMAP["attrMap<br/>(SDK attrs)"]
        APPMAP["appAttrMap<br/>(App attrs)"]
        DEC["decode(String, long)"]
    end
    
    subgraph "Code Entity Space: ResXmlGen"
        RXG["ResXmlGen"]
        MRX["makeResourcesXml(JadxArgs)"]
    end

    subgraph "Supporting Data"
        STRINGS["BinaryXMLStrings<br/>(string pool)"]
        RESMAP["resMap<br/>Map&lt;Integer, String&gt;"]
        ANDROID["AndroidResourcesMap<br/>(SDK resources)"]
    end
    
    RE --> GVS
    RV --> DV
    NV --> DNR
    PV --> GVS
    
    GVS --> DV
    GVS --> DNR
    
    DV --> STRINGS
    DV --> RESMAP
    DV --> ANDROID
    
    DNR --> RESMAP
    DNR --> ANDROID
    
    MA --> AMAP
    MA --> APPMAP
    MA --> DEC
    
    DEC --> AMAP
    DEC --> APPMAP
    
    VP --> STRINGS
    VP --> RESMAP

    RE --> RXG
    RXG --> VP
    RXG --> MA
```

**Value Decoding Pipeline**: `ValuesParser` processes resource entries by extracting values (simple or named), decoding them based on their data types, and resolving references through string pools and resource name maps. `ManifestAttributes` provides specialized decoding for Android manifest attributes using pre-loaded attribute definitions from `attrs.xml`. `ResXmlGen` consumes these parsers to write resource files like `attrs.xml` and `styles.xml`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-168](), [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1-77](), [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:25-112](), [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:1-158]()

## ValuesParser Class

### Constructor and Dependencies

`ValuesParser` requires two dependencies for value decoding:

Title: "ValuesParser Dependencies"
```mermaid
graph LR
    BXS["BinaryXMLStrings<br/>strings"]
    RM["Map&lt;Integer, String&gt;<br/>resMap"]
    VP["ValuesParser"]
    
    BXS --> VP
    RM --> VP
    
    VP --> DEC["decodeValue()"]
    VP --> REF["decodeNameRef()"]
    
    DEC --> BXS
    DEC --> RM
    REF --> RM
```

The constructor initializes these fields at [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:22-25](). The `strings` field provides access to the parsed string pool for `TYPE_STRING` values, while `resMap` maps resource IDs to their type-qualified names.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:19-25]()

### Value String Extraction

`ValuesParser` provides methods for extracting string representations from `ResourceEntry` objects:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getSimpleValueString()` | Extracts simple scalar values | Returns `ProtoValue.getValue()` or decodes `RawValue` [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:28-38]() |
| `getValueString()` | Extracts all values, including complex | Handles `ProtoValue`, `RawValue`, and `List<RawNamedValue>` [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:41-74]() |

The `getValueString()` method handles three value formats:
1.  **ProtoValue**: Returns value directly or formats named values as a list [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:42-57]().
2.  **RawValue**: Delegates to `decodeValue()` [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:58-61]().
3.  **Named Values**: Formats as `name=value` pairs for complex entries like styles [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:62-73]().

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:27-74]()

### Type-Specific Decoding

The core decoding logic in `decodeValue(int dataType, int data)` handles distinct data types defined in `ParserConstants`:

Title: "Type Decoding Logic Map"
```mermaid
graph TB
    DV["decodeValue(dataType, data)"]
    
    DV --> NULL["TYPE_NULL (0x00)<br/>→ null"]
    DV --> STR["TYPE_STRING (0x03)<br/>→ strings.get(data)"]
    DV --> DEC["TYPE_INT_DEC (0x10)<br/>→ Integer.toString(data)"]
    DV --> HEX["TYPE_INT_HEX (0x11)<br/>→ 0x + hex(data)"]
    DV --> BOOL["TYPE_INT_BOOLEAN (0x12)<br/>→ false/true"]
    DV --> FLOAT["TYPE_FLOAT (0x04)<br/>→ floatBitsToFloat(data)"]
    DV --> COLOR["TYPE_INT_COLOR_* (0x1c-0x1f)<br/>→ Hex color string (#ARGB)"]
    DV --> REF["TYPE_REFERENCE (0x01)<br/>TYPE_DYNAMIC_REFERENCE (0x07)<br/>→ @type/name"]
    DV --> ATTR["TYPE_ATTRIBUTE (0x02)<br/>→ ?type/name"]
    DV --> COMP["TYPE_DIMENSION (0x05)<br/>TYPE_FRACTION (0x06)<br/>→ XmlGenUtils.decodeComplex()"]
```

**Reference Type Handling**: Reference types follow a tiered resolution strategy:
1.  Check local `resMap` [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:109-110]().
2.  Check `AndroidResourcesMap` for SDK resources [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:111-114]().
3.  Fallback to `?unknown_ref` or `0` [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:115-118]().

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:84-147](), [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:40-90]()

## ManifestAttributes System

### Architecture and Purpose

`ManifestAttributes` manages Android attribute definitions loaded from embedded XML schemas (`attrs.xml` and `attrs_manifest.xml`). It provides specialized decoding for attributes that use enumerated or flag-based values.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1-77]()

### Attribute Definition Loading

During initialization, `ManifestAttributes` parses embedded XML files [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:79-83]():
*   `/android/attrs.xml`
*   `/android/attrs_manifest.xml`

The attribute parsing methods extract `<enum>` or `<flag>` definitions and store them in internal lookup maps.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:79-172]()

### Attribute Value Decoding

Attribute value decoding performs attribute-specific value interpretation:

1.  **Enum Attributes**: Performs a simple map lookup to find string representations of numeric enum values.
2.  **Flag Attributes**: Performs bitwise matching to support combined flags. It sorts flag keys descending to match larger masks first, then joins matches with `|`.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:174-206]()

### App-Specific Attribute Updates

App-defined attributes are extracted from the resource table to support custom UI elements and themes. It processes `ResourceEntry` objects with type `"attr"`, identifying `ATTR_TYPE_FLAGS` or `ATTR_TYPE_ENUM` via bitmasking [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:120-125]().

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:208-240](), [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:120-125]()

## 9-Patch Image Decoding

Android 9-patch images (`.9.png`) contain custom binary metadata chunks that specify stretchable regions and padding boxes. JADX reconstructs standard PNG images with 1-pixel black borders representing the stretch and padding lines.

1.  **Chunk Discovery**: Scans the PNG input stream for specific chunk types indicating 9-patch metadata.
2.  **Metadata Extraction**: Reads left/right/top/bottom padding values as well as coordinate arrays for stretch divisions.
3.  **Canvas Reconstruction**: Expands the image dimensions and paints black lines along the borders corresponding to the patch divisions and padding boxes.

Sources: [jadx-core/src/main/java/jadx/core/utils/android/Res9patchStreamDecoder.java:1-67]()

## Supporting Components

### Binary Stream Parsing
The `ParserStream` class extends `InputStream` to provide little-endian reading capabilities required for binary resource decoding, such as reading 32-bit integers and fixed-size UTF-16 strings.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:12-61]()

### Resource Table Parsing and Storage
`ResTableBinaryParser` orchestrates the decoding of `resources.arsc`. It initializes a `ResourceStorage` to hold `ResourceEntry` objects [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java:90-95](). During `decodeFiles()`, it creates a `ValuesParser` using the collected string pool and resource names [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java:103-110]().

Title: "Resource Parsing Data Flow"
```mermaid
graph TD
    RTBP["ResTableBinaryParser"]
    PS["ParserStream"]
    RS["ResourceStorage"]
    VP["ValuesParser"]
    MA["ManifestAttributes"]
    RXG["ResXmlGen"]
    
    RTBP --> PS
    RTBP -- "populates" --> RS
    RTBP -- "creates" --> VP
    RTBP -- "initializes" --> MA
    RTBP --> RXG
    
    RS -- "provides names" --> VP
    VP -- "decodes" --> RS
    RXG --> VP
    RXG --> MA
```

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java:90-110](), [jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java:1-96](), [jadx-core/src/main/java/jadx/core/xmlgen/ResXmlGen.java:25-83]()

---

# Page: Resource Storage and Integration

# Resource Storage and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/api/ResourceFile.java](jadx-core/src/main/java/jadx/api/ResourceFile.java)
- [jadx-core/src/main/java/jadx/api/ResourceFileContent.java](jadx-core/src/main/java/jadx/api/ResourceFileContent.java)
- [jadx-core/src/main/java/jadx/api/ResourceType.java](jadx-core/src/main/java/jadx/api/ResourceType.java)
- [jadx-core/src/main/java/jadx/api/ResourcesLoader.java](jadx-core/src/main/java/jadx/api/ResourcesLoader.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java](jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java)
- [jadx-core/src/main/java/jadx/core/export/gen/AndroidGradleGenerator.java](jadx-core/src/main/java/jadx/core/export/gen/AndroidGradleGenerator.java)
- [jadx-core/src/main/java/jadx/core/utils/ImmutableList.java](jadx-core/src/main/java/jadx/core/utils/ImmutableList.java)
- [jadx-core/src/main/java/jadx/core/utils/Utils.java](jadx-core/src/main/java/jadx/core/utils/Utils.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AppAttribute.java](jadx-core/src/main/java/jadx/core/utils/android/AppAttribute.java)
- [jadx-core/src/main/java/jadx/core/utils/android/ApplicationParams.java](jadx-core/src/main/java/jadx/core/utils/android/ApplicationParams.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java](jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java](jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java)
- [jadx-core/src/main/resources/export/android/build.gradle.tmpl](jadx-core/src/main/resources/export/android/build.gradle.tmpl)
- [jadx-core/src/test/java/jadx/core/utils/ImmutableListTest.java](jadx-core/src/test/java/jadx/core/utils/ImmutableListTest.java)
- [jadx-core/src/test/java/jadx/tests/functional/TemplateFileTest.java](jadx-core/src/test/java/jadx/tests/functional/TemplateFileTest.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxProject.java](jadx-gui/src/main/java/jadx/gui/settings/JadxProject.java)
- [jadx-gui/src/main/java/jadx/gui/settings/data/ProjectData.java](jadx-gui/src/main/java/jadx/gui/settings/data/ProjectData.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JResSearchNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/JResSearchNode.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JResource.java](jadx-gui/src/main/java/jadx/gui/treemodel/JResource.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JRoot.java](jadx-gui/src/main/java/jadx/gui/treemodel/JRoot.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JSubResource.java](jadx-gui/src/main/java/jadx/gui/treemodel/JSubResource.java)
- [jadx-gui/src/main/java/jadx/gui/ui/codearea/BinaryContentPanel.java](jadx-gui/src/main/java/jadx/gui/ui/codearea/BinaryContentPanel.java)
- [jadx-gui/src/main/java/jadx/gui/ui/hexviewer/HexPreviewPanel.java](jadx-gui/src/main/java/jadx/gui/ui/hexviewer/HexPreviewPanel.java)
- [jadx-gui/src/main/java/jadx/gui/utils/res/ResTableHelper.java](jadx-gui/src/main/java/jadx/gui/utils/res/ResTableHelper.java)

</details>



This document covers the resource storage and integration subsystem in JADX, which manages loading, parsing, decoding, saving, and resolving Android resources (`AndroidManifest.xml`, `resources.arsc`, layouts, assets, and raw files) and integrating them with the decompiler core structures via `ResourcesLoader`, `ResourceFile`, `ResourceType`, `ResourcesSaver`, `AndroidManifestParser`, `ApplicationParams`, and `ConstStorage`.

## Purpose and Scope

The resource subsystem performs these primary functions:
1.  **Resource Loading**: Discovering and loading input resource streams and files via `ResourcesLoader` [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:39-62]().
2.  **File Classification**: Categorizing files into standard types via `ResourceType` and wrapping them in `ResourceFile` [jadx-core/src/main/java/jadx/api/ResourceType.java:14-31](), [jadx-core/src/main/java/jadx/api/ResourceFile.java:14-37]().
3.  **Manifest Parsing**: Extracting Android application metadata, minimum SDK versions, package names, and main activities via `AndroidManifestParser` and `ApplicationParams` [jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java:23-60]().
4.  **Resource Storage & Saving**: Storing resource entries and writing decoded resources to disk via `ResourcesSaver` [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:20-54]().
5.  **Name Resolution and R Class Integration**: Mapping numeric resource IDs to named references (`R.type.name`) in decompiled Java code via `ConstStorage` [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:69-158]().

Sources: [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:39-62](), [jadx-core/src/main/java/jadx/api/ResourceFile.java:14-37](), [jadx-core/src/main/java/jadx/api/ResourceType.java:14-31](), [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:20-54](), [jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java:23-60](), [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:69-158]()

---

## ResourcesLoader and Resource File Representation

`ResourcesLoader` coordinates the loading of input files and binary resource tables. It implements `IResourcesLoader` and handles custom loaders, binary XML parsing, table decoding, and image processing (such as 9-patch decoding) [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:39-182]().

Each file or archive entry is represented by `ResourceFile`, which tracks its original name, deobfuscated name (`deobfName`), and `ResourceType` [jadx-core/src/main/java/jadx/api/ResourceFile.java:14-53]().

Title: "ResourcesLoader Input Processing Flow"
```mermaid
flowchart TB
    InputFiles["JadxDecompiler.getArgs().getInputFiles()"] --> ResLoader["ResourcesLoader.load(RootNode)"]
    ResLoader --> CustomLoader{"CustomResourcesLoader?"}
    CustomLoader -->|Yes| LoadCustom["loader.load(ResourcesLoader, List, File)"]
    CustomLoader -->|No| LoadFile["loadFile(List, File)"]
    LoadFile --> ParseType["ResourceType.getFileType(String)"]
    ParseType --> CreateRF["ResourceFile.createResourceFile()"]
```
Sources: [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:54-62](), [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:184-196](), [jadx-core/src/main/java/jadx/api/ResourceType.java:62-78]()

### Resource Types

`ResourceType` classifies files based on their extensions and contents into predefined types such as `CODE`, `XML`, `ARSC`, `APK`, `FONT`, `IMG`, `MANIFEST`, and `UNKNOWN` [jadx-core/src/main/java/jadx/api/ResourceType.java:14-31]().

Sources: [jadx-core/src/main/java/jadx/api/ResourceType.java:14-31]()

---

## Resource Saving Architecture

`ResourcesSaver` implements `Runnable` to write decoded resources from `ResContainer` hierarchies to disk [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:20-40]().

Title: "ResourcesSaver Disk Write Subsystem"
```mermaid
flowchart TD
    Saver["ResourcesSaver.run()"] --> LoadContent["resourceFile.loadContent()"]
    LoadContent --> CheckRC{"ResContainer.DataType"}
    CheckRC -->|RES_TABLE| SavePublic["Save public.xml & SubFiles"]
    CheckRC -->|TEXT| SaveText["SaveCode.save()"]
    CheckRC -->|DECODED_DATA| SaveData["Files.write()"]
    CheckRC -->|RES_LINK| SaveLink["ResourcesLoader.decodeStream()"]
```
Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:33-54](), [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:65-90](), [jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java:15-38]()

---

## AndroidManifestParser and ApplicationParams

`AndroidManifestParser` reads binary XML parsed from `AndroidManifest.xml` and extracts application configurations into an `ApplicationParams` data holder [jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java:23-60]().

Title: "AndroidManifestParser Extraction Pipeline"
```mermaid
flowchart LR
    ManifestRes["ResourceFile (MANIFEST)"] --> Parser["AndroidManifestParser"]
    AppStrings["ResContainer (appStrings)"] --> Parser
    Parser --> ParseAttrs["parseAttributes()"]
    ParseAttrs --> Params["ApplicationParams"]
    Params --> GetApp["getApplication()"]
    Params --> GetMain["getMainActivity()"]
    Params --> GetSDK["getMinSdkVersion() / getTargetSdkVersion()"]
```
Sources: [jadx-core/src/main/java/jadx/core/utils/android/AndroidManifestParser.java:29-60]()

---

## R Class Synthesis and Resource Name Resolution

`ConstStorage` maintains mapping information between raw integer constant literals and resource names (`resourcesNames`), enabling the decompiler to replace hardcoded resource IDs with references like `R.string.app_name` [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:69-158]().

Title: "ConstStorage Resource Reference Resolution"
```mermaid
flowchart TB
    Literal["LiteralArg (integer value)"] --> GetField["ConstStorage.getConstFieldByLiteralArg()"]
    GetField --> SearchRes["ConstStorage.getResourceField()"]
    SearchRes --> LookupMap["resourcesNames.get(value)"]
    LookupMap --> FindAppRes["RootNode.getAppResClass()"]
    FindAppRes --> ResolveField["InnerClass.searchFieldByName(fieldName)"]
    ResolveField --> Result["FieldNode (R.type.name)"]
```
Sources: [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:96-158](), [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:160-192]()

---

# Page: Data Structures and Core Utilities

# Data Structures and Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Consts.java](jadx-core/src/main/java/jadx/core/Consts.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/Region.java](jadx-core/src/main/java/jadx/core/dex/regions/Region.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/SwitchRegion.java](jadx-core/src/main/java/jadx/core/dex/regions/SwitchRegion.java)
- [jadx-core/src/main/java/jadx/core/dex/trycatch/ExceptionHandler.java](jadx-core/src/main/java/jadx/core/dex/trycatch/ExceptionHandler.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ProcessAnonymous.java](jadx-core/src/main/java/jadx/core/dex/visitors/ProcessAnonymous.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CleanRegions.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/CleanRegions.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IRegionPartialVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/IRegionPartialVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ReturnVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/ReturnVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TracedRegionVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/TracedRegionVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/ListUtils.java](jadx-core/src/main/java/jadx/core/utils/ListUtils.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass20.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass20.java)
- [jadx-core/src/test/java/jadx/tests/integration/synchronize/TestSynchronized7.java](jadx-core/src/test/java/jadx/tests/integration/synchronize/TestSynchronized7.java)

</details>



This page documents the fundamental data structures and utility classes used throughout the JADX decompiler engine (`jadx-core`). These structures form the foundation of the intermediate representation (IR), control flow structures, attribute metadata systems, caching tiers, and core collection utilities.

This is a parent page. For deep technical details, see the respective child pages:
- [Instruction Representation](#8.1) — InsnNode base class, InsnArg hierarchy, instruction wrapping, and specialized instruction types.
- [Info Classes, Attributes and Metadata](#8.2) — ClassInfo/MethodInfo/FieldInfo, the attribute system (`AttributeStorage`, `AttrNode`, `AType`/`AFlag`), debug info, and error/comment reporting.
- [Caching System](#8.3) — `ICodeCache`, `InMemoryCodeCache`, `DiskCodeCache`, cache modes, usage info cache, and memory management.
- [ZIP, Security and File Utilities](#8.4) — `jadx-zip` parser, `ZipSecurity`, `IJadxSecurity` API, Gradle export templates, and `FileUtils`.

## Overview

JADX organizes decompilation state into hierarchical nodes and metadata containers defined in `jadx.core.dex.nodes` [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38]():

1. **Node Structures**: Represent hierarchical program elements (`RootNode`, `ClassNode`, `MethodNode`, `FieldNode`, `BlockNode`, `InsnNode`) [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:35](), [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28]().
2. **Instruction Representation**: The low-level IR consisting of operation nodes and argument hierarchies. For details, see [Instruction Representation](#8.1).
3. **Info Classes**: Immutable metadata used for identity and deduplication (`ClassInfo`, `MethodInfo`, `FieldInfo`). For details, see [Info Classes, Attributes and Metadata](#8.2).
4. **Utilities & Caching**: Core services for caching, collection management, file handling, and global constants [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-37]().

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-37]()

## Node Hierarchy and Attributes

The node hierarchy represents the structure of decompiled programs. All structural nodes inherit from base classes that provide common functionality for attributes, dependencies, and processing state.

### Core Decompilation Node Architecture
```mermaid
graph TD
    title "Core Decompilation Node Architecture"
    RootNode["RootNode"] --> ClassNode["ClassNode"]
    ClassNode --> FieldNode["FieldNode"]
    ClassNode --> MethodNode["MethodNode"]
    MethodNode --> BlockNode["BlockNode"]
    BlockNode --> InsnNode["InsnNode"]

    classDef default fill:none,stroke:#000000,stroke-width:1px;
```
Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:35](), [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28]()

### Attribute System

Most structural nodes in JADX extend `AttrNode` or `LineAttrNode`, providing a flexible mechanism for attaching metadata (flags and attributes) without modifying class schemas.

* **`AFlag` (Flags)**: Boolean markers used to signal compilation state or processing flags (e.g., `AFlag.DONT_GENERATE`, `AFlag.RETURN`) [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java]().
* **`AType` (Attributes)**: Complex objects associated with specific nodes (e.g., `AType.ANONYMOUS_CLASS`, `AType.TRY_BLOCK`) [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java]().

For details on attributes and metadata handling, see [Info Classes, Attributes and Metadata](#8.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java](), [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java]()

## Instruction Representation

Instructions are represented through a hierarchy of `InsnNode` subclasses. Each instruction consists of an `InsnType`, an optional result `RegisterArg`, and a list of `InsnArg` inputs.

### Instruction Argument Hierarchy
```mermaid
graph TD
    title "Instruction Argument Hierarchy"
    InsnArg["InsnArg"] --> RegisterArg["RegisterArg"]
    InsnArg --> LiteralArg["LiteralArg"]
    InsnArg --> InsnWrapArg["InsnWrapArg"]

    classDef default fill:none,stroke:#000000,stroke-width:1px;
```

For a comprehensive breakdown of `InsnNode` and the argument hierarchy, see [Instruction Representation](#8.1).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28-46](), [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:23-28]()

## Info Classes and Metadata

Metadata for classes, methods, and fields is stored in immutable "Info" classes (`ClassInfo`, `MethodInfo`, `FieldInfo`). These objects are deduplicated across the project via canonical lookup tables to ensure reference equality checks can be used safely.

For details on the aliasing system and identifier generation, see [Info Classes, Attributes and Metadata](#8.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java:15](), [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:17](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:16]()

## Caching System

JADX uses a multi-tier caching architecture (`ICodeCache`, `InMemoryCodeCache`, `DiskCodeCache`) to balance memory usage and disk performance, handling node unloading and persistent caching of decompiled class code.

For details on cache modes, disk storage, and memory management strategies, see [Caching System](#8.3).

Sources: [jadx-core/src/main/java/jadx/api/ICodeCache.java](), [jadx-core/src/main/java/jadx/core/cache/InMemoryCodeCache.java]()

## Core Utilities and Helpers

JADX includes several specialized utility classes for common tasks, collection manipulations, and global configuration constants:

* **`ListUtils`**: Provides collection manipulation helpers such as `mutableListOf`, `filter`, `safeReplace`, and ordered/unordered collection equivalence tests [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-160]().
* **`Consts`**: Central repository for standard Java class name constants (e.g., `CLASS_OBJECT`, `CLASS_STRING`, `CLASS_STRING_BUILDER`) and global debug flags [jadx-core/src/main/java/jadx/core/Consts.java:3-34]().
* **`DepthRegionTraversal`**: Traversal utilities for control flow region trees [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java:19-54]().

For details on custom ZIP parsing, security checks, and filesystem utilities, see [ZIP, Security and File Utilities](#8.4).

Sources: [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-160](), [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java:19-54]()

## Detailed Sub-Pages

* [Instruction Representation](#8.1) — Detailed breakdown of `InsnNode` and the argument system.
* [Info Classes, Attributes and Metadata](#8.2) — Deep dive into `ClassInfo`, `MethodInfo`, and attribute storage.
* [Caching System](#8.3) — Technical details of `ICodeCache` implementations and memory management.
* [ZIP, Security and File Utilities](#8.4) — Documentation for `jadx-zip` and core filesystem helpers.

---

# Page: Instruction Representation

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LineAttrNode.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LineAttrNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/ArithOp.java](jadx-core/src/main/java/jadx/core/dex/instructions/ArithOp.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/ConstClassNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/ConstClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/ConstStringNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/ConstStringNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/GotoNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/GotoNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/IfNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/IfNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/IndexInsnNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/IndexInsnNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/InvokeCustomBuilder.java](jadx-core/src/main/java/jadx/core/dex/instructions/InvokeCustomBuilder.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/InvokeCustomNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/InvokeCustomNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/TargetInsnNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/TargetInsnNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java](jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/invokedynamic/CustomStringConcat.java](jadx-core/src/main/java/jadx/core/dex/instructions/invokedynamic/CustomStringConcat.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/AdjustForIfMergeVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/AdjustForIfMergeVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java](jadx-core/src/main/java/jadx/core/dex/visitors/PrepareForCodeGen.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugChecks.java](jadx-core/src/main/java/jadx/core/utils/DebugChecks.java)
- [jadx-core/src/main/java/jadx/core/utils/InsnRemover.java](jadx-core/src/main/java/jadx/core/utils/InsnRemover.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestArith.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestArith.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestArith2.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestArith2.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestArith4.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestArith4.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestFieldIncrement.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestFieldIncrement.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestFieldIncrement3.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestFieldIncrement3.java)
- [jadx-core/src/test/java/jadx/tests/integration/arith/TestXor.java](jadx-core/src/test/java/jadx/tests/integration/arith/TestXor.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions16.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions16.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions8.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions8.java)
- [jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestVariablesNames.java](jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestVariablesNames.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassFakeSyntheticConstructor.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassFakeSyntheticConstructor.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassSyntheticConstructor.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassSyntheticConstructor.java)
- [jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInArray.java](jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInArray.java)
- [jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInstance.java](jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaInstance.java)
- [jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaStatic.java](jadx-core/src/test/java/jadx/tests/integration/java8/TestLambdaStatic.java)
- [jadx-core/src/test/java/jadx/tests/integration/loops/TestEndlessLoop.java](jadx-core/src/test/java/jadx/tests/integration/loops/TestEndlessLoop.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestStringConcatWideArgs.java](jadx-core/src/test/java/jadx/tests/integration/others/TestStringConcatWideArgs.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchReturnFromCase2.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchReturnFromCase2.java)
- [jadx-core/src/test/java/jadx/tests/integration/types/TestFieldAccess.java](jadx-core/src/test/java/jadx/tests/integration/types/TestFieldAccess.java)
- [jadx-core/src/test/java/jadx/tests/integration/variables/TestVariables7.java](jadx-core/src/test/java/jadx/tests/integration/variables/TestVariables7.java)
- [jadx-core/src/test/raung/others/TestStringConcatJava11.raung](jadx-core/src/test/raung/others/TestStringConcatJava11.raung)
- [jadx-core/src/test/smali/arith/TestXor.smali](jadx-core/src/test/smali/arith/TestXor.smali)
- [jadx-core/src/test/smali/inner/TestInnerClassFakeSyntheticConstructor.smali](jadx-core/src/test/smali/inner/TestInnerClassFakeSyntheticConstructor.smali)
- [jadx-core/src/test/smali/variables/TestVariables7.smali](jadx-core/src/test/smali/variables/TestVariables7.smali)

</details>



This page documents JADX's intermediate representation (IR) for instructions, including the `InsnNode` base class, the `InsnArg` argument hierarchy (`RegisterArg`, `LiteralArg`, `InsnWrapArg`), instruction wrapping mechanisms, specialized instruction types, and associated optimization and utility passes.

## Overview

JADX represents DEX and Java bytecode instructions as an intermediate representation (IR) that preserves semantic information while enabling high-level code transformations, optimization passes, and ultimate Java code generation. Each instruction is encapsulated by an `InsnNode` instance (`jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java`) `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28]()` that contains:

- An instruction type from the `InsnType` enum `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:29]()`.
- Zero or more arguments stored as `InsnArg` objects `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:32]()`.
- An optional result register (`RegisterArg`) `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:31]()`.
- Metadata such as bytecode offset and source line number `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:33]()`.

The IR natively supports nested expressions through instruction wrapping (`InsnWrapArg`), where one instruction serves as an argument to another, forming hierarchical expression trees.

### Instruction Representation Architecture (Code-Entity Bridge)

```mermaid
classDiagram
    class InsnNode {
        #InsnType insnType
        -RegisterArg result
        -List~InsnArg~ arguments
        #int offset
        +getType() InsnType
        +getResult() RegisterArg
        +getArg(int n) InsnArg
        +getArgsCount() int
        +addArg(InsnArg arg)
        +replaceArg(InsnArg from, InsnArg to) boolean
        +canReorder() boolean
    }
    
    class LineAttrNode {
        +getSourceLine() int
        +setSourceLine(int line)
    }
    
    class ArithNode {
        -ArithOp op
        +getOp() ArithOp
    }
    
    class InvokeNode {
        -InvokeType type
        -MethodInfo mth
        +getCallMth() MethodInfo
    }
    
    class ConstructorInsn {
        -MethodInfo callMth
        +isSuper() boolean
        +isThis() boolean
    }
    
    class IndexInsnNode {
        -Object index
        +getIndex() Object
    }
    
    class IfNode {
        -IfOp op
        -BlockNode thenBlock
        -BlockNode elseBlock
        +getOp() IfOp
        +getThenBlock() BlockNode
    }
    
    LineAttrNode <|-- InsnNode
    InsnNode <|-- ArithNode
    InsnNode <|-- InvokeNode
    InsnNode <|-- ConstructorInsn
    InsnNode <|-- IndexInsnNode
    InsnNode <|-- IfNode
```
Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28-305]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/IfNode.java:17-23]`, `[jadx-core/src/main/java/jadx/core/dex/attributes/nodes/LineAttrNode.java:16]`

---

## InsnNode: The Base Instruction Class

`InsnNode` (`jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java`) is the foundation of JADX's IR. It provides a flexible, polymorphic structure accommodating arbitrary DEX and Java bytecode instructions while maintaining type safety.

### Core Components

1. **Instruction Type** (`InsnType`): Identifies the category of operation (e.g., `MOVE`, `INVOKE`, `ARITH`, `IF`, `CONST`) `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:86-88]`.
2. **Result Register** (`RegisterArg`): The destination operand where the instruction's output is stored, if applicable `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:54-63]`.
3. **Arguments List** (`List<InsnArg>`): Input operands consumed by the instruction `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:98-100]`.
4. **Bytecode Offset** (`int`): The original DEX bytecode offset, used for debugging and line mapping `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:190-196]`.

### Key Methods and Operations

- **Argument Management**: `addArg(InsnArg)` appends an argument `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:65-68]`, while `replaceArg(InsnArg from, InsnArg to)` recursively searches and replaces argument references across wrapped expressions `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:132-146]`.
- **Register Collection**: `getRegisterArgs(Collection<RegisterArg>)` collects all register references, traversing into wrapped instructions `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:198-206]`.
- **Reorderability**: `canReorder()` evaluates whether an instruction is side-effect-free and can be safely moved or eliminated by optimization passes `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:244-286]`.

### Specialized Subclasses

- **`ArithNode`**: Represents arithmetic and bitwise operations governed by `ArithOp`.
- **`InvokeNode`**: Represents method calls, storing `MethodInfo` and `InvokeType` (`STATIC`, `VIRTUAL`, `DIRECT`, `INTERFACE`, `SUPER`).
- **`ConstructorInsn`**: Specialized invocation subclass for instance creation and constructor execution (`new` + `<init>`), distinguishing `super()` and `this()` calls `[jadx-core/src/main/java/jadx/core/dex/instructions/mods/ConstructorInsn.java:15-25]`.
- **`IndexInsnNode`**: Instructions referencing constant pool items, such as field accesses (`SGET`/`SPUT`) or type casts (`CAST`/`CHECK_CAST`) `[jadx-core/src/main/java/jadx/core/dex/instructions/IndexInsnNode.java:1]`.
- **`IfNode`**: Conditional branches linking comparison conditions (`IfOp`) to `thenBlock` and `elseBlock` `[jadx-core/src/main/java/jadx/core/dex/instructions/IfNode.java:17-23]`.
- **`ConstStringNode`** / **`ConstClassNode`**: Specialized constant nodes for string literals and class references `[jadx-core/src/main/java/jadx/core/dex/instructions/ConstStringNode.java:1]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/ConstClassNode.java:1]`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28-307]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/IfNode.java:17-23]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/InvokeNode.java:12-15]`

---

## Instruction Arguments

Instruction arguments are modeled by the `InsnArg` class hierarchy (`jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java`). Arguments can represent registers, literal constants, or nested wrapped instructions.

### InsnArg Hierarchy

```mermaid
classDiagram
    class InsnArg {
        <<abstract>>
        #InsnNode parentInsn
        +isRegister() boolean
        +isLiteral() boolean
        +isInsnWrap() boolean
        +wrapInstruction(MethodNode mth, InsnNode insn) InsnArg
    }
    
    class Typed {
        <<abstract>>
        -ArgType type
        +getType() ArgType
        +setType(ArgType type)
    }
    
    class RegisterArg {
        -int regNum
        -SSAVar sVar
        +getRegNum() int
        +getSVar() SSAVar
    }
    
    class LiteralArg {
        -long literal
        +getLiteral() long
    }
    
    class InsnWrapArg {
        -InsnNode wrappedInsn
        +getWrapInsn() InsnNode
    }
    
    Typed <|-- InsnArg
    InsnArg <|-- RegisterArg
    InsnArg <|-- LiteralArg
    InsnArg <|-- InsnWrapArg
```
Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:23-246]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java:11-59]`

### RegisterArg
`RegisterArg` (`jadx-core/src/main/java/jadx/core/dex/instructions/args/RegisterArg.java`) represents a local variable register operand. It maintains:
- `regNum`: The numerical register identifier from bytecode `[jadx-core/src/main/java/jadx/core/dex/instructions/args/RegisterArg.java:17]`.
- `sVar`: A back-reference to the corresponding `SSAVar` instance `[jadx-core/src/main/java/jadx/core/dex/instructions/args/RegisterArg.java:19]`.

Factory methods such as `InsnArg.reg(int regNum, ArgType type)` and `InsnArg.typeImmutableReg(int regNum, ArgType type)` control argument creation and type immutability flags `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:30-59]`.

### LiteralArg
`LiteralArg` (`jadx-core/src/main/java/jadx/core/dex/instructions/args/LiteralArg.java`) holds constant scalar values (integers, longs, floats, doubles) along with helper methods like `isTrue()` and `isFalse()` for boolean contexts `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:61-67,236-250]`.

### InsnWrapArg
`InsnWrapArg` (`jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java`) encapsulates an inner `InsnNode` as an operand, allowing instructions to be nested into expression trees. Wrapped instructions carry the `AFlag.WRAPPED` attribute `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:69-72]`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:23-250]`, `[jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnWrapArg.java:11-104]`

---

## SSA Variables and Data Flow

JADX transforms local registers into Static Single Assignment (SSA) form via `SSATransform` `[jadx-core/src/main/java/jadx/core/dex/visitors/ssa/SSATransform.java:32-37]`. The `SSAVar` class (`jadx-core/src/main/java/jadx/core/dex/instructions/args/SSAVar.java`) tracks the single definition site and all use sites of a logical variable.

### SSAVar Data Flow and Relationships (Code-Entity Bridge)

```mermaid
graph TB
    subgraph "SSAVarContainer [SSAVar]"
        SSAVar["SSAVar<br/>regNum: 0<br/>version: 1"]
        Assign["RegisterArg (assign)<br/>r0 = INVOKE ..."]
        Use1["RegisterArg (use)<br/>IF r0 > 0"]
        Use2["RegisterArg (use)<br/>RETURN r0"]
    end
    
    subgraph "InstructionNodes [InsnNode]"
        InvokeInsn["InvokeNode<br/>result: r0"]
        IfInsn["IfNode<br/>arg[0]: r0"]
        ReturnInsn["ReturnNode<br/>arg[0]: r0"]
    end
    
    SSAVar -->|"assign"| Assign
    SSAVar -->|"useList"| Use1
    SSAVar -->|"useList"| Use2
    
    Assign -.->|"parentInsn"| InvokeInsn
    Use1 -.->|"parentInsn"| IfInsn
    Use2 -.->|"parentInsn"| ReturnInsn
    
    InvokeInsn -->|"getResult()"| Assign
    IfInsn -->|"getArg(0)"| Use1
    ReturnInsn -->|"getArg(0)"| Use2
```
Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:54-84]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/ssa/SSATransform.java:122-135]`

---

## Instruction Wrapping and Expression Trees

Transforming flat register-based bytecode into readable high-level Java expressions relies heavily on instruction wrapping.

### Key Passes Involved in Wrapping
1. **`CodeShrinkVisitor`**: Inlines variables whose assignment has a single use, wrapping the assignment instruction directly into the usage site `[jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:30-76]`.
2. **`SimplifyVisitor`**: Simplifies expressions, converts assignments, and handles constructor/string optimizations `[jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:109-173]`.
3. **`TernaryMod`**: Converts `IfRegion` structures into `TernaryInsn` expressions by wrapping branch statements `[jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:65-146]`.
4. **`ConstInlineVisitor`**: Inlines literal constants and constant strings directly into instructions `[jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:50-116]`.

Sources: `[jadx-core/src/main/java/jadx/core/dex/visitors/shrink/CodeShrinkVisitor.java:30-146]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/SimplifyVisitor.java:109-173]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/regions/TernaryMod.java:65-146]`, `[jadx-core/src/main/java/jadx/core/dex/visitors/ConstInlineVisitor.java:50-116]`

---

## Instruction Utilities and Validation

JADX provides dedicated utility classes to manipulate and validate instructions safely:
- **`InsnRemover`**: Handles removal of instructions from basic blocks while unbinding arguments and result `SSAVar` instances to maintain structural integrity `[jadx-core/src/main/java/jadx/core/utils/InsnRemover.java:91-104]`.
- **`InsnUtils`**: Provides helper methods for searching instructions, retrieving constant values by argument or instruction, and checking instruction types `[jadx-core/src/main/java/jadx/core/utils/InsnUtils.java:57-114,129-142]`.
- **`DebugChecks`**: Validates IR consistency and SSA invariants during testing after visitor execution `[jadx-core/src/main/java/jadx/core/utils/DebugChecks.java:59-72]`.

Sources: `[jadx-core/src/main/java/jadx/core/utils/InsnRemover.java:91-178]`, `[jadx-core/src/main/java/jadx/core/utils/InsnUtils.java:57-114]`, `[jadx-core/src/main/java/jadx/core/utils/DebugChecks.java:59-72]`

---

# Page: Info Classes, Attributes and Metadata

# Info Classes, Attributes and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java](jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java](jadx-core/src/main/java/jadx/core/dex/attributes/AType.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AttrList.java](jadx-core/src/main/java/jadx/core/dex/attributes/AttrList.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java](jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java](jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/EmptyAttrStorage.java](jadx-core/src/main/java/jadx/core/dex/attributes/EmptyAttrStorage.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/CodeFeaturesAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/CodeFeaturesAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/EnumClassAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/EnumClassAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/SkipMethodArgsAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/SkipMethodArgsAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/info/AccessInfo.java](jadx-core/src/main/java/jadx/core/dex/info/AccessInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java](jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java](jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/InvokeNode.java](jadx-core/src/main/java/jadx/core/dex/instructions/InvokeNode.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/mods/ConstructorInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/mods/ConstructorInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/EnumVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/fixaccessmodifiers/PrepareAccessFlags.java](jadx-core/src/main/java/jadx/core/dex/visitors/fixaccessmodifiers/PrepareAccessFlags.java)
- [jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java](jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java)
- [jadx-core/src/main/java/jadx/core/utils/InsnUtils.java](jadx-core/src/main/java/jadx/core/utils/InsnUtils.java)
- [jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestLineNumbers2.java](jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestLineNumbers2.java)
- [jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestLineNumbers3.java](jadx-core/src/test/java/jadx/tests/integration/debuginfo/TestLineNumbers3.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumObfuscated.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumObfuscated.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums11.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums11.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassStaticFlagStripped.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestInnerClassStaticFlagStripped.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestStringConstructor.java](jadx-core/src/test/java/jadx/tests/integration/others/TestStringConstructor.java)
- [jadx-core/src/test/raung/enums/TestEnums11.raung](jadx-core/src/test/raung/enums/TestEnums11.raung)
- [jadx-core/src/test/smali/enums/TestEnumObfuscated.smali](jadx-core/src/test/smali/enums/TestEnumObfuscated.smali)
- [jadx-core/src/test/smali/inner/TestInnerClassStaticFlagStripped/a$b.smali](jadx-core/src/test/smali/inner/TestInnerClassStaticFlagStripped/a$b.smali)
- [jadx-core/src/test/smali/inner/TestInnerClassStaticFlagStripped/a.smali](jadx-core/src/test/smali/inner/TestInnerClassStaticFlagStripped/a.smali)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexAnnotationsConvert.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/sections/DexAnnotationsConvert.java)

</details>



This document describes the **Info classes** (`ClassInfo`, `MethodInfo`, `FieldInfo`), the `InfoStorage` system that manages metadata about classes, methods, and fields, the **Attribute system** (`AttributeStorage`, `AttrNode`, `AFlag`, `AType`), debug info handling, and the **Error and Comment reporting** subsystem (`ErrorsCounter`).

---

## Purpose and Architecture

The Info classes provide **immutable, deduplicated identity objects** that represent:
- **ClassInfo**: A class's type, package, name, and parent class.
- **MethodInfo**: A method's signature including name, parameters, and return type `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:15-24]()`.
- **FieldInfo**: A field's declaring class, name, and type `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-17]()`.

These objects serve as **canonical keys** throughout JADX, ensuring that references to the same entity share the same identity object. This is critical for efficient lookups, comparison operations, and memory usage.

**Key distinction**: Info classes store **metadata and identity**, while Node classes (`ClassNode`, `MethodNode`, `FieldNode`) store **full data and processing state**. Node classes inherit from `AttrNode` to store additional metadata through the `AttributeStorage` system `[jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:15-19](), [jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java:13-17]()`.

Sources: [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:15-25](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-17](), [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:15-19](), [jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java:13-17]()

---

## Info Classes Architecture

The following diagram shows how metadata classes relate to the heavy-weight node classes and the central storage.

**Metadata to Code Entity Mapping**
```mermaid
graph TB
    subgraph "InfoClasses[Identity and Metadata]"
        ClassInfo["ClassInfo<br/>type: ArgType<br/>name: String<br/>pkg: String<br/>parentClass: ClassInfo<br/>alias: String"]
        MethodInfo["MethodInfo<br/>name: String<br/>retType: ArgType<br/>argTypes: List&lt;ArgType&gt;<br/>declClass: ClassInfo<br/>shortId: String<br/>alias: String"]
        FieldInfo["FieldInfo<br/>name: String<br/>type: ArgType<br/>declClass: ClassInfo<br/>alias: String"]
    end
    
    subgraph "Storage and Deduplication"
        InfoStorage["InfoStorage<br/>classes: Map&lt;ArgType, ClassInfo&gt;<br/>uniqueMethods: Map&lt;MethodInfo, MethodInfo&gt;<br/>fields: Map&lt;FieldInfo, FieldInfo&gt;"]
    end
    
    subgraph "NodeClasses[Full Data]"
        ClassNode["ClassNode<br/>Contains: ClassInfo<br/>+ methods, fields<br/>+ AttributeStorage"]
        MethodNode["MethodNode<br/>Contains: MethodInfo<br/>+ instructions<br/>+ AttributeStorage"]
        FieldNode["FieldNode<br/>Contains: FieldInfo<br/>+ access flags<br/>+ AttributeStorage"]
    end
    
    ClassInfo -->|"stored in"| InfoStorage
    MethodInfo -->|"stored in"| InfoStorage
    FieldInfo -->|"stored in"| InfoStorage
    
    ClassNode -->|"holds reference to"| ClassInfo
    MethodNode -->|"holds reference to"| MethodInfo
    FieldNode -->|"holds reference to"| FieldInfo
    
    MethodInfo -->|"references"| ClassInfo
    FieldInfo -->|"references"| ClassInfo
```
Sources: [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:20-23](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:13-15](), [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:17-19](), [jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java:27-45]()

---

## MethodInfo

`MethodInfo` represents a method's signature. It is uniquely identified by its declaring class, name, parameter types, and return type `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:15-24]()`.

### Creation and Deduplication
Methods are often created from `IMethodRef` (provided by input plugins). JADX uses a `uniqId` system to quickly map plugin-level references to the internal `MethodInfo` stored in `InfoStorage` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:38-58]()`.

**MethodInfo Creation Flow**
```mermaid
graph TD
    Input["Input:<br/>IMethodRef"] --> fromRef["MethodInfo.fromRef()"]
    fromRef --> checkUniq["InfoStorage.getByUniqId()"]
    checkUniq -->|"found"| returnCached["Return cached MethodInfo"]
    checkUniq -->|"not found"| parseRef["Parse types and signature"]
    parseRef --> createNew["new MethodInfo()"]
    createNew --> dedupe["InfoStorage.putMethod()"]
    dedupe --> saveUniq["InfoStorage.putByUniqId()"]
    saveUniq --> returnNew["Return deduplicated MethodInfo"]
```
Sources: [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:38-58](), [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:81-93]()

### Identifier Generation
`MethodInfo` generates various identifiers used for indexing and code generation:
- `shortId`: Method name and parameter signatures (e.g., `test(ILjava/lang/String;)V`). Generated by `makeShortId()` `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:81-93]()`.
- `rawFullId`: Declaring class's raw name plus `shortId`. Used as a key in deobfuscation maps `[jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:34-34]()`.

Sources: [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:33-35](), [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:113-119]()

---

## FieldInfo

`FieldInfo` represents a field's identity. It combines the declaring class, the field name, and the `ArgType` `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:11-17]()`.

### Identification
A field's unique ID is generated by `getRawFullId()` which produces a string like: `com.example.Class.fieldName:Ljava/lang/String;`. This identifier is used by the deobfuscation system to store and retrieve field aliases `[jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:72-74]()`.

Sources: [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:72-74](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:64-70]()

---

## The Attribute System (`AttributeStorage` and `AttrNode`)

JADX uses a flexible attribute storage mechanism attached to code nodes via `AttrNode` `[jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java:13-17]()`. This allows passes and visitors to attach custom metadata without polluting core classes.

### AttributeStorage Structure
`AttributeStorage` manages two categories of metadata `[jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java:21-27]()`:
1. **Flags (`AFlag`)**: Boolean flags (set or not set), optimized using bitsets/enums (`EnumSet`) `[jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java:44-48]()`.
2. **Attributes (`IJadxAttribute`)**: Complex attribute instances associated with an `IJadxAttrType` (`AType`) key inside an `IdentityHashMap` `[jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java:45-50](), [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java:49-111]()`.

**Attribute Storage Layout**
```mermaid
graph TD
    AttrNode["AttrNode (e.g. ClassNode, MethodNode, InsnNode)"] --> Storage["AttributeStorage"]
    Storage --> Flags["Flags: EnumSet&lt;AFlag&gt;<br/>(e.g., SYNTHETIC, INLINE, DONT_GENERATE)"]
    Storage --> Attributes["Attributes: Map&lt;IJadxAttrType, IJadxAttribute&gt;<br/>(e.g., METHOD_OVERRIDE, JADX_COMMENTS, JADX_ERROR)"]
```
Sources: [jadx-core/src/main/java/jadx/core/dex/attributes/AttributeStorage.java:27-50](), [jadx-core/src/main/java/jadx/core/dex/attributes/AttrNode.java:13-25](), [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java:49-111]()

---

## Error and Comment Reporting (`ErrorsCounter`)

The `ErrorsCounter` utility class tracks and reports decompilation errors and warnings across nodes `[jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:21-29]()`.

### Error Handling Flow
- When an error occurs during processing, `ErrorsCounter.error(node, msg, throwable)` is invoked `[jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:30-32]()`.
- The node records a `JadxError` attribute via `addAttr(AType.JADX_ERROR, ...)` `[jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:68-68]()`.
- The error is logged with appropriate details (stack traces, overflow exceptions, method sizes if debug is enabled) `[jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:42-70]()`.
- `printReport()` provides a summary of all nodes containing errors or warnings at the end of decompilation `[jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:78-94]()`.

Sources: [jadx-core/src/main/java/jadx/core/utils/ErrorsCounter.java:21-111]()

---

## Deobfuscation and Aliasing

All Info classes support an aliasing system used for deobfuscation. When an identifier is renamed, the `alias` field is updated, but the original name is preserved for internal mapping.

### DeobfPresets
The `DeobfPresets` class manages the persistence of these aliases. It loads and saves `.jobf` files containing mappings in the format `type originalName = aliasName` `[jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:72-107]()`.

| Type Prefix | Entity | Example Entry |
|-------------|--------|---------------|
| `p` | Package | `p com.example.a = com.example.utils` |
| `c` | Class | `c Lcom/example/a; = MyClass` |
| `f` | Field | `f Lcom/a;.b:I = count` |
| `m` | Method | `m Lcom/a;.a()V = start` |

Sources: [jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:90-107](), [jadx-core/src/main/java/jadx/core/deobf/DeobfPresets.java:149-177]()

---

## Code Entity Space Bridge

The following diagram bridges the raw bytecode identifiers found in the input files to the high-level aliased names used in the generated Java source.

**Identifier Mapping Flow**
```mermaid
graph LR
    subgraph "BytecodeSpace[Input]"
        B_Cls["Lcom/app/a;"]
        B_Mth["a(Landroid/os/Bundle;)V"]
        B_Fld["b:I"]
    end

    subgraph "MetadataBridge[InfoClasses]"
        ClassInfo["ClassInfo<br/>rawName: Lcom/app/a;"]
        MethodInfo["MethodInfo<br/>shortId: a(Landroid/os/Bundle;)V"]
        FieldInfo["FieldInfo<br/>name: b"]
    end

    subgraph "JavaSourceSpace[Output]"
        U_Cls["MainActivity"]
        U_Mth["onCreate"]
        U_Fld["mState"]
    end

    B_Cls --> ClassInfo -->|"alias"| U_Cls
    B_Mth --> MethodInfo -->|"alias"| U_Mth
    B_Fld --> FieldInfo -->|"alias"| U_Fld
```
Sources: [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:152-158](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:48-54](), [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:76-83]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-commons/jadx-app-commons/README.md](jadx-commons/jadx-app-commons/README.md)
- [jadx-commons/jadx-app-commons/build.gradle.kts](jadx-commons/jadx-app-commons/build.gradle.kts)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonEnv.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java)
- [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java](jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxSystemInfo.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadProject.java)
- [jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java](jadx-core/src/main/java/jadx/core/clsp/ClspGraph.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodOverrideAttr.java](jadx-core/src/main/java/jadx/core/dex/attributes/nodes/MethodOverrideAttr.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/utils/MethodUtils.java](jadx-core/src/main/java/jadx/core/dex/nodes/utils/MethodUtils.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/OverrideMethodVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java](jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/input/InsnDataUtils.java](jadx-core/src/main/java/jadx/core/utils/input/InsnDataUtils.java)
- [jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsUsage.java](jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsUsage.java)
- [jadx-core/src/test/java/jadx/tests/integration/generics/TestUsageInGenerics.java](jadx-core/src/test/java/jadx/tests/integration/generics/TestUsageInGenerics.java)
- [jadx-gui/src/main/java/jadx/gui/JadxGUI.java](jadx-gui/src/main/java/jadx/gui/JadxGUI.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java](jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java](jadx-gui/src/main/java/jadx/gui/cache/code/disk/DiskCodeCache.java)
- [jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java](jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java)
- [jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java](jadx-gui/src/main/java/jadx/gui/plugins/quark/QuarkManager.java)
- [jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java](jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java](jadx-gui/src/main/java/jadx/gui/settings/ui/cache/CachesTable.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java](jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java)
- [jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java](jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java)
- [jadx-gui/src/main/java/jadx/gui/utils/NLS.java](jadx-gui/src/main/java/jadx/gui/utils/NLS.java)
- [jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java](jadx-gui/src/main/java/jadx/gui/utils/files/JadxFiles.java)
- [jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java](jadx-gui/src/main/java/jadx/gui/utils/shortcut/Shortcut.java)
- [jadx-gui/src/test/java/jadx/gui/TestI18n.java](jadx-gui/src/test/java/jadx/gui/TestI18n.java)
- [jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java](jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java)
- [jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java](jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java)
- [jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java](jadx-plugins-tools/src/main/java/jadx/plugins/tools/utils/PluginFiles.java)

</details>



## Purpose and Scope

The caching system in JADX provides a multi-tier storage architecture for decompiled code and cross-reference (usage) information. It enables fast access to previously processed classes, reduces redundant decompilation work, and manages memory pressure by offloading generated source code and internal data structures. This page details the implementation of `ICodeCache`, its concrete implementations (`InMemoryCodeCache`, `DiskCodeCache`, `BufferCodeCache`), cache configuration modes, memory management through node unloading, and cross-reference caching via `IUsageInfoCache` and `UsageInfoVisitor`.

Sources: [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java](), [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java]()

---

## Cache Architecture Overview

JADX employs a hierarchical caching strategy with two primary components: the **Code Cache** for decompiled source code and the **Usage Cache** for cross-reference information. The system is designed to be pluggable via interfaces, allowing different implementations based on environment (CLI vs. GUI) and resource constraints.

Title: Cache Consumer to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ClassDecompilation["ClassDecompilationEngine"]
        APIInterface["PublicAPIfaceLayer"]
        ProcessPipeline["DecompilationPipeline"]
    end
    
    subgraph "CodeEntitySpace"
        ClassNode["jadx.core.dex.nodes.ClassNode"]
        JavaClass["jadx.api.JavaClass"]
        ProcessClass["jadx.core.ProcessClass"]
        ICodeCache["jadx.api.ICodeCache"]
        IUsageInfoCache["jadx.api.IUsageInfoCache"]
    end

    ClassDecompilation --> ClassNode
    APIInterface --> JavaClass
    ProcessPipeline --> ProcessClass
    
    ClassNode --> ICodeCache
    JavaClass --> ICodeCache
    ProcessClass --> ICodeCache
```

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java]()

---

## Code Cache Implementations

The `ICodeCache` interface defines the contract for storing and retrieving `ICodeInfo` (the result of decompilation). In the GUI application, the mode is configurable via `CodeCacheMode`.

Title: Code Cache Hierarchy and Implementations
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ICodeCache["jadx.api.ICodeCache"]
        InMemoryCodeCache["jadx.gui.cache.code.memory.InMemoryCodeCache"]
        DiskCodeCache["jadx.gui.cache.code.disk.DiskCodeCache"]
        BufferCodeCache["jadx.gui.cache.code.BufferCodeCache"]
        NoOpCodeCache["jadx.api.impl.NoOpCodeCache"]
        CodeCacheMode["jadx.gui.cache.code.CodeCacheMode"]
    end

    ICodeCache --> InMemoryCodeCache
    ICodeCache --> DiskCodeCache
    ICodeCache --> BufferCodeCache
    ICodeCache --> NoOpCodeCache
    
    BufferCodeCache --> DiskCodeCache
    CodeCacheMode --> InMemoryCodeCache
    CodeCacheMode --> DiskCodeCache
    CodeCacheMode --> BufferCodeCache
```

### 1. InMemoryCodeCache
Stores decompiled code in a memory-based structure (typically a `ConcurrentHashMap`) in the JVM heap.
- **Persistence**: Session-only.
- **Performance**: Fastest access.
- **Use Case**: Small to medium projects where RAM is abundant.
- **GUI Label**: `preferences.codeCacheMode.memory` [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java:9-9]().

### 2. DiskCodeCache
Persists decompiled code to the file system using common directory structures defined in `JadxCommonFiles`.
- **Persistence**: Persistent across application restarts.
- **Mechanism**: Serializes code and metadata to files on disk [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:21-36]().
- **GUI Label**: `preferences.codeCacheMode.disk` [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java:11-11]().

### 3. BufferCodeCache
A hybrid implementation that acts as a memory buffer sitting in front of a `DiskCodeCache`.
- **Logic**: Provides immediate memory access for recently used classes while ensuring they are eventually persisted to disk via the wrapped `DiskCodeCache`.
- **GUI Label**: `preferences.codeCacheMode.diskWithCache` [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java:10-10]().

### 4. NoOpCodeCache
A dummy implementation that does not store anything.
- **Use Case**: Default for CLI to minimize overhead when saving all files to disk anyway.

Sources: [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java:9-11](), [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:21-36]()

---

## Cache Modes and Configuration

The cache behavior is controlled by settings passed via configuration adapters and command arguments. The `RootNode` maintains cache storage instances to hold various data during the execution lifecycle.

| Mode | Implementation | Description |
| :--- | :--- | :--- |
| `MEMORY` | `InMemoryCodeCache` | All data kept in RAM. |
| `DISK_WITH_CACHE` | `BufferCodeCache` | Data buffered in RAM and saved to Disk. |
| `DISK` | `DiskCodeCache` | Data saved directly to Disk. |

### Initialization Logic
The decompilation engine orchestrates the loading process. During initialization, root structures set up storage mechanisms and configure the active cache strategy.

Sources: [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java:8-39]()

---

## Memory Management: Node Unloading

To prevent `OutOfMemoryError` on large APKs, JADX supports unloading class data while retaining the ability to restore it from cache.

Title: Class Node Process States and Unloading
```mermaid
stateDiagram-v2
    direction LR
    [*] --> NOT_LOADED
    NOT_LOADED --> LOADED : "load()"
    LOADED --> PROCESS_STARTED : "DepthTraversal"
    PROCESS_STARTED --> PROCESS_COMPLETE : "finish visitors"
    PROCESS_COMPLETE --> GENERATED_AND_UNLOADED : "generateCode() + unload()"
    GENERATED_AND_UNLOADED --> NOT_LOADED : "force loading again"
```

- **LOADED**: Class bytecode is loaded into memory nodes.
- **PROCESS_COMPLETE**: All decompilation visitors have finished execution.
- **GENERATED_AND_UNLOADED**: Code has been generated and saved to cache; internal structures (instructions, regions) are cleared to save memory.

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:21-36]()

---

## GUI Cache Management

The JADX GUI provides settings and interfaces for managing disk caches.

Title: GUI Cache Management and Task Flow
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CachesTable["jadx.gui.settings.ui.cache.CachesTable"]
        CacheManager["jadx.gui.cache.manager.CacheManager"]
        ReloadProject["jadx.api.plugins.events.types.ReloadProject"]
    end

    CachesTable --> CacheManager
    CacheManager --> CalcSizeTask["calcSizeOfDirectory"]
    CacheManager --> DeleteTask["removeCacheEntry"]
    DeleteTask --> ReloadProject
```

- **Size Calculation**: Inspects directory structures to accurately report disk usage [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:21-36]().
- **Project Integration**: If cache entries for the currently open project are deleted, JADX triggers a reload event to ensure the UI stays consistent with the filesystem [jadx-api/src/main/java/jadx/api/plugins/events/types/ReloadProject.java]().

Sources: [jadx-commons/jadx-app-commons/src/main/java/jadx/commons/app/JadxCommonFiles.java:21-36]()

---

## Usage Info Cache

The Usage Cache tracks cross-references (XREFs) via `UsageInfo` and `UsageInfoVisitor`. It allows the engine to quickly find where a class, method, or field is referenced without re-scanning the entire bytecode input.

- **Initialization**: `UsageInfoVisitor.init(RootNode)` checks the usage cache provider and either applies cached usage data or builds it via `UsageInfo` [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:54-68]().
- **Application**: `UsageInfo.apply()` assigns the collected reference lists back to their respective nodes [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java:29-58]().

Sources: [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfoVisitor.java:54-68](), [jadx-core/src/main/java/jadx/core/dex/visitors/usage/UsageInfo.java:29-58]()

---

# Page: ZIP, Security and File Utilities

# ZIP, Security and File Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxAppCommon.java](jadx-cli/src/main/java/jadx/cli/JadxAppCommon.java)
- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/ZipReader.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/ZipReader.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/fallback/FallbackException.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/fallback/FallbackException.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/fallback/FallbackZipParser.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/fallback/FallbackZipParser.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/io/ByteBufferBackedInputStream.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/io/ByteBufferBackedInputStream.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/io/LimitedInputStream.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/io/LimitedInputStream.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/JadxZipEntry.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/JadxZipEntry.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/JadxZipParser.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/JadxZipParser.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/ZipDeflate.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/ZipDeflate.java)
- [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java](jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java)
- [jadx-core/src/main/java/jadx/api/plugins/utils/ZipSecurity.java](jadx-core/src/main/java/jadx/api/plugins/utils/ZipSecurity.java)
- [jadx-core/src/main/java/jadx/api/security/IJadxSecurity.java](jadx-core/src/main/java/jadx/api/security/IJadxSecurity.java)
- [jadx-core/src/main/java/jadx/api/security/JadxSecurityFlag.java](jadx-core/src/main/java/jadx/api/security/JadxSecurityFlag.java)
- [jadx-core/src/main/java/jadx/api/security/SanitizeType.java](jadx-core/src/main/java/jadx/api/security/SanitizeType.java)
- [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java](jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java)
- [jadx-core/src/main/java/jadx/core/export/TemplateFile.java](jadx-core/src/main/java/jadx/core/export/TemplateFile.java)
- [jadx-core/src/main/java/jadx/core/export/gen/SimpleJavaGradleGenerator.java](jadx-core/src/main/java/jadx/core/export/gen/SimpleJavaGradleGenerator.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-core/src/main/resources/export/android/app.build.gradle.tmpl](jadx-core/src/main/resources/export/android/app.build.gradle.tmpl)
- [jadx-core/src/main/resources/export/android/lib.build.gradle.tmpl](jadx-core/src/main/resources/export/android/lib.build.gradle.tmpl)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



This page covers JADX's infrastructure for archive parsing, path traversal protection, security policy management (`IJadxSecurity`), template-based Gradle project exports, and filesystem utilities (`FileUtils`). Central to archive processing is the custom `jadx-zip` module designed to handle malformed or obfuscated APK/ZIP files that standard Java libraries might fail to parse.

---

## 1. Custom ZIP Parsing (`jadx-zip`)

The `jadx-zip` module is a standalone implementation for reading ZIP archives. It provides multiple parsing strategies to ensure compatibility with various Android packaging quirks and malformed Central Directories.

### 1.1 Key Components and Data Flow

The system uses a tiered approach to archive access, orchestrated by `ZipReader` [jadx-api/plugins/utils/ZipSecurity.java:37-37]() and `JadxZipParser` [jadx-api/plugins/utils/ZipSecurity.java:18-18]().

| Class | Role |
| --- | --- |
| `ZipReader` | The primary entry point for reading ZIP files. It manages the lifecycle of the underlying parser and security configurations [jadx-api/plugins/utils/ZipSecurity.java:37-37](). |
| `JadxZipParser` | The default custom parser. It performs manual parsing of the ZIP Central Directory to handle non-standard archives [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/JadxZipParser.java:1-50](). |
| `FallbackZipParser` | A wrapper around `java.util.zip.ZipFile` used if the custom parser fails [jadx-commons/jadx-zip/src/main/java/jadx/zip/fallback/FallbackZipParser.java:1-30](). |
| `IZipEntry` | Interface representing a single entry (file) within the ZIP archive [jadx-api/plugins/utils/ZipSecurity.java:17-17](). |
| `ZipDeflate` | Handles decompression logic using `java.util.zip.Inflater` and `InflaterInputStream` [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/ZipDeflate.java:11-38](). |

Diagram: ZIP Parsing Pipeline
```mermaid
graph TD
    InputFile["Input File (APK/JAR/ZIP)"] --> ZipReader["ZipReader"]
    ZipReader --> JadxZipParser{"JadxZipParser"}
    JadxZipParser -- "Success" --> ZipEntries["List of IZipEntry"]
    JadxZipParser -- "Failure" --> FallbackParser["FallbackZipParser"]
    FallbackParser --> ZipEntries
    ZipEntries --> ZipDeflate["Decompression (ZipDeflate)"]
    ZipDeflate --> StreamOut["InputStream / byte[]"]
```
Sources: [jadx-api/plugins/utils/ZipSecurity.java:37-37](), [jadx-commons/jadx-zip/src/main/java/jadx/zip/parser/ZipDeflate.java:11-38](), [jadx-commons/jadx-zip/src/main/java/jadx/zip/ZipReader.java:1-50]()

### 1.2 Specialized Stream Handling
To optimize memory and performance, `jadx-zip` provides specialized input streams:
*   `LimitedInputStream`: Ensures that a stream cannot read beyond the declared entry size, preventing resource exhaustion [jadx-api/plugins/utils/ZipSecurity.java:76-76]().
*   `ByteBufferBackedInputStream`: Allows streaming data directly from a memory-mapped `ByteBuffer` without extra copying [jadx-commons/jadx-zip/src/main/java/jadx/zip/io/ByteBufferBackedInputStream.java:1-25]().

Sources: [jadx-api/plugins/utils/ZipSecurity.java:71-78](), [jadx-commons/jadx-zip/src/main/java/jadx/zip/io/ByteBufferBackedInputStream.java:1-25]()

---

## 2. ZipSecurity & Path Traversal Protection

The `JadxZipSecurity` class implements `IJadxZipSecurity` to protect JADX from malicious archives designed to exploit path traversal vulnerabilities or memory exhaustion via ZIP bombs [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:13-136](). Security checks can be bypassed or tuned using environment variables like `JADX_DISABLE_ZIP_SECURITY` and `JADX_ZIP_MAX_ENTRIES_COUNT` [jadx-api/plugins/utils/ZipSecurity.java:31-33]().

### 2.1 Path Traversal Validation
JADX validates every entry name to ensure it does not attempt to write outside the intended output directory:
*   **Quick Pre-Check**: Checks for `../` or `..\` token sequences [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:55-60]().
*   **NIO Path Resolution**: Resolves paths against the current working directory (`CWD`) and verifies that the resulting normalized path starts with `CWD`, rejecting absolute paths and directory escapes [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:61-82]().

### 2.2 ZIP Bomb Detection
The `isZipBomb(IZipEntry entry)` check prevents decompression of entries with suspicious compression ratios:
*   **Thresholds**: Entries with an uncompressed size greater than `zipBombMinUncompressedSize` (default 25 MB) are checked against a `zipBombDetectionFactor` (default 100) [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:24-29]().
*   **Entry Count Limits**: Limits total entries processed to `maxEntriesCount` (default 100,000) [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:30-30]().

Sources: [jadx-api/plugins/utils/ZipSecurity.java:30-92](), [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:13-136]()

---

## 3. The `IJadxSecurity` API

Beyond ZIP archives, JADX centralizes security policies through the `IJadxSecurity` interface, implemented by `jadx.api.security.impl.JadxSecurity` [jadx-core/src/main/java/jadx/api/security/IJadxSecurity.java:1-27](), [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:27-140]().

### 3.1 Security Flags (`JadxSecurityFlag`)
Behavior is governed by an `EnumSet<JadxSecurityFlag>` [jadx-core/src/main/java/jadx/api/security/JadxSecurityFlag.java:1-20]():
*   `VERIFY_APP_PACKAGE`: Validates app package identifiers [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:69-76]().
*   `SECURE_XML_PARSER`: Configures `DocumentBuilderFactory` to disallow DOCTYPE declarations, external DTDs, and general/parameter entities to prevent XXE attacks [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:121-139]().
*   `SECURE_ZIP_READER`: Enforces `JadxZipSecurity` checks instead of `DisabledZipSecurity` [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:30-36]().
*   `SANITIZE_STRINGS`: Sanitizes user-supplied or metadata strings for target formats like Gradle scripts [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:79-100]().

Sources: [jadx-core/src/main/java/jadx/api/security/IJadxSecurity.java:1-27](), [jadx-core/src/main/java/jadx/api/security/JadxSecurityFlag.java:1-20](), [jadx-core/src/main/java/jadx/api/security/impl/JadxSecurity.java:27-140]()

---

## 4. Gradle Export Templates

JADX supports exporting decompiled Android applications and libraries into complete, buildable Gradle project structures. This system relies on template parsing and manifest parsing.

### 4.1 `TemplateFile` Engine
The `TemplateFile` class parses template files (stored in resources such as `app.build.gradle.tmpl` and `lib.build.gradle.tmpl`) [jadx-core/src/main/resources/export/android/app.build.gradle.tmpl:1-43](), [jadx-core/src/main/resources/export/android/lib.build.gradle.tmpl:1-36]().
*   **Syntax**: Variables are enclosed in double curly braces (`{{variable}}`) [jadx-core/src/main/java/jadx/core/export/TemplateFile.java:19-24]().
*   **Sanitization**: Values are automatically sanitized unless escaped with `{{!!variable}}` [jadx-core/src/main/java/jadx/core/export/TemplateFile.java:21-24]().

Diagram: Gradle Template Generation Pipeline
```mermaid
graph TD
    ResList["ResourceFile List"] --> GradleGen["AndroidGradleGenerator"]
    GradleGen --> ManifestParser["AndroidManifestParser"]
    ManifestParser --> AppParams["ApplicationParams (minSdk, targetSdk, etc.)"]
    AppParams --> TemplateEngine["TemplateFile Engine"]
    TemplateEngine --> GradleFiles["build.gradle / settings.gradle / gradle.properties"]
```
Sources: [jadx-core/src/main/java/jadx/core/export/TemplateFile.java:25-170](), [jadx-core/src/main/resources/export/android/app.build.gradle.tmpl:1-43]()

---

## 5. File Utilities (`FileUtils`)

The `FileUtils` utility class (`jadx.core.utils.files.FileUtils`) manages low-level file and directory operations across JADX, including temporary directory isolation, stream copying, jar packaging, and recursive directory deletion.

### 5.1 Key Functions
*   **Temp Root Directory Management**: `updateTempRootDir(Path newTempRootDir)` and `createTempRootDir()` initialize isolated temporary working spaces (`jadx-instance-`, `jadx-tmp-`) that are marked for deletion on exit [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:55-81]().
*   **Directory Expansion**: `expandDirs(List<Path> paths)` traverses input paths and flattens directory hierarchies into regular files [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:99-109]().
*   **JAR Construction**: `addFileToJar(JarOutputStream jar, File source, String entryName)` streams and records individual files into JAR outputs [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:119-128]().
*   **Safe Directory Creation & Deletion**: `makeDirs(File dir)` and `deleteDir(Path dir)` provide synchronized directory creation and parallelized recursive file deletion [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:144-152](), [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:169-221]().

Sources: [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:55-221]()

---

## 6. Architectural Integration

The following diagram links high-level classes to the security, ZIP, and export utility subsystems.

Diagram: Security and File Utilities Component Architecture
```mermaid
classDiagram
    class JadxDecompiler {
        +load()
        +getZipReader()
    }
    class ZipReader {
        +visitEntries(File file, Function visitor)
        +readEntries(File file, BiConsumer visitor)
    }
    class JadxZipSecurity {
        +isValidEntry(IZipEntry entry)
        +isValidEntryName(String entryName)
        +isZipBomb(IZipEntry entry)
    }
    class FileUtils {
        +expandDirs(List paths)
        +makeDirs(File dir)
        +deleteDir(Path dir)
    }
    class TemplateFile {
        +add(String name, Object val)
        +save(File outFile)
    }

    JadxDecompiler --> ZipReader : "uses for input loading"
    ZipReader --> JadxZipSecurity : "delegates zip checks"
    JadxDecompiler --> FileUtils : "manages temporary files"
    TemplateFile --> FileUtils : "writes template output"
```
Sources: [jadx-api/plugins/utils/ZipSecurity.java:30-92](), [jadx-commons/jadx-zip/src/main/java/jadx/zip/security/JadxZipSecurity.java:13-136](), [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:55-221](), [jadx-core/src/main/java/jadx/core/export/TemplateFile.java:25-170]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)

</details>



The JADX testing framework provides a robust infrastructure for validating decompiler correctness. It enables end-to-end verification by compiling Java source code into DEX/JAR, decompiling it back to Java, and performing both static assertions on the resulting code and functional verification via reflection.

## Overview

The framework is built around the `IntegrationTest` base class, which orchestrates the lifecycle of a test from environment setup to final assertions.

Diagram: Testing Framework Architecture Overview
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserTest["Developer writes Test Class"]
        Verify["Verify Logic & Structure"]
    end

    subgraph "Code Entity Space"
        direction TB
        IT["IntegrationTest [jadx.tests.api.IntegrationTest]"]
        TC["TestCompiler [jadx.tests.api.compiler.TestCompiler]"]
        JD["JadxDecompiler [jadx.api.JadxDecompiler]"]
        
        UserTest --> IT
        IT -->|"compiles via"| TC
        TC -->|"provides input to"| JD
        JD -->|"generates"| ClassNode["ClassNode [jadx.core.dex.nodes.ClassNode]"]
        ClassNode -->|"verified by"| JCA["JadxCodeAssertions"]
        Verify --> JCA
    end
```
Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-132]()

## Infrastructure Components

The testing system is split into two primary areas: the integration infrastructure and utility/assertion extensions. As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages.

### Integration Test Infrastructure
The core of the framework is `IntegrationTest`. It manages a temporary directory for build artifacts and configures `JadxArgs` with strict settings for testing, such as enabling debug comments and SSA consistency checks [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:134-160](). 

Subclasses like `SmaliTest` and `RaungTest` allow testing alternate input formats directly without compiling Java source code [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java:19-36]().

For details, see [Integration Test Infrastructure](#9.1).

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:134-160](), [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java:19-36]()

### Test Utilities and Assertions
JADX uses specialized utilities and fluent assertions to ensure the decompiler's internal state remains valid throughout the transformation pipeline, validating constraints such as SSA consistency using `DebugChecks` [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:56-57]().

For details, see [Test Utilities and Assertions](#9.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:56-57]()

## Testing Workflow

A typical JADX test involves defining a target class as an inner static class, which JADX then compiles, decompiles, and verifies through structured execution steps.

Diagram: Decompilation Test Execution Workflow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        DefineTest["Define Test Class"]
        ExecuteTest["Run JUnit Test"]
    end

    subgraph "Code Entity Space"
        direction TB
        ClassNodeInput["RootNode [jadx.core.dex.nodes.RootNode]"]
        DecompileMethod["JavaClass.getCodeInfo() [jadx.api.JavaClass]"]
        AssertOutput["assertThat() Assertions"]

        DefineTest --> ClassNodeInput
        ClassNodeInput --> DecompileMethod
        DecompileMethod --> AssertOutput
        AssertOutput --> ExecuteTest
    end
```
Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:187-205](), [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:141-152]()

## Execution and Verification

### Static Verification
Tests use assertions on the `ClassNode` or the generated code string to verify the decompiler's structural output. This ensures that high-level constructs like control flow regions, expressions, and assignments are correctly reconstructed.

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:187-205]()

### Functional Verification (Auto-Check)
If the test class contains a method named `check()`, the framework can perform a functional "round-trip" verification:
1. The framework identifies the `check` method name constant [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:105-105]().
2. It executes the logic on the original compiled bytecode.
3. It compiles the **decompiled** source code generated by JADX.
4. It executes the `check()` method on the re-compiled class to ensure the decompiler did not break program semantics.

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:105-105](), [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:137-160]()

---

# Page: Integration Test Infrastructure

# Integration Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/test/java/jadx/cli/TestInput.java](jadx-cli/src/test/java/jadx/cli/TestInput.java)
- [jadx-cli/src/test/resources/samples/HelloWorld.smali](jadx-cli/src/test/resources/samples/HelloWorld.smali)
- [jadx-cli/src/test/resources/samples/defpkg.smali](jadx-cli/src/test/resources/samples/defpkg.smali)
- [jadx-cli/src/test/resources/samples/hello.dex](jadx-cli/src/test/resources/samples/hello.dex)
- [jadx-cli/src/test/resources/samples/resources-only.apk](jadx-cli/src/test/resources/samples/resources-only.apk)
- [jadx-core/src/main/java/jadx/core/dex/visitors/FixSwitchOverEnum.java](jadx-core/src/main/java/jadx/core/dex/visitors/FixSwitchOverEnum.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/MoveInlineVisitor.java)
- [jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java](jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java)
- [jadx-core/src/test/java/jadx/tests/api/RaungTest.java](jadx-core/src/test/java/jadx/tests/api/RaungTest.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/ClassFileManager.java](jadx-core/src/test/java/jadx/tests/api/compiler/ClassFileManager.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/DynamicClassLoader.java](jadx-core/src/test/java/jadx/tests/api/compiler/DynamicClassLoader.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/JavaClassObject.java](jadx-core/src/test/java/jadx/tests/api/compiler/JavaClassObject.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/JavaUtils.java](jadx-core/src/test/java/jadx/tests/api/compiler/JavaUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/StringJavaFileObject.java](jadx-core/src/test/java/jadx/tests/api/compiler/StringJavaFileObject.java)
- [jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java](jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java)
- [jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java](jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions14.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions14.java)
- [jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions22.java](jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions22.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestSwitchOverEnum.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestSwitchOverEnum.java)
- [jadx-core/src/test/smali/enums/TestSwitchOverEnum/Count.smali](jadx-core/src/test/smali/enums/TestSwitchOverEnum/Count.smali)
- [jadx-core/src/test/smali/enums/TestSwitchOverEnum/TestSwitchOverEnum.smali](jadx-core/src/test/smali/enums/TestSwitchOverEnum/TestSwitchOverEnum.smali)

</details>



The integration test infrastructure in JADX provides a comprehensive testing framework designed to verify the correctness of the multi-stage decompilation pipeline. It supports writing tests in Java source code, Smali assembly, or Raung, compiling them into bytecode or DEX, decompiling them back through `JadxDecompiler`, and asserting structural correctness or runtime execution behavior.

Sources: `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java]()`, `[jadx-core/src/test/java/jadx/tests/api/SmaliTest.java]()`

## IntegrationTest Base Class

The `IntegrationTest` abstract class serves as the primary base for the JADX testing suite. It manages test execution lifecycles using JUnit 5, initializing deterministic configuration parameters in `@BeforeEach` and cleaning up compilation and decompiler resources in `@AfterEach`.

### Lifecycle and Data Flow

1. **Initialization**: `IntegrationTest.init()` configures `JadxArgs` with deterministic settings (e.g., single thread count, predictable string formatting, disabled deobfuscation by default).
2. **Compilation**: Source files are compiled using `TestCompiler` `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:32-148]()` into `.class` or `.dex` files.
3. **Loading and Decompilation**: Loaded via `JadxDecompiler` and processed via `RootNode`.
4. **Assertion**: Decompiled code structures are verified using fluent assertions.

### Data Flow Diagram: Test Preparation to Decompilation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestJavaSourceCode"] --> B["IntegrationTest.getClassNode"]
    end

    subgraph "CodeEntitySpace"
        B --> C["TestCompiler.compileFiles"]
        C --> D["JadxDecompiler.load"]
        D --> E["RootNode.loadClasses"]
        E --> F["ClassNode"]
    end

    subgraph "VerificationSpace"
        F --> G["ClassNode.decompile"]
        G --> H["JadxCodeAssertions.assertThat"]
    end
```
Sources: `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:56-66]()`, `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java]()`

## TestCompiler and Compilation Pipeline

`TestCompiler` manages the translation of Java source files or `ClassNode` instances into compiled class files or in-memory class representations using either the system Java compiler or the Eclipse ECJ compiler `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:32-54]()`.

### Key Compilation Functions

* `TestCompiler.compileFiles()`: Compiles raw Java source files into class files placed in a temporary directory `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:56-66]()`.
* `TestCompiler.compileNodes()`: Compiles `ClassNode` objects directly from string source representation `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:68-74]()`.
* `TestCompiler.invoke()`: Instantiates compiled test classes via reflection and invokes methods to verify runtime behavior `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:114-128]()`.

Sources: `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:32-148]()`, `[jadx-core/src/test/java/jadx/tests/api/compiler/ClassFileManager.java:15-47]()`

## Test Profiles and Parameterized Testing

JADX tests utilize the `TestProfile` enumeration and `@TestWithProfiles` annotation to execute integration tests across different compiler versions, target Java bytecode versions (e.g., Java 8, 11, 17), and dex compilers (`dx` vs `d8`) `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:7-73]()`.

* `DX_J8`: Targets Java 8 using the legacy `dx` toolchain `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:8-11]()`.
* `D8_J8` / `D8_J11`: Targets Java 8 or 11 using the `d8` toolchain `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:12-19]()`.
* `D8_J11_DESUGAR`: Enables D8 desugaring options via plugin configuration `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:20-25]()`.
* `JAVA` / `JAVA8` / `JAVA11` / `JAVA17`: Pure Java source compilation profiles without DEX conversion step `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:26-42]()`.

Sources: `[jadx-core/src/test/java/jadx/tests/api/extensions/profiles/TestProfile.java:7-73]()`, `[jadx-core/src/test/java/jadx/tests/integration/conditions/TestConditions22.java:57-65]()`

## Specialized Test Formats: SmaliTest and RaungTest

In addition to standard Java source compilation, JADX supports specialized low-level bytecode formats to test edge cases, custom instructions, and obfuscation workarounds.

### SmaliTest

`SmaliTest` extends `IntegrationTest` to load and test Smali assembly files.
* **Input Enforcement**: Automatically enforces DEX input mode since Smali represents DEX bytecode.
* **File Resolution**: Resolves `.smali` files from the test resources directory.
* **Loading**: Parses Smali directories into `ClassNode` structures via `RootNode`.

Sources: `[jadx-core/src/test/java/jadx/tests/api/SmaliTest.java]()`

### RaungTest

`RaungTest` provides equivalent testing infrastructure for Raung-formatted files, configuring Java input loading by default and locating `.raung` files in test source trees `[jadx-core/src/test/java/jadx/tests/api/RaungTest.java:17-85]()`.

Sources: `[jadx-core/src/test/java/jadx/tests/api/RaungTest.java:17-85]()`

## Compilation and Execution Verification

Tests can verify not only that the decompiled text matches expected strings, but also that the logic remains executable and functionally identical to the original input.

### Execution Verification Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestLogicVerification"] --> B["IntegrationTest.invoke"]
    end

    subgraph "CodeEntitySpace"
        B --> C["TestCompiler.getClass"]
        C --> D["TestCompiler.getMethod"]
        D --> E["Method.invoke"]
    end

    subgraph "AssertionSpace"
        E --> F["Assertions.assertThat"]
    end
```
Sources: `[jadx-core/src/test/java/jadx/tests/api/compiler/TestCompiler.java:106-128]()`, `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java]()`

---

# Page: Test Utilities and Assertions

# Test Utilities and Assertions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/dex/nodes/ProcessState.java](jadx-core/src/main/java/jadx/core/dex/nodes/ProcessState.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/utils/SelectFromDuplicates.java](jadx-core/src/main/java/jadx/core/dex/nodes/utils/SelectFromDuplicates.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/SwitchOverStringVisitor.java)
- [jadx-core/src/test/java/jadx/core/dex/nodes/utils/SelectFromDuplicatesTest.java](jadx-core/src/test/java/jadx/core/dex/nodes/utils/SelectFromDuplicatesTest.java)
- [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java](jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java](jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java)
- [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java](jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsMix.java](jadx-core/src/test/java/jadx/tests/integration/annotations/TestAnnotationsMix.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums2.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnums2.java)
- [jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumsInterface.java](jadx-core/src/test/java/jadx/tests/integration/enums/TestEnumsInterface.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass13.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass13.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass2.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass2.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass3.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass3.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass4.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass4.java)
- [jadx-core/src/test/java/jadx/tests/integration/loops/TestArrayForEachNegative.java](jadx-core/src/test/java/jadx/tests/integration/loops/TestArrayForEachNegative.java)
- [jadx-core/src/test/java/jadx/tests/integration/others/TestClassReGen.java](jadx-core/src/test/java/jadx/tests/integration/others/TestClassReGen.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings2.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings2.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings4.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings4.java)
- [jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings5.java](jadx-core/src/test/java/jadx/tests/integration/switches/TestSwitchOverStrings5.java)
- [jadx-core/src/test/smali/switches/TestSwitchOverStrings4.smali](jadx-core/src/test/smali/switches/TestSwitchOverStrings4.smali)
- [jadx-core/src/test/smali/switches/TestSwitchOverStrings5.smali](jadx-core/src/test/smali/switches/TestSwitchOverStrings5.smali)

</details>



## Purpose and Scope
This page documents the specialized testing infrastructure used by JADX to verify decompilation quality, maintain IR consistency, assert code patterns via fluent assertions (`JadxCodeAssertions`), validate error-free outputs (`TestUtils.checkCode`), and run external integration test suites (`BaseExternalTest`).

---

## JadxCodeAssertions
`JadxCodeAssertions` is a fluent assertion engine built on AssertJ for validating decompiled Java source code [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:10-17](). It enables concise checks for code matching, occurrence counting, lines, blocks, and sequence validation.

### Key Assertion Methods
- `containsOne(String substring)`: Asserts exactly one occurrence of a substring [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:25-27]().
- `countString(int count, String substring)`: Counts occurrences of a substring [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:29-36]().
- `containsLine(int indent, String line)`: Asserts a line exists with specific indentation [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:42-44]().
- `containsLines(int commonIndent, String... lines)`: Asserts multiple lines with a shared indentation [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:55-73]().
- `doesNotContainSubsequence(CharSequence... values)`: Ensures a sequence of strings does not appear in order [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:75-88]().
- `oneOf(Function<JadxCodeAssertions, JadxCodeAssertions>... checks)`: Higher-order assertion ensuring exactly one check succeeds [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:124-141]().

**Code Assertion Workflow (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestReq["Test Requirement"] -->|"Assert Code Contains Lines"| AssertionCall
    end

    subgraph "CodeEntitySpace"
        AssertionCall["JadxAssertions.assertThat(String code)"] -->|"wraps"| CodeAssert["JadxCodeAssertions"]
        CodeAssert --> ContainsLines["containsLines(int commonIndent, String... lines)"]
        ContainsLines --> IndentUtil["TestUtils.indent(int)"]
        ContainsLines --> StringMatch["contains(String searchLine)"]
        StringMatch --> FailCheck{"Match Success?"}
        FailCheck -->|"No"| FailHandler["Failures.instance().failure(...)"]
        FailCheck -->|"Yes"| ReturnSelf["Return JadxCodeAssertions"]
    end
```
Sources: [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:17-88](), [jadx-core/src/test/java/jadx/tests/api/utils/assertj/JadxCodeAssertions.java:124-141](), [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:29-47]()

---

## TestUtils and Consistency Checks
`TestUtils` provides foundational helper functions for tests, including indentation generation, string counting, resource file loading, and code validation via `checkCode(ClassNode cls, boolean allowWarnInCode)` [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:23-85]().

### Invariant Validation
`TestUtils.checkCode` inspects `ClassNode` and its constituent `MethodNode` instances to ensure:
1. Absence of `AFlag.INCONSISTENT_CODE` and `AType.JADX_ERROR` flags [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:49-63]().
2. Level-appropriate check on comments via `hasErrors` (disallowing `CommentsLevel.WARN` when warnings are not permitted) [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:65-76]().
3. Final generated code strings do not contain `"inconsistent"` or `"JADX ERROR"` text blocks unless explicitly permitted [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:57-63]().

Sources: [jadx-core/src/test/java/jadx/tests/api/utils/TestUtils.java:23-85]()

---

## External Test Infrastructure (`BaseExternalTest`)
`BaseExternalTest` is an abstract test helper designed for testing large real-world APKs, DEX files, or JAR samples outside of small unit tests [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java:23-26]().

### Core Components and Methods
- `prepare(File input)` / `prepare(String inputFile)`: Configures a `JadxArgs` instance with output directories, skipping file/resource saves, enabling inconsistent code display, and setting comments level to `DEBUG` [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java:30-43]().
- `decompile(JadxArgs jadxArgs, String clsPatternStr, String mthPatternStr)`: Initializes `JadxDecompiler`, loads input files, processes specific class/method patterns or saves all classes, and verifies error counts [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java:53-64]().
- `processByPatterns` and `processCls`: Locate specific classes in the `RootNode`, trigger loading and decompilation, check IR consistency via `checkCode`, and print debug output [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java:66-110]().

**External Test Decompilation Flow (Natural Language to Code Entity Space)**
```mermaid
sequenceDiagram
    participant TestScript as "BaseExternalTest"
    participant ArgsBuilder as "JadxArgs"
    participant DecompilerEngine as "JadxDecompiler"
    participant RootGraph as "RootNode"
    participant TargetClass as "ClassNode"

    TestScript->>ArgsBuilder: prepare(input)
    TestScript->>DecompilerEngine: decompile(args, clsPatternStr, mthPatternStr)
    DecompilerEngine->>DecompilerEngine: load()
    alt Class Pattern Specified
        DecompilerEngine->>RootGraph: getClasses(true)
        RootGraph-->>DecompilerEngine: ClassNode list
        DecompilerEngine->>TargetClass: load() & decompile()
        TargetClass->>TestScript: checkCode(classNode, false)
    else No Pattern
        DecompilerEngine->>DecompilerEngine: save()
    end
    DecompilerEngine->>DecompilerEngine: printErrorsReport()
```
Sources: [jadx-core/src/test/java/jadx/tests/external/BaseExternalTest.java:23-146]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/core/Consts.java](jadx-core/src/main/java/jadx/core/Consts.java)
- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java](jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java](jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java)
- [jadx-core/src/main/java/jadx/core/utils/BlockUtils.java](jadx-core/src/main/java/jadx/core/utils/BlockUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugUtils.java](jadx-core/src/main/java/jadx/core/utils/DebugUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java)
- [jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali](jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within JADX. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific implementation details.

---

## Core Decompilation Concepts

### Node Hierarchy
JADX represents the structure of the input files using a hierarchical "Node" system. These nodes store both the structural data and the attributes discovered during the visitor pipeline.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **RootNode** | The central registry and entry point for a decompilation session. It holds global configuration, class maps, and resource storage. | `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-90]()` |
| **ClassNode** | Represents a single class. It contains methods, fields, and inner classes. It manages its own `ProcessState`. | `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-87]()` |
| **MethodNode** | Represents a method within a class. It contains the instructions, blocks, and final region structure. | `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-96]()` |
| **FieldNode** | Represents a field within a class. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:63-63]()` |

Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-90]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-87]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-96]`

### IR (Intermediate Representation) Levels
JADX transforms code through several levels of abstraction, referred to as different IRs.

*   **Instructions IR**: The initial flat list of `InsnNode` objects decoded from bytecode by `InsnDecoder`.
*   **Blocks IR**: A Control Flow Graph (CFG) where instructions are grouped into `BlockNode` units connected by edges.
*   **Regions IR**: A hierarchical structure where blocks are grouped into high-level Java constructs (If, Loop, Try/Catch) represented by `IRegion`.

Title: IR Transformation Flow
```mermaid
graph TD
    subgraph "BytecodeSpace"
        A["ICodeReader"] -->|"InsnDecoder.process()"| B["InsnNodeArray"]
    end

    subgraph "BlockIRSpace"
        B -->|"BlockSplitter"| C["BlockNodeCFG"]
        C -->|"SSATransform"| D["SSAVarVariables"]
    end

    subgraph "RegionIRSpace"
        D -->|"RegionMakerVisitor"| E["IRegionHierarchy"]
    end

    subgraph "JavaSpace"
        E -->|"ClassGenAndMethodGen"| F["JavaSourceCode"]
    end
```
Sources: `[jadx-core/src/main/java/jadx/core/Jadx.java:122-173]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:171-177]()`

---

## Technical Jargon & Abbreviations

### SSA (Static Single Assignment)
A property of the IR where every variable is assigned exactly once. JADX performs an `SSATransform` to convert registers into `SSAVar` instances, which simplifies type inference and optimization passes.
*   **Implementation**: `SSATransform` is added to the visitor list in `Jadx.getRegionsModePasses`.
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/Jadx.java:144-144]()`.

### Visitor Pipeline
The sequence of `IDexTreeVisitor` implementations that process the `RootNode`. Passes are divided into "Pre-Decompile" (global analysis) and "Decompile" (method-specific) stages.
*   **Orchestrator**: `ProcessClass` executes the pipeline for each class.
*   **Key Function**: `[jadx-core/src/main/java/jadx/core/Jadx.java:88-100]()` defines the lists of visitors based on `DecompilationMode`.

### Deobfuscation Alias
JADX distinguishes between the "Original Name" (from bytecode) and the "Alias" (the name that will appear in generated code). If deobfuscation is enabled, `NameMapper` generates new aliases for cryptic identifiers.
*   **Implementation**: `ClassInfo`, `MethodInfo`, and `FieldInfo` all provide alias management.
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-197]()` shows usage of aliases during class declaration generation.

### Attribute Storage
A mechanism to attach metadata to any Node without changing the class structure. Attributes (e.g., `AFlag`, `AType`) signal to later passes or code generators that specific logic should be applied (e.g., `AFlag.DONT_GENERATE`).
*   **Base Class**: `NotificationAttrNode` (extended by `ClassNode`, `MethodNode`, etc.).
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-60]()`.

Sources: `[jadx-core/src/main/java/jadx/core/Jadx.java:88-120]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-60]()`, `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-197]()`

---

## Domain Concepts

### Resource Processing
Android-specific decoding of binary files into human-readable formats.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **ARSC** | The `resources.arsc` file containing the resource table. | `[jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java:1]()` |
| **Binary XML** | Compiled XML format used in APKs (e.g., `AndroidManifest.xml`). | `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:1]()` |
| **String Pool** | A block in binary XML or ARSC containing all unique strings. | `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java:1]()` |
| **ManifestAttributes** | Interprets Android-specific integer constants in the manifest. | `[jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1]()` |

Title: Resource Data Flow
```mermaid
graph LR
    subgraph "InputSpace"
        A["InputStreamBinaryXML"]
    end

    subgraph "ParsingLogic"
        B["ParserStream"] --> C["BinaryXMLParser"]
        C --> D["BinaryXMLStringsPool"]
        C --> E["ValuesParserResIDs"]
    end

    subgraph "OutputSpace"
        F["ICodeWriter"] --> G["HumanReadableXML"]
    end

    A --> B
    E -->|"resolve ID to name"| C
    C --> F
```
Sources: `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:1]()`, `[jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:1]()`

### Instruction Wrapping
The process of nesting instructions to create complex expressions. For example, converting `s1 = a + b; s2 = s1 * c;` into `(a + b) * c`.
*   **Entity**: `InsnWrapArg` is an argument that contains another `InsnNode`.
*   **Implementation**: `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:138-147]()`.

### Fallback Mode
A decompilation mode that skips complex structural analysis (Region building) and outputs a linear representation of instructions with `goto` statements.
*   **Trigger**: User flag `--fallback` or a `JadxRuntimeException` during normal processing.
*   **Implementation**: `[jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-67]()`, `[jadx-core/src/main/java/jadx/core/dex/visitors/FallbackModeVisitor.java:1]()`.

Sources: `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:138-147]()`, `[jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-67]()`, `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-118]()`

### Integration Testing Infrastructure
The testing framework used to verify decompilation accuracy by compiling Java source, decompiling the resulting DEX, and executing assertions.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **IntegrationTest** | Base class for tests that automate the full compile-decompile-verify cycle. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-88]()` |
| **check()** | A magic method name in test classes that is automatically executed by the test runner after decompilation. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:101-105]()` |
| **JadxDecompiler** | The primary orchestrator for library-mode usage, also used in tests to load files. | `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-95]()` |

Title: Test Execution Flow
```mermaid
graph TD
    subgraph "TestPreparation"
        A["IntegrationTestGetClassNode"] -->|"JavaUtilsCompile"| B["DEXFiles"]
    end

    subgraph "DecompilationPhase"
        B -->|"JadxDecompilerLoad"| C["RootNode"]
        C -->|"ProcessClassProcess"| D["DecompiledJavaSource"]
    end

    subgraph "VerificationPhase"
        D -->|"TestCompilerCompile"| E["LoadedClass"]
        E -->|"ReflectionInvokeCheck"| F["TestAssertions"]
    end
```
Sources: `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-132]()`, `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-139]()`