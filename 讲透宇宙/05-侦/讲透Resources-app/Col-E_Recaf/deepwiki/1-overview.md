<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java](recaf-core/src/main/java/software/coley/recaf/Bootstrap.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitCodes.java](recaf-core/src/main/java/software/coley/recaf/ExitCodes.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java](recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java](recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java](recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java)
- [recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java](recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java](recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java](recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java](recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java)
- [recaf-ui/src/main/java/software/coley/recaf/Main.java](recaf-ui/src/main/java/software/coley/recaf/Main.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java](recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java)

</details>



Recaf is a modern Java bytecode editor designed to make working with compiled Java applications accessible and intuitive by abstracting away the complexities of bytecode manipulation. This document provides a high-level introduction to Recaf, its purpose, and key features.

## Purpose and Scope

Recaf serves as a tool for analyzing, editing, and transforming Java and Android bytecode. It aims to simplify bytecode editing by handling complex details like constant pool management, stack frame calculation, and correct instruction selection, allowing users to focus on the logic they want to modify rather than the intricacies of the JVM bytecode format. [README.md:5-6](), [README.md:17-22]()

For detailed information about Recaf's architecture and component interactions, see [Architecture](#1.1).

Sources: [README.md:1-6](), [README.md:17-22]()

## Key Features

Recaf offers a comprehensive set of features for Java bytecode manipulation:

| Feature Category | Description |
|-----------------|-------------|
| Bytecode Editing | High and low-level bytecode editing with abstraction of complex details like the constant pool and stack frames. [README.md:17-22]() |
| Platform Support | Support for standard Java and Android applications. [README.md:24]() |
| Decompilation | Multiple configurable decompilers (Vineflower, CFR, Procyon). [README.md:25]() |
| Recompilation | Built-in compiler (`JavacCompiler`) allowing recompilation of decompiled classes even with missing dependencies. [README.md:26](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-45]() |
| Assembly | Bytecode assembler with a simple syntax and stack/variable state visualization. [README.md:27-30]() |
| Analysis | Searching for strings, constants, references, and instruction patterns. [README.md:31]() |
| Deobfuscation | Tools for automatically patching tools-crashing classes and renaming obfuscated members. [README.md:32-37]() |
| Instrumentation | Attach to running Java processes to modify code at runtime. [README.md:38]() |
| Extensibility | Modular API supporting automation via scripts and plugins. [README.md:43-47]() |

