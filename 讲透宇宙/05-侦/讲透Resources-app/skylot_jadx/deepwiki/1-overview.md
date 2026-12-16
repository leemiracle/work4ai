<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 1 Overview · fetched 2026-11-16 -->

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