For more information about deobfuscation capabilities, see [Deobfuscation Tools](#5.2).

Sources: [README.md:15-39](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-58]()

## System Architecture

Recaf is organized around a central bytecode editing core that interacts with specialized components for various transformation, assembly, and navigation tasks. The application is bootstrapped using a CDI (Contexts and Dependency Injection) container via Weld. [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:20-43]()

```mermaid
graph TD
    subgraph "Bootstrap & Lifecycle"
        Main["Main"]
        Bootstrap["Bootstrap"]
        Weld["Weld CDI Container"]
    end
    
    subgraph "Core Services"
        WorkspaceManager["WorkspaceManager"]
        JavacCompiler["JavacCompiler"]
        PluginManager["PluginManager"]
        ScriptEngine["ScriptEngine"]
    end
    
    subgraph "UI Layer (recaf-ui)"
        RecafApp["RecafApplication (JavaFX)"]
        Editor["Editor Component"]
        DecompilerPane["JvmDecompilerPane"]
    end

    Main --> Bootstrap
    Bootstrap --> Weld
    Weld --> WorkspaceManager
    Weld --> JavacCompiler
    Weld --> PluginManager
    
    Main --> RecafApp
    RecafApp --> Editor
    Editor --> DecompilerPane
    DecompilerPane --> JavacCompiler
```

**High-Level Architecture Overview**

The diagram shows how the major components in Recaf interact:
- `Main` initializes the environment and invokes the `Bootstrap` to create the CDI container. [recaf-ui/src/main/java/software/coley/recaf/Main.java:98-116]()
- `Bootstrap` configures `Weld` to manage the lifecycle of services like `WorkspaceManager` and `JavacCompiler`. [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:63-84]()
- The UI layer, built with JavaFX, utilizes these services to provide editing capabilities. [recaf-ui/src/main/java/software/coley/recaf/Main.java:132]()

For more detailed information about the architecture, see [Architecture](#1.1).

Sources: [recaf-ui/src/main/java/software/coley/recaf/Main.java:51-134](), [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:20-86]()

## Core Component Relationships

```mermaid
graph TB
    subgraph "Resource Management"
        Workspace["Workspace"]
        WorkspaceManager["WorkspaceManager"]
        ResourceImporter["ResourceImporter"]
    end
    
    subgraph "Compilation & Assembly"
        JavacCompiler["JavacCompiler"]
        CompilerResult["CompilerResult"]
        JvmAssembler["JvmAssembler"]
    end
    
    subgraph "Decompilation"
        DecompilerManager["DecompilerManager"]
        JvmDecompiler["JvmDecompiler Interface"]
    end
    
    subgraph "Extensibility"
        PluginManager["PluginManager"]
        ScriptEngine["ScriptEngine"]
    end
    
    WorkspaceManager --> Workspace
    ResourceImporter --> Workspace
    
    JavacCompiler --> Workspace
    JavacCompiler --> CompilerResult
    
    DecompilerManager --> JvmDecompiler
    
    PluginManager --> WorkspaceManager
    ScriptEngine --> WorkspaceManager
```

**Core Component Relationships**

This diagram illustrates how Recaf's main components interact:
- `WorkspaceManager` maintains the current `Workspace`, which is the primary data model. [recaf-ui/src/main/java/software/coley/recaf/Main.java:23]()
- `JavacCompiler` uses the `Workspace` to provide a classpath for recompiling classes. [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:72-76]()
- `DecompilerManager` abstracts the various decompiler implementations. [recaf-ui/src/main/java/software/coley/recaf/pane/editing/jvm/JvmDecompilerPaneConfigurator.java:12]()
- `PluginManager` and `ScriptEngine` allow external code to interact with the workspace and services. [recaf-ui/src/main/java/software/coley/recaf/Main.java:19-21]()

For a deeper understanding of the workspace and resource system, see [Workspace and Resources](#4).

Sources: [recaf-ui/src/main/java/software/coley/recaf/Main.java:17-24](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-58]()

## Usage Scenarios

Recaf is designed for a variety of users and use cases:

1. **Developers**: Debugging third-party libraries or examining compiled output.
2. **Security researchers**: Analyzing applications for vulnerabilities or malware behavior.
3. **Reverse engineers**: Deobfuscating applications using built-in mapping and transformation tools. [README.md:32-37]()
4. **Mod developers**: Editing compiled classes for applications like Minecraft.
5. **Educational purposes**: Learning JVM bytecode and class file structures. [README.md:17-22]()

For getting started with Recaf, see [Getting Started](#1.2).

Sources: [README.md:15-39]()

## Extensibility

Recaf is designed to be extended through plugins and scripts:

- **Plugins**: Managed by `PluginManager`, these can register hooks into Recaf's APIs. [recaf-ui/src/main/java/software/coley/recaf/Main.java:19]()
- **Scripts**: Managed by `ScriptEngine`, allowing for quick automation of workspace tasks. [recaf-ui/src/main/java/software/coley/recaf/Main.java:21]()
- **Command Line**: Recaf supports a headless mode for batch processing via `LaunchArguments`. [recaf-ui/src/main/java/software/coley/recaf/Main.java:106-108]()

For more information about development and extending Recaf, see [Developer Guide](#8).

Sources: [README.md:43-51](), [recaf-ui/src/main/java/software/coley/recaf/Main.java:17-23]()

---

