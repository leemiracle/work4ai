# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



Vineflower is a modern, general-purpose JVM decompiler focused on providing high-quality, readable Java source code from compiled bytecode. It is a direct continuation of the **Fernflower** project, incorporating improvements from **ForgeFlower**, **Quiltflower**, and other community forks. Vineflower supports all Java language features up to Java 21+, including records, sealed classes, switch expressions, and pattern matching [README.md:1-10]().

## Project Evolution and Ecosystem

Vineflower fits into the JVM ecosystem as an extensible, high-performance tool for reverse engineering, debugging, and analysis. It serves as the default engine for the Vineflower IntelliJ IDEA plugin [README.md:29-30]() and is used extensively in modding ecosystems like Fabric and Forge.

- **History**: Forked from Fernflower, with roots in ForgeFlower and Quiltflower [README.md:43-50]().
- **Language Support**: While primarily a Java decompiler, its plugin system allows for multi-language support, including **Kotlin** and **Scala** [src/org/jetbrains/java/decompiler/main/Fernflower.java:83-95]().
- **Integration**: Can be used as a CLI tool via `ConsoleDecompiler` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-70]() or as a library via the `Fernflower` class [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-40]().

## High-Level Architecture

Vineflower transforms bytecode through a multi-stage pipeline. The process begins with raw class parsing and ends with structured Java source code generation.

### The Decompilation Pipeline

The orchestrator for method-level decompilation is `MethodProcessor.codeToJava` (referenced in [src/org/jetbrains/java/decompiler/main/ClassWriter.java:55-55]()).

```mermaid
flowchart TD
    subgraph "Phase 1: Parsing"
        A["StructContext"] --> B["StructClass"]
        B --> C["StructMethod"]
    end
    
    subgraph "Phase 2: Control Flow"
        C --> D["ControlFlowGraph"]
        D --> E["DomHelper (Dominator Analysis)"]
    end
    
    subgraph "Phase 3: Structuring"
        E --> F["Statement Tree"]
        F --> G["StackVarsProcessor (Simplification)"]
    end
    
    subgraph "Phase 4: Expressions"
        G --> H["ExprProcessor"]
        H --> I["Exprent Tree"]
    end
    
    subgraph "Phase 5: Output"
        I --> J["ClassWriter"]
        J --> K["TextBuffer (Java Source)"]
    end

    Sources["Sources: src/org/jetbrains/java/decompiler/main/ClassWriter.java, src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java, src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java"]
```

## Code Entity Space

Vineflower maps bytecode structures to a rich internal hierarchy of `Statement` and `Exprent` objects.

### Structural Components

| Class | Role | Source |
|-------|------|--------|
| `Fernflower` | Main entry point for library usage; manages `StructContext`. | [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-34]() |
| `ClassesProcessor` | Handles class hierarchy, nested classes, and lambdas. | [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-44]() |
| `ClassNode` | Represents a class in the processing tree (ROOT, MEMBER, ANONYMOUS, etc). | [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:172-172]() |
| `StructClass` | The raw representation of a class file, including constant pool and attributes. | [src/org/jetbrains/java/decompiler/struct/StructClass.java]() |
| `VarProcessor` | Manages variable naming, type inference, and LVT mapping. | [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java]() |

### Statement and Expression System

The decompiler uses two primary trees to represent code: **Statements** (control flow) and **Exprents** (logic/values).

```mermaid
classDiagram
    class Statement {
        <<abstract>>
        +StatementType type
        +List~Exprent~ exprents
        +toJava()
    }
    Statement <|-- RootStatement
    Statement <|-- IfStatement
    Statement <|-- SwitchStatement
    Statement <|-- DoStatement
    Statement <|-- CatchStatement

    class Exprent {
        <<abstract>>
        +int type
        +toJava()
    }
    Exprent <|-- InvocationExprent
    Exprent <|-- VarExprent
    Exprent <|-- AssignmentExprent
    Exprent <|-- NewExprent
    Exprent <|-- FunctionExprent

    Statement "1" *-- "many" Exprent : contains
    
    Sources["Sources: src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java, src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java"]
```

## Key Features

- **Multi-Version Testing**: Vineflower uses a massive test suite (`SingleClassesTest`) covering Java 8 through Java 21+ patterns [test/org/jetbrains/java/decompiler/SingleClassesTest.java:13-100]().
- **Advanced Deobfuscation**: Includes `IdentifierConverter` and `PoolInterceptor` to handle renamed or obfuscated entities [src/org/jetbrains/java/decompiler/main/Fernflower.java:69-78]().
- **Flexible Output**: Supports saving to folders, JARs, or ZIPs via `IResultSaver` implementations like `DirectoryResultSaver` and `SingleFileSaver` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:158-178]().
- **Plugin System**: Allows third-party extensions to hook into the decompilation process via `PluginContext` and `LanguageSpec` [src/org/jetbrains/java/decompiler/main/Fernflower.java:83-89]().

## Configuration

Vineflower is highly configurable through `IFernflowerPreferences`. These options control everything from variable naming (`USE_DEBUG_VAR_NAMES`) to specific language feature recovery (`DECOMPILE_ENUM`, `PATTERN_MATCHING`) [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:11-184]().

- **Source Mapping**: `BYTECODE_SOURCE_MAPPING` enables mapping between original bytecode offsets and generated source lines [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:150-154]().
- **Simplification**: `TERNARY_CONSTANT_SIMPLIFICATION` and `SIMPLIFY_STACK_SECOND_PASS` control the aggressiveness of the expression cleaner [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:174-178](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:168-173]().

---

**Next Steps:**
- See **Getting Started** for installation and CLI usage.
- See **Architecture** for a deep dive into the `ControlFlowGraph` and `Statement` logic.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)

</details>



This guide explains how to set up and use Vineflower, a powerful JVM decompiler. Whether you need to decompile a single class file, an entire JAR, or integrate decompilation capabilities into your own application, this page covers the essential information to get you started with Vineflower. For detailed information about Vineflower's architecture and internal systems, see [Architecture](#3).

## Overview of Usage Methods

Vineflower can be used in three primary ways:

```mermaid
flowchart LR
    subgraph "Usage Methods"
        CLI["ConsoleDecompiler"]
        LIB["Fernflower API"]
        IDEA["IntelliJ IDEA Plugin"]
    end
    
    USER["User"] --> CLI
    USER --> LIB
    USER --> IDEA
    
    CLI --> DECOMPILE["Fernflower.decompileContext()"]
    LIB --> DECOMPILE
    IDEA --> DECOMPILE
    
    DECOMPILE --> OUTPUT["Decompiled Java Code"]
```

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:28-199](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-156](), [README.md:12-31]()

## Installation

### Command-line Tool

1. Download the latest Vineflower release JAR from the [Releases page](https://github.com/Vineflower/vineflower/releases).
2. Ensure you have Java 17 or higher installed (required for Vineflower 1.11+) [README.md:19-19]().

### Library Dependency

Add Vineflower to your project via Maven Central [README.md:19-20]().

For Gradle:
```gradle
dependencies {
    implementation 'org.vineflower:vineflower:<version>'
}
```

Sources: [README.md:12-30]()

## Using the Command-line Tool

The command-line entry point is `ConsoleDecompiler.main` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-34](). The basic syntax is:

```
java -jar vineflower.jar [options] <source> <destination>
```

Where:
- `<source>`: One or more JAR files, directories, or class files to decompile.
- `<destination>`: Output location (directory, JAR file, or omitted to print to console).

### Command-line Workflow

```mermaid
flowchart TD
    INPUT["Bytecode Source (.class/.jar)"] --> CONSOLE["ConsoleDecompiler.main()"]
    OPTIONS["OptionParser.parse()"] --> CONSOLE
    CONSOLE --> ENGINE["Fernflower Engine"]
    ENGINE --> DECOMPILE["Fernflower.decompileContext()"]
    DECOMPILE --> SAVE["IResultSaver.saveClassEntry()"]
    SAVE --> OUTPUT["Decompiled Source"]
    
    subgraph "Main Logic"
        CONSOLE
        ENGINE
    end
```

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-199](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:144-156](), [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:18-18]()

### Command-line Options

Vineflower uses `OptionParser` to process arguments [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:18-18]().

| Option | Description |
|--------|-------------|
| `--file` | Force output to a single ZIP/JAR file [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:98-104](). |
| `--folder` | Force output to a directory structure [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:105-111](). |
| `-s`, `--silent` | Set `IFernflowerPreferences.LOG_LEVEL` to "error" [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:129-130](). |
| `-e=<path>` | Add external libraries via `addLibrary` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:131-134](). |
| `-only=<pattern>` | Whitelist specific classes/packages [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:135-136](). |
| `-cfg=<path>` | Load arguments from a configuration file [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:37-60](). |

For details, see [Command-Line Usage](#2.1).

## Using Vineflower as a Library

The primary API entry point is the `Fernflower` class [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-34]().

### Library Components Diagram

```mermaid
classDiagram
    class Fernflower {
        +addSource(File source)
        +addLibrary(File library)
        +decompileContext()
        +clearContext()
    }
    
    class IResultSaver {
        <<interface>>
        +saveClassFile()
        +saveClassEntry()
        +createArchive()
    }
    
    class IFernflowerLogger {
        <<interface>>
        +writeMessage()
        +setSeverity()
    }
    
    class StructContext {
        +addSpace(source, isOwn)
    }
    
    Fernflower "1" *-- "1" StructContext : contains
    Fernflower ..> IResultSaver : provides data to
    Fernflower ..> IFernflowerLogger : logs to
```

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-156](), [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java:8-8]()

### Basic Library Usage Example

```java
// Initialize the decompiler with a saver and options
Fernflower decompiler = new Fernflower(myResultSaver, myOptions, myLogger);

// Add sources to be decompiled
decompiler.addSource(new File("input.jar"));

// Run the engine
decompiler.decompileContext();
```

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:45-112](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:144-156]()

### Plugin System

Vineflower features an extensible plugin architecture managed by `PluginContext` [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:1-100](). Plugins are loaded via `JarPluginLoader` or `ServicePluginSource` [src/org/jetbrains/java/decompiler/main/Fernflower.java:83-88]().

Bundled plugins include:
- **Kotlin**: Decompiles Kotlin bytecode [README.md:41-41]().
- **Scala**: Support for Scala structures [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java:1-20]().
- **Idea-not-null**: Handles JetBrains `@NotNull` annotations [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:1-20]().

For details, see [Library API and Plugin System](#2.2).

## Using the IntelliJ IDEA Plugin

The Vineflower IntelliJ IDEA plugin (formerly Quiltflower) replaces the internal Fernflower decompiler [README.md:29-30](). It uses the same core engine but integrates with the IDE's `IResultSaver` and `IFernflowerLogger` implementations to display source code directly in the editor.

Configuration is available under **Settings → Tools → Vineflower Decompiler**, where users can toggle preferences defined in `IFernflowerPreferences` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:1-100]().

Sources: [README.md:29-30](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:46-56]()

---

# Page: Command-Line Usage

# Command-Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)

</details>



Vineflower provides a robust command-line interface (CLI) for decompiling JVM bytecode. The primary entry point for the CLI is the `ConsoleDecompiler` class, which handles argument parsing, source loading, and output management.

## Entry Point and Orchestration

The `ConsoleDecompiler` class serves as the main driver for CLI operations. It implements the `IResultSaver` interface to handle the persistence of decompiled results and manages the lifecycle of the `Fernflower` engine.

### Main Execution Flow

1.  **Argument Pre-processing**: The `main` method first scans for `-cfg` flags to load additional arguments from external configuration files [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:35-65]().
2.  **Option Parsing**: Arguments starting with `--` are passed to the `OptionParser` to configure decompilation preferences [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:122-124]().
3.  **Source Discovery**: Remaining arguments are identified as either source files (JARs, ZIPs, folders, or classes), libraries (via `-e=` or `--add-external=`), or the destination path [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:131-152]().
4.  **Engine Initialization**: A `Fernflower` instance is created with the parsed options and a logger [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:181-182]().
5.  **Decompilation**: The `decompileContext()` method is called to execute the pipeline [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:195]().

### CLI Orchestration Logic
The following diagram illustrates the relationship between the CLI entry point and the core engine components.

Title: ConsoleDecompiler Orchestration
```mermaid
graph TD
    subgraph "CLI Entry Space"
        Main["ConsoleDecompiler.main()"]
        OP["OptionParser.parse()"]
        CH["ConsoleHelp.printHelp()"]
    end

    subgraph "Core Engine Space"
        FF["Fernflower"]
        SC["StructContext"]
        CP["ClassesProcessor"]
    end

    subgraph "Persistence Space"
        RS["IResultSaver"]
        SFS["SingleFileSaver"]
        DRS["DirectoryResultSaver"]
    end

    Main -->|"--help"| CH
    Main -->|"--option=val"| OP
    Main -->|Initialize| FF
    Main -->|addSource| SC
    FF -->|contains| SC
    FF -->|contains| CP
    Main -.->|Implements| RS
    RS <|-- SFS
    RS <|-- DRS
```
Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-199](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-112](), [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:10-25]()

## Argument Parsing and Preferences

Vineflower uses a key-value system for configuration. Preferences are defined in the `IFernflowerPreferences` interface and parsed via the `OptionParser`.

### OptionParser Implementation
The `OptionParser` maps CLI strings to internal preference keys. It supports:
-   **Long Form**: `--decompile-generics=1` [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:27-35]().
-   **Short Form**: `-dcg=1` [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:48-55]().

### Common Preferences
| CLI Flag | Preference Key | Default | Description |
| :--- | :--- | :--- | :--- |
| `--decompile-generics` | `IFernflowerPreferences.DECOMPILE_GENERIC_SIGNATURES` | `1` | Decompile generic signatures. |
| `--indent-string` | `IFernflowerPreferences.INDENT_STRING` | `"  "` | String used for indentation. |
| `--log-level` | `IFernflowerPreferences.LOG_LEVEL` | `info` | Logging severity (info, warn, error). |
| `--include-runtime` | `IFernflowerPreferences.INCLUDE_JAVA_RUNTIME` | `jrt` | Include the current JRE in the classpath. |

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:10-100](), [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java:10-60]()

## Output Formats and Savers

Vineflower determines the output format based on the destination path provided and the `SaveType` enum [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:158-178]().

### IResultSaver Implementations

The decompiler uses specialized implementations of `IResultSaver` to handle different output targets:

1.  **DirectoryResultSaver**: Used when the destination is a folder. It mirrors the package structure of the source as physical directories on disk [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:10-25]().
2.  **SingleFileSaver**: Used when the destination is a `.jar` or `.zip` file. It uses a `ZipOutputStream` (or `JarOutputStream` if a manifest is provided) to package all decompiled classes and resources into a single archive [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20-33]().
3.  **ConsoleFileSaver**: A specialized saver that prints decompiled content directly to `System.out` when no destination is provided [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:160]().

### File Saving Data Flow
This diagram shows how `Fernflower` interacts with `IResultSaver` to write data.

Title: Data Flow to Persistence
```mermaid
graph LR
    subgraph "Engine"
        FF["Fernflower.decompileContext()"]
        SC["StructContext.saveContext()"]
    end

    subgraph "Savers"
        IRS["IResultSaver (Interface)"]
        SFS["SingleFileSaver"]
        DRS["DirectoryResultSaver"]
    end

    subgraph "Filesystem"
        JAR[".jar / .zip"]
        DIR["Directory Structure"]
    end

    FF --> SC
    SC -->|calls| IRS
    IRS <|-- SFS
    IRS <|-- DRS
    SFS -->|ZipOutputStream| JAR
    DRS -->|FileOutputStream| DIR
```
Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:144-156](), [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:55-69](), [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:30-45]()

## Resource Management

The `ConsoleDecompiler` and its savers implement `AutoCloseable` to ensure file handles are released correctly.

-   **ZipFileCache**: `SingleFileSaver` uses a `ZipFileCache` to manage open handles to source archives during the decompilation of large projects, preventing "too many open files" errors [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:26-27]().
-   **Stream Handling**: `InterpreterUtil.copyStream` is used throughout the savers to efficiently move data from source inputs to destination outputs [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:47]().

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:28](), [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20](), [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java:10-20]()

---

# Page: Library API and Plugin System

# Library API and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/net/fabricmc/fernflower/api/IFabricResultSaver.java](src/net/fabricmc/fernflower/api/IFabricResultSaver.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java](src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java](src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java)
- [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java](src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/PrintStreamLogger.java](src/org/jetbrains/java/decompiler/main/decompiler/PrintStreamLogger.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java)
- [src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java](src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java](src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java](src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java)
- [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/IDecompiledData.java](src/org/jetbrains/java/decompiler/struct/IDecompiledData.java)
- [src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java](src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [testData/results/pkg/TestInnerClassExtend.dec](testData/results/pkg/TestInnerClassExtend.dec)
- [testData/results/pkg/TestInnerClassReference.dec](testData/results/pkg/TestInnerClassReference.dec)
- [testData/src/java8/pkg/TestInnerClassExtend.java](testData/src/java8/pkg/TestInnerClassExtend.java)

</details>



Vineflower is designed to be deeply embeddable and extensible. It provides a robust API for managing decompilation contexts and a modular plugin architecture that allows developers to extend the decompilation pipeline, support new JVM languages, or customize variable renaming strategies.

## Decompiler API

The core of Vineflower's library functionality resides in the `StructContext` and `ContextUnit` classes. These manage the lifecycle of classes being decompiled and provide the bridge between raw bytecode and the decompiler engine.

### Key Interfaces

To embed Vineflower, you must implement or utilize several key interfaces that handle data input and output:

| Interface | Purpose |
| --- | --- |
| `IResultSaver` | Handles the output of decompiled content. It defines methods for saving folders, class files, and archives [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java:9-29](). |
| `IDecompiledData` | Provides a mechanism for the decompiler to query information about the classes it is currently processing [src/org/jetbrains/java/decompiler/struct/IDecompiledData.java:1-10](). |
| `IContextSource` | Represents a source of classes (e.g., a JAR, a directory, or a single file). It provides input streams for class bytes and metadata [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:26-45](). |
| `IFernflowerLogger` | An abstract class for receiving progress updates and error messages during decompilation [src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java:4-65](). |

### Data Flow and Context Management

The `StructContext` acts as the central repository for all classes and units in a decompilation session [src/org/jetbrains/java/decompiler/struct/StructContext.java:27-57](). It maintains a mapping of class names to `StructClass` objects and manages `ContextUnit` instances, which represent physical containers like JARs [src/org/jetbrains/java/decompiler/struct/StructContext.java:50-54]().

**Decompilation Data Flow Diagram**

This diagram illustrates how a class is loaded from a `ContextUnit` through the `StructContext` to be processed.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Source (JAR/Folder)"]
        Output["Decompiled Java/Kotlin"]
    end

    subgraph "Code Entity Space"
        Input --> CS["IContextSource"]
        CS --> CU["ContextUnit.tryLoadClass()"]
        CU --> SCX["StructContext.getClass()"]
        SCX --> SC["StructClass"]
        SC --> CW["ClassWriter.write()"]
        CW --> RS["IResultSaver.saveClassEntry()"]
        RS --> Output
    end
```
Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:72-105](), [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:96-103](), [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java:22-26]()

## Plugin Architecture

Vineflower's plugin system allows for modifying the decompilation logic without altering the core engine. Plugins are defined by the `Plugin` interface [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-74]().

### Plugin Components

A `Plugin` can contribute several components to the system:

*   **`JavaPassRegistrar`**: Used to register custom `NamedPass` or `ClassPass` implementations that run at specific stages of the decompilation pipeline [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java:1-20]().
*   **`LanguageSpec`**: Defines a custom language (like Kotlin or Scala). It includes a `LanguageChooser` to detect if a class belongs to that language and a `StatementWriter` to handle the final source generation [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java:1-20]().
*   **`IVariableNamingFactory`**: Provides custom logic for naming variables, allowing plugins to implement specific naming conventions [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:71-73]().
*   **`PluginOptions`**: Defines plugin-specific configuration flags that can be toggled via the command line or API [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:66-68]().

### Plugin Loading Mechanism

Plugins are managed by the `PluginContext` [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:24-31](). They are discovered through `PluginSource` implementations:

1.  **`ServicePluginSource`**: Uses the standard Java `ServiceLoader` mechanism to find plugins on the classpath.
2.  **`JarPluginLoader`**: A specialized loader for "Jar-in-Jar" scenarios, specifically looking for plugins inside the `META-INF/plugins` directory of the Vineflower JAR [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:11-48]().

**Plugin Initialization Diagram**

```mermaid
sequenceDiagram
    participant PC as PluginContext
    participant PS as PluginSources.PLUGIN_SOURCES
    participant P as Plugin Implementation
    participant JR as JavaPassRegistrar

    PC->>PS: findPlugins()
    PS-->>PC: List<Plugin>
    PC->>P: initialize()
    PC->>P: getPluginOptions()
    PC->>P: registerJavaPasses(JR)
    JR-->>PC: Map<JavaPassLocation, List<NamedPass>>
```
Sources: [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:42-88](), [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java:1-10]()

## Bundled Plugins

Vineflower includes several standard plugins that demonstrate the power of the architecture:

| Plugin | Purpose | Key Classes |
| --- | --- | --- |
| **Kotlin** | Decompiles Kotlin bytecode back to Kotlin source. | `KotlinChooser`, `KotlinWriter` |
| **Scala** | Provides support for Scala-compiled bytecode. | `ScalaPlugin` [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java:1-15]() |
| **Idea-Not-Null** | Handles IntelliJ IDEA's `@NotNull` instrumentation by removing synthetic checks. | `IdeaNotNullPlugin`, `IdeaNotNullPass` [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:1-20]() |
| **Variable Renaming** | Provides advanced variable renaming strategies (e.g., JAD-style). | `VariableRenamingPlugin` [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java:1-20]() |

### Fabric API Extensions
For integration with the Fabric modding ecosystem, Vineflower supports `IFabricResultSaver`, which extends `IResultSaver` to provide additional metadata required by Fabric tooling [src/net/fabricmc/fernflower/api/IFabricResultSaver.java:1-10]().

Sources:
* `StructContext`: [src/org/jetbrains/java/decompiler/struct/StructContext.java]()
* `ContextUnit`: [src/org/jetbrains/java/decompiler/struct/ContextUnit.java]()
* `Plugin`: [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java]()
* `PluginContext`: [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java]()
* `JarPluginLoader`: [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java]()
* `IResultSaver`: [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java]()
* `IFernflowerLogger`: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java](src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This document provides a high-level overview of Vineflower's architecture, detailing the main components, their relationships, and the processing pipeline. Vineflower is a JVM bytecode decompiler that transforms compiled class files back into readable Java source code.

## System Overview

Vineflower's decompilation process involves several key stages that transform bytecode into structured Java code. The system is designed around a pipeline architecture where bytecode is progressively transformed into higher-level representations.

```mermaid
flowchart TB
    Input["Class Files/.jar Archives"] --> ConsoleDecompiler["ConsoleDecompiler"]
    ConsoleDecompiler --> StructContext["StructContext"]
    StructContext --> ClassesProcessor["ClassesProcessor"]
    ClassesProcessor --> MethodProcessor["MethodProcessor.codeToJava()"]
    MethodProcessor --> ControlFlowGraph["ControlFlowGraph"]
    ControlFlowGraph --> StatementBuilder["Statement Hierarchy"]
    StatementBuilder --> ExprProcessor["ExprProcessor"]
    ExprProcessor --> VarProcessor["VarProcessor"]
    VarProcessor --> ClassWriter["ClassWriter"]
    ClassWriter --> Output["Java Source Files"]

    DecompilerContext["DecompilerContext"] -.-> |"Context & Options"| ConsoleDecompiler
    DecompilerContext -.-> |"Context & Options"| ClassesProcessor
    DecompilerContext -.-> |"Context & Options"| MethodProcessor
```

The decompiler follows a multi-phase approach:
1. **Input Processing**: Reading class files and constructing internal representations.
2. **Structural Analysis**: Analyzing class, method, and field structures.
3. **Control Flow Analysis**: Building control flow graphs from bytecode instructions.
4. **Statement Generation**: Transforming control flow into structured statements.
5. **Expression Processing**: Simplifying expressions and identifying patterns.
6. **Variable Handling**: Managing variable declarations, types, and names.
7. **Output Generation**: Producing formatted Java source code.

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:182-199](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:92-153](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-112]()

## Core Components

The following diagram bridges the natural language concepts of the decompiler to the specific code entities responsible for them.

```mermaid
classDiagram
    class DecompilerContext {
        +getOption(String)
        +setProperty(String, Object)
        +getClassProcessor()
        +getStructContext()
    }
    
    class StructContext {
        +getClass(String)
        +getOwnClasses()
        +addSpace(File, boolean)
    }
    
    class ClassesProcessor {
        +loadClasses(IIdentifierRenamer)
        +getMapRootClasses()
    }
    
    class MethodProcessor {
        +codeToJava(ClassNode, StructMethod)
    }
    
    class ExprProcessor {
        +processExprent(Exprent)
    }
    
    class VarProcessor {
        +setVarType(VarVersionPair, VarType)
        +setVarName(VarVersionPair, String)
    }
    
    class ClassWriter {
        +writeClass(ClassNode, TextBuffer, int)
        +writeMethod(MethodWrapper, TextBuffer, int)
    }
    
    DecompilerContext --> StructContext : accesses
    DecompilerContext --> ClassesProcessor : accesses
    ClassesProcessor --> MethodProcessor : invokes
    MethodProcessor --> ExprProcessor : uses
    ExprProcessor --> VarProcessor : updates
    ClassWriter --> ClassesProcessor : writes nodes
```

### DecompilerContext
The `DecompilerContext` is a thread-local container that stores global settings and provides access to various components. It maintains references to configuration options, the `ClassesProcessor`, and `StructContext`.
Sources: [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:1-4](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:80-81]()

### StructContext
The `StructContext` holds the raw representation of the classes being decompiled. It is responsible for managing the "space" of classes, including those provided as sources or libraries.
Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:1-20](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:128-142]()

### ClassesProcessor
The `ClassesProcessor` manages the class hierarchy and relationships, such as identifying inner, local, and anonymous classes. It builds a tree of `ClassNode` objects.
Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-100](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:46-109]()

### MethodProcessor
The `MethodProcessor` is the orchestrator for method-level decompilation. Its primary entry point, `codeToJava`, triggers the pipeline from raw bytecode to a structured `RootStatement`.
Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java:1-10](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:53-59]()

### ClassWriter
The `ClassWriter` is responsible for the final serialization of the decompiled structures (Statements and Exprents) into Java source code. It handles late-stage processing like enum simplification and initializer hiding.
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-145]()

## Decompilation Pipeline

The decompilation process is divided into several discrete stages. For a detailed breakdown of this process, see [Decompilation Pipeline](#3.1).

1.  **Bytecode Reading**: `StructMethod.parseBytecode` reads raw class file data.
2.  **CFG Construction**: `ControlFlowGraph` identifies basic blocks and edges.
3.  **Statement Structuring**: Dominator analysis (`DomHelper`) transforms the graph into a `Statement` hierarchy.
4.  **Expression Parsing**: `ExprProcessor` converts bytecode instructions into `Exprent` objects.
5.  **Stack Variable Simplification**: `StackVarsProcessor` removes temporary stack variables and collapses expressions.
6.  **Variable Processing**: `VarProcessor` handles type inference and naming (LVT or synthetic).
7.  **Java Writing**: `ClassWriter` produces the final text.

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:91-125](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:42-94]()

## Internal Representations

Vineflower uses two primary tree structures to represent code.

### Statement Hierarchy
Represents Java control flow (loops, conditionals, try-catch). The base `Statement` class and its subclasses (e.g., `IfStatement`, `DoStatement`) form the backbone of the decompiled method.
For details, see [Statement Representation](#3.2).
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29-44]()

### Expression System (Exprents)
Represents Java expressions (method calls, assignments, constants). The base `Exprent` class and its subclasses (e.g., `InvocationExprent`, `VarExprent`) are contained within `BasicBlockStatement` objects.
For details, see [Expression System](#3.3).
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:1-22](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:68-73]()

## Configuration and Preferences

The decompiler's behavior is highly configurable via `IFernflowerPreferences`. These flags affect everything from variable naming (`USE_DEBUG_VAR_NAMES`) to advanced resugaring like pattern matching (`PATTERN_MATCHING`).

| Preference Constant | Description |
| --- | --- |
| `REMOVE_BRIDGE` | Removes bridge methods from output. |
| `DECOMPILE_INNER` | Enables processing of inner classes. |
| `USE_DEBUG_VAR_NAMES` | Uses Local Variable Table (LVT) names if available. |
| `PATTERN_MATCHING` | Enables Java 16+ pattern matching for `instanceof`. |

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-183](), [test/org/jetbrains/java/decompiler/SingleClassesTest.java:15-26]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java](src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/InstructionSequence.java](src/org/jetbrains/java/decompiler/code/InstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/DecompileRecord.java](src/org/jetbrains/java/decompiler/main/rels/DecompileRecord.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomTracer.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomTracer.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/SupportComponent.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/SupportComponent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)
- [test/org/jetbrains/java/decompiler/collections/FastSparseSetTest.java](test/org/jetbrains/java/decompiler/collections/FastSparseSetTest.java)
- [test/org/jetbrains/java/decompiler/collections/FixedFastSetTest.java](test/org/jetbrains/java/decompiler/collections/FixedFastSetTest.java)
- [testData/results/pkg/TestFinallyThrow.dec](testData/results/pkg/TestFinallyThrow.dec)
- [testData/results/pkg/TestLVTReassignmentNoDebug.dec](testData/results/pkg/TestLVTReassignmentNoDebug.dec)
- [testData/src/java8nodebug/pkg/TestLVTReassignmentNoDebug.java](testData/src/java8nodebug/pkg/TestLVTReassignmentNoDebug.java)

</details>



This page documents the core decompilation pipeline of Vineflower, which transforms JVM bytecode into readable Java source code. It covers the sequence of transformations that bytecode undergoes from initial loading to final Java code generation, specifically referencing `MethodProcessor.codeToJava` as the primary orchestrator.

## Overview

Vineflower's decompilation pipeline consists of six main phases that progressively transform bytecode into increasingly high-level representations.

```mermaid
flowchart TD
    classDef phase fill:#f0f0f0,stroke:#333,stroke-width:1px
    
    Input["Class Files/.jar Archives"] --> A
    
    subgraph Phase1["1. Class Loading & Parsing"]:::phase
        A["StructContext"] --> B["Context Units"]
        B --> C["StructClass"]
    end
    
    subgraph Phase2["2. Control Flow Analysis"]:::phase
        C --> D["MethodProcessor.codeToJava"]
        D --> E["FullInstructionSequence"]
        E --> F["ControlFlowGraph"]
        F --> G["DeadCodeHelper / ExceptionDeobfuscator"]
    end
    
    subgraph Phase3["3. Code Structuring"]:::phase
        G --> H["DomHelper"]
        H --> I["Statement Tree"]
        I --> J["FastExtendedPostdominanceHelper"]
        J --> L["Structured Statements"]
    end
    
    subgraph Phase4["4. Expression Analysis"]:::phase
        L --> M["ExprProcessor"]
        M --> N["Exprent Tree"]
        N --> O["SimplifyExprentsHelper"]
        O --> Q["StackVarsProcessor"]
    end
    
    subgraph Phase5["5. Variable Processing"]:::phase
        Q --> R["VarProcessor"]
        R --> S["SSAUConstructorSparseEx"]
        S --> T["VarTypeProcessor"]
        T --> U["Type Inference"]
    end
    
    subgraph Phase6["6. Code Generation"]:::phase
        U --> V["Enhancement Processors"]
        V --> W["ClassWriter"]
        W --> Y["TextBuffer"]
    end
    
    Y --> Output["Java Source Output"]
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:87-173](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:144-156](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-150]()

## Key Classes and Relationships

The following diagram maps the high-level pipeline logic to the specific code entities in the Vineflower codebase.

```mermaid
classDiagram
    ConsoleDecompiler --> Fernflower: initializes
    Fernflower --> StructContext: uses
    Fernflower --> ClassesProcessor: contains
    ClassesProcessor --> ClassNode: manages
    ClassNode --> ClassWrapper: contains
    ClassWrapper --> MethodWrapper: contains
    MethodProcessor --> ControlFlowGraph: builds in codeToJava()
    MethodProcessor --> RootStatement: creates
    RootStatement --|> Statement: extends
    Statement --> Exprent: contains
    ControlFlowGraph --> BasicBlock: contains
    StackVarsProcessor --> SSAUConstructorSparseEx: uses
    ClassWriter ..|> StatementWriter: implements
    ClassWriter --> TextBuffer: generates
    
    class MethodProcessor {
        +static codeToJava(StructClass, StructMethod, MethodDescriptor, VarProcessor, LanguageSpec) RootStatement
    }
    
    class ControlFlowGraph {
        +FullInstructionSequence sequence
        +VBStyleCollection~BasicBlock, Integer~ blocks
        +inlineJsr(StructClass, StructMethod)
    }
    
    class StackVarsProcessor {
        +static simplifyStackVars(RootStatement, StructMethod, StructClass)
    }
    
    class ClassWriter {
        -invokeProcessors(TextBuffer, ClassNode) boolean
        +writeMethod(MethodWrapper, TextBuffer, int)
    }
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:31-60](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-125](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:20-51](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:39-94]()

## Phase 1: Class Loading and Parsing

The decompilation process begins with loading class files into an internal representation.

- **`ConsoleDecompiler`**: The CLI entry point that parses arguments via `OptionParser` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-144]().
- **`StructContext`**: Acts as the repository for all loaded classes, fields, and methods [src/org/jetbrains/java/decompiler/main/Fernflower.java:66-67]().
- **`StructMethod.parseBytecode`**: Though not explicitly shown in the provided snippets, `MethodProcessor.codeToJava` calls `mt.expandData(cl)` to prepare instruction sequences [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:97-98]().

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:153-156](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:97-98]()

## Phase 2: Control Flow Analysis

`MethodProcessor.codeToJava` orchestrates the construction of the Control Flow Graph (CFG).

1. **CFG Construction**: A `ControlFlowGraph` is initialized using a `FullInstructionSequence` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:98-99]().
2. **Dead Code Elimination**: `DeadCodeHelper.removeDeadBlocks` removes unreachable instructions [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:105]().
3. **JSR Inlining**: If the bytecode version is old or forced by preferences, `graph.inlineJsr` handles subroutines [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:107-109]().
4. **Exception Handling**: `ExceptionDeobfuscator` resolves obfuscated exception ranges and inserts dummy handler blocks to normalize the graph [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:134-169]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:98-173](), [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:16-44](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:106-113]()

## Phase 3: Code Structuring

The flat CFG is transformed into a hierarchical tree of `Statement` objects.

- **`DomHelper`**: Used to calculate dominators and identify the structure of loops and conditionals [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:18-18]().
- **`FastExtendedPostdominanceHelper`**: Assists in identifying the exit points of complex structures to ensure proper nesting.
- **Statement Construction**: The CFG is parsed into a `RootStatement`, which serves as the container for the entire method body.

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:122-127](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29-44]()

## Phase 4: Expression Analysis & Stack Variable Simplification

Once the control flow is structured, the pipeline focuses on the logic within the blocks.

- **`ExprProcessor`**: Converts low-level bytecode instructions (like `aload`, `invokevirtual`) into high-level `Exprent` objects (like `VarExprent`, `InvocationExprent`).
- **`StackVarsProcessor`**: This is a critical stage that removes the JVM stack by collapsing push/pop operations into complex expressions. It uses `SSAConstructorSparseEx` to split variables and `SSAUConstructorSparseEx` for variable versioning [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:42-94]().
- **Iterative Refinement**: `StackVarsProcessor.simplifyStackVars` runs in a loop, repeatedly applying `SimplifyExprentsHelper` until no more simplifications can be made [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:49-84]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:42-120](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:17-17]()

## Phase 5: Variable Processing

Variable names and types are finalized in this stage.

- **`VarProcessor`**: Orchestrates variable naming and scope resolution.
- **Type Inference**: `VarTypeProcessor` (referenced in `ClassWriter` and `StackVarsProcessor`) determines the most specific Java types for variables based on their usage in expressions [src/org/jetbrains/java/decompiler/main/ClassWriter.java:28-28]().
- **LVT Integration**: If available, the Local Variable Table (LVT) is used to recover original parameter and variable names [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:120-125]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:135-135](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:21-23]()

## Phase 6: Java Source Generation

The final phase transforms the internal `Statement` and `Exprent` tree into formatted Java text.

- **`ClassWriter`**: The primary entry point for writing the class structure. It iterates through `MethodWrapper` objects and calls `writeMethod` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-150]().
- **`invokeProcessors`**: Performs late-stage simplifications, such as `SwitchHelper.simplifySwitches` and `IfHelper.prettifyIfs`, which require the entire class context [src/org/jetbrains/java/decompiler/main/ClassWriter.java:75-107]().
- **`TextBuffer`**: A specialized buffer that tracks line mappings and bytecode offsets while accumulating the generated source code [src/org/jetbrains/java/decompiler/main/ClassWriter.java:75-75]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-150](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:35-35]()

---

# Page: Statement Representation

# Statement Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/RootStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/RootStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [testData/results/pkg/TestGoto.dec](testData/results/pkg/TestGoto.dec)
- [testData/src/jasm/TestGoto.jasm](testData/src/jasm/TestGoto.jasm)

</details>



This page describes the internal representation of control flow structures in Vineflower. The `Statement` hierarchy is the core building block for structuring decompiled code, converting raw bytecode instructions and control flow graphs into a structured tree that represents Java language constructs.

## Overview of Statement Representation

In Vineflower, statements represent Java control flow structures like conditionals, loops, and exception handling. The decompilation pipeline transforms bytecode into a hierarchical tree of statements, which is then processed and optimized before being rendered as Java source code.

### Core Class Hierarchy

The `Statement` class is the abstract base for all control flow nodes. Each `Statement` can contain child statements (`stats`) and a list of expressions (`exprents`).

```mermaid
classDiagram
    class Statement {
        <<abstract>>
        +StatementType type
        +VBStyleCollection stats
        +Statement parent
        +Statement first
        +List~Exprent~ exprents
        +toJava(int indent) TextBuffer
        +getSuccessorEdges(int type) List~StatEdge~
    }
    
    Statement <|-- SequenceStatement
    Statement <|-- IfStatement
    Statement <|-- SwitchStatement
    Statement <|-- DoStatement
    Statement <|-- RootStatement
    Statement <|-- CatchStatement
    Statement <|-- CatchAllStatement
    Statement <|-- BasicBlockStatement
    Statement <|-- SynchronizedStatement
    Statement <|-- DummyExitStatement
    Statement <|-- GeneralStatement
    
    class StatEdge {
        +int type
        +Statement source
        +Statement destination
        +Statement closure
        +List~String~ exceptions
    }
    
    Statement "1" *-- "*" StatEdge : "successor/predecessor"
    Statement "1" *-- "*" Statement : "contains"
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29-121](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:21-43](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-40]()

## Concrete Statement Types

The `StatementType` enum defines the various structural blocks Vineflower recognizes:

| Class | StatementType | Java Construct | Implementation Details |
|-------|---------------|----------------|------------------------|
| `BasicBlockStatement` | `BASIC_BLOCK` | Simple Block | Wraps a `BasicBlock` from the CFG. Contains the raw `Exprent` list. |
| `SequenceStatement` | `SEQUENCE` | `{ ... }` | A linear sequence of statements executed one after another. |
| `IfStatement` | `IF` | `if` / `else` | Contains a head condition (`IfExprent`), an `ifstat`, and an optional `elsestat`. |
| `DoStatement` | `DO` | `for`, `while`, `do` | Represents all loop types. Uses `looptype` (INFINITE, DO_WHILE, WHILE, FOR, FOR_EACH). |
| `SwitchStatement` | `SWITCH` | `switch` | Manages `case` values, guards (Java 17+), and case statements. |
| `CatchStatement` | `TRY_CATCH` | `try-catch` | Handles standard exception ranges and multiple catch blocks. |
| `CatchAllStatement` | `CATCH_ALL` | `finally` | Used for `finally` blocks and generic exception cleanup. |
| `SynchronizedStatement`| `SYNCHRONIZED`| `synchronized` | Wraps a monitor-enter/exit region. |
| `RootStatement` | `ROOT` | Method Body | The top-level container for a method's logic. |
| `DummyExitStatement` | `DUMMY_EXIT` | Virtual Exit | A sink node for all return/throw paths in the graph. |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:30-44](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:19-27](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:23-43](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:30-42]()

## Control Flow: StatEdge

Statements are connected via `StatEdge` objects. Unlike raw CFG edges, `StatEdge` carries high-level semantic information about the transition.

### Edge Types
- `TYPE_REGULAR`: Normal sequential or branching flow.
- `TYPE_BREAK`: A jump out of a loop or switch.
- `TYPE_CONTINUE`: A jump to the start of a loop.
- `TYPE_EXCEPTION`: Control flow triggered by a thrown exception.

```mermaid
graph LR
    subgraph "Statement A"
        direction TB
        NodeA["BasicBlockStatement"]
    end

    subgraph "Statement B"
        direction TB
        NodeB["SequenceStatement"]
    end

    NodeA -- "StatEdge (TYPE_BREAK)" --> NodeB
    style NodeA stroke-dasharray: 5 5
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:46-52](), [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java:1-30]()

## Statement Structuring Process

The transformation from a `ControlFlowGraph` to a `Statement` tree involves several stages, primarily orchestrated in `MethodProcessor.codeToJava`.

```mermaid
flowchart TD
    CFG["ControlFlowGraph (BasicBlocks)"] --> Dom["DomHelper.parseGraphToStatement"]
    Dom --> Struct["Initial Statement Tree (GeneralStatements)"]
    Struct --> Loops["MergeHelper.matchLoops (DoStatements)"]
    Loops --> Ifs["IfHelper.buildIfs (IfStatements)"]
    Ifs --> Sw["SwitchHelper.simplifySwitches (SwitchStatements)"]
    Sw --> Seq["SequenceHelper.condenseSequences (SequenceStatements)"]
    Seq --> Final["Final Statement Hierarchy"]
```

### Key Functions
- `Statement.isHead(Statement)`: Static factory methods in subclasses (e.g., `IfStatement.isHead`) that attempt to recognize a pattern in the current graph and collapse it into a structured statement.
- `collapseNodesToStatement(Statement)`: Replaces a set of internal nodes with a single collapsed structured statement, updating all incoming and outgoing `StatEdge` references.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:158-200](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:163-192](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:84-105]()

## Expression Integration

Statements contain `Exprent` objects (Expressions). The relationship varies by type:
- **Conditionals**: `IfStatement` stores its condition in `headexprent`.
- **Loops**: `DoStatement` stores `initExprent`, `conditionExprent`, and `incExprent`.
- **Switch**: `SwitchStatement` stores the switch head in `headexprent` and case values in `caseValues`.

### Pattern Matching (Java 16+)
Modern Java features like pattern matching in `instanceof` or `switch` are represented by `Exprent` objects inside the statement. For example, `IfStatement` tracks if it is `patternMatched` to correctly handle variable scopes.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:38-43](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:25-27](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:34-42]()

## Java Source Generation

Each statement implements `toJava(int indent)`, which recursively generates the source code.

1. **Variable Definitions**: Statements first output any variables defined within their scope via `ExprProcessor.listToJava(varDefinitions, indent)`.
2. **Structural Syntax**: The statement writes its specific keywords (`if`, `while`, `switch`).
3. **Child Delegation**: It calls `toJava()` on its children, increasing the indentation level.
4. **Jumps**: For `StatEdge` types like `BREAK` or `CONTINUE`, the statement logic determines if an explicit label is required.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:195-238](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:92-154](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:108-200]()

## Validation

Vineflower maintains internal consistency via `ValidationHelper.validateStatement(root)`. This ensures:
- All `StatEdge` sources and destinations are correctly linked within the hierarchy.
- No statements are orphaned (every statement except `RootStatement` has a parent).
- Control flow types match the structural nesting (e.g., a `BREAK` edge must target a valid closure).

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:56-89](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:56-64]()

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchHeadExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchHeadExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/util/TextBuffer.java](src/org/jetbrains/java/decompiler/util/TextBuffer.java)
- [testData/results/pkg/TestAnnotationFormatting.dec](testData/results/pkg/TestAnnotationFormatting.dec)
- [testData/results/pkg/TestExtendsList.dec](testData/results/pkg/TestExtendsList.dec)
- [testData/results/pkg/TestGenericMap.dec](testData/results/pkg/TestGenericMap.dec)
- [testData/results/pkg/TestGenericMapEntireClasspath.dec](testData/results/pkg/TestGenericMapEntireClasspath.dec)
- [testData/results/pkg/TestSwitchExpressionIfBlocks.dec](testData/results/pkg/TestSwitchExpressionIfBlocks.dec)
- [testData/results/pkg/TestTextTokens.dec](testData/results/pkg/TestTextTokens.dec)
- [testData/results/pkg/TestTypeAnnotations.dec](testData/results/pkg/TestTypeAnnotations.dec)
- [testData/results/pkg/TestUnknownCastJ17.dec](testData/results/pkg/TestUnknownCastJ17.dec)
- [testData/results/pkg/TypeAnnotations.dec](testData/results/pkg/TypeAnnotations.dec)
- [testData/src/java16/pkg/TestSwitchExpressionIfBlocks.java](testData/src/java16/pkg/TestSwitchExpressionIfBlocks.java)
- [testData/src/java21/pkg/TestTypeAnnotations.java](testData/src/java21/pkg/TestTypeAnnotations.java)
- [testData/src/java8/pkg/TestTextTokens.java](testData/src/java8/pkg/TestTextTokens.java)

</details>



The Expression System is a core component of Vineflower that represents Java expressions during the decompilation process. This system handles the creation, transformation, and output of expression trees that model Java code constructs like variables, method calls, operators, and object instantiations.

This page covers the expression class hierarchy, type system integration, and expression processing pipeline. For related information about control flow and statements, see [Statement Representation](#3.2).

## Core Expression Classes

At the heart of the Expression System is the abstract `Exprent` class, which provides the foundation for all expressions in Vineflower. Each expression has a specific type defined in the `Exprent.Type` enum [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:32-53]().

Every expression instance includes:
- A unique identifier from `CounterContainer` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:64]().
- A `BitSet` tracking the original bytecode offsets [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:60]().
- Type resolution methods like `getExprType()` and `getInferredExprType()` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:71-78]().

```mermaid
classDiagram
    class Exprent {
        <<abstract>>
        +Type type
        +int id
        +BitSet bytecode
        +getExprType() VarType
        +getInferredExprType(VarType) VarType
        +checkExprTypeBounds() CheckTypesResult
        +getAllExprents(List~Exprent~) List~Exprent~
        +toJava(int indent) TextBuffer
        +copy() Exprent
    }
    
    class Type {
        <<enum>>
        ANNOTATION
        ARRAY
        ASSERT
        ASSIGNMENT
        CONST
        EXIT
        FIELD
        FUNCTION
        IF
        INVOCATION
        MONITOR
        NEW
        PATTERN
        SWITCH
        SWITCH_HEAD
        VAR
        YIELD
        OTHER
    }
    
    Exprent -- Type
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:27-78]()

## Expression Hierarchy

Vineflower provides specialized expression classes for different Java constructs. Each specialization implements `toJava(int indent)` to serialize itself into a `TextBuffer` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:174]().

```mermaid
classDiagram
    Exprent <|-- ConstExprent
    Exprent <|-- VarExprent
    Exprent <|-- FieldExprent
    Exprent <|-- AssignmentExprent
    Exprent <|-- FunctionExprent
    Exprent <|-- InvocationExprent
    Exprent <|-- NewExprent
    Exprent <|-- ExitExprent
    Exprent <|-- SwitchExprent
    Exprent <|-- ArrayExprent
    Exprent <|-- YieldExprent
    Exprent <|-- AnnotationExprent
    Exprent <|-- IfExprent
    
    class ConstExprent {
        +adjustConstType(VarType)
    }
    class VarExprent {
        +int index
        +boolean definition
        +VarProcessor processor
    }
    class InvocationExprent {
        +InvocationType invocationType
        +MethodDescriptor descriptor
        +List~Exprent~ lstParameters
    }
    class AssignmentExprent {
        +Exprent left
        +Exprent right
        +FunctionType condType
    }
```

Sources: 
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:32-53]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:22-120]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:43-63]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:42-76]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:31-48]()

## Expression Processing Pipeline

Expressions are created during the flattening of statements and refined through iterative passes in `MethodProcessor.codeToJava` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:93-96]().

1.  **Creation**: `ExprProcessor.processStatement` builds a `DirectGraph` and populates `BasicBlockStatement` objects with initial `Exprent` lists derived from bytecode [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:111-156]().
2.  **Simplification**: `SimplifyExprentsHelper` runs various passes to collapse stack variables, identify lambdas, and handle array initializers [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:98-215]().
3.  **Variable Definition**: `VarDefinitionHelper` analyzes the expression tree to determine where variable declarations (definitions) should be placed [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:155-190]().
4.  **Serialization**: The `toJava()` method is called on the root of the expression tree, recursively building a `TextBuffer` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:170-174]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:111-156]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:98-215]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:155-190]()

## Concrete Exprent Types

### InvocationExprent
Handles all method call types: `VIRTUAL`, `STATIC`, `SPECIAL`, `INTERFACE`, `DYNAMIC` (lambdas), and `CONSTANT_DYNAMIC` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-45](). It parses the `MethodDescriptor` to pop the correct number of parameters from the stack [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:134-138]().

### ConstExprent
Represents literal values. It includes sophisticated "uninlining" logic to restore named constants like `Math.PI`, `Double.NaN`, or `Double.POSITIVE_INFINITY` from their raw bit representations [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:44-120]().

### VarExprent
Represents a local variable or parameter. It uses a `VarProcessor` to resolve names and types [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:65-75](). When `definition` is true, it renders the type declaration (e.g., `int x`) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:133-146]().

### FunctionExprent
Handles arithmetic, logical, and comparison operators. It uses the `FunctionType` enum which stores operator strings (e.g., `+`, `==`, `instanceof`) and operator precedence for correct parenthesization [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:34-141]().

### AssignmentExprent
Models assignments. It supports compound assignments (e.g., `+=`) by storing a `condType` from `FunctionType` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:44-47](). During serialization, it can optimize out redundant casts [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:144-162]().

### NewExprent
Handles `new` instructions for objects and arrays. It detects anonymous classes and lambdas by checking the `ClassNode.Type` of the target type [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:60-71]().

## Type Serialization (toJava)

The `toJava()` pattern uses `TextBuffer` to collect strings while maintaining bytecode mappings for debugging and IDE integration.

```mermaid
graph TD
    subgraph "Serialization Flow"
        A["Exprent.toJava()"] --> B["addBytecodeMapping()"]
        B --> C["ChildExprent.toJava()"]
        C --> D["buffer.append(operator)"]
        D --> E["Final TextBuffer"]
    end
    
    subgraph "System Entities"
        F["AssignmentExprent:107"] -- "calls" --> G["Exprent:174"]
        G -- "uses" --> H["TextBuffer:125"]
    end
```

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:107-180]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:122-180]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:170-174]()

## Special Expressions

- **ExitExprent**: Represents `return` or `throw` statements [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java:24-33]().
- **AnnotationExprent**: Used for representing Java annotations in class, method, or field declarations [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:22-30]().
- **SwitchExprent / YieldExprent**: Handle Java 12+ switch expressions and the `yield` keyword [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:24-35](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java:24-30]().
- **IfExprent**: A wrapper for conditional expressions used in `if` statements or ternary operators [src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java:24-35]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java:24-33]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:22-30]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:24-35]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java:24-30]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/fabricmc/fernflower/api/IFabricResultSaver.java](src/net/fabricmc/fernflower/api/IFabricResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java](src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java](src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This document provides an overview of the core components that make up the Vineflower decompiler. It covers the foundational elements of the system that are critical to understanding how the decompilation process works, from bytecode intake to Java source output.

## Core Component Architecture

The following diagram shows the key components of Vineflower and their relationships, bridging the conceptual stages to the specific classes implementing them.

```mermaid
graph TD
    subgraph "Bytecode Loading Space"
        Input["Class Files/JARs"] --> ConsoleDecompiler["ConsoleDecompiler"]
        ConsoleDecompiler --> Fernflower["Fernflower"]
        Fernflower --> SC["StructContext"]
        SC --> CU["ContextUnit"]
        CU --> SCl["StructClass"]
        SCl --> SM["StructMethod"]
    end
    
    subgraph "Structural Analysis Space"
        SCl --> CP["ClassesProcessor"]
        CP --> CN["ClassNode"]
        CN --> CW["ClassWrapper"]
        SM --> MW["MethodWrapper"]
        MW --> MP["MethodProcessor.codeToJava()"]
    end
    
    subgraph "Transformation Space"
        MP --> CFG["ControlFlowGraph"]
        CFG --> DH["DomHelper"]
        DH --> ST["Statement Hierarchy"]
        ST --> EP["ExprProcessor"]
        EP --> EX["Exprent Tree"]
    end
    
    subgraph "Variable & Output Space"
        EX --> SVP["StackVarsProcessor"]
        SVP --> VP["VarProcessor"]
        VP --> VTP["VarTypeProcessor"]
        ST --> CWr["ClassWriter"]
        EX --> CWr
        CWr --> Output["Java Source Files"]
    end

    DecompilerContext["DecompilerContext"] -.-> Fernflower
    DecompilerContext -.-> CP
    DecompilerContext -.-> MP
```

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](), [src/org/jetbrains/java/decompiler/main/Fernflower.java](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-48](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52](), [src/org/jetbrains/java/decompiler/struct/StructContext.java:27](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:23]()

## Key Subsystems

### 1. Bytecode Structures (`struct/`)
The structure system represents the raw bytecode entities as parsed from class files.
- `StructContext`: The global container for all loaded classes, managing `ContextUnit` instances [src/org/jetbrains/java/decompiler/struct/StructContext.java:27-55]().
- `StructClass`: High-level representation of a class file, including its constant pool, fields, and methods [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-109]().
- `StructMethod`: Contains the raw bytecode and exception tables for a method [src/org/jetbrains/java/decompiler/struct/StructMethod.java:36-59]().
- `StructGeneralAttribute`: The base for all class file attributes (e.g., `Code`, `Signature`, `InnerClasses`) [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:20-45]().

For details, see [Bytecode Structures](#4.4).

### 2. Control Flow Analysis
This subsystem converts linear bytecode into a structured graph.
- `ControlFlowGraph`: A graph of `BasicBlock` objects representing the method's execution paths.
- `DomHelper`: Analyzes dominance and post-dominance to identify high-level control structures [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().
- `DirectGraph`: A simplified graph used specifically for data flow analysis.

For details, see [Control Flow Analysis](#4.1).

### 3. Statement Transformation
The statement system transforms the control flow graph into a hierarchy of structured Java statements.
- `Statement`: The abstract base for constructs like `IfStatement`, `DoStatement`, and `SwitchStatement` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:27]().
- `MergeHelper` & `IfHelper`: Utility classes used in `MethodProcessor.codeToJava` to refine and simplify statement structures [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().

For details, see [Statement Transformation](#4.2).

### 4. Variable Processing
This system handles variable recovery, type inference, and naming.
- `VarProcessor`: Coordinates variable versioning and naming [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:12-13]().
- `VarTypeProcessor`: Performs type inference based on usage patterns.
- `SSAUConstructor`: Builds the Static Single Assignment form required for accurate data flow analysis.

For details, see [Variable Processing](#4.3).

## The Decompiler Context

`DecompilerContext` is a thread-local singleton that provides global access to the current decompilation state [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:64-66](). It acts as the primary registry for:
- **Options**: Accessing user preferences via `getOption(String)` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:121-123]().
- **State**: Tracking the `CURRENT_CLASS`, `CURRENT_METHOD_WRAPPER`, and `CURRENT_VAR_PROCESSOR` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:24-28]().
- **Services**: Providing access to the `StructContext`, `ClassesProcessor`, and `IFernflowerLogger` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:138-148]().

## Output Generation (`ClassWriter`)

The `ClassWriter` class implements `StatementWriter` and serves as the final serialization stage [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52](). It iterates through the `ClassNode` hierarchy, invoking late-stage processors like `InitializerProcessor` and `EnumProcessor` before writing the final source code to a `TextBuffer` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:128-140]().

### Late-Stage Refinement
Even during writing, Vineflower performs final simplifications:
- `SwitchHelper.simplifySwitches`: Late-stage switch refinement [src/org/jetbrains/java/decompiler/main/ClassWriter.java:97]().
- `IfHelper.prettifyIfs`: Final conditional cleanup [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:88-146](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:71-103]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java](src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/Instruction.java](src/org/jetbrains/java/decompiler/code/Instruction.java)
- [src/org/jetbrains/java/decompiler/code/InstructionSequence.java](src/org/jetbrains/java/decompiler/code/InstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/JumpInstruction.java](src/org/jetbrains/java/decompiler/code/JumpInstruction.java)
- [src/org/jetbrains/java/decompiler/code/SwitchInstruction.java](src/org/jetbrains/java/decompiler/code/SwitchInstruction.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java](src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/DecompileRecord.java](src/org/jetbrains/java/decompiler/main/rels/DecompileRecord.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomTracer.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DomTracer.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/GenericDominatorEngine.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/GenericDominatorEngine.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/SupportComponent.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/SupportComponent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/flow/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/TextUtil.java](src/org/jetbrains/java/decompiler/util/TextUtil.java)
- [test/org/jetbrains/java/decompiler/collections/FastSparseSetTest.java](test/org/jetbrains/java/decompiler/collections/FastSparseSetTest.java)
- [test/org/jetbrains/java/decompiler/collections/FixedFastSetTest.java](test/org/jetbrains/java/decompiler/collections/FixedFastSetTest.java)
- [testData/results/pkg/TestArrayFieldAccess.dec](testData/results/pkg/TestArrayFieldAccess.dec)
- [testData/results/pkg/TestFinallyThrow.dec](testData/results/pkg/TestFinallyThrow.dec)
- [testData/results/pkg/TestLVTReassignmentNoDebug.dec](testData/results/pkg/TestLVTReassignmentNoDebug.dec)
- [testData/results/pkg/TestSwitchExpressionNested1.dec](testData/results/pkg/TestSwitchExpressionNested1.dec)
- [testData/results/pkg/TestTernaryReturn2.dec](testData/results/pkg/TestTernaryReturn2.dec)
- [testData/src/java16/pkg/TestSwitchExpressionNested1.java](testData/src/java16/pkg/TestSwitchExpressionNested1.java)
- [testData/src/java16/pkg/TestTernaryReturn2.java](testData/src/java16/pkg/TestTernaryReturn2.java)
- [testData/src/java8/pkg/TestArrayFieldAccess.java](testData/src/java8/pkg/TestArrayFieldAccess.java)
- [testData/src/java8nodebug/pkg/TestLVTReassignmentNoDebug.java](testData/src/java8nodebug/pkg/TestLVTReassignmentNoDebug.java)

</details>



Control Flow Analysis is a critical phase in Vineflower's decompilation pipeline where bytecode instructions are transformed into a structured representation of program flow. This phase bridges the gap between linear bytecode instructions and the hierarchical statement structures needed for generating Java source code. It forms the foundation upon which later phases like Code Structuring (see **Statement Transformation**) and Expression Analysis (see **Expression System**) can operate.

## Where Control Flow Analysis Fits in the Decompilation Pipeline

Control Flow Analysis is the second major phase in Vineflower's decompilation process, orchestrated primarily by `MethodProcessor.codeToJava`.

```mermaid
flowchart TB
    classDef currentPhase fill:#ddd,stroke:#333,stroke-width:2px
    
    A["1. Bytecode Parsing (StructMethod.expandData)"] --> B
    
    subgraph Phase2["2. Control Flow Analysis"]:::currentPhase
        B["Instruction Sequence"] --> C["ControlFlowGraph Construction"]
        C --> D["Dead Code Removal (DeadCodeHelper)"]
        D --> E["JSR Inlining (ControlFlowGraph.inlineJsr)"]
        E --> F["Exception Deobfuscation (ExceptionDeobfuscator)"]
        F --> G["Dominance Analysis (DomHelper & DominatorEngine)"]
    end
    
    G --> H["3. Statement Tree Construction"]
    H --> I["4. Variable Processing (StackVarsProcessor)"]
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:87-174]()

## Key Components 

Control Flow Analysis involves several specialized classes that handle graph construction, simplification, and dominance calculations.

```mermaid
classDiagram
    class ControlFlowGraph {
        +VBStyleCollection blocks
        +List exceptions
        +BasicBlock first
        +BasicBlock last
        +buildBlocks(FullInstructionSequence seq)
        +inlineJsr(StructClass cl, StructMethod mt)
        +removeBlock(BasicBlock block)
    }
    
    class DomHelper {
        +parseGraph(Statement statement)
        +calcPostDominators(Statement statement)
    }
    
    class DeadCodeHelper {
        +removeDeadBlocks(ControlFlowGraph graph)
        +removeEmptyBlocks(ControlFlowGraph graph)
        +mergeBasicBlocks(ControlFlowGraph graph)
    }
    
    class DominatorEngine {
        +initialize()
        +isDominator(int node, int dom)
    }
    
    class FastExtendedPostdominanceHelper {
        +getExtendedPostdominators(Statement statement)
    }
    
    class DirectGraph {
        +DirectNode first
        +List nodes
    }

    ControlFlowGraph ..> DeadCodeHelper : processed by
    ControlFlowGraph ..> DomHelper : structured by
    DomHelper --> DominatorEngine : uses
    DomHelper --> FastExtendedPostdominanceHelper : uses
    FlattenStatementsHelper --> DirectGraph : produces
```

Sources: 
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:20-51]()
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:14-44]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java:10-20]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java:23-48]()

## Control Flow Graph Construction

The decompilation process begins by transforming the bytecode instruction sequence into a `ControlFlowGraph` (CFG).

### Basic Structure and Blocks
A `ControlFlowGraph` represents the program as a set of `BasicBlock` objects. A `BasicBlock` is a sequence of instructions with a single entry point and a single exit point [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:197-212]().

The construction process:
1. **Identify Starts**: `findStartInstructions` marks offsets that begin new blocks (targets of jumps, exception handlers, etc.) [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:212-225]().
2. **Create Blocks**: `createBasicBlocks` instantiates `BasicBlock` objects for identified ranges [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:201]().
3. **Connect Edges**: `connectBlocks` and `setExceptionEdges` establish the relationships between blocks [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:203-205]().

### CFG Preprocessing
Before the CFG can be turned into high-level Java statements, it must be cleaned:

- **Dead Code Elimination**: `DeadCodeHelper.removeDeadBlocks` performs a reachability analysis starting from the entry block and removes any unreachable `BasicBlock` [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:16-44]().
- **JSR Inlining**: For older bytecode (pre-Java 6), `inlineJsr` replaces `jsr`/`ret` subroutines with inlined copies of the subroutine blocks [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:106-113]().
- **Block Merging**: `DeadCodeHelper.mergeBasicBlocks` collapses chains of blocks that have a single predecessor/successor relationship into a single larger block [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:155]().

Sources:
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:106-113]()
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:16-44]()
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:105-115]()

## Exception Handling Analysis

Exceptions are represented in the CFG via `ExceptionRangeCFG` objects. These define a "protected range" of basic blocks and a "handler" block [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java:11-20]().

Key transformations include:
- **Circular Range Removal**: `ExceptionDeobfuscator.removeCircularRanges` cleans up ranges where the handler is inside the protected range [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:134]().
- **Multiple Entry Handling**: `handleMultipleEntryExceptionRanges` splits ranges that have more than one way to enter the protected code, which is necessary for valid Java `try` blocks [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:160]().
- **Dummy Handlers**: `insertDummyExceptionHandlerBlocks` adds synthetic blocks to satisfy requirements for certain deobfuscation patterns [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:167]().

Sources:
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java:134-169]()
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:34-38]()

## Dominance Analysis

Dominance analysis is the core logic used to identify where structured blocks (like `if` or `while`) begin and end.

### DominatorEngine
The `DominatorEngine` calculates the immediate dominators for the graph. A node $D$ dominates node $N$ if every path from the entry to $N$ must go through $D$ [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java:10-20](). This is used by `DomHelper` to determine the "head" of statements.

### FastExtendedPostdominanceHelper
Postdominance is the inverse: node $P$ postdominates $N$ if every path from $N$ to the exit goes through $P$. Vineflower uses an "Extended" version to handle `GeneralStatement` types where standard postdominance might be ambiguous due to multiple exits or infinite loops [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java:23-40]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorEngine.java:10-113]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java:23-87]()

## Irreducible CFG Handling

If a graph is "irreducible" (contains multiple entry points into a loop), it cannot be represented using standard Java loops without transformations. The `IrreducibleCFGDeobfuscator` handles these cases by duplicating blocks or introducing synthetic variables to track state, effectively "reducing" the graph into a form that can be expressed as structured code.

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:92-93]()

## DirectGraph and Data Flow

While the `ControlFlowGraph` is based on bytecode offsets and `BasicBlock` objects, Vineflower uses a `DirectGraph` for data flow analysis (specifically in `StackVarsProcessor` and `VarVersionsProcessor`).

### DirectNode and DirectEdge
A `DirectGraph` is a "flattened" version of the statement structure.
- `DirectNode`: Represents a unit of execution (often a single `Exprent` or a `BasicBlockStatement`) [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java:13-25]().
- `DirectEdge`: Connects nodes with types like `REGULAR`, `EXCEPTION`, or `FINALLY_CLOSE` [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectEdge.java]().

This graph is constructed by `FlattenStatementsHelper` and is used to propagate variable versions and simplify stack variables [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:123-130]().

```mermaid
flowchart LR
    subgraph "Statement Space"
        S1["IfStatement"] --> S2["BasicBlockStatement (Then)"]
        S1 --> S3["BasicBlockStatement (Else)"]
    end
    
    Flatten["FlattenStatementsHelper"] --> DG
    
    subgraph "DirectGraph Space"
        DG["DirectGraph"]
        DN1["DirectNode (Condition)"] --> DN2["DirectNode (Then)"]
        DN1 --> DN3["DirectNode (Else)"]
    end
```

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectGraph.java]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/DirectNode.java]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/flow/FlattenStatementsHelper.java]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:123-134]()

---

# Page: Statement Transformation

# Statement Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec](plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec)
- [plugins/kotlin/testData/results/pkg/TestTryReturn.dec](plugins/kotlin/testData/results/pkg/TestTryReturn.dec)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IfNode.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfNode.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SFormsConstructor.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SFormsConstructor.java)
- [testData/results/pkg/TestFinallyBlockVariableUse.dec](testData/results/pkg/TestFinallyBlockVariableUse.dec)
- [testData/results/pkg/TestIfTernary1.dec](testData/results/pkg/TestIfTernary1.dec)
- [testData/results/pkg/TestIfTernary1J17.dec](testData/results/pkg/TestIfTernary1J17.dec)
- [testData/results/pkg/TestLoopFinally.dec](testData/results/pkg/TestLoopFinally.dec)
- [testData/results/pkg/TestTryCatchFinally.dec](testData/results/pkg/TestTryCatchFinally.dec)
- [testData/results/pkg/TestTryReturn.dec](testData/results/pkg/TestTryReturn.dec)
- [testData/results/pkg/TestTryWithResourcesNestedLoop.dec](testData/results/pkg/TestTryWithResourcesNestedLoop.dec)
- [testData/results/pkg/TestVarRedef.dec](testData/results/pkg/TestVarRedef.dec)
- [testData/src/java17/pkg/TestIfElseTernary1J17.java](testData/src/java17/pkg/TestIfElseTernary1J17.java)
- [testData/src/java17/pkg/TestIfTernary1J17.java](testData/src/java17/pkg/TestIfTernary1J17.java)
- [testData/src/java8/pkg/TestIfElseTernary1.java](testData/src/java8/pkg/TestIfElseTernary1.java)
- [testData/src/java8/pkg/TestIfTernary1.java](testData/src/java8/pkg/TestIfTernary1.java)
- [testData/src/java8/pkg/TestLoopFinally.java](testData/src/java8/pkg/TestLoopFinally.java)

</details>



Statement transformation is a critical phase in Vineflower's decompilation process where the initial control flow graph is progressively restructured into high-level Java constructs. This stage follows expression parsing and stack variable simplification, focusing on identifying, transforming, and optimizing statement structures such as loops, conditionals, and sequences.

## Statement Transformation Pipeline

Statement transformation in Vineflower works through a series of specialized "helper" classes that each focus on specific aspects of restructuring the code. These helpers are applied in a deliberate sequence to progressively refine the statement structure, often called iteratively within `MethodProcessor.codeToJava`.

### Transformation Orchestration

The pipeline is primarily driven by iterative refinement. For instance, `MergeHelper.enhanceLoops` will continue to run as long as it detects changes, and `SequenceHelper.condenseSequences` is frequently called between other transformations to clean up the resulting structure.

Title: Statement Transformation Data Flow
```mermaid
flowchart TD
    classDef helper fill:#ddd,stroke:#333,stroke-width:1px
    
    CFG["Control Flow Graph"] --> MergeHelper:::helper
    MergeHelper -->|"enhanceLoops()"| IfHelper:::helper
    IfHelper -->|"mergeAllIfs()"| LabelHelper:::helper
    LabelHelper -->|"cleanUpEdges()"| SecondaryFunctions["SecondaryFunctionsHelper"]:::helper
    SecondaryFunctions -->|"identifySecondaryFunctions()"| SequenceHelper:::helper
    SequenceHelper -->|"condenseSequences()"| InlineSingleBlock["InlineSingleBlockHelper"]:::helper
    InlineSingleBlock -->|"inlineSingleBlocks()"| ExitHelper:::helper
    ExitHelper -->|"condenseExits()"| LoopExtractHelper:::helper
    LoopExtractHelper -->|"extractLoops()"| FinallyProcessor:::helper
    FinallyProcessor -->|"iterateGraph()"| ValidationHelper:::helper
    
    ValidationHelper -->|"validateStatement()"| ProcessedStatement["Processed Statement Tree"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:20-30](), [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java:18-24](), [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:17-28](), [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java:15-24](), [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:27-92]()

## Core Transformation Helpers

### MergeHelper (Loop Enhancement)
`MergeHelper` is responsible for elevating basic `DoStatement` structures (initially identified as `INFINITE` loops) into high-level Java loops.

- **`matchWhile`**: Identifies if the loop has a condition at the entrance [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:168-188]().
- **`matchDoWhile`**: Searches for an `IfStatement` at the end of the loop that breaks or continues back to the loop head [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:75-104]().
- **`matchFor`**: Looks for initialization expressions before the loop and increment expressions at the end of the loop body to form a standard `for(;;)` loop.
- **`matchForEach`**: Detects iterator-based patterns (e.g., `hasNext()`/`next()`) or array indexing patterns to reconstruct enhanced for-loops.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:48-73](), [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:75-150]()

### IfHelper (Conditional Collapsing)
`IfHelper` focuses on merging nested or adjacent `IfStatement` nodes into complex boolean expressions or `if-else` chains.

- **`collapseIfIf`**: Merges nested if-statements into a single if with a `BOOLEAN_AND` condition [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java:135-194]().
- **`collapseIfElse`**: Handles patterns that can be simplified into `if (cond1 && !cond2)` [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java:215-220]().
- **`collapseTernary`**: Identifies control flow patterns that represent the `? :` operator [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java:95-99]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java:54-120]()

### LabelHelper (Edge & Label Management)
`LabelHelper` manages the complexity of `StatEdge` objects, specifically `TYPE_BREAK` and `TYPE_CONTINUE`.

- **`liftClosures`**: Moves edges to higher-level statements if they point outside their current container [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:44-89]().
- **`lowContinueLabels`**: Adjusts continue edges to point to the correct loop header [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:105-139]().
- **`identifyLabels`**: Determines which statements require explicit Java labels based on the edges targeting them [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:30-42]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:17-28]()

### SequenceHelper & ExitHelper
These helpers simplify the overall tree structure.
- **`SequenceHelper.condenseSequences`**: Unfolds nested `SequenceStatement` objects and removes empty statements that contain no expressions [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java:31-103]().
- **`ExitHelper.integrateExits`**: Converts `break` edges that target a return statement into direct `return` statements within the block [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java:84-123]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java:21-27](), [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java:15-24]()

## Finally Block Processing

`FinallyProcessor` handles the complex task of de-inlining `finally` blocks. Java compilers often duplicate the code inside a `finally` block for every exit path (return, break, continue, or exception).

- **`iterateGraph`**: Traverses the statement tree to find `CatchAllStatement` nodes that represent potential finally blocks [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:58-120]().
- **Semaphore Insertion**: If a finally block cannot be cleanly de-inlined, Vineflower may insert a synthetic semaphore variable to preserve the original control flow [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:95-101]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:41-56](), [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:134-153]()

## Validation and Integrity

The `ValidationHelper` ensures that transformations haven't corrupted the statement tree or the underlying `DirectGraph`.

Title: Validation Checkpoints
```mermaid
graph TD
    V["ValidationHelper.validateStatement"] --> E["Check StatEdge Source/Dest"]
    V --> P["Verify Parent/Child Links"]
    V --> DG["Flatten to DirectGraph"]
    DG --> DGV["Validate DirectGraph Consistency"]
    
    subgraph "Code Entities"
    E --- S1["StatEdge.java"]
    P --- S2["Statement.java"]
    DG --- F["FlattenStatementsHelper.java"]
    end
```

- **`validateStatement`**: Recursively checks that every `StatEdge` points to a statement that actually exists within the `RootStatement` [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:27-58]().
- **`validateEdge`**: Verifies that `TYPE_BREAK` edges have a valid `closure` and do not point to their own source [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:144-169]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:24-92](), [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java:112-197]()

## Secondary Function Optimization

`SecondaryFunctionsHelper` performs expression-level optimizations that are best handled after the statement structure is mostly stable.

- **Negation**: It can negate `IfStatement` conditions to eliminate empty `if` blocks and move code into the `then` branch [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:53-87]().
- **Operator Identification**: It identifies compound assignments and other secondary Java operators [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:165-170]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:46-50](), [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:142-160]()

---

# Page: Variable Processing

# Variable Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java](src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/VarMapHolder.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/VarMapHolder.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionNode.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionNode.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTypeTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTypeTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/match/IMatchable.java](src/org/jetbrains/java/decompiler/struct/match/IMatchable.java)
- [src/org/jetbrains/java/decompiler/struct/match/MatchEngine.java](src/org/jetbrains/java/decompiler/struct/match/MatchEngine.java)
- [src/org/jetbrains/java/decompiler/struct/match/MatchNode.java](src/org/jetbrains/java/decompiler/struct/match/MatchNode.java)
- [src/org/jetbrains/java/decompiler/util/collections/fixed/ShortFastFixedSetFactory.java](src/org/jetbrains/java/decompiler/util/collections/fixed/ShortFastFixedSetFactory.java)
- [testData/results/pkg/TestRenameEntities.dec](testData/results/pkg/TestRenameEntities.dec)
- [testData/results/pkg/TestReturnTernaryChar.dec](testData/results/pkg/TestReturnTernaryChar.dec)
- [testData/results/pkg/TestTextTokens.dec](testData/results/pkg/TestTextTokens.dec)
- [testData/src/java8/pkg/TestRenameEntities.java](testData/src/java8/pkg/TestRenameEntities.java)
- [testData/src/java8/pkg/TestReturnTernaryChar.java](testData/src/java8/pkg/TestReturnTernaryChar.java)
- [testData/src/java8/pkg/TestTextTokens.java](testData/src/java8/pkg/TestTextTokens.java)

</details>



This document explains how Vineflower processes Java variables during decompilation, transforming bytecode-level variables into meaningful Java source code variables with proper types and names. Variable processing is a critical phase in the decompilation pipeline that takes place after control flow analysis and before final code generation.

## Overview of Variable Processing

Java bytecode operates with a simpler variable model than Java source code. At the bytecode level, variables are represented by local variable slots (numeric indices) and stack slots for temporary values. Vineflower's variable processing system converts these into properly typed, appropriately named Java source variables through several key phases:

```mermaid
flowchart LR
    subgraph "Variable Processing Pipeline"
    A["Split Variables\n(SSA Construction)"] --> B["Phi Node\nMerging"]
    B --> C["Type\nInference"]
    C --> D["Variable\nDefinition Placement"]
    D --> E["Final Variable\nNaming"]
    end
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:56-77](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:44-55]()

## Key Components

The variable processing system consists of several specialized components that work together:

```mermaid
classDiagram
    class VarProcessor {
        +setVarVersions(RootStatement)
        +setVarDefinitions(RootStatement)
        +getVarName(VarVersionPair)
        +getVarType(VarVersionPair)
    }
    
    class VarVersionsProcessor {
        +setVarVersions()
        -mergePhiVersions()
        -typeProcessor: VarTypeProcessor
    }
    
    class VarTypeProcessor {
        +calculateVarTypes(RootStatement, DirectGraph)
        -checkTypeExprent(Exprent)
        -changeExprentType(Exprent, VarType, Bound)
    }
    
    class VarDefinitionHelper {
        +setVarDefinitions()
        -mergeVars(Statement)
        -initStatement(Statement)
    }
    
    class SSAUConstructorSparseEx {
        +splitVariables(RootStatement, StructMethod)
        +ssuVersions: VarVersionsGraph
    }
    
    class VarExprent {
        -index: int
        -version: int
        -varType: VarType
        -definition: boolean
        +toJava(int)
    }
    
    VarProcessor --> VarVersionsProcessor : orchestrates
    VarProcessor --> VarDefinitionHelper : orchestrates
    VarVersionsProcessor --> VarTypeProcessor : uses
    VarVersionsProcessor --> SSAUConstructorSparseEx : uses
    VarDefinitionHelper --> VarExprent : configures
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:22-55](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:25-33](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:22-36](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:36-55](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:43-65]()

## Static Single Assignment (SSA) Form

Vineflower uses Static Single Assignment (SSA) form as an intermediate representation. In SSA form, each variable is assigned exactly once, which simplifies analysis of variable usage and data flow.

### SSA Construction

The SSA construction process is primarily handled by `SSAUConstructorSparseEx` (Sparse SSU Constructor). It tracks assignments to find effectively final variables and manages versioned memory dependencies via a `VarVersionsGraph`.

Key behaviors in `SSAUConstructorSparseEx`:
- **Variable Splitting**: The entry point `splitVariables` initiates the process [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:42-51]().
- **Read Handling**: `varReadSingleVersion` and `varReadMultipleVersions` manage how variable reads link back to previous versions or create PHI nodes [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:89-135]().
- **PHI Nodes**: `createOrUpdatePhiNode` handles control flow merge points by converting single-version reads into multi-version PHI nodes [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:138-188]().

### SSA vs SSU
Vineflower implements both `SSAConstructorSparseEx` (standard SSA) and `SSAUConstructorSparseEx` (SSA with Use-Def information). `SSAUConstructorSparseEx` is typically used for more advanced analysis as it maintains a full `VarVersionsGraph` [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:26-27]().

## Variable Type Inference

After SSA construction, Vineflower infers variable types using `VarTypeProcessor`. This component uses a lattice-based approach with `lowerBounds` and `upperBounds` for each `VarVersionPair`.

### Type Calculation Process
1. **Initialization**: Types are seeded from method parameters, `this` references, and implicitly defined variables (like catch block exceptions) [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:62-103]().
2. **Iteration**: The processor iterates over all expressions in the `DirectGraph`, calling `checkTypeExprent` to propagate constraints [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:124-138]().
3. **Constraint Propagation**: `changeExprentType` updates the bounds for a variable. If a lower bound exceeds an upper bound, a validation error is triggered [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:174-192]().
4. **Lattice Convergence**: The process continues until a fixed point is reached where no types change [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:43-46]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:38-60]()

## Scope Analysis and Definition Placement

`VarDefinitionHelper` is responsible for determining where variable definitions (e.g., `int x = 0;`) should be placed in the generated Java code.

### Scope Analysis logic
- **Implicit Definitions**: Parameters and catch variables are marked as implicitly defined so they don't get redundant declarations [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:90-116]().
- **Statement Mapping**: `mapVarDefStatements` tracks which statement a variable should be defined in [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:38-41]().
- **Loop Handling**: Special logic exists for `for` and `for-each` loops to ensure loop variables are defined in the loop header if possible [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:169-195]().
- **Name Clash Resolution**: `remapClashingNames` ensures that variables in nested scopes do not hide variables in outer scopes with the same name [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:49]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:155-200]()

## Variable Naming and LVT Integration

Variable naming is orchestrated by `VarProcessor`, which maintains the mapping between `VarVersionPair` and the final string name.

### Naming Strategies
1. **Local Variable Table (LVT)**: If debug information is present, `VarProcessor.setDebugVarNames` attempts to use names from the bytecode's LVT [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:57-80]().
2. **Method Parameters**: Parameter names are retrieved from the `MethodParameters` attribute or generated based on index [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:82-102]().
3. **Synthesized Names**: If no debug info is available, `VarNamesCollector` provides unique names like `var1`, `var2` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:23](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:167]().

### VarExprent Rendering
The `VarExprent.toJava()` method handles the final serialization of a variable. It determines:
- Whether to print a type definition (e.g., `int `) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:133-146]().
- Whether the variable is `final` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:134-136]().
- Whether to use Java 10+ `var` syntax for unrepresentable or intersection types [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:139-143]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:122-150](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:149-166]()

## Summary of Variable States

Variables transition through several internal states during the `MethodProcessor.codeToJava` pipeline:

| Phase | Representation | Key Class |
|-------|----------------|-----------|
| **Bytecode** | Slot Index | `StructMethod` |
| **SSA Construction** | `VarVersionPair` | `SSAUConstructorSparseEx` |
| **Type Inference** | `VarType` | `VarTypeProcessor` |
| **Naming** | String Name | `VarProcessor` |
| **Java Writing** | `TextBuffer` | `VarExprent` |

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessor.java](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:22-38]()

---

# Page: Bytecode Structures

# Bytecode Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/fabricmc/fernflower/api/IFabricResultSaver.java](src/net/fabricmc/fernflower/api/IFabricResultSaver.java)
- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/interpreter/InstructionImpact.java](src/org/jetbrains/java/decompiler/code/interpreter/InstructionImpact.java)
- [src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java](src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java](src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTypeTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTypeTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructModuleAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructModuleAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java)
- [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java](src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [src/org/jetbrains/java/decompiler/util/collections/NullableConcurrentHashMap.java](src/org/jetbrains/java/decompiler/util/collections/NullableConcurrentHashMap.java)
- [testData/results/module-info.dec](testData/results/module-info.dec)
- [testData/results/pkg/TestFmtProcessor.dec](testData/results/pkg/TestFmtProcessor.dec)
- [testData/results/pkg/TestGenericWildcard.dec](testData/results/pkg/TestGenericWildcard.dec)
- [testData/results/pkg/TestGenericsInvocUnchecked.dec](testData/results/pkg/TestGenericsInvocUnchecked.dec)
- [testData/results/pkg/TestRecordGenericSuperclass.dec](testData/results/pkg/TestRecordGenericSuperclass.dec)
- [testData/results/pkg/TestRecordInner.dec](testData/results/pkg/TestRecordInner.dec)
- [testData/results/pkg/TestRecordPatterns1.dec](testData/results/pkg/TestRecordPatterns1.dec)
- [testData/results/pkg/TestRecordPatterns2.dec](testData/results/pkg/TestRecordPatterns2.dec)
- [testData/src/java21/pkg/TestRecordPatterns1.java](testData/src/java21/pkg/TestRecordPatterns1.java)
- [testData/src/java21/pkg/TestRecordPatterns2.java](testData/src/java21/pkg/TestRecordPatterns2.java)
- [testData/src/java8/pkg/TestGenericWildcard.java](testData/src/java8/pkg/TestGenericWildcard.java)
- [testData/src/java9/sample.module/TestModuleAnno.java](testData/src/java9/sample.module/TestModuleAnno.java)
- [testData/src/java9/sample.module/module-info.java](testData/src/java9/sample.module/module-info.java)

</details>



This page describes how Vineflower parses, represents, and manages raw JVM class file structures. The system transforms binary bytecode into a structured object model that serves as the foundation for all subsequent decompilation stages.

## Data Representation Model

Vineflower uses a hierarchical model to represent the components of a Java class file. Most structural entities inherit from `StructMember`, which provides common handling for access flags and attributes [src/org/jetbrains/java/decompiler/struct/StructMember.java:20-27]().

### Core Structural Entities

| Entity | Class | Responsibility |
| :--- | :--- | :--- |
| **Class** | `StructClass` | Represents a full `.class` file, including constant pool, fields, methods, and interfaces [src/org/jetbrains/java/decompiler/struct/StructClass.java:53](). |
| **Method** | `StructMethod` | Contains method descriptors, access flags, and raw bytecode/exception data [src/org/jetbrains/java/decompiler/struct/StructMethod.java:36](). |
| **Field** | `StructField` | Represents a class field with its name and descriptor [src/org/jetbrains/java/decompiler/struct/StructField.java:12](). |
| **Record Component** | `StructRecordComponent` | Specifically handles components for Java 14+ Record types [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java:13](). |

### Class Structure Parsing
The `StructClass.create()` method implements the standard JVM class file format parser. It reads the magic number, versions, and then sequentially processes the constant pool before moving to class metadata [src/org/jetbrains/java/decompiler/struct/StructClass.java:54-95]().

### Method Bytecode Parsing
`StructMethod` manages the transition from raw bytes to instruction sequences. Bytecode is parsed lazily via `expandData()` [src/org/jetbrains/java/decompiler/struct/StructMethod.java:100-105](). The `parseBytecode()` function iterates through the byte array, identifying opcodes and their operands, and produces a `FullInstructionSequence` [src/org/jetbrains/java/decompiler/struct/StructMethod.java:115-125]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructMember.java](), [src/org/jetbrains/java/decompiler/struct/StructClass.java](), [src/org/jetbrains/java/decompiler/struct/StructMethod.java]()

## Context and Loading

The decompiler maintains a global state of all classes being processed through the `StructContext`.

### StructContext and ContextUnit
`StructContext` acts as the primary container for all loaded classes, organized into `ContextUnit` objects [src/org/jetbrains/java/decompiler/struct/StructContext.java:50-52](). 
*   **ContextUnit**: Represents a source of bytecode (e.g., a JAR file, a directory, or a single class) [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:24-45]().
*   **Lazy Loading**: Classes are not fully parsed until needed. `StructContext.getClass()` uses a `SENTINEL_CLASS` pattern to manage missing or pending classes [src/org/jetbrains/java/decompiler/struct/StructContext.java:77-93]().
*   **LazyLoader**: Implements the `IBytecodeProvider` logic to fetch raw bytes from external sources only when a `StructClass` requires expansion [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java:16]().

### Entity Space Mapping: Loading Pipeline

This diagram maps the natural language concepts of "loading a project" to the specific code entities involved.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input JAR/Folder"]
        Request["Class Request"]
        Binary["Raw Bytecode"]
    end

    subgraph "Code Entity Space"
        SC["StructContext"]
        CU["ContextUnit"]
        LL["LazyLoader"]
        SClass["StructClass"]
        IS["IContextSource"]
    end

    Input --> SC
    SC -->|"contains"| CU
    CU -->|"wraps"| IS
    Request -->|"getClass(name)"| SC
    SC -->|"tryLoadClass()"| CU
    CU -->|"getClassBytes()"| IS
    IS -->|"provides"| Binary
    Binary -->|"StructClass.create()"| SClass
    SClass -.->|"uses for expansion"| LL
```
Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java](), [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](), [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java]()

## Attributes System

JVM attributes (e.g., `Code`, `Signature`, `LineNumberTable`) are handled by the `attr/` package.

### StructGeneralAttribute
All attributes extend `StructGeneralAttribute`. The system uses a registry-based factory pattern:
1.  `ClassAttributeRegistry` maps attribute names (as `Key<T>`) to suppliers [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:48-56]().
2.  `init()` registers standard attributes like `BootstrapMethods`, `InnerClasses`, and `LocalVariableTable` [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:59-85]().
3.  `readAttributes()` in `StructMember` iterates through the class file's attribute table and dispatches to concrete implementations [src/org/jetbrains/java/decompiler/struct/StructMember.java:58-87]().

### Key Attribute Types
*   **StructCodeAttribute**: Extracts the actual bytecode, stack size, and local variable count. It also contains nested attributes specific to the code block [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java:16]().
*   **StructGenericSignatureAttribute**: Stores the raw string for generic types [src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java:12]().
*   **StructLineNumberTableAttribute**: Maps bytecode offsets to source line numbers [src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java:19]().

Sources: [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](), [src/org/jetbrains/java/decompiler/struct/StructMember.java](), [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java]()

## Constant Pool

The `ConstantPool` class parses and resolves the `cp_info` table [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:20]().

### Constant Types
Vineflower categorizes constants into two main types:
1.  **PrimitiveConstant**: Holds direct values like `UTF8`, `Integer`, `Float`, `Long`, `Double`, and `Class` (as a name index) [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java:11]().
2.  **LinkConstant**: Represents symbolic references that point to other pool entries, such as `Fieldref`, `Methodref`, `InterfaceMethodref`, and `NameAndType` [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java:12]().

### Resolution Process
The pool is resolved in multiple passes to handle dependencies (e.g., a `Methodref` pointing to a `NameAndType` which points to `UTF8` entries) [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:98-103]().

Sources: [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](), [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](), [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java]()

## Type System

The `gen/` package defines the internal representation of Java types and descriptors.

### VarType and CodeType
`VarType` is the fundamental unit for representing variable types. It uses `CodeType` (an enum/constant set) to distinguish between primitives, objects, and metadata types [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:15-43]().
*   It handles array dimensions via `arrayDim` [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:61]().
*   It provides static constants for common types like `VARTYPE_INT`, `VARTYPE_OBJECT`, and `VARTYPE_STRING` [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:20-45]().

### GenericType and Descriptors
`GenericType` extends `VarType` to support complex signatures including wildcards and type arguments [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:20]().
*   **Parsing**: `GenericType.parse()` handles the recursive parsing of formal type parameters (e.g., `Ljava/util/List<Ljava/lang/String;>;`) [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:40-139]().
*   **Wildcards**: Supports `EXTENDS`, `SUPER`, and `UNBOUND` (`*`) wildcards [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:22-25]().

### Type System Interaction

This diagram shows how raw signatures are converted into the `VarType` hierarchy.

```mermaid
graph LR
    subgraph "Bytecode Descriptors"
        Desc["(Ljava/lang/String;)V"]
        Sig["Ljava/util/Map<TK;TV;>;"]
    end

    subgraph "Type Objects"
        MD["MethodDescriptor"]
        VT["VarType"]
        GT["GenericType"]
    end

    Desc -->|"MethodDescriptor.parseDescriptor()"| MD
    MD -->|"return/params"| VT
    Sig -->|"GenericType.parse()"| GT
    GT --|> VT
```

Sources: [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](), [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](), [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java]()

---

# Page: Special Features

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This page provides an overview of the specialized decompilation features in Vineflower that handle complex Java language constructs. These features go beyond basic bytecode-to-source transformation to reconstruct modern Java syntax and make decompiled code more readable and maintainable.

## Modern Java Language Features

Vineflower supports decompilation of modern Java language features introduced in Java 8 through Java 21+. The orchestration of these features is primarily handled during the statement and expression transformation phases.

```mermaid
flowchart TD
    classDef feature fill:#f5f5f5,stroke:#333,stroke-width:1px

    subgraph "Java 8 Features":::feature
        Lambdas["Lambda Expressions"]
        MethodRef["Method References"]
        DefaultMethods["Interface Default Methods"]
    end

    subgraph "Java 9-15 Features":::feature
        PrivateInterfaceMethods["Private Interface Methods"]
        VarHandles["VarHandles"]
        StringConcat["String Concatenation Strategies"]
    end

    subgraph "Java 16+ Features":::feature
        Records["Record Classes"]
        SealedClasses["Sealed Classes"]
        PatternMatching["Pattern Matching for instanceof"]
        SwitchExpr["Switch Expressions"]
        SwitchPattern["Pattern Matching in Switch"]
    end

    subgraph "Java 21 Features":::feature
        RecordPatterns["Record Patterns"]
        StringTemplates["String Templates"]
        UnnamedVars["Unnamed Variables"]
    end
```

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:180-202](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:60-71]()

### Feature Sub-Topics

For detailed technical implementation details, see the following child pages:

- **[Switch Processing](#5.1)**: Covers `SwitchStatement`, `SwitchExprent`, and the `SwitchHelper` used for enum and string switch simplification [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:91-100]().
- **[Exception Handling](#5.2)**: Details the processing of `try-catch-finally` blocks, `try-with-resources`, and the `FinallyProcessor` which handles de-inlining [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:138-142]().
- **[Pattern Matching](#5.3)**: Explains the recovery of `instanceof` patterns and switch patterns introduced in modern Java [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:180-184]().
- **[Lambda and Nested Class Recovery](#5.4)**: Describes how `LambdaProcessor` and `NestedClassProcessor` reconstruct anonymous classes and functional expressions [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java:1-20]().
- **[Bytecode Mapping](#5.5)**: Details the `BytecodeSourceMapper` and `TextBuffer` mechanisms for linking source lines to bytecode offsets [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:150-154]().
- **[String Concatenation and Special Expressions](#5.6)**: Covers `ConcatenationHelper`, `CondyHelper`, and assertion recovery [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:36-40]().

## Special Value and Expression Handling

Vineflower includes several helpers to simplify complex bytecode patterns back into idiomatic Java expressions.

### Mathematical and Special Constants

The `ConstExprent` class recognizes raw numeric values that correspond to known mathematical constants or boundary values. This significantly improves readability by replacing obscure literals with named constants like `Math.PI` or `Double.MAX_VALUE`.

```mermaid
flowchart TD
    RawValue["Raw Numeric Value (ConstExprent)"] -->|"Recognize Pattern"| SpecialValue["Special Value Check"]
    
    SpecialValue -->|"π/e Constants"| MathConstants["UNINLINED_DOUBLES / UNINLINED_FLOATS"]
    SpecialValue -->|"NaN/Infinity"| FloatingConstants["Double/Float Constants"]
    SpecialValue -->|"MIN/MAX Values"| BoundaryConstants["Type Boundary Constants"]
    
    MathConstants --> FormattedOutput["toJava() Output"]
    FloatingConstants --> FormattedOutput
    BoundaryConstants --> FormattedOutput
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:42-130]()

### Complex Constant Dynamic (Condy)

Vineflower supports the decompilation of `CONSTANT_Dynamic` entries. When `DECOMPILE_COMPLEX_CONDYS` is enabled, the decompiler attempts to resugar these into readable expressions rather than leaving them as raw bootstrap method calls.

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:361-365](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:117-120]()

## Control Flow Enhancement

### Ternary and If-Else Simplification

The `SimplifyExprentsHelper` and `IfHelper` work together to collapse complex control flow into ternary expressions (`? :`) or simplified `if` structures. This includes merging composed conditions and simplifying boolean logic.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:72-74](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:102-106]()

### Try-Loop Fixes

Vineflower includes specific logic to handle try-catch blocks that are interleaved with loop structures in ways that are difficult to structure. The `TRY_LOOP_FIX` preference enables heuristics to correctly nest these blocks.

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:186-190]()

## Type Handling and Inference

Vineflower performs advanced type inference to properly reconstruct generic type information, especially for method invocations and variable assignments.

```mermaid
graph TD
    subgraph "Type System Components"
        direction TB
        VarType["VarType (Basic & Object Types)"]
        GenericType["GenericType (Type Parameters & Bounds)"]
        MethodDescriptor["MethodDescriptor (Parameter/Return Types)"]
    end

    subgraph "Inference Logic"
        direction TB
        InvocationExprent["InvocationExprent.getInferredExprType()"]
        AssignmentExprent["AssignmentExprent.checkExprTypeBounds()"]
        NewExprent["NewExprent.getInferredExprType()"]
    end

    VarType --> Inference["Type Inference Engine"]
    GenericType --> Inference
    MethodDescriptor --> Inference
    
    Inference --> InvocationExprent
    Inference --> AssignmentExprent
    Inference --> NewExprent
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:206-308](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:58-87](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-118]()

### Record Classes and Enums

Vineflower has specialized logic for high-level class types:
- **Records**: Reconstructs components and canonical constructors [src/org/jetbrains/java/decompiler/main/ClassWriter.java:143-144]().
- **Enums**: Clears synthetic methods like `values()` and `valueOf()` to restore the original `enum` declaration [src/org/jetbrains/java/decompiler/main/ClassWriter.java:137-139]().

## Configuration and Extension

The behavior of these special features is governed by the `IFernflowerPreferences` system, allowing users to toggle specific resugaring logic (e.g., `DECOMPILE_INNER`, `REMOVE_BRIDGE`, `FINALLY_DEINLINE`).

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-148]()

---

# Page: Switch Processing

# Switch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchHeadExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchHeadExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [testData/results/TestEclipseSwitchString.dec](testData/results/TestEclipseSwitchString.dec)
- [testData/results/pkg/TestExtendsList.dec](testData/results/pkg/TestExtendsList.dec)
- [testData/results/pkg/TestGenericMap.dec](testData/results/pkg/TestGenericMap.dec)
- [testData/results/pkg/TestGenericMapEntireClasspath.dec](testData/results/pkg/TestGenericMapEntireClasspath.dec)
- [testData/results/pkg/TestPatternMatchSwitchString.dec](testData/results/pkg/TestPatternMatchSwitchString.dec)
- [testData/results/pkg/TestSingleCaseStrSwitch.dec](testData/results/pkg/TestSingleCaseStrSwitch.dec)
- [testData/results/pkg/TestStringSwitchTypes.dec](testData/results/pkg/TestStringSwitchTypes.dec)
- [testData/results/pkg/TestSwitchDefaultCaseReturn.dec](testData/results/pkg/TestSwitchDefaultCaseReturn.dec)
- [testData/results/pkg/TestSwitchExprString1.dec](testData/results/pkg/TestSwitchExprString1.dec)
- [testData/results/pkg/TestSwitchExpressionIfBlocks.dec](testData/results/pkg/TestSwitchExpressionIfBlocks.dec)
- [testData/results/pkg/TestSwitchInTry.dec](testData/results/pkg/TestSwitchInTry.dec)
- [testData/results/pkg/TestSwitchOnEnumJ21.dec](testData/results/pkg/TestSwitchOnEnumJ21.dec)
- [testData/results/pkg/TestUnknownCastJ17.dec](testData/results/pkg/TestUnknownCastJ17.dec)
- [testData/src/java16/pkg/TestSwitchExprString1.java](testData/src/java16/pkg/TestSwitchExprString1.java)
- [testData/src/java16/pkg/TestSwitchExpressionIfBlocks.java](testData/src/java16/pkg/TestSwitchExpressionIfBlocks.java)
- [testData/src/java17/pkg/TestSingleCaseStrSwitch.java](testData/src/java17/pkg/TestSingleCaseStrSwitch.java)
- [testData/src/java17/pkg/TestStringSwitchTypes.java](testData/src/java17/pkg/TestStringSwitchTypes.java)
- [testData/src/java17/pkg/TestSwitchDefaultCaseReturn.java](testData/src/java17/pkg/TestSwitchDefaultCaseReturn.java)
- [testData/src/java21/pkg/TestSwitchOnEnumJ21.java](testData/src/java21/pkg/TestSwitchOnEnumJ21.java)
- [testData/src/java25/pkg/TestPatternMatchSwitchString.java](testData/src/java25/pkg/TestPatternMatchSwitchString.java)

</details>



This page documents how Vineflower decompiles and transforms switch statements and expressions, focusing on specialized handling for different switch types. The decompiler must overcome several challenges, particularly with enum switches, string switches, and pattern matching switches, as the Java compiler transforms these into complex structures in bytecode.

## Overview of Switch Representation

In Vineflower, switches are represented by several interrelated classes that handle different aspects of the switch construct:

```mermaid
classDiagram
    direction TB
    class "SwitchStatement" {
        -List~Statement~ caseStatements
        -List~List~StatEdge~~ caseEdges
        -List~List~Exprent~~ caseValues
        -List~Exprent~ caseGuards
        -StatEdge defaultEdge
        -List~Exprent~ headexprent
        +isPhantom() boolean
        +toJava(indent) TextBuffer
    }
    
    class "SwitchHeadExprent" {
        -Exprent value
        -List~List~Exprent~~ caseValues
        +getExprType() VarType
        +toJava(indent) TextBuffer
    }
    
    class "SwitchExprent" {
        -SwitchStatement backing
        -VarType type
        -boolean fallthrough
        -boolean standalone
        +toJava(indent) TextBuffer
    }
    
    class "SwitchHelper" {
        +simplifySwitches(Statement, StructMethod, RootStatement) boolean
        -simplify(SwitchStatement, StructMethod, RootStatement) boolean
        -simplifySwitchOnEnumJ21(SwitchStatement, RootStatement) boolean
    }

    class "SwitchExpressionHelper" {
        +processSwitchExpressions(Statement) boolean
    }

    class "SwitchPatternMatchProcessor" {
        +processPatternMatching(Statement) boolean
    }
    
    SwitchStatement --> "1" SwitchHeadExprent : contains
    SwitchExprent --> "1" SwitchStatement : references
    SwitchHelper ..> SwitchStatement : processes
    SwitchExpressionHelper ..> SwitchStatement : transforms
    SwitchPatternMatchProcessor ..> SwitchStatement : processes
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:24-42](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:16-30](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:26-40](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:13-38](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:22-50]()

## Switch Processing Flow

The process of identifying and transforming switch statements occurs in several stages, orchestrated primarily within `MethodProcessor.codeToJava`.

```mermaid
flowchart TB
    A["Control Flow Analysis"] --> B["Basic Block with LastBasicType.SWITCH"]
    B --> C["SwitchStatement.isHead()"]
    C --> D["Create SwitchStatement"]
    D --> E["SwitchExpressionHelper.processSwitchExpressions()"]
    E --> F["SwitchHelper.simplifySwitches()"]
    F --> G{{"Switch Type?"}}
    
    G -- "Enum Switch" --> H["Simplify Enum Switch"]
    G -- "String Switch" --> I["Simplify String Switch"]
    
    F --> J["SwitchPatternMatchProcessor.processPatternMatching()"]
    J --> K["Generate Java Source via toJava()"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:84-105](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:15-36](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:27-38](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:23-31]()

## Enum Switch Processing

Java compiles switches on enum values into switches on ordinal values, usually using a synthetic array that maps ordinals to case labels. Vineflower must reverse this process to recover the original enum values.

### Enum Switch Transformation Logic
1. **Detection**: `SwitchHelper.getEnumArrayExprent` identifies if the switch value is an access to a synthetic mapping array [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:47-48]().
2. **Mapping Recovery**: The helper looks into the `<clinit>` of the class containing the array to find how the array is populated with enum ordinals [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:56-60]().
3. **Replacement**: Integer constants in `case` labels are replaced with the actual `FieldExprent` representing the enum constant [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:157-158]().

For Java 21+, `simplifySwitchOnEnumJ21` handles the new `invokedynamic` based enum switches using `SwitchBootstraps` [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:41-43]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:40-126](), [testData/results/pkg/TestSwitchOnEnumJ21.dec:7-13]()

## String Switch Processing

String switches are compiled into a two-step process: a switch on the string's `hashCode()`, followed by an `equals()` check, and finally a switch on a generated integer index.

`SwitchHelper` detects this pattern by looking for `hashCode()` invocations in the switch head [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:444-446](). It then:
1. Identifies the "second" switch that uses the result of the string comparisons.
2. Maps the integer case values back to the original string constants.
3. Collapses the structure back into a single `SwitchStatement` on the string variable.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:440-540]()

## Pattern Matching in Switches (Java 17-21+)

The `SwitchPatternMatchProcessor` handles modern Java pattern matching in switches. It specifically looks for the `typeSwitch` bootstrap method [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:103]().

### Key Transformations:
- **Selector Recovery**: Replaces the `typeSwitch` invocation with the actual object being switched on [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:69]().
- **Guard Extraction**: Detects and extracts "guards" (the `when` clause) by analyzing if-statements inside case blocks that jump back to the switch for re-evaluation [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:90-116]().
- **Pattern Variable Recovery**: Identifies `PatternExprent` and associates it with the case label [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:169-181]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:50-185](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:159-167]()

## Switch Expressions and Yield

Switch expressions (introduced in Java 12/14) are handled by `SwitchExpressionHelper` and represented by `SwitchExprent`.

### Transformation Process:
1. **Identification**: `processStatement` analyzes `SwitchStatement` to see if all exit paths assign to the same variable or return a value [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:38-84]().
2. **Phantomization**: The original `SwitchStatement` is marked as `phantom` [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:199]().
3. **Yield Insertion**: Assignments within the cases are replaced with `YieldExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:208-210]().
4. **Expression Creation**: A `SwitchExprent` is created, wrapping the phantom statement, allowing it to be used inside other expressions (like assignments or return statements) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:24-30]().

### Yield Representation:
`YieldExprent` represents the `yield` keyword. During `toJava()`, if it's a simple switch expression, the `yield` keyword might be omitted in favor of the arrow `->` syntax [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:145-152]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:15-118](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:133-163]()

## Summary of Key Classes

| Class | Responsibility |
|-------|----------------|
| `SwitchStatement` | The core structural representation of a switch in the CFG [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:24](). |
| `SwitchHelper` | Simplifies complex bytecode patterns (Enum, String) into high-level switches [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:26](). |
| `SwitchExpressionHelper` | Converts `SwitchStatement` into `SwitchExprent` where applicable [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchExpressionHelper.java:13](). |
| `SwitchPatternMatchProcessor` | Handles Java 17+ pattern matching and guards [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:22](). |
| `SwitchExprent` | Represents a switch that returns a value [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:16](). |
| `YieldExprent` | Represents the `yield` statement within switch expressions [src/org/jetbrains/java/decompiler/modules/decompiler/exps/YieldExprent.java:13](). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:24-42](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:26-38](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java:16-30]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec](plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec)
- [plugins/kotlin/testData/results/pkg/TestTryReturn.dec](plugins/kotlin/testData/results/pkg/TestTryReturn.dec)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SynchronizedHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SynchronizedHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [testData/classes/custom/TestJava1Synchronized.class](testData/classes/custom/TestJava1Synchronized.class)
- [testData/classes/custom/source/TestJava1Synchronized.java](testData/classes/custom/source/TestJava1Synchronized.java)
- [testData/results/TestHotjava.dec](testData/results/TestHotjava.dec)
- [testData/results/TestJava1Synchronized.dec](testData/results/TestJava1Synchronized.dec)
- [testData/results/pkg/TestFinallyBlockVariableUse.dec](testData/results/pkg/TestFinallyBlockVariableUse.dec)
- [testData/results/pkg/TestGroovyClass.dec](testData/results/pkg/TestGroovyClass.dec)
- [testData/results/pkg/TestGroovyTryCatch.dec](testData/results/pkg/TestGroovyTryCatch.dec)
- [testData/results/pkg/TestLoopFinally.dec](testData/results/pkg/TestLoopFinally.dec)
- [testData/results/pkg/TestSynchronized.dec](testData/results/pkg/TestSynchronized.dec)
- [testData/results/pkg/TestTryCatchFinally.dec](testData/results/pkg/TestTryCatchFinally.dec)
- [testData/results/pkg/TestTryLoop.dec](testData/results/pkg/TestTryLoop.dec)
- [testData/results/pkg/TestTryReturn.dec](testData/results/pkg/TestTryReturn.dec)
- [testData/results/pkg/TestTryWithResourcesLoopJ16.dec](testData/results/pkg/TestTryWithResourcesLoopJ16.dec)
- [testData/results/pkg/TestTryWithResourcesNestedLoop.dec](testData/results/pkg/TestTryWithResourcesNestedLoop.dec)
- [testData/results/pkg/TestTryWithResourcesReturn.dec](testData/results/pkg/TestTryWithResourcesReturn.dec)
- [testData/results/pkg/TestTryWithResourcesReturnJ16.dec](testData/results/pkg/TestTryWithResourcesReturnJ16.dec)
- [testData/results/pkg/TestTryWithResourcesSwitchJ16.dec](testData/results/pkg/TestTryWithResourcesSwitchJ16.dec)
- [testData/results/pkg/TestVarRedef.dec](testData/results/pkg/TestVarRedef.dec)
- [testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java](testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java)
- [testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java](testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java)
- [testData/src/java8/pkg/TestLoopFinally.java](testData/src/java8/pkg/TestLoopFinally.java)
- [testData/src/java8/pkg/TestSynchronized.java](testData/src/java8/pkg/TestSynchronized.java)
- [testData/src/java8/pkg/TestTryWithResourcesReturn.java](testData/src/java8/pkg/TestTryWithResourcesReturn.java)

</details>



Exception handling is a critical component of the Vineflower decompiler that reconstructs Java's try-catch-finally blocks and try-with-resources statements from JVM bytecode. This page explains how Vineflower processes Java's exception handling constructs, including control flow analysis, transformation of finally blocks, and reconstruction of try-with-resources statements.

## Overview

In Java bytecode, exception handling is implemented using exception tables and jump instructions rather than the high-level structured exception handling syntax of Java source code. Vineflower must analyze these low-level constructs to recreate the original source-level exception handling structures.

The exception handling system in Vineflower addresses several key challenges:

1. Processing try-catch-finally blocks with proper control flow.
2. Handling try-with-resources statements (both Java 8 and Java 11+ implementations).
3. Managing complex control flow in finally blocks (like breaks, continues, and returns).
4. De-inlining duplicated finally block code or using semaphores to preserve logic.

## Key Components

The following diagram maps the logical exception handling flow to the primary classes and statements involved in the process.

```mermaid
graph TD
    MethodProcessor["MethodProcessor.codeToJava()"] --> FinallyProcessor["FinallyProcessor"]
    MethodProcessor --> TryHelper["TryHelper"]
    
    FinallyProcessor --> CatchAllStmt["CatchAllStatement"]
    FinallyProcessor --> VarProc["VarProcessor.getSyntheticSemaphores()"]
    
    TryHelper --> TryWithResProc["TryWithResourcesProcessor"]
    TryHelper --> SequenceHelper["SequenceHelper.condenseSequences()"]
    
    TryWithResProc --> CatchStmt["CatchStatement"]
    TryWithResProc --> CatchAllStmt
    
    SynchronizedHelper["SynchronizedHelper"] --> SyncStmt["SynchronizedStatement"]
```

### Core Classes

1.  **`FinallyProcessor`**: Analyzes and transforms finally blocks. It handles the "de-inlining" of code that the Java compiler duplicates for different exit paths (normal, exception, and control flow jumps) [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:41-56]().
2.  **`TryWithResourcesProcessor`**: Specifically handles the reconstruction of `try-with-resources`. It contains logic for both the "old style" (Java 8, involving complex finally/catch blocks) and "new style" (Java 11+, involving `addSuppressed` calls) [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:22-25]().
3.  **`TryHelper`**: Orchestrates try statement enhancement, including merging nested try-with-resources and invoking the version-specific TWR processors [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:12-27]().
4.  **`SynchronizedStatement` & `SynchronizedHelper`**: Handle the `synchronized` block, which is represented in bytecode via `monitorenter`/`monitorexit` and an implicit exception handler [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:21-23]().
5.  **`CatchStatement`**: Represents a standard `try-catch` block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-36]().
6.  **`CatchAllStatement`**: Represents a `try-finally` or a monitor-exit catch-all block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:21-25]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:41-56]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:22-25]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:12-27]()

## Finally Block Processing

Finally blocks are challenging because the bytecode does not have a "finally" instruction. Instead, the compiler duplicates the finally code or uses a subroutine (JSR/RET in older versions). Vineflower's `FinallyProcessor` identifies these patterns to reconstruct a single `finally` block.

### De-inlining and Semaphores

When Vineflower cannot safely verify that duplicated code blocks are identical "finally" segments, or when control flow is too complex to inline, it uses **Synthetic Semaphores** [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:95-105]().

```mermaid
flowchart TD
    FindCatchAll["Find CatchAllStatement"] --> IsFinally{"Is it a Finally?"}
    IsFinally -->|"Yes"| Verify{"verifyFinallyEx()"}
    Verify -->|"Success"| Inline["Inline return/exit vars"]
    Verify -->|"Failure"| Semaphore["Insert Semaphore Variable"]
    Semaphore -->|"Mark Synthetic"| VarProc["VarProcessor.getSyntheticSemaphores()"]
    Inline --> DeadCode["DeadCodeHelper.removeDeadBlocks()"]
```

- **Verification**: `verifyFinallyEx` checks if the code at the handler matches the duplicated code in the try/catch blocks [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:90-94]().
- **Semaphores**: If verification fails, a semaphore variable (integer) is introduced to track the exit path. This variable is added to `varProcessor.getSyntheticSemaphores()` to ensure it can be identified (and commented) in the final output [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:95-100]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:58-120]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:90-105]()

## Try-with-Resources (TWR)

Vineflower supports TWR reconstruction for multiple Java versions. This is orchestrated by `TryHelper.enhanceTryStats` [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:13-27]().

### Java 8 (Old Style)
Java 8 TWR involves a complex `finally` block that handles `null` checks and `Throwable.addSuppressed`. `TryWithResourcesProcessor.makeTryWithResource` looks for this specific `CatchAllStatement` structure [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:24-103]().

### Java 11+ (New Style)
Java 11 changed the TWR bytecode generation to remove the explicit finally block in favor of a simpler catch block structure. `TryWithResourcesProcessor.makeTryWithResourceJ11` detects these patterns by looking for `Throwable` catch blocks and `close()` invocations [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:107-267]().

### Merging Nested Resources
Compilers often generate nested `try` statements for multiple resources. `TryHelper.mergeTry` flattens these into a single `try (Res r1 = ...; Res r2 = ...)` statement [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:69-128]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:24-105]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:107-267]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:69-128]()

## Synchronized Blocks

Synchronized blocks are handled similarly to try-finally because they require a "catch-all" handler to ensure the monitor is released (`monitorexit`) even if an exception occurs.

- **`SynchronizedStatement`**: Encapsulates the monitor object and the protected body [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:24-34]().
- **`SynchronizedHelper`**: Helps in identifying and clean up the `monitorenter`/`monitorexit` patterns and the associated temporary variables used for the monitor object [src/org/jetbrains/java/decompiler/modules/decompiler/SynchronizedHelper.java:1-20]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:24-34]()

## Implementation Details: Statement Structure

The following table describes the `Statement` types used for exception handling:

| Class | StatementType | Description |
| :--- | :--- | :--- |
| `CatchStatement` | `TRY_CATCH` | Represents `try { ... } catch (Exception e) { ... }`. Contains a list of `resources` for TWR [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-29](). |
| `CatchAllStatement` | `CATCH_ALL` | Represents a `try { ... } finally { ... }`. The `isFinally` flag distinguishes it from raw catch-all handlers [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:21-25](). |
| `SynchronizedStatement` | `SYNCHRONIZED` | Represents `synchronized(obj) { ... }`. Tracks the `headexprent` for the monitor [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:24-40](). |

### Data Flow in CatchStatement
When writing to Java, `CatchStatement` maps the first instruction of the handler block to the `catch` keyword to support bytecode mapping [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:172-177](). It also handles multi-catch blocks (Java 7+) by iterating through `exctstrings` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:181-188]().

Sources:
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-36]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:172-188]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:21-25]()
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:24-40]()

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [testData/results/pkg/TestPPMMIf.dec](testData/results/pkg/TestPPMMIf.dec)
- [testData/results/pkg/TestPPMMLoop.dec](testData/results/pkg/TestPPMMLoop.dec)
- [testData/results/pkg/TestPatternMatchSwitchString.dec](testData/results/pkg/TestPatternMatchSwitchString.dec)
- [testData/results/pkg/TestPatternMatching.dec](testData/results/pkg/TestPatternMatching.dec)
- [testData/results/pkg/TestPatternMatching17.dec](testData/results/pkg/TestPatternMatching17.dec)
- [testData/results/pkg/TestPatternMatching17FakeLoops.dec](testData/results/pkg/TestPatternMatching17FakeLoops.dec)
- [testData/results/pkg/TestPatternMatching17FakeLoopsInverted.dec](testData/results/pkg/TestPatternMatching17FakeLoopsInverted.dec)
- [testData/results/pkg/TestPatternMatching17FakeNew.dec](testData/results/pkg/TestPatternMatching17FakeNew.dec)
- [testData/results/pkg/TestPatternMatchingCompoundBool.dec](testData/results/pkg/TestPatternMatchingCompoundBool.dec)
- [testData/results/pkg/TestPatternMatchingFakeLoops.dec](testData/results/pkg/TestPatternMatchingFakeLoops.dec)
- [testData/results/pkg/TestPatternMatchingFakeLoopsInverted.dec](testData/results/pkg/TestPatternMatchingFakeLoopsInverted.dec)
- [testData/results/pkg/TestPatternMatchingFakeNew.dec](testData/results/pkg/TestPatternMatchingFakeNew.dec)
- [testData/results/pkg/TestPatternMatchingVariableScope.dec](testData/results/pkg/TestPatternMatchingVariableScope.dec)
- [testData/results/pkg/TestRecordPatterns1J25.dec](testData/results/pkg/TestRecordPatterns1J25.dec)
- [testData/results/pkg/TestRecordPatterns6.dec](testData/results/pkg/TestRecordPatterns6.dec)
- [testData/results/pkg/TestSwitchOnEnumJ21.dec](testData/results/pkg/TestSwitchOnEnumJ21.dec)
- [testData/results/pkg/TestSwitchPatternMatching1.dec](testData/results/pkg/TestSwitchPatternMatching1.dec)
- [testData/results/pkg/TestSwitchPatternMatching10.dec](testData/results/pkg/TestSwitchPatternMatching10.dec)
- [testData/results/pkg/TestSwitchPatternMatching3.dec](testData/results/pkg/TestSwitchPatternMatching3.dec)
- [testData/results/pkg/TestSwitchPatternMatching4.dec](testData/results/pkg/TestSwitchPatternMatching4.dec)
- [testData/results/pkg/TestSwitchPatternMatching7.dec](testData/results/pkg/TestSwitchPatternMatching7.dec)
- [testData/results/pkg/TestSwitchPatternMatchingConstructor2.dec](testData/results/pkg/TestSwitchPatternMatchingConstructor2.dec)
- [testData/results/pkg/TestSwitchPatternMatchingJ25.dec](testData/results/pkg/TestSwitchPatternMatchingJ25.dec)
- [testData/results/pkg/TestSwitchPatternMatchingReturn1.dec](testData/results/pkg/TestSwitchPatternMatchingReturn1.dec)
- [testData/results/pkg/TestUnnamedVar1.dec](testData/results/pkg/TestUnnamedVar1.dec)
- [testData/src/java16/pkg/TestPatternMatchingVariableScope.java](testData/src/java16/pkg/TestPatternMatchingVariableScope.java)
- [testData/src/java17/pkg/TestPatternMatching17.java](testData/src/java17/pkg/TestPatternMatching17.java)
- [testData/src/java17preview/pkg/TestSwitchPatternMatching10.java](testData/src/java17preview/pkg/TestSwitchPatternMatching10.java)
- [testData/src/java21/pkg/TestSwitchOnEnumJ21.java](testData/src/java21/pkg/TestSwitchOnEnumJ21.java)
- [testData/src/java25/pkg/TestPatternMatchSwitchString.java](testData/src/java25/pkg/TestPatternMatchSwitchString.java)
- [testData/src/java25/pkg/TestRecordPatterns1J25.java](testData/src/java25/pkg/TestRecordPatterns1J25.java)
- [testData/src/java25/pkg/TestSwitchPatternMatchingJ25.java](testData/src/java25/pkg/TestSwitchPatternMatchingJ25.java)
- [testData/src/java8/pkg/TestPPMMLoop.java](testData/src/java8/pkg/TestPPMMLoop.java)

</details>



Vineflower provides comprehensive support for Java 16+ pattern matching features, including `instanceof` pattern matching, pattern matching for `switch` (introduced in Java 17 and refined in subsequent versions), record patterns, and unnamed variables. The implementation primarily resides in specialized processors that transform low-level bytecode patterns (often involving synthetic variables and `invokedynamic` calls) into high-level Java constructs.

## Overview of Implementation

Pattern matching decompilation is handled by two main orchestrators:
1.  **`IfPatternMatchProcessor`**: Handles `instanceof` patterns within `if` statements and boolean expressions [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:14]().
2.  **`SwitchPatternMatchProcessor`**: Handles pattern matching in `switch` statements and expressions, including the resolution of `SwitchBootstraps` [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:22]().

### Data Flow and Transformation Pipeline

The following diagram illustrates how raw bytecode structures are transformed into pattern matching constructs.

**Pattern Matching Discovery and Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Bytecode Stream"]
        B["SSA Variables"]
        C["High-level Pattern"]
    end

    subgraph "Code Entity Space"
        D["ControlFlowGraph"]
        E["VarExprent"]
        F["FunctionExprent (INSTANCEOF)"]
        G["IfPatternMatchProcessor"]
        H["SwitchPatternMatchProcessor"]
        I["PatternExprent"]
    end

    A --> D
    D --> E
    E --> G
    E --> H
    F --> G
    G -- "matchInstanceofRec()" --> I
    H -- "processPatternMatchingRec()" --> I
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:34](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:33]()

---

## Instanceof Pattern Matching

`IfPatternMatchProcessor` identifies the standard pattern where an `instanceof` check is immediately followed by a cast and assignment to a local variable.

### Key Logic
-   **Identification**: The processor searches for `FunctionExprent` of type `INSTANCEOF` [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:102]().
-   **Cast Discovery**: It looks inside the branch (if-true or if-false) for an `AssignmentExprent` where the right side is a `CAST` of the same source object [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:122-130]().
-   **Verification**: It ensures the variable being assigned is not used before the pattern match and that the types align [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:182-191]().
-   **Record Patterns**: If the assignment is not a simple cast, it attempts to identify record deconstruction patterns via `identifyIfRecordPatternMatch` [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:140]().

### Variable Integration
When a match is found, the `IfStatement` is marked as pattern-matched [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:145](). This prevents the decompiler from declaring the pattern variable at the top of the method, instead allowing it to be implicitly defined within the `if` condition.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:14-165]()

---

## Switch Pattern Matching

Pattern matching in `switch` is significantly more complex due to the use of `invokedynamic` with `SwitchBootstraps.typeSwitch` or `enumSwitch`.

### Processing Steps
1.  **Bootstrap Identification**: The `SwitchPatternMatchProcessor` checks if the `SwitchHeadExprent` contains an `InvocationExprent` targeting a pattern bootstrap [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:55-71]().
2.  **Selector Recovery**: It extracts the "real" selector (the object being switched on) from the bootstrap arguments [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:69]().
3.  **Guard Elimination**: Modern Java switches often use an index variable to handle guards (e.g., `when` clauses). The processor tracks references to this index variable and attempts to fold the logic back into the switch cases [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:89-116]().
4.  **Case Transformation**: Integer constants in the bytecode `tableswitch` or `lookupswitch` are mapped back to `PatternExprent` or `ConstExprent` (for null/default) based on the bootstrap's static arguments [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:141-157]().

### Switch Bootstrap Handling
The processor specifically handles:
-   **`typeSwitch`**: Mapping indices to class types [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:64]().
-   **`enumSwitch`**: Handling enum constants combined with patterns [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:71]().

**Switch Pattern Resolution**
```mermaid
classDiagram
    class SwitchStatement {
        +Exprent headexprent
        +List caseValues
        +List caseGuards
    }
    class SwitchPatternMatchProcessor {
        +processStatement(SwitchStatement, Statement)
        -isSwitchPatternMatch(SwitchHeadExprent)
        -eliminateGuardRef(SwitchStatement, Map, Pair, boolean)
    }
    class PatternExprent {
        +VarType exprType
        +Exprent variable
    }
    
    SwitchPatternMatchProcessor ..> SwitchStatement : transforms
    SwitchStatement --> PatternExprent : contains
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:22-116]()

---

## Record Patterns and Unnamed Variables

Vineflower supports the deconstruction of records within both `if` and `switch` contexts.

### Record Patterns
Record patterns are identified by looking for a sequence of accessor calls (e.g., `record.field()`) immediately following a type check.
-   In `if` statements: `identifyIfRecordPatternMatch` [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:140]().
-   In `switch` statements: `identifySwitchRecordPatternMatch` [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:173]().

### Unnamed Variables (`_`)
Introduced in Java 21/22, unnamed variables are used when a pattern variable is required by syntax but not used in logic. Vineflower detects variables that are defined by a pattern but have no subsequent references and renders them as `_` (or `var` with no name in certain contexts) [testData/results/pkg/TestUnnamedVar1.dec:36]().

---

## Technical Summary Table

| Feature | Primary Class | Key Method |
| :--- | :--- | :--- |
| **`instanceof` Pattern** | `IfPatternMatchProcessor` | `matchInstanceof` |
| **`switch` Pattern** | `SwitchPatternMatchProcessor` | `processPatternMatching` |
| **Guards (`when`)** | `SwitchPatternMatchProcessor` | `eliminateGuardRef` |
| **Record Patterns** | `IfPatternMatchProcessor` | `identifyIfRecordPatternMatch` |
| **Null Cases** | `SwitchPatternMatchProcessor` | `processStatement` (caseValue == -1) |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/IfPatternMatchProcessor.java:15](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:23](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:107](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternMatchProcessor.java:145]()

---

# Page: Lambda and Nested Class Recovery

# Lambda and Nested Class Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericClassDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericClassDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericFieldDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericFieldDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericsChecker.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericsChecker.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)
- [testData/classes/custom/TestCorruptedSignatures.class](testData/classes/custom/TestCorruptedSignatures.class)

</details>



This page describes how Vineflower recovers high-level Java constructs from bytecode patterns associated with lambda expressions, anonymous classes, and nested classes. The recovery process involves structural analysis of the class hierarchy, identification of synthetic accessors, and the resugaring of `invokedynamic` instructions.

## The ClassNode Type System

Vineflower organizes classes into a hierarchy using the `ClassNode` class [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-44](). Each class is assigned a specific type that dictates how it is handled during decompilation and writing.

| Type | Description |
| --- | --- |
| `ROOT` | A top-level class or a standard outer class. |
| `MEMBER` | A named inner class defined within the scope of another class. |
| `LOCAL` | A named class defined within a method body. |
| `ANONYMOUS` | An unnamed class, typically created via `new Interface() { ... }`. |
| `LAMBDA` | A synthetic construct representing a Java 8+ lambda expression. |

Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:160-160](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:172-175]()

## ClassesProcessor: Hierarchy Building

The `ClassesProcessor` is responsible for discovering the relationships between classes by parsing the `InnerClasses` and `EnclosingMethod` attributes [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:139-160]().

### Hierarchy Discovery Flow
1. **Attribute Parsing**: Reads `StructInnerClassesAttribute` to identify potential nested relationships [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:139-141]().
2. **Classification**: Distinguishes between `ANONYMOUS` (simple name index is 0), `LOCAL` (outer name index is 0), and `MEMBER` classes [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:160-160]().
3. **Tree Construction**: Links child `ClassNode` instances to their parents. `ROOT` nodes are stored in `mapRootClasses` [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:48-48]().
4. **Whitelist Filtering**: If configured, only classes matching specific prefixes are processed for full decompilation [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:76-90]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:92-160]()

## LambdaProcessor: Invokedynamic Detection

The `LambdaProcessor` handles the conversion of Java 8+ lambda expressions. These are represented in bytecode as `invokedynamic` instructions pointing to a `LambdaMetafactory`.

### Recovery Logic
- **Detection**: Identifies `invokedynamic` calls that correspond to lambda bootstrap methods.
- **Content Mapping**: Maps the lambda to its implementation method (often a synthetic method named `lambda$xxx`).
- **Resugaring**: If `IFernflowerPreferences.LAMBDA_TO_ANONYMOUS_CLASS` is disabled (default), it recovers the `() -> ...` syntax [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:144-148]().
- **Method References**: Detects if the lambda can be simplified to a method reference (e.g., `System.out::println`).

Sources: [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:144-148]()

## NestedClassProcessor: Member Refinement

Once the hierarchy is established, the `NestedClassProcessor` performs "cleanup" and variable mapping [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:45-45]().

### Key Functions
- **Synthetic Hiding**: Hides synthetic methods used to house lambda bodies in the parent class [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:47-53]().
- **Variable Renaming**: For lambdas and local classes, it renames captured variables to match the names used in the enclosing scope.
- **Enclosing Method Discovery**: Uses `StructEnclosingMethodAttribute` to correctly place `LOCAL` classes within their parent methods [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:27-27](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:97-102]().
- **Nameless Class Handling**: Assigns names like `NamelessClass_1` to local or member classes that lack a simple name in the bytecode [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:75-88]().

### Variable Mapping Diagram
This diagram illustrates how `NestedClassProcessor` bridges the gap between raw JVM variables and the high-level captured variables in a lambda.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L[Lambda Expression]
        CV[Captured Variable]
    end

    subgraph "Code Entity Space"
        NCP["NestedClassProcessor.setLambdaVars()"]
        VP["VarProcessor.setVarName()"]
        LI["LambdaInformation.content_method_key"]
        VV["VarVersionPair"]
    end

    L -- "analyzed by" --> NCP
    CV -- "renamed via" --> VP
    NCP -- "retrieves body via" --> LI
    VP -- "targets" --> VV
```
Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:91-93](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:111-144]()

## NestedMemberAccess: Synthetic Bridge Recovery

When a nested class accesses a private member of its outer class (or vice-versa), the Java compiler generates synthetic "bridge" methods (e.g., `access$000`). `NestedMemberAccess` identifies these patterns and replaces calls to the bridge methods with direct access to the underlying field or method [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java]().

### Implementation Logic
1. **Pattern Matching**: Scans for methods marked `ACC_SYNTHETIC` that only perform a field get/set or a method invocation.
2. **Replacement**: Updates `InvocationExprent` or `FieldExprent` to point to the actual target.
3. **Hiding**: Adds the synthetic bridge method to the `hiddenMembers` set in the `ClassWrapper` so it is not written to the output [src/org/jetbrains/java/decompiler/main/ClassWriter.java:128-129]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:128-129]()

## Recovery Pipeline Data Flow

The following diagram shows the flow of data through the various processors during the recovery of nested structures.

```mermaid
graph TD
    SC["StructContext (Raw Classes)"] --> CP["ClassesProcessor"]
    CP -- "Builds ClassNode Tree" --> NCP["NestedClassProcessor"]
    
    subgraph "Refinement Stage"
        NCP -- "Hides Lambda Methods" --> LP["LambdaProcessor"]
        NCP -- "Fixes Local Scopes" --> NMA["NestedMemberAccess"]
    end
    
    NMA -- "Identifies Synthetic Accessors" --> CW["ClassWriter"]
    LP -- "Resugars invokedynamic" --> CW
    
    CW -- "Writes Final Java" --> Output["Java Source Code"]
```
Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:18-20](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:75-130](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:153-155]()

---

# Page: Bytecode Mapping

# Bytecode Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java](src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)
- [src/org/jetbrains/java/decompiler/util/TextBuffer.java](src/org/jetbrains/java/decompiler/util/TextBuffer.java)
- [testData/results/InvalidMethodSignature.dec](testData/results/InvalidMethodSignature.dec)
- [testData/results/pkg/TestAnnotationFormatting.dec](testData/results/pkg/TestAnnotationFormatting.dec)
- [testData/results/pkg/TestTypeAnnotations.dec](testData/results/pkg/TestTypeAnnotations.dec)
- [testData/results/pkg/TypeAnnotations.dec](testData/results/pkg/TypeAnnotations.dec)
- [testData/src/java21/pkg/TestTypeAnnotations.java](testData/src/java21/pkg/TestTypeAnnotations.java)

</details>



The Bytecode Mapping system in Vineflower is responsible for maintaining relationships between JVM bytecode instructions and the generated source code. This correlation is critical for debugging support, proper line number information, and traceability between decompiled code and the original bytecode.

## Overview

Bytecode mapping is handled primarily through the interaction of `TextBuffer`, `BytecodeMappingTracer`, and `BytecodeSourceMapper`. While `TextBuffer` manages the raw character data and tracks current offsets, the mapping classes correlate these offsets back to the original bytecode instructions and source lines defined in the class file's `LineNumberTable`.

The system is controlled by the `BYTECODE_SOURCE_MAPPING` preference (defined in `IFernflowerPreferences`). When enabled, Vineflower tracks the relationship between bytecode offsets and the lines of the generated text.

## Core Components

### TextBuffer
`TextBuffer` is the primary container for generated source code. It extends the concept of a standard `StringBuilder` by adding metadata about the text being written.

- **Line Tracking**: It maintains `myLineToOffsetMapping` to track the start of each line [src/org/jetbrains/java/decompiler/util/TextBuffer.java:49]().
- **Bytecode Offset Recording**: It stores a mapping from `BytecodeMappingKey` to the current character offset in the buffer [src/org/jetbrains/java/decompiler/util/TextBuffer.java:50]().
- **Formatting Support**: It handles indentation, line separators, and complex structures like type annotations [src/org/jetbrains/java/decompiler/util/TextBuffer.java:80-120]().

### BytecodeMappingTracer
`BytecodeMappingTracer` tracks mappings at the method level during the decompilation of a single method.

- **Source Line Management**: It tracks `currentSourceLine` and can increment it as code is emitted [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:12-28]().
- **Mapping Storage**: It stores a map of bytecode offsets to source lines [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:14]().
- **LineNumberTable Integration**: It accepts a `StructLineNumberTableAttribute` to correlate decompiled lines back to the original source lines [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:62-102]().

### BytecodeSourceMapper
`BytecodeSourceMapper` serves as the central aggregator for mapping information across all decompiled classes and methods within a decompilation unit.

- **Aggregation**: It collects data from multiple `BytecodeMappingTracer` instances [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:28-34]().
- **Dumping**: It generates a structured representation of the mapping, often appended to the end of decompiled files (seen in `.dec` files) [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:36-89]().

Sources: [src/org/jetbrains/java/decompiler/util/TextBuffer.java:39-51](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:9-15](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:10-18]()

## Data Flow and Implementation

The mapping process begins when a `MethodProcessor` generates Java source. As `Exprent` and `Statement` objects call `toJava()`, they use the `TextBuffer`.

### Mapping Logic Flow
The following diagram illustrates how bytecode mapping information is captured and stored.

```mermaid
flowchart TD
    subgraph "Capture Phase"
    A["Exprent.toJava()"] -->|calls| B["TextBuffer.append()"]
    C["BytecodeMappingTracer.addMapping(offset)"] -->|links| D["Current Line"]
    end

    subgraph "Aggregation Phase"
    E["Method Decompilation Finish"] -->|calls| F["BytecodeSourceMapper.addTracer()"]
    F -->|stores| G["mapping: Class -> Method -> Offset -> Line"]
    end

    subgraph "Output Phase"
    H["BytecodeSourceMapper.dumpMapping()"] -->|writes to| I["Final TextBuffer"]
    end
```

Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:30-41](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:28-34](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:36-45]()

### Mapping Entities and Associations
This diagram bridges the conceptual mapping to the specific classes and methods responsible for the data.

```mermaid
classDiagram
    class TextBuffer {
        +Map myBytecodeOffsetMapping
        +append(String str)
        +appendLineSeparator()
    }
    class BytecodeMappingTracer {
        -int currentSourceLine
        -Map mapping
        +addMapping(int bytecode_offset)
        +getOriginalLinesMapping()
    }
    class BytecodeSourceMapper {
        -Map mapping
        -Map linesMapping
        +addTracer(String class, String method, BytecodeMappingTracer tracer)
        +dumpMapping(TextBuffer buffer, boolean offsetsToHex)
    }
    class StructLineNumberTableAttribute {
        +int[] getRawData()
        +findLineNumber(int pc)
    }

    TextBuffer "1" -- "0..*" BytecodeMappingTracer : records lines for
    BytecodeMappingTracer "1" -- "1" StructLineNumberTableAttribute : references original lines
    BytecodeSourceMapper "1" -- "0..*" BytecodeMappingTracer : aggregates
```

Sources: [src/org/jetbrains/java/decompiler/util/TextBuffer.java:39-51](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:9-15](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:10-18]()

## Source Map Representation

When `BYTECODE_SOURCE_MAPPING` is enabled, the output includes a footer describing the mappings. This is used by IDEs (like IntelliJ IDEA) to provide navigation between bytecode and source.

### Example Output Structure
A typical mapping dump contains class-level and method-level mappings, followed by a summary of original-to-decompiled line correlations.

```text
class 'pkg/TypeAnnotations' {
   method 'm1 ()I' {
      0      11
      1      11
      2      11
   }
}

Lines mapping:
18 <-> 12
21 <-> 16
```

In this example:
- `0 11` means bytecode offset 0 in `m1` corresponds to line 11 of the decompiled output [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:64]().
- `18 <-> 12` means line 18 in the original source code corresponds to line 12 in the decompiled output [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:78]().

Sources: [testData/results/pkg/TypeAnnotations.dec:29-43](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:60-80]()

## Type Annotation Mapping
Vineflower handles complex mappings for Java 8+ Type Annotations. The `TypeAnnotation` class and `StructTypeAnnotationAttribute` parse these from the bytecode [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java:33-87]().

During decompilation, `AnnotationExprent` and `TypeAnnotation` work with `TextBuffer` to ensure these annotations are placed correctly in the source text, maintaining the link to their original bytecode attributes [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:53-105](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java:113-186]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:155-159](), [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java:16-31]()

---

# Page: String Concatenation and Special Expressions

# String Concatenation and Special Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/code/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/code/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EnumProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/EnumProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/InitializerProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/InitializerProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/RecordHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/RecordHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/util/TextBuffer.java](src/org/jetbrains/java/decompiler/util/TextBuffer.java)
- [testData/results/pkg/TestAnnotationFormatting.dec](testData/results/pkg/TestAnnotationFormatting.dec)
- [testData/results/pkg/TestAssertPatternMatching.dec](testData/results/pkg/TestAssertPatternMatching.dec)
- [testData/results/pkg/TestComplexCondy.dec](testData/results/pkg/TestComplexCondy.dec)
- [testData/results/pkg/TestCondy.dec](testData/results/pkg/TestCondy.dec)
- [testData/results/pkg/TestFloatOrderOfOperations.dec](testData/results/pkg/TestFloatOrderOfOperations.dec)
- [testData/results/pkg/TestJava9StringConcat.dec](testData/results/pkg/TestJava9StringConcat.dec)
- [testData/results/pkg/TestLabeledBlockInConstructor.dec](testData/results/pkg/TestLabeledBlockInConstructor.dec)
- [testData/results/pkg/TestRecordPatterns8.dec](testData/results/pkg/TestRecordPatterns8.dec)
- [testData/results/pkg/TestStringConcat.dec](testData/results/pkg/TestStringConcat.dec)
- [testData/results/pkg/TestTypeAnnotations.dec](testData/results/pkg/TestTypeAnnotations.dec)
- [testData/results/pkg/TypeAnnotations.dec](testData/results/pkg/TypeAnnotations.dec)
- [testData/src/jasm/TestComplexCondy.jasm](testData/src/jasm/TestComplexCondy.jasm)
- [testData/src/jasm/TestCondy.jasm](testData/src/jasm/TestCondy.jasm)
- [testData/src/java11/pkg/TestJava11StringConcat.java](testData/src/java11/pkg/TestJava11StringConcat.java)
- [testData/src/java21/pkg/TestRecordPatterns8.java](testData/src/java21/pkg/TestRecordPatterns8.java)
- [testData/src/java21/pkg/TestTypeAnnotations.java](testData/src/java21/pkg/TestTypeAnnotations.java)
- [testData/src/java25/pkg/TestAssertPatternMatching.java](testData/src/java25/pkg/TestAssertPatternMatching.java)
- [testData/src/java8/pkg/TestFloatOrderOfOperations.java](testData/src/java8/pkg/TestFloatOrderOfOperations.java)
- [testData/src/java8/pkg/TestLabeledBlockInConstructor.java](testData/src/java8/pkg/TestLabeledBlockInConstructor.java)
- [testData/src/java8/pkg/TestStringConcat.java](testData/src/java8/pkg/TestStringConcat.java)
- [testData/src/java8/pkg/TestSynchronizedTrySharing.java](testData/src/java8/pkg/TestSynchronizedTrySharing.java)
- [testData/src/java9/pkg/TestJava9StringConcat.java](testData/src/java9/pkg/TestJava9StringConcat.java)

</details>



This page details how Vineflower recovers high-level Java constructs from specialized bytecode patterns, including various string concatenation strategies, constant dynamic (Condy) simplifications, annotations, and assertion statements.

## String Concatenation

Vineflower supports the recovery of string concatenation from three primary bytecode patterns: legacy `StringBuilder`/`StringBuffer` chains (Java 8 and below), `invokedynamic`-based concatenation (Java 9+), and Kotlin string templates.

### StringBuilder and StringBuffer Chains
In older Java versions, the compiler translates `a + b` into a sequence of `new StringBuilder()`, followed by multiple `.append()` calls, and a final `.toString()`. 

The `ConcatenationHelper` identifies these patterns by:
1. Locating an `InvocationExprent` for `toString()` on a `StringBuilder` or `StringBuffer` class [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:69-80]().
2. Recursively traversing the "instance" of the invocation to collect all `append()` arguments [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:115-147]().
3. Collapsing the collected operands into a single `FunctionExprent` of type `STR_CONCAT` [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:183-196]().

### Java 9+ invokedynamic (JEP 280)
Java 9 introduced `StringConcatFactory`, which uses `invokedynamic` to handle concatenation. Vineflower detects calls to `makeConcatWithConstants` or `makeConcat` [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:81-81]().

The decompiler parses the bootstrap arguments to reconstruct the template. It handles:
- **Recipe-based concatenation**: Uses a control string where `\u0001` represents an argument and `\u0002` represents a constant [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:199-201]().
- **Implicit Type Conversion**: Ensures that if the concatenation starts with a non-string type, an empty string `""` is prepended to maintain Java's string conversion semantics [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:85-101]().

### Concatenation Transformation Flow
The following diagram illustrates how `ConcatenationHelper` transforms an `InvocationExprent` chain back into a high-level concatenation expression.

**String Concatenation Recovery Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["String a = 'Count: ' + i;"]
    end

    subgraph "Code Entity Space"
        B["InvocationExprent (toString)"]
        C["ConcatenationHelper.contractStringConcat()"]
        D["isAppendConcat() check"]
        E["FunctionExprent (STR_CONCAT)"]
    end

    A -->|Bytecode| B
    B --> C
    C --> D
    D -->|Match| E
    E -->|toJava()| A
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:29-61](), [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:63-107]()

## Constant Dynamic (Condy) Simplification

The `CondyHelper` class is responsible for simplifying `LDC` instructions that point to `CONSTANT_Dynamic` entries in the constant pool [src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java:25-31](). It maps standard `java.lang.invoke.ConstantBootstraps` methods to their Java source equivalents.

| Bootstrap Method | Decompiled Result | Implementation |
| :--- | :--- | :--- |
| `nullConstant` | `null` | [CondyHelper.java:42-44]() |
| `primitiveClass` | `int.class`, `void.class`, etc. | [CondyHelper.java:45-52]() |
| `enumConstant` | `MyEnum.VALUE` | [CondyHelper.java:53-55]() |
| `getStaticFinal` | `MyClass.FIELD` | [CondyHelper.java:56-77]() |
| `fieldVarHandle` | `MethodHandles.lookup().findVarHandle(...)` | [CondyHelper.java:78-92]() |
| `arrayVarHandle`| `MethodHandles.arrayElementVarHandle(...)` | [CondyHelper.java:93-103]() |

If the preference `DECOMPILE_COMPLEX_CONDYS` is disabled, complex handles remain as explicit `ConstantBootstraps` calls [src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java:80-82]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java:1-106]()

## Annotations and Type Annotations

Annotations are represented by `AnnotationExprent`. Unlike standard expressions, they often appear as metadata attached to classes, methods, or fields.

### AnnotationExprent
This class handles the rendering of both standard annotations and their parameters. It distinguishes between three types:
1. `MARKER`: `@Annotation`
2. `SINGLE_ELEMENT`: `@Annotation("value")`
3. `NORMAL`: `@Annotation(name = "value", index = 1)` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:19-21]().

The `toJava()` method uses `DecompilerContext.getImportCollector()` to resolve short names for the annotation classes [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:57-57]().

### Type Annotations
Type annotations (JSR 308) are significantly more complex because they can target specific parts of a type (e.g., `List<@Anno String>`). `TypeAnnotation.java` manages the `target_type` and `target_path` structures from the class file [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java:17-43]().

The `appendCastTypeName` function in `TypeAnnotation` handles the logic of placing annotations correctly within:
- Array dimensions: `String @Anno []` vs `@Anno String[]` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java:116-126]().
- Nested classes: `Outer.@Anno Inner` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java:153-184]().
- Generic arguments: `List<@Anno String>` [src/org/jetbrains/java/decompiler/util/TextBuffer.java:174-193]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:53-105](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/TypeAnnotation.java:113-186](), [src/org/jetbrains/java/decompiler/util/TextBuffer.java:92-146]()

## Assert Statements

The `AssertProcessor` recovers `assert` statements by identifying the synthetic `$assertionsDisabled` field and the specific `if` logic generated by the compiler [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:20-24]().

### Detection Logic
1. **Field Discovery**: The processor looks for a static final boolean field (usually synthetic) initialized in `<clinit>` via `desiredAssertionStatus()` [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:29-34]().
2. **Pattern Matching**: It searches for `IfStatement` nodes where the condition checks this field.
3. **AssertionError Identification**: It verifies if the "true" branch of the `if` leads to the construction and throwing of a `java.lang.AssertionError` [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:123-144]().

### Transformation
Once a pattern is matched, the `IfStatement` is replaced by an `AssertExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:165-171](). If the assertion included a message (e.g., `assert condition : "message"`), this is captured from the `AssertionError` constructor parameters [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:161-163]().

**Assertion Decompilation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["assert x > 0 : 'Error';"]
    end

    subgraph "Code Entity Space"
        AP["AssertProcessor.buildAssertions()"]
        IS["IfStatement (checks $assertionsDisabled)"]
        IE["InvocationExprent (new AssertionError)"]
        AE["AssertExprent"]
    end

    NL -->|Compiler| IS
    IS --> AP
    AP -->|Identifies| IE
    IE -->|Collapses| AE
    AE -->|toJava()| NL
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:24-50](), [src/org/jetbrains/java/decompiler/modules/decompiler/AssertProcessor.java:123-165]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java](src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java](src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java)
- [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java](src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java](src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java](src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java)
- [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java)
- [src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java](src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java)

</details>



Vineflower features a modular architecture that allows the decompiler to be extended through a dedicated plugin system. This system enables the support of non-Java JVM languages (like Kotlin and Scala), the addition of custom transformation passes, and the integration of specialized variable renaming strategies.

### Architecture Overview

The plugin system is centered around the `Plugin` interface [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-10](). Plugins are discovered at runtime and managed by the `PluginContext` [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:24-24](). 

#### Plugin Discovery and Loading
Vineflower employs multiple strategies to locate and load plugins via `PluginSource` implementations [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java]():
*   **`ServicePluginSource`**: Uses the standard Java `ServiceLoader` mechanism to find classes implementing the `Plugin` interface [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java:10-10]().
*   **`JarPluginLoader`**: A specialized loader for "Jar-in-Jar" plugins located within the main Vineflower JAR under `META-INF/plugins` [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:11-22](). It utilizes a custom `InJarClassLoader` to isolate plugin dependencies [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:42-42]().

#### System Interaction Diagram
The following diagram illustrates how the `PluginContext` bridges the core decompiler with external extensions.

**Plugin Registration and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Plugin Discovery"]
        Init["Initialization"]
        Execution["Pass Execution"]
    end

    subgraph "Code Entity Space"
        PS["PluginSource"]
        PC["PluginContext"]
        PR["JavaPassRegistrar"]
        P["Plugin"]
        
        PS -- "findPlugins()" --> PC
        PC -- "initialize()" --> P
        P -- "registerJavaPasses(registrar)" --> PR
        PC -- "runPasses(location, context)" --> PR
    end

    Discovery --- PS
    Init --- PC
    Execution --- PR
```
**Sources:** [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:42-88](), [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:52-54]()

### Extension Points

Plugins can hook into the decompilation pipeline through several mechanisms:

1.  **Custom Passes**: Plugins register `NamedPass` or `ClassPass` objects using the `JavaPassRegistrar` [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java:12-12](). These are executed at specific `JavaPassLocation` points, such as the `MAIN_LOOP` [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java]().
2.  **Language Specifications**: By providing a `LanguageSpec`, a plugin can define a completely custom decompilation process, including a specialized `LanguageChooser` for detection and a `StatementWriter` for output generation [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java:6-15]().
3.  **Variable Renaming**: Plugins can provide an `IVariableNamingFactory` to implement custom logic for naming local variables and parameters [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:71-73]().
4.  **Custom Options**: Plugins can define their own CLI and configuration options via `PluginOptions` [src/org/jetbrains/java/decompiler/api/plugin/PluginOptions.java](), which are integrated into the help system [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:62-70]().

**Plugin Capability Mapping**
```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +id() String
        +getLanguageSpec() LanguageSpec
        +getRenamingFactory() IVariableNamingFactory
        +registerJavaPasses(JavaPassRegistrar)
    }
    class LanguageSpec {
        +name: String
        +chooser: LanguageChooser
        +writer: StatementWriter
        +extension: String
    }
    class JavaPassRegistrar {
        +register(JavaPassLocation, NamedPass)
        +registerClassPass(ClassPassLocation, ClassPass)
    }
    Plugin --> LanguageSpec : "defines language"
    Plugin --> JavaPassRegistrar : "registers passes"
```
**Sources:** [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-74](), [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java:6-26](), [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java:12-29]()

---

### Bundled Plugins

Vineflower includes several built-in plugins that leverage the architecture described above.

#### Kotlin Plugin
The Kotlin plugin provides full support for decompiling Kotlin-compiled bytecode back into Kotlin source code. It uses a `LanguageChooser` to detect Kotlin metadata and a specialized `StatementWriter` for Kotlin syntax.

For details, see [Kotlin Plugin](#6.1).

#### Other Plugins
Several other plugins are bundled to handle specific bytecode patterns or improve output quality:
*   **IdeaNotNull**: Resugars code generated by IntelliJ IDEA's `@NotNull` annotations [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:19-19]().
*   **Variable Renaming**: Provides improved variable naming strategies, including "JAD" and "Tiny" styles [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:9-11]().
*   **Scala Plugin**: Basic support for decompiling Scala-compiled bytecode [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java]().

For details, see [Other Plugins](#6.2).

**Sources:** [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:1-146](), [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:109-122](), [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:1-74]()

---

# Page: Kotlin Plugin

# Kotlin Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/libs/metadata.jar](plugins/kotlin/libs/metadata.jar)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinPlugin.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinPlugin.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KAnnotationExprent.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KAnnotationExprent.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KFunctionExprent.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KFunctionExprent.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KInvocationExprent.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KInvocationExprent.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KVarExprent.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/expr/KVarExprent.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/metadata/MetadataNameResolver.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/metadata/MetadataNameResolver.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/CollapseStringConcatPass.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/CollapseStringConcatPass.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/EliminateDeadVarsPass.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/EliminateDeadVarsPass.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/KMergePass.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/KMergePass.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/ReplaceExprentsPass.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/ReplaceExprentsPass.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/stat/KIfStatement.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/stat/KIfStatement.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/DefaultArgsMap.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/DefaultArgsMap.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFile.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFile.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KParameter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KParameter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KPropertyAccessor.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KPropertyAccessor.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KTypeParameter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KTypeParameter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KTypes.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KTypes.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KUtils.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KUtils.java)
- [plugins/kotlin/src/test/java/org/vineflower/kotlin/KotlinTests.java](plugins/kotlin/src/test/java/org/vineflower/kotlin/KotlinTests.java)
- [plugins/kotlin/testData/results/pkg/TestClassDec.dec](plugins/kotlin/testData/results/pkg/TestClassDec.dec)
- [plugins/kotlin/testData/results/pkg/TestConvertedK2JOps.dec](plugins/kotlin/testData/results/pkg/TestConvertedK2JOps.dec)
- [plugins/kotlin/testData/results/pkg/TestInfixFun.dec](plugins/kotlin/testData/results/pkg/TestInfixFun.dec)
- [plugins/kotlin/testData/results/pkg/TestKotlinTypes.dec](plugins/kotlin/testData/results/pkg/TestKotlinTypes.dec)
- [plugins/kotlin/testData/results/pkg/TestMultifile.dec](plugins/kotlin/testData/results/pkg/TestMultifile.dec)
- [plugins/kotlin/testData/results/pkg/TestMultifile__TestMultifileA.dec](plugins/kotlin/testData/results/pkg/TestMultifile__TestMultifileA.dec)
- [plugins/kotlin/testData/results/pkg/TestMultifile__TestMultifileB.dec](plugins/kotlin/testData/results/pkg/TestMultifile__TestMultifileB.dec)
- [plugins/kotlin/testData/results/pkg/TestNonInlineLambda.dec](plugins/kotlin/testData/results/pkg/TestNonInlineLambda.dec)
- [plugins/kotlin/testData/results/pkg/TestObject.dec](plugins/kotlin/testData/results/pkg/TestObject.dec)
- [plugins/kotlin/testData/results/pkg/TestPoorNames.dec](plugins/kotlin/testData/results/pkg/TestPoorNames.dec)
- [plugins/kotlin/testData/results/pkg/TestPropertyAccess.dec](plugins/kotlin/testData/results/pkg/TestPropertyAccess.dec)
- [plugins/kotlin/testData/results/pkg/TestSealedHierarchy.dec](plugins/kotlin/testData/results/pkg/TestSealedHierarchy.dec)
- [plugins/kotlin/testData/results/pkg/TestShadowParam.dec](plugins/kotlin/testData/results/pkg/TestShadowParam.dec)
- [plugins/kotlin/testData/results/pkg/TestTopLevelKt.dec](plugins/kotlin/testData/results/pkg/TestTopLevelKt.dec)
- [plugins/kotlin/testData/results/pkg/TestTryFinally.dec](plugins/kotlin/testData/results/pkg/TestTryFinally.dec)
- [plugins/kotlin/testData/results/pkg/TestTrySynchronized.dec](plugins/kotlin/testData/results/pkg/TestTrySynchronized.dec)
- [plugins/kotlin/testData/results/pkg/TestTryVar.dec](plugins/kotlin/testData/results/pkg/TestTryVar.dec)
- [plugins/kotlin/testData/results/pkg/TestVarReplace.dec](plugins/kotlin/testData/results/pkg/TestVarReplace.dec)
- [plugins/kotlin/testData/results/pkg/TestVars.dec](plugins/kotlin/testData/results/pkg/TestVars.dec)
- [plugins/kotlin/testData/results/pkg/TestWhenControlFlow.dec](plugins/kotlin/testData/results/pkg/TestWhenControlFlow.dec)
- [plugins/kotlin/testData/src/kt/ext/Person.kt](plugins/kotlin/testData/src/kt/ext/Person.kt)
- [plugins/kotlin/testData/src/kt/pkg/TestMultifileA.kt](plugins/kotlin/testData/src/kt/pkg/TestMultifileA.kt)
- [plugins/kotlin/testData/src/kt/pkg/TestMultifileB.kt](plugins/kotlin/testData/src/kt/pkg/TestMultifileB.kt)
- [plugins/kotlin/testData/src/kt/pkg/TestPropertyAccess.kt](plugins/kotlin/testData/src/kt/pkg/TestPropertyAccess.kt)
- [plugins/kotlin/testData/src/kt/pkg/TestVarReplace.kt](plugins/kotlin/testData/src/kt/pkg/TestVarReplace.kt)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionPair.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionPair.java)

</details>



The Kotlin Plugin is a specialized extension for Vineflower designed to decompile Kotlin-compiled bytecode back into high-quality Kotlin source code. It achieves this by leveraging the `@kotlin.Metadata` annotation found in class files to reconstruct language-specific constructs (like properties, extension functions, and nullability) that are otherwise lost or obscured during compilation to JVM bytecode.

## Overview and Metadata Detection

The entry point for Kotlin decompilation is the `KotlinChooser` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:26](). It determines if a class should be handled by the Kotlin plugin by checking for the presence of the `kotlin/Metadata` annotation [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:48]().

### Metadata Parsing Flow
When a Kotlin class is detected, `KotlinChooser` parses the Protobuf-encoded metadata stored in the annotation's `d1` (data) and `d2` (strings) fields [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:110-123]().

| Metadata Kind (`k`) | Representation | Purpose |
|---|---|---|
| 1 | `KClass` | Standard Kotlin class or interface. |
| 2 | `KFile` | File facade for top-level functions/properties. |
| 3 | `KFunction` | Synthetic class (e.g., lambdas). |
| 4 | `KMultifileFacade` | Wrapper for multi-file class parts. |
| 5 | `KFile` | Part of a multi-file class. |

Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:128-162](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KElement.java:1-10]()

### Entity Mapping Diagram

This diagram shows how the `KotlinChooser` maps raw `StructClass` attributes to the internal `K-element` model.

```mermaid
graph TD
    subgraph "Bytecode Space"
        A["StructClass"] --> B["@kotlin.Metadata"]
        B --> C["d1 (Bit-encoded Bytes)"]
        B --> D["d2 (String Table)"]
    end

    subgraph "Kotlin Plugin Space"
        E["KotlinChooser.parseMetadataFor()"]
        F["MetadataNameResolver"]
        G["KElement Model"]
        
        C --> E
        D --> F
        E --> F
        F --> G
        
        G --> H["KClass"]
        G --> I["KProperty"]
        G --> J["KFunction"]
        G --> K["KConstructor"]
    end

    E -.->|"stores in StructClass attributes"| A
```
Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:59-166](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/metadata/MetadataNameResolver.java:1-10]()

## The K-Element Model

Vineflower represents Kotlin-specific structures using a hierarchy of "K-elements". These elements store data extracted from Protobuf that isn't present in standard JVM `StructMethod` or `StructField` objects.

### KProperty
Represents a Kotlin property, which may consist of an underlying field, a getter, and a setter [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java:35-46]().
*   **Handling Accessors:** It distinguishes between default accessors and custom ones [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java:117-192]().
*   **Delegation:** Detects `by` clauses [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java:103]().

### KFunction & KConstructor
*   **KFunction:** Handles extension functions (via `receiverType`), `suspend` modifiers, and context receivers [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java:30-44]().
*   **KConstructor:** Manages primary vs. secondary constructors. The primary constructor is often stored as a class-level attribute `PRIMARY_CONSTRUCTOR` [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java:44]().
*   **Default Arguments:** Kotlin implements default parameters by generating a hidden `$default` method. The `DefaultArgsMap` class parses the bytecode of these methods to recover the original default expressions [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/DefaultArgsMap.java:36-134]().

### KType & KContract
*   **KType:** Extends `VarType` to support Kotlin's nullability (`?`), type aliases, and specialized types like `Unit`, `Nothing`, and unsigned integers [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java:13-31]().
*   **KContract:** Represents Kotlin Contracts (`contract { ... }`). It parses `KEffect` objects (e.g., `returnsNotNull`, `callsInPlace`) from the metadata [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java:15-65]().

Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java:35-46](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java:30-44](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java:34-43](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java:13-31](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java:15-26]()

## Kotlin-Specific Passes

The `KotlinPlugin` defines a custom decompilation pipeline via `makePass()` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinPlugin.java:71](). These passes clean up Java-isms and recover Kotlin syntax.

| Pass Name | Implementation Class | Purpose |
|---|---|---|
| `MergeLoop` / `EnhanceLoops` | `KMergePass` | Merges Kotlin-specific loop patterns (e.g., `forEach`, ranges). [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/KMergePass.java:1-10]() |
| `EliminateDead` | `EliminateDeadVarsPass` | Removes variables used only for Kotlin's null checks or synthetic iterators. [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/EliminateDeadVarsPass.java:1-10]() |
| `ReplaceStats` | `ReplaceStatsPass` | Replaces standard statements with Kotlin-specific versions like `KIfStatement`. [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/ReplaceStatsPass.java:1-10]() |
| `CollapseStringConcat` | `CollapseStringConcatPass` | Converts `StringBuilder` chains or `StringConcatFactory` calls into Kotlin string templates (`$var`). [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/CollapseStringConcatPass.java:1-10]() |
| `ResugarMethods` | `ResugarKotlinMethodsPass` | Simplifies calls to Kotlin intrinsic functions. [plugins/kotlin/src/main/java/org/vineflower/kotlin/pass/ResugarKotlinMethodsPass.java:1-10]() |

Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinPlugin.java:71-120]()

## KotlinWriter

`KotlinWriter` implements `StatementWriter` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:51](). It is responsible for the final serialization of the `K-element` model into text.

### Key Functions
*   **`writeClassHeader`**: Handles `@file:JvmName` and package declarations [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:156]().
*   **`writeMethod`**: Uses `KFunction` metadata to write signatures, including extension receivers [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:435]().
*   **`writeMethodBody`**: Orchestrates the writing of the method's `RootStatement` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:625]().
*   **`toValidKotlinIdentifier`**: Escapes keywords (e.g., `fun`, `val`) and handles backticked identifiers [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:953]().

### Data Flow Diagram: From Bytecode to Kotlin Source

```mermaid
graph LR
    subgraph "Input"
        BC["Bytecode + Metadata"]
    end

    subgraph "Analysis"
        KC["KotlinChooser"]
        KP["KotlinPlugin Passes"]
    end

    subgraph "Model"
        KM["K-Element Model"]
    end

    subgraph "Output"
        KW["KotlinWriter"]
        SRC["Kotlin Source"]
    end

    BC --> KC
    KC --> KM
    KM --> KP
    KP --> KW
    KW --> SRC
```
Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java:26](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinPlugin.java:21](), [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java:51]()

## Configuration Options

Kotlin-specific behavior can be tuned using `KotlinOptions` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:7]().

*   `DECOMPILE_KOTLIN` (`kt-enable`): Master switch for the plugin [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:16]().
*   `SHOW_PUBLIC_VISIBILITY` (`kt-show-public`): Whether to explicitly write `public` [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:11]().
*   `COLLAPSE_STRING_CONCATENATION` (`kt-collapse-string-concat`): Toggles string template recovery [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:26]().
*   `DECOMPILE_FACADES` (`kt-decompile-facades`): If enabled, decompiles multi-file facade classes [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:36]().

Sources: [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinOptions.java:7-46]()

---

# Page: Other Plugins

# Other Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/net/fabricmc/fernflower/api/FabricJavadocStyle.java](src/net/fabricmc/fernflower/api/FabricJavadocStyle.java)
- [src/net/fabricmc/fernflower/api/IFabricJavadocProvider.java](src/net/fabricmc/fernflower/api/IFabricJavadocProvider.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java](src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java](src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java)
- [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java](src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java](src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java](src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java)
- [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java)
- [src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java](src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java)
- [testData/results/pkg/TestMarkdownJavadoc.dec](testData/results/pkg/TestMarkdownJavadoc.dec)
- [testData/src/java8/pkg/TestMarkdownJavadoc.java](testData/src/java8/pkg/TestMarkdownJavadoc.java)

</details>



Vineflower includes several bundled plugins that extend its decompilation capabilities beyond standard Java. These plugins handle specialized bytecode patterns generated by IDEs, alternative JVM languages, or provide enhanced variable naming strategies. This page details the implementation and functionality of the non-Kotlin plugins and the Fabric API extensions.

## Plugin Infrastructure Overview

Plugins are integrated into Vineflower via the `PluginContext` [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:24-146](). They are discovered using `PluginSource` implementations, such as `ServicePluginSource` (which uses `ServiceLoader`) [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java:10-20]() and `JarPluginLoader` (which handles "Jar-In-Jar" bundled plugins) [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:11-56]().

### Plugin Data Flow and Registration

The following diagram illustrates how a plugin's components are registered and utilized within the decompiler's lifecycle.

**Diagram: Plugin Component Registration**
```mermaid
graph TD
    subgraph "Plugin Lifecycle"
        A["Plugin::id()"] --> B["PluginContext::initialize()"]
        C["Plugin::registerJavaPasses()"] --> D["JavaPassRegistrar"]
        E["Plugin::getLanguageSpec()"] --> F["LanguageSpec"]
        G["Plugin::getRenamingFactory()"] --> H["IVariableNamingFactory"]
    end

    subgraph "Decompilation Phase"
        D --> I["PluginContext::runPasses()"]
        F --> J["PluginContext::getLanguageSpec(StructClass)"]
        H --> K["PluginContext::getVariableRenamer()"]
    end

    I -- "Executes" --> L["NamedPass / ClassPass"]
    J -- "Determines" --> M["LanguageChooser / StatementWriter"]
```
Sources: `[src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-74]()`, `[src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:54-88]()`

---

## IdeaNotNull Plugin

The **IdeaNotNull** plugin targets synthetic code injected by IntelliJ IDEA when using the `@NotNull` annotation. IDEA often inserts runtime checks (e.g., `if (var == null) throw new IllegalArgumentException(...)`) at the beginning of methods or after field assignments.

### Implementation
- **Plugin Class**: `IdeaNotNullPlugin` [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:11-31]()
- **Pass Implementation**: `IdeaNotNullPass` [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java]()
- **Registration**: The plugin registers `IdeaNotNullPass` into the `JavaPassLocation.MAIN_LOOP` [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:24]().

The `IdeaNotNullPass` identifies these boilerplate null-checks and removes them from the statement tree, relying on the original annotation to convey the intent. This results in cleaner decompiled source code that matches the developer's original input rather than the compiler-augmented bytecode.

### Configuration
The plugin provides options to toggle this behavior via `IdeaNotNullOptions` [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java]().

Sources: `[plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:1-31]()`, `[src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java:1-10]()`

---

## Variable Renaming Plugin

The **VariableRenamingPlugin** provides an extensible mechanism for improving variable names when Local Variable Tables (LVT) are missing or obfuscated.

### Implementation
- **Plugin Class**: `VariableRenamingPlugin` [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java]()
- **Factory**: It implements `getRenamingFactory()` to return an `IVariableNamingFactory` [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:71-73]().

### Supported Renamers
The plugin supports multiple naming strategies via the `variable-renaming` option [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:11]():
- **jad**: Mimics the naming convention of the JAD decompiler (e.g., `var1`, `var2`).
- **tiny**: A compact naming strategy.

### Options
| Option ID | Type | Description |
|-----------|------|-------------|
| `variable-renaming` | String | Sets the active renamer (e.g., "jad", "tiny") [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:11]() |
| `rename-parameters` | Boolean | If true, applies the renamer to method parameters [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:16]() |

Sources: `[plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:7-34]()`, `[src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:127-136]()`

---

## Scala Plugin

The **ScalaPlugin** enables support for Scala-compiled bytecode. Unlike Java, Scala uses complex encoding for features like traits, objects, and closures.

### Implementation
- **Plugin Class**: `ScalaPlugin` [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java]()
- **Language Specification**: Provides a `LanguageSpec` via `getLanguageSpec()` [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:61-63]().

The plugin detects Scala classes by looking for specific markers in the bytecode (such as the `ScalaSig` or `Scala` attributes) and provides a specialized `LanguageChooser` and `StatementWriter` to handle Scala's unique structure.

Sources: `[plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java]()`, `[src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java]()`

---

## Fabric API Extensions

Vineflower includes support for the Fabric project's extensions, specifically for providing Javadocs and custom result saving.

### IFabricJavadocProvider
This interface allows external tools (like Loom or Quiltflower-related toolchains) to inject Javadoc comments into the decompiled output [net/fabricmc/fernflower/api/IFabricJavadocProvider.java:15-34]().

- **Property Key**: `fabric:javadoc` [net/fabricmc/fernflower/api/IFabricJavadocProvider.java:16]()
- **Key Functions**:
    - `getClassDoc(StructClass)` [net/fabricmc/fernflower/api/IFabricJavadocProvider.java:18]()
    - `getFieldDoc(StructClass, StructField)` [net/fabricmc/fernflower/api/IFabricJavadocProvider.java:20]()
    - `getMethodDoc(StructClass, StructMethod)` [net/fabricmc/fernflower/api/IFabricJavadocProvider.java:22]()

The `ClassWriter` queries this provider during the source generation phase to attach comments to the corresponding members.

### IFabricResultSaver
While standard decompilation uses `IResultSaver`, the Fabric API extensions allow for more granular control over how results are persisted, often used in complex build environments where classes are remapped or processed in-memory.

**Diagram: Fabric Javadoc Integration**
```mermaid
graph LR
    subgraph "Vineflower Core"
        CW["ClassWriter"]
    end

    subgraph "Fabric API"
        FJP["IFabricJavadocProvider"]
        FJS["FabricJavadocStyle"]
    end

    CW -- "Request Doc for StructMethod" --> FJP
    FJP -- "Return String" --> CW
    FJP -- "Return Style (HTML/Markdown)" --> FJS
    FJS -- "Format Doc" --> CW
```
Sources: `[net/fabricmc/fernflower/api/IFabricJavadocProvider.java:15-34]()`, `[net/fabricmc/fernflower/api/FabricJavadocStyle.java]()`

---

## Console Help and Plugin Listing

The `ConsoleHelp` class provides utility methods to display information about loaded plugins and their specific options to the user.

- **`printPlugins()`**: Iterates through `PluginContext` to display the ID, source, and description of every loaded plugin [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:109-122]().
- **`writeOptions()`**: Dynamically builds the help screen by fetching options from both the core decompiler and individual plugins [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:73-107]().

Sources: `[src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:50-122]()`, `[src/org/jetbrains/java/decompiler/api/DecompilerOption.java:1-20]()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java](buildSrc/src/main/java/org/vineflower/build/JasmCompile.java)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java](buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)

</details>



This page documents the Gradle-based build configuration, artifact generation, and CI/CD pipelines for Vineflower. It covers how the project is compiled, tested, packaged, and distributed.

## Project Configuration

Vineflower uses Gradle for build automation, with Java 17 as the minimum compilation requirement [build.gradle:28-35](). The project structure consists of the main decompiler module and several plugins managed as subprojects [settings.gradle:14-21]().

```mermaid
graph TD
    A["Root Project (vineflower)"] --> B["Core Decompiler"]
    A --> C["Plugins (plugins/)"]
    C --> D["idea-not-null"]
    C --> E["kotlin"]
    C --> F["variable-renaming"]
    
    B --> H["src/ (Main Source Code)"]
    B --> I["test/ (Test Code)"]
    B --> J["testFixtures/ (Test Utilities)"]
    B --> K["testData/ (Test Bytecode)"]
```

Sources: [settings.gradle:12-21](), [build.gradle:66-73]()

### Gradle Setup

The project uses Gradle 9.2.1 via the Gradle wrapper [gradle/wrapper/gradle-wrapper.properties:3]().

| File | Purpose |
|------|---------|
| `gradle/wrapper/gradle-wrapper.properties` | Defines Gradle version and distribution URL [gradle/wrapper/gradle-wrapper.properties:1-7]() |
| `gradlew` / `gradlew.bat` | Platform-specific Gradle launcher scripts [gradlew:1-201](), [gradlew.bat:1-95]() |
| `build.gradle` | Main build configuration [build.gradle:1-257]() |
| `settings.gradle` | Project structure and plugin management [settings.gradle:1-21]() |

Sources: [gradle/wrapper/gradle-wrapper.properties:1-8](), [gradlew:1-201](), [gradlew.bat:1-95](), [settings.gradle:1-21]()

### Build Plugins

Vineflower's build leverages several key plugins for lifecycle management:

```groovy
plugins {
  id 'jacoco'                                      // Code coverage [build.gradle:9]()
  id 'com.gradleup.shadow' version '8.3.8'         // Uber JAR creation [build.gradle:10]()
  id 'org.jetbrains.kotlin.jvm' version '2.0.0'    // Kotlin support [build.gradle:11]()
  id 'io.github.gradle-nexus.publish-plugin' version '2.0.0' // Sonatype publishing [build.gradle:12]()
}
```

Sources: [build.gradle:8-20]()

## Test Data Generation System

A significant portion of the build system is dedicated to generating and compiling test data across multiple Java versions and JVM languages to ensure decompiler accuracy.

For details, see [Test Data Compilation](#7.2).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        JS["Java Sources"]
        KS["Kotlin Sources"]
        AS["Assembly (JASM)"]
    end

    subgraph "Code Entity Space"
        CJT["createJavaTestDataSet()"]
        JCT["JasmCompile"]
        TDRP["TestDataRuntimesProvider"]
    end

    JS --> CJT
    KS --> CJT
    AS --> JCT
    CJT --> OUT["testData/classes/"]
    JCT --> OUT
    OUT --> TDRP
    TDRP --> RUN["test task"]
```

Sources: [build.gradle:115-150](), [build.gradle:174-178](), [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java:1-10]()

### Multi-Java Version Support

The build compiles test data with a matrix of JDKs (Java 8 through 25) [build.gradle:132-140](). It uses the `createJavaTestDataSet` helper to configure specific toolchains for each version [build.gradle:115-128]().

Sources: [build.gradle:115-140]()

## Artifact Generation

Vineflower produces multiple artifact variants, primarily a "slim" JAR and an "all" JAR.

### Core Artifacts

1.  **Slim JAR** (`vineflower-slim.jar`): Contains only the core decompiler classes [build.gradle:184-196]().
2.  **All JAR** (`vineflower.jar`): A fat JAR containing the core decompiler plus all bundled plugins [build.gradle:223-233]().
3.  **Sources & Javadoc**: Standard artifacts for library consumption [build.gradle:213-216]().

Sources: [build.gradle:184-233]()

## CI/CD Pipeline

Vineflower uses GitHub Actions for continuous integration and deployment. For details, see [CI/CD Pipeline](#7.1).

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        BW["build.yml"]
        SW["snapshot.yml"]
        RW["release.yml"]
    end

    subgraph "Build Tasks"
        GTB["./gradlew build"]
        GTP["./gradlew publish"]
        GTR["./gradlew publishToSonatype"]
    end

    BW --> GTB
    SW --> GTP
    RW --> GTR
```

Sources: [.github/workflows/build.yml:1-47](), [.github/workflows/snapshot.yml:1-21](), [.github/workflows/release.yml:1-24]()

### Version Management

The project version is defined in `build.gradle` and appended with metadata based on the environment:
- **Local**: `1.12.0+local` [build.gradle:63]()
- **Snapshot**: `1.12.0-SNAPSHOT` [build.gradle:64]()
- **Release**: `1.12.0` [build.gradle:60]()

Sources: [build.gradle:60-65]()

## Publishing

Artifacts are published to Maven Central via Sonatype using the `io.github.gradle-nexus.publish-plugin` [build.gradle:12](). Releases require PGP signing, configured via the `signing` plugin [build.gradle:20]().

Sources: [build.gradle:12-20](), [.github/workflows/release.yml:18-23]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java](buildSrc/src/main/java/org/vineflower/build/JasmCompile.java)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java](buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)

</details>



This wiki page documents the automated Continuous Integration (CI) and Continuous Deployment (CD) pipeline for Vineflower. It covers how code is automatically built, tested, and published to Maven repositories when changes are made to the codebase.

For information about the general build system and how to build the project locally, see [Build System (7.1)]().

## Overview

Vineflower uses GitHub Actions for its CI/CD pipeline. The system has three main workflows:

1.  **Build** - Runs on all pushes and pull requests to verify code correctness.
2.  **Snapshot** - Automatically publishes development builds from the `develop` branch.
3.  **Release** - Publishes official releases when a tag is created.

### Pipeline Flow Diagram

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        Push["Push to Branch"]
        Tag["Create Release Tag"]
        Manual["Manual Trigger"]
    end

    subgraph "CI Workflows"
        Build["build.yml"]
        Snapshot["snapshot.yml"]
        Release["release.yml"]
    end

    subgraph "Artifacts"
        TestResults["Test Results"]
        SnapshotJar["Snapshot JAR"]
        ReleaseJar["Release JAR"]
    end

    subgraph "Deployment"
        SonatypeSnapshot["Sonatype Snapshots"]
        MavenCentral["Maven Central"]
    end

    PR --> Build
    Push --> Build
    Push --> CheckBranch
    Tag --> Release
    Manual --> Release

    CheckBranch{"develop branch?"}
    CheckBranch -->|"Yes"| Snapshot
    CheckBranch -->|"No"| Stop["No deployment"]

    Build --> TestResults
    Snapshot --> SnapshotJar --> SonatypeSnapshot
    Release --> ReleaseJar --> MavenCentral
```

Sources: [.github/workflows/build.yml:1-3](), [.github/workflows/snapshot.yml:1-2](), [.github/workflows/release.yml:1-6]()

## CI Pipeline

The CI pipeline is triggered on every push to any branch and on all pull requests. It ensures that the codebase builds correctly and passes all tests.

### Build Workflow

The primary CI workflow is defined in `build.yml` and performs the following operations:

```mermaid
flowchart LR
    Checkout["actions/checkout@v4"] --> Setup["gradle/actions/setup-gradle@v4"]
    Setup --> Build["./gradlew build"]
    Build --> Archive["actions/upload-artifact@v4"]
    Archive --> Publish["EnricoMi/publish-unit-test-result-action@v2"]
```

Sources: [.github/workflows/build.yml:12-46]()

### Matrix Strategy

The build job runs in parallel on multiple Java versions to ensure compatibility. While the project is compiled for Java 17, the test suite is validated against multiple runtimes:

| Java Version | Purpose |
|--------------|---------|
| 17           | Minimum supported version for building Vineflower [build.gradle:34-35]() |
| 21           | Latest LTS version for forward compatibility testing [.github/workflows/build.yml:7]() |

The build matrix is defined in the workflow configuration:

```yaml
strategy:
  matrix:
    java: [17, 21]
```

Sources: [.github/workflows/build.yml:5-7]()

### Test Results Publishing

After tests are completed, results are uploaded as artifacts and then published to the GitHub interface. This allows developers to see test failures directly in the GitHub pull request interface.

The publishing job `publish-test-results` has specific permissions to write test results to issues, pull requests, and checks.

Sources: [.github/workflows/build.yml:29-46]()

## CD Pipeline

Vineflower has two distinct deployment workflows that handle different release strategies:

### Snapshot Publishing

Snapshot builds are automatically published when changes are pushed to the `develop` branch. These builds have the `-SNAPSHOT` suffix in their version and are intended for testing upcoming changes.

```mermaid
flowchart TD
    Push["Push to develop"] --> Check{"github.repository_owner == 'Vineflower'"}
    Check -->|"Yes"| Checkout["actions/checkout@v4"]
    Checkout --> Setup["gradle/actions/setup-gradle@v4"]
    Setup --> Publish["./gradlew publish"]
    Publish --> Sonatype["Sonatype Snapshots Repository"]
```

The snapshot workflow:
1.  Verifies the push is to the official repository's `develop` branch [.github/workflows/snapshot.yml:5]().
2.  Sets the `STATUS` environment variable to `snapshot` [.github/workflows/snapshot.yml:17]().
3.  Runs the `publish` task with signing keys and Sonatype credentials provided via secrets [.github/workflows/snapshot.yml:18-21]().

Sources: [.github/workflows/snapshot.yml:1-21](), [build.gradle:64-65]()

### Release Publishing

Official releases are triggered either manually (through `workflow_dispatch`) or automatically when a tag is created.

The release workflow performs a comprehensive sequence of tasks:
1.  Runs `./gradlew build` to ensure the final artifact is correct.
2.  Executes `publish` and `publishToSonatype`.
3.  Calls `closeAndReleaseSonatypeStagingRepository` to finalize the release on Maven Central.
4.  Skips tests (`-x test`) to speed up the release process, assuming CI has already passed.

Sources: [.github/workflows/release.yml:1-23]()

## Artifact Management

### Types of Artifacts

Vineflower produces multiple artifacts as part of its build process:

| Artifact | Description | Configuration |
|----------|-------------|---------------|
| slim JAR | Core Vineflower only | `jar` task with `archiveClassifier = "slim"` [build.gradle:184-185]() |
| all JAR | Vineflower with all plugins | `allJar` task with empty classifier [build.gradle:223-225]() |
| sources JAR | Source code | `withSourcesJar()` [build.gradle:214]() |
| javadoc JAR | API documentation | `withJavadocJar()` [build.gradle:215]() |

Sources: [build.gradle:184-245]()

### Versioning Strategy

The versioning is configured in `build.gradle` with special handling for local and snapshot builds:

```groovy
version = '1.12.0'
def ENV = System.getenv()
version = version + (ENV.GITHUB_ACTIONS ? "" : "+local")
version = version + (ENV.STATUS == "snapshot" ? "-SNAPSHOT" : "")
```

- **Base version**: Currently `1.12.0` [build.gradle:60]().
- **Local builds**: Not on GitHub Actions get a `+local` suffix [build.gradle:63]().
- **Snapshots**: When the `STATUS` environment variable is `snapshot`, a `-SNAPSHOT` suffix is added [build.gradle:64]().

Sources: [build.gradle:60-65]()

## Signing and Publishing

### Artifact Signing

For Maven Central, all artifacts must be cryptographically signed. Vineflower uses the Gradle `signing` plugin [build.gradle:20]().

The signing configuration only activates when the `SIGNING_KEY` environment variable is available. It uses `useInMemoryPgpKeys` to process the ASCII-armored key and passphrase provided by GitHub Secrets.

Sources: [.github/workflows/snapshot.yml:18-19](), [build.gradle:320-328]()

### Sonatype Configuration

The `io.github.gradle-nexus.publish-plugin` [build.gradle:12]() configures the Sonatype connection:

- **Nexus URL**: `https://s01.oss.sonatype.org/service/local/` [build.gradle:307]()
- **Snapshot URL**: `https://s01.oss.sonatype.org/content/repositories/snapshots/` [build.gradle:308]()

This configuration allows the project to target the modern S01 instance of Sonatype OSSRH.

Sources: [build.gradle:303-318]()

## Secret Management

The CI/CD pipeline requires several secrets to function properly:

| Secret | Purpose |
|--------|---------|
| `SIGNING_KEY` | GPG private key for signing artifacts |
| `SIGNING_KEY_PASSPHRASE` | Passphrase for the GPG key |
| `SONATYPE_USER` | Sonatype repository username |
| `SONATYPE_PASS` | Sonatype repository password |

Sources: [.github/workflows/snapshot.yml:18-21](), [.github/workflows/release.yml:20-23]()

## Plugin Integration

Vineflower includes several plugins (`idea-not-null`, `kotlin`, `variable-renaming`) defined in `settings.gradle` [settings.gradle:14-21](). The `allJar` task automatically aggregates these:

```mermaid
flowchart TD
    Main["build.gradle: allJar task"]
    Sub1["plugins/kotlin"]
    Sub2["plugins/idea-not-null"]
    Sub3["plugins/variable-renaming"]
    
    Sub1 -- "shadowJar/jar" --> Main
    Sub2 -- "shadowJar/jar" --> Main
    Sub3 -- "shadowJar/jar" --> Main
    Main -- "into" --> Final["META-INF/plugins/"]
```

The `allJar` task iterates through subprojects, identifies the appropriate JAR task (preferring `shadowJar` if `does_shadow` is true), and copies the output into the final bundle.

Sources: [build.gradle:223-257](), [settings.gradle:14-21]()

---

# Page: Test Data Compilation

# Test Data Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java](buildSrc/src/main/java/org/vineflower/build/JasmCompile.java)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java](buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)
- [src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/CondyHelper.java)
- [testData/results/pkg/TestComplexCondy.dec](testData/results/pkg/TestComplexCondy.dec)
- [testData/results/pkg/TestCondy.dec](testData/results/pkg/TestCondy.dec)
- [testData/src/jasm/TestComplexCondy.jasm](testData/src/jasm/TestComplexCondy.jasm)
- [testData/src/jasm/TestCondy.jasm](testData/src/jasm/TestCondy.jasm)

</details>



Vineflower utilizes a sophisticated multi-version test data compilation pipeline to ensure the decompiler correctly handles bytecode patterns across different JVM versions (Java 8 through 25), alternative JVM languages (Kotlin, Scala, Groovy), and hand-crafted bytecode (JASM). This system is primarily orchestrated within `build.gradle` using custom Gradle tasks and helpers.

## Source Organization

Test data is organized by language and Java version within the `testData/src` directory. This structure allows the build system to apply specific compilers and flags to different subsets of the test suite.

| Directory | Language/Type | Purpose |
|-----------|---------------|---------|
| `testData/src/java{N}` | Java | Standard Java source for version N (e.g., `java8`, `java17`). |
| `testData/src/java{N}preview` | Java | Java source requiring `--enable-preview` flags [build.gradle:138](). |
| `testData/src/java{N}nodebug` | Java | Java source compiled with `-g:none` to test de-obfuscation without LVT [build.gradle:139](). |
| `testData/src/kt` | Kotlin | Kotlin source files [build.gradle:71](). |
| `testData/src/scala` | Scala | Scala source files [build.gradle:72](). |
| `testData/src/groovy` | Groovy | Groovy source files [build.gradle:70](). |
| `testData/src/jasm` | JASM | Bytecode assembly files for manual bytecode manipulation [build.gradle:142](). |

**Sources:** [build.gradle:66-73](), [build.gradle:132-140]()

## Java Compilation Pipeline

The core of the Java test data compilation is the `createJavaTestDataSet` helper function. This function dynamically creates source sets and compilation tasks for specific Java versions.

### The `createJavaTestDataSet` Helper
This function performs three primary actions:
1.  **SourceSet Creation**: Defines a new `sourceSet` for the specific version and suffix [build.gradle:116-118]().
2.  **Task Configuration**: Configures the `JavaCompile` task to use a specific `javaToolchain` compiler matching the target version [build.gradle:121-123]().
3.  **Dependency Mapping**: Links the version-specific classes task to the aggregate `testDataClasses` task [build.gradle:127]().

### Compilation Data Flow
The following diagram illustrates how a version-specific Java test set is processed.

**Java Test Data Flow**
```mermaid
graph TD
    subgraph "Gradle Configuration"
        "createJavaTestDataSet(version, suffix)" --> "sourceSets.create()"
        "createJavaTestDataSet(version, suffix)" --> "tasks.getByName(compileTask)"
    end

    subgraph "Execution Phase"
        "testData/src/java{N}" -- "Source Files" --> "JavaCompile (Toolchain N)"
        "JavaCompile (Toolchain N)" -- "compilerArgs (e.g. -g:none)" --> "testData/classes/java{N}"
    end

    "testDataClasses" -- "dependsOn" --> "testDataJava{N}Classes"
    "testDataJava{N}Classes" -- "dependsOn" --> "JavaCompile (Toolchain N)"
```
**Sources:** [build.gradle:115-128](), [build.gradle:132-140]()

## Custom Bytecode Assembly (JASM)

For tests requiring invalid Java or specific low-level bytecode patterns (like `CONSTANT_DYNAMIC` tests), Vineflower uses JASM.

*   **JasmCompile Task**: A custom task type `org.vineflower.build.JasmCompile` is used to assemble `.jasm` files into `.class` files [build.gradle:3]().
*   **Configuration**: The task `compileTestDataJasm` targets `testData/src/jasm/` and outputs to `testData/classes/jasm/` with debug info enabled (`-g`) [build.gradle:141-145]().

**Sources:** [build.gradle:3](), [build.gradle:141-151](), [testData/src/jasm/TestCondy.jasm:1-5]()

## Multi-Runtime Test Execution

Vineflower tests don't just compile with different JDKs; they are often executed using the specific JVM runtimes they were compiled for to ensure behavioral parity.

### `TestDataRuntimesProvider`
The `TestDataRuntimesProvider` is a Gradle `CommandLineArgumentProvider` that passes the paths of various JVM launchers to the test suite [build.gradle:174-178]().

1.  **Launcher Collection**: As Java test sets are created, their corresponding `javaToolchain.launcherFor` instances are stored in a map [build.gradle:134-136]().
2.  **System Properties**: These launchers are provided to the `test` task, allowing `SingleClassesTest` and other suites to spawn sub-processes using the correct JVM version for validation [build.gradle:175-177]().

### Runtime Provider Architecture
This diagram bridges the build-time configuration to the test-time execution environment.

**Test Runtime Integration**
```mermaid
graph LR
    subgraph "build.gradle"
        "testJavaRuntimes[Map]" -- "Populated by" --> "createJavaTestDataSet"
        "testJavaRuntimes[Map]" -- "Transferred to" --> "TestDataRuntimesProvider"
        "TestDataRuntimesProvider" -- "Registered in" --> "test.jvmArgumentProviders"
    end

    subgraph "JUnit Execution"
        "test.jvmArgumentProviders" -- "Provides" --> "JVM Launchers"
        "JVM Launchers" -- "Used by" --> "TestDataRuntimesProvider.launchers"
    end
```
**Sources:** [build.gradle:130-137](), [build.gradle:174-179]()

## Language-Specific Compilers

Other JVM languages are handled through standard Gradle plugins but redirected to the `testData` directory:

*   **Groovy**: Compiled via `compileTestDataGroovyGroovy` to `testData/classes/groovy` [build.gradle:152-155]().
*   **Kotlin**: Compiled via `compileTestDataKotlinKotlin` to `testData/classes/kt` [build.gradle:157-160]().
*   **Scala**: Compiled via `compileTestDataScalaScala` to `testData/classes/scala` [build.gradle:162-165]().

**Sources:** [build.gradle:152-166]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/testData/results/pkg/TestWhenBoolean.dec](plugins/kotlin/testData/results/pkg/TestWhenBoolean.dec)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/struct/DirectoryContextSource.java](src/org/jetbrains/java/decompiler/struct/DirectoryContextSource.java)
- [src/org/jetbrains/java/decompiler/struct/JarContextSource.java](src/org/jetbrains/java/decompiler/struct/JarContextSource.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [test/org/jetbrains/java/decompiler/BulkDecompilationTest.java](test/org/jetbrains/java/decompiler/BulkDecompilationTest.java)
- [test/org/jetbrains/java/decompiler/CommandLineTest.java](test/org/jetbrains/java/decompiler/CommandLineTest.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)
- [testData/bulk.zip](testData/bulk.zip)
- [testData/classes/bulk/META-INF/MANIFEST.MF](testData/classes/bulk/META-INF/MANIFEST.MF)
- [testData/classes/bulk/pkg/Main.class](testData/classes/bulk/pkg/Main.class)
- [testData/classes/bulk/pkg/res/Loader.class](testData/classes/bulk/pkg/res/Loader.class)
- [testData/classes/bulk/pkg/res/resource.txt](testData/classes/bulk/pkg/res/resource.txt)
- [testData/kt25937/kt/Kt25937Kt.java](testData/kt25937/kt/Kt25937Kt.java)
- [testData/kt25937/kt/Kt25937_1Kt.java](testData/kt25937/kt/Kt25937_1Kt.java)
- [testData/results/pkg/TestAnonymousClassConstructor.dec](testData/results/pkg/TestAnonymousClassConstructor.dec)
- [testData/results/pkg/TestBinaryOperationWrapping.dec](testData/results/pkg/TestBinaryOperationWrapping.dec)
- [testData/results/pkg/TestGroovyClass.dec](testData/results/pkg/TestGroovyClass.dec)
- [testData/results/pkg/TestGroovyTryCatch.dec](testData/results/pkg/TestGroovyTryCatch.dec)
- [testData/results/pkg/TestIfLoop.dec](testData/results/pkg/TestIfLoop.dec)
- [testData/results/pkg/TestMethodHandles.dec](testData/results/pkg/TestMethodHandles.dec)
- [testData/results/pkg/TestRecordBig.dec](testData/results/pkg/TestRecordBig.dec)
- [testData/results/pkg/TestTextBlocks.dec](testData/results/pkg/TestTextBlocks.dec)
- [testData/results/pkg/TestTryWithResourcesLoopJ16.dec](testData/results/pkg/TestTryWithResourcesLoopJ16.dec)
- [testData/results/pkg/TestTryWithResourcesReturn.dec](testData/results/pkg/TestTryWithResourcesReturn.dec)
- [testData/results/pkg/TestTryWithResourcesReturnJ16.dec](testData/results/pkg/TestTryWithResourcesReturnJ16.dec)
- [testData/results/pkg/TestTryWithResourcesSwitchJ16.dec](testData/results/pkg/TestTryWithResourcesSwitchJ16.dec)
- [testData/results/pkg/TestVarHandles.dec](testData/results/pkg/TestVarHandles.dec)
- [testData/src/java16/pkg/TestTextBlocks.java](testData/src/java16/pkg/TestTextBlocks.java)
- [testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java](testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java)
- [testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java](testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java)
- [testData/src/java8/pkg/TestBinaryOperationWrapping.java](testData/src/java8/pkg/TestBinaryOperationWrapping.java)
- [testData/src/java8/pkg/TestMethodHandles.java](testData/src/java8/pkg/TestMethodHandles.java)
- [testData/src/java8/pkg/TestTryWithResourcesReturn.java](testData/src/java8/pkg/TestTryWithResourcesReturn.java)
- [testData/src/java9/pkg/TestVarHandles.java](testData/src/java9/pkg/TestVarHandles.java)
- [testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java](testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java)
- [testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java](testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java)

</details>



The Vineflower testing framework provides a comprehensive set of tools for validating decompiler correctness. It operates by processing compiled Java classes (and other JVM languages) and comparing the resulting source code against expected output files.

## Primary Regression Suite: SingleClassesTest

`SingleClassesTest` is the central regression testing class. It extends `SingleClassesTestBase` to define and execute hundreds of individual test cases organized into functional sets.

### Test Sets and Configuration
Tests are grouped into "sets" that apply specific `IFernflowerPreferences` to the decompiler engine. This allows testing the same input code under different transformation rules.

| Test Set | Key Preferences Applied | Purpose |
| :--- | :--- | :--- |
| **Default** | `BYTECODE_SOURCE_MAPPING`, `DUMP_ORIGINAL_LINES` | Standard decompilation with line mapping. |
| **LVT** | `USE_DEBUG_VAR_NAMES`, `DECOMPILE_GENERIC_SIGNATURES` | Testing variable name recovery using the Local Variable Table. |
| **No LVT** | `USE_DEBUG_VAR_NAMES = 0` | Testing synthetic variable naming when debug info is missing. |
| **Renaming** | `RENAME_ENTITIES` | Validating the `IIdentifierRenamer` logic for obfuscated code. |
| **Javadoc** | `IFabricJavadocProvider` implementation | Testing the injection of custom Javadoc via the Fabric API. |

Sources: [test/org/jetbrains/java/decompiler/SingleClassesTest.java:13-135](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-180]()

### Test Registration
Tests are registered using the `register` method, which associates a Java version (e.g., `JAVA_8`, `JAVA_16`, `JASM`) with a class name.

```mermaid
flowchart TD
    subgraph Registration["Test Registration Phase"]
        A["SingleClassesTest.registerAll()"] --> B["registerSet('Default', ...)"]
        B --> C["register(JAVA_16, 'TestTryWithResourcesSwitchJ16')"]
        C --> D["register(JASM, 'TestComplexCondy')"]
    end

    subgraph Execution["Test Execution Phase"]
        E["SingleClassesTestBase"] --> F["DecompilerTestFixture.setUp()"]
        F --> G["DecompilerContext Initialization"]
        G --> H["ClassesProcessor.loadClasses()"]
        H --> I["ClassWriter.writeClass()"]
    end

    Registration -.-> Execution
```
Sources: [test/org/jetbrains/java/decompiler/SingleClassesTest.java:15-155](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:92-128](), [testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java:11-13]()

## Expected Output Format (.dec)

Vineflower uses a specialized `.dec` file format for expected outputs. These files contain the expected Java source code followed by a metadata section for line mappings and bytecode offsets.

### Structure of a .dec File
1.  **Java Source**: The recovered source code.
2.  **Class Mapping**: A `class 'package/ClassName'` block mapping method descriptors to line numbers.
3.  **Lines Mapping**: A summary of bytecode-to-source line correspondences.

Example from `TestGroovyTryCatch.dec`:
```java
// Source code...
class 'pkg/TestGroovyTryCatch' {
   method 'test ()V' {
      1      19
      5      23
   }
}
Lines mapping:
5 <-> 24
```
Sources: [testData/results/pkg/TestGroovyTryCatch.dec:1-264](), [testData/results/pkg/TestGroovyClass.dec:1-287]()

## Infrastructure Components

### DecompilerTestFixture
`DecompilerTestFixture` manages the lifecycle of a decompilation test. It initializes the `StructContext`, configures the `IResultSaver` to capture output in memory, and provides the `decompile()` method that orchestrates the engine.
Sources: [testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java:1-20]()

### BulkDecompilationTest
Unlike `SingleClassesTest` which focuses on individual classes, `BulkDecompilationTest` validates the decompiler's ability to handle entire JAR files or directories. It ensures that `ConsoleDecompiler` correctly navigates complex structures like `testData/bulk.zip`.
Sources: [test/org/jetbrains/java/decompiler/BulkDecompilationTest.java:1-20]()

### CommandLineTest
This suite tests the `ConsoleDecompiler` entry point and the `OptionParser`. It verifies that CLI arguments are correctly translated into `IFernflowerPreferences`.
Sources: [test/org/jetbrains/java/decompiler/CommandLineTest.java:1-10]()

## Debugging and Visualization Utilities

### DotExporter
`DotExporter` is a critical debugging tool that visualizes the internal state of the decompiler at various stages. It generates Graphviz `.dot` files for:
*   **Control Flow Graphs (CFG)**: Visualizing `BasicBlock` and `ExceptionRangeCFG`.
*   **Statement Trees**: Showing the hierarchy of `Statement` objects (e.g., `IfStatement`, `CatchStatement`).
*   **Data Flow**: Visualizing `DirectGraph` and `VarVersionsGraph` for SSA analysis.

It is triggered automatically during failures if `DUMP_ERROR_DOTS` is enabled via the `DOT_ERROR_EXPORT_DIR` system property.

```mermaid
flowchart LR
    A["MethodProcessor.codeToJava"] --> B{Error Occurred?}
    B -- Yes --> C["DotExporter.errorToDotFile()"]
    B -- No --> D["ClassWriter.invokeProcessors"]
    D --> E["DotExporter.toDotFile('lateDecompileRecord')"]
    C --> F[".dot File Output"]
    E --> F
```
Sources: [src/org/jetbrains/java/decompiler/util/DotExporter.java:30-158](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:113-121]()

### Error Handling in ClassWriter
When decompilation fails, `ClassWriter` attempts to provide a "partial" decompilation. It catches `Throwable` during method processing and appends a comment to the source indicating where the failure occurred (e.g., `MethodProcessor.codeToJava`).
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:53-85](), [testData/results/pkg/TestTryWithResourcesReturnJ16.dec:94-156]()

## Specialized Feature Testing

The framework includes dedicated tests for complex transformations:
*   **Try-With-Resources**: Handled by `TryWithResourcesProcessor` and `TryHelper`. Tests like `TestTryWithResourcesReturnJ16` verify the merging of nested try blocks and resource recovery for both Java 8 and Java 11+ patterns.
*   **Groovy/Kotlin/Scala**: Specialized test data in `testData/results/pkg/` ensures that language-specific patterns (like Groovy `CallSite` arrays) are handled correctly.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:22-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:13-49](), [testData/results/pkg/TestGroovyTryCatch.dec:1-10]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java](buildSrc/src/main/java/org/vineflower/build/JasmCompile.java)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java](buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)

</details>



This guide provides comprehensive information for developers who want to contribute to Vineflower, a modern JVM decompiler. It covers the development setup, contribution workflow, code standards, and testing requirements.

## Development Environment Setup

### Prerequisites

- Java Development Kit (JDK) 17 or newer [build.gradle:28-35]()
- Git
- Gradle (wrapper is included in the repository) [gradle/wrapper/gradle-wrapper.properties:3-3]()

### Building the Project

1. Clone the repository:
```bash
git clone https://github.com/Vineflower/vineflower.git
cd vineflower
```

2. Build the project using the Gradle wrapper: [README.md:34-34]()
```bash
./gradlew build
```

3. Run the full test suite: [build.gradle:48-50]()
```bash
./gradlew test
```

The build produces multiple artifacts:
- `vineflower-slim.jar`: Core decompiler only [build.gradle:184-185]()
- `vineflower.jar`: Complete decompiler with bundled plugins [build.gradle:223-226]()

Sources: [build.gradle:28-35](), [build.gradle:184-185](), [build.gradle:223-226](), [README.md:34-34](), [gradle/wrapper/gradle-wrapper.properties:3-3]()

## Contribution Workflow

Vineflower follows a standard GitHub flow. Contributors should discuss significant changes on social platforms before implementation.

### Branch Strategy and PR Process

```mermaid
flowchart TD
    A["Find Issue/Feature"] --> B["Discuss on Social Platforms"]
    B --> C["Fork Repository"]
    C --> D["Create Branch from develop/1.xx.y"]
    D --> E["Implement Changes"]
    E --> F["Add Tests in testData/src/"]
    F --> G["Run ./gradlew test"]
    G --> H["Submit PR to develop branch"]
    H --> I["Address Review Feedback"]
    I --> J["PR Merged into develop"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

- **Target Branch**: Always target the latest `develop/1.xx.y` branch for pull requests [README.md:41-41](). The `master` branch is reserved for releases.
- **AI Policy**: Contributions must be the original work of the author. While AI tools can assist, the contributor is responsible for the correctness and style of the code.
- **License**: All contributions are licensed under the Apache License, Version 2.0 [build.gradle:1-1](), [gradlew:6-18]().

Sources: [README.md:41-41](), [build.gradle:1-1](), [gradlew:6-18]()

## Project Structure and Entities

This diagram maps the conceptual decompilation pipeline to specific code entities within the Vineflower codebase.

```mermaid
graph TB
    subgraph "Entry and IO"
        ConsoleDecompiler["ConsoleDecompiler (Main Entry)"]
        SingleFileSaver["SingleFileSaver (JAR/ZIP Output)"]
        DirectoryResultSaver["DirectoryResultSaver (Folder Output)"]
    end
    
    subgraph "Core Pipeline (MethodProcessor.codeToJava)"
        StructContext["StructContext (Bytecode Reading)"]
        ClassesProcessor["ClassesProcessor (Class Hierarchy)"]
        MethodProcessor["MethodProcessor (Orchestrator)"]
        ControlFlowGraph["ControlFlowGraph (CFG Construction)"]
        ExprProcessor["ExprProcessor (Expression Parsing)"]
    end
    
    subgraph "Plugins"
        KotlinPlugin["Kotlin Plugin (plugins/kotlin)"]
        VarRenaming["Variable Renaming (plugins/variable-renaming)"]
        IdeaNotNull["Idea NotNull (plugins/idea-not-null)"]
    end
    
    ConsoleDecompiler --> StructContext
    ConsoleDecompiler --> SingleFileSaver
    ConsoleDecompiler --> DirectoryResultSaver
    
    StructContext --> ClassesProcessor
    ClassesProcessor --> MethodProcessor
    MethodProcessor --> ControlFlowGraph
    MethodProcessor --> ExprProcessor
    
    KotlinPlugin -.-> ConsoleDecompiler
    VarRenaming -.-> ConsoleDecompiler
```

### Key Components

- **Main Entry**: `org.jetbrains.java.decompiler.main.decompiler.ConsoleDecompiler` is the CLI entry point [build.gradle:190-190]().
- **Result Savers**: `SingleFileSaver` [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20-20]() and `DirectoryResultSaver` [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:15-15]() implement the `IResultSaver` interface to handle decompiled output.
- **Plugins**: Bundled plugins are located in the `plugins/` directory and include `kotlin`, `variable-renaming`, and `idea-not-null` [settings.gradle:14-21]().

Sources: [build.gradle:190-190](), [settings.gradle:14-21](), [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20-20](), [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:15-15]()

## Coding Standards

### Code Style Guidelines

- **Instance Fields**: Always qualify with `this.` to distinguish from local variables.
- **Braces**: Always use braces for control flow statements (`if`, `for`, `while`), even for single-line blocks.
- **Finality**: Use `final` for variables and parameters where possible to ensure immutability.
- **Naming**: Follow standard Java conventions (UpperCamelCase for classes, camelCase for methods/variables).

### Recommended Resources

Contributors are encouraged to be familiar with:
- **JVM Specification**: Specifically Chapter 6 for bytecode instructions.
- **Graph Theory**: Concepts like Dominators, Post-dominators, and Irreducible Graphs.
- **SSA Form**: Static Single Assignment form used for variable analysis.

## Testing

Vineflower uses a regression-based testing framework that compares decompiler output against expected source files.

### Test Data Compilation

The project uses a custom Gradle setup to compile test data across multiple JDK versions [build.gradle:132-137]().

```mermaid
graph LR
    subgraph "testData/src/"
        J8["java8/"]
        J17["java17/"]
        J21["java21/"]
        Koltin["kt/"]
        Jasm["jasm/"]
    end
    
    subgraph "Gradle Tasks"
        TaskJ["compileTestDataJava..."]
        TaskJasm["compileTestDataJasm"]
    end
    
    J8 --> TaskJ
    J17 --> TaskJ
    J21 --> TaskJ
    Jasm --> TaskJasm
    
    TaskJ --> Output["testData/classes/"]
    TaskJasm --> Output
```

- **Adding a Test**: 
    1. Add a source file to `testData/src/java<version>/`.
    2. Run `./gradlew testDataClasses` to compile the bytecode [build.gradle:110-113]().
    3. Create a `.dec` file in the corresponding `testData/results/` directory containing the expected output.
- **JASM**: For tests requiring specific, possibly invalid, bytecode sequences, use the `.jasm` format in `testData/src/jasm/` [build.gradle:141-145]().

Sources: [build.gradle:110-113](), [build.gradle:132-137](), [build.gradle:141-145]()

## Build and CI/CD Process

The project uses GitHub Actions for continuous integration and deployment.

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `build.yml` | Push, PR | Compiles and runs tests on JDK 17 and 21 [.github/workflows/build.yml:1-7]() |
| `snapshot.yml` | Push to `develop` | Publishes SNAPSHOT builds to Sonatype [.github/workflows/snapshot.yml:1-5]() |
| `release.yml` | Tag Push | Performs full release to Maven Central and Sonatype [.github/workflows/release.yml:1-6]() |

- **Version Management**: Versions are defined in `build.gradle` [build.gradle:60-60](). Local builds are suffixed with `+local` [build.gradle:63-63]().
- **Artifacts**: Releases include a `slim` JAR (core only) and an `all` JAR (with plugins) [build.gradle:184-185](), [build.gradle:223-226]().

Sources: [build.gradle:60-65](), [build.gradle:184-185](), [build.gradle:223-226](), [.github/workflows/build.yml:1-7](), [.github/workflows/snapshot.yml:1-5](), [.github/workflows/release.yml:1-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/libs/metadata.jar](plugins/kotlin/libs/metadata.jar)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinChooser.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/KotlinWriter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/metadata/MetadataNameResolver.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/metadata/MetadataNameResolver.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/DefaultArgsMap.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/DefaultArgsMap.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KConstructor.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KContract.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KFunction.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KParameter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KParameter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KProperty.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KPropertyAccessor.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KPropertyAccessor.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KType.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KTypeParameter.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/struct/KTypeParameter.java)
- [plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KUtils.java](plugins/kotlin/src/main/java/org/vineflower/kotlin/util/KUtils.java)
- [plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec](plugins/kotlin/testData/results/pkg/TestTryCatchFinally.dec)
- [plugins/kotlin/testData/results/pkg/TestTryReturn.dec](plugins/kotlin/testData/results/pkg/TestTryReturn.dec)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/code/interpreter/InstructionImpact.java](src/org/jetbrains/java/decompiler/code/interpreter/InstructionImpact.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ValidationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SFormsConstructor.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SFormsConstructor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)
- [src/org/jetbrains/java/decompiler/util/collections/NullableConcurrentHashMap.java](src/org/jetbrains/java/decompiler/util/collections/NullableConcurrentHashMap.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)
- [testData/results/pkg/TestFinallyBlockVariableUse.dec](testData/results/pkg/TestFinallyBlockVariableUse.dec)
- [testData/results/pkg/TestGenericWildcard.dec](testData/results/pkg/TestGenericWildcard.dec)
- [testData/results/pkg/TestGenericsInvocUnchecked.dec](testData/results/pkg/TestGenericsInvocUnchecked.dec)
- [testData/results/pkg/TestLoopFinally.dec](testData/results/pkg/TestLoopFinally.dec)
- [testData/results/pkg/TestTextTokens.dec](testData/results/pkg/TestTextTokens.dec)
- [testData/results/pkg/TestTryCatchFinally.dec](testData/results/pkg/TestTryCatchFinally.dec)
- [testData/results/pkg/TestTryReturn.dec](testData/results/pkg/TestTryReturn.dec)
- [testData/results/pkg/TestTryWithResourcesNestedLoop.dec](testData/results/pkg/TestTryWithResourcesNestedLoop.dec)
- [testData/results/pkg/TestVarRedef.dec](testData/results/pkg/TestVarRedef.dec)
- [testData/src/java8/pkg/TestGenericWildcard.java](testData/src/java8/pkg/TestGenericWildcard.java)
- [testData/src/java8/pkg/TestLoopFinally.java](testData/src/java8/pkg/TestLoopFinally.java)
- [testData/src/java8/pkg/TestTextTokens.java](testData/src/java8/pkg/TestTextTokens.java)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within Vineflower. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and its mapping to the implementation.

## Core Decompiler Concepts

### Control Flow Graph (CFG)
The initial graph representation of a method's bytecode. It consists of `BasicBlock` nodes connected by control flow edges.
*   **Implementation**: `ControlFlowGraph` [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java]() manages the collection of blocks and their transitions.
*   **Data Flow**: Bytecode is parsed into `Instruction` sequences within these blocks [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:139-143]().

### Statement
A high-level structural unit representing Java control flow (e.g., `if`, `while`, `switch`). Unlike a `BasicBlock`, a `Statement` can contain other statements, forming a hierarchical tree.
*   **Base Class**: `Statement` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29]()
*   **Key Types**: 
    *   `RootStatement`: The top-level container for a method [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:31]().
    *   `BasicBlockStatement`: A wrapper around a CFG `BasicBlock` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:31]().
    *   `DoStatement`: Represents `while`, `do-while`, and `for` loops [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:33]().

### Exprent (Expression)
Short for "Expression Entity." It represents a single Java expression (e.g., a method call, an assignment, or a constant). Exprents are stored within `Statement` objects.
*   **Base Class**: `Exprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java]()
*   **Key Types**:
    *   `InvocationExprent`: Method calls (static, virtual, interface, dynamic) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:42]().
    *   `VarExprent`: Variable access or definition [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java]().
    *   `ConstExprent`: Literal values like strings, integers, or `null` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:22]().

### StatEdge
An edge between `Statement` nodes in the structured graph. Unlike raw CFG edges, `StatEdge` carries semantic meaning about the type of jump.
*   **Implementation**: `StatEdge` [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java]()
*   **Types**: Includes `TYPE_REGULAR`, `TYPE_BREAK`, `TYPE_CONTINUE`, and `TYPE_EXCEPTION` [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java]().

---

## Pipeline and Processing Terms

### Struct (Structure Classes)
Classes prefixed with `Struct` represent the raw data parsed from the `.class` file (the "Physical Space").
*   **Examples**: `StructClass` [src/org/jetbrains/java/decompiler/struct/StructClass.java](), `StructMethod` [src/org/jetbrains/java/decompiler/struct/StructMethod.java](), and `StructField` [src/org/jetbrains/java/decompiler/struct/StructField.java]().

### Processor
A component responsible for a specific transformation or analysis stage in the pipeline.
*   **ExprProcessor**: Converts bytecode instructions into a list of `Exprent` objects [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:40]().
*   **VarProcessor**: Handles variable naming, type inference, and scope analysis [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java]().
*   **ClassesProcessor**: Manages the discovery and hierarchy of classes, including inner and anonymous classes [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44]().

### Mapping Natural Language to Code Entities

The following diagram illustrates how conceptual decompiler stages map to specific implementation classes and their data flow.

**Decompilation Pipeline Mapping**
```mermaid
graph TD
    subgraph "Physical Space (Bytecode)"
        A["Class File"] --> B["StructClass"]
        B --> C["StructMethod"]
    end

    subgraph "Logical Space (Analysis)"
        C --> D["ControlFlowGraph"]
        D --> E["DomHelper (Dominators)"]
        E --> F["Statement (Hierarchical)"]
    end

    subgraph "Expression Space"
        F --> G["ExprProcessor"]
        G --> H["Exprent Tree"]
    end

    subgraph "Source Space"
        H --> I["ClassWriter"]
        I --> J["Java Source Code"]
    end

    B["StructClass [StructClass.java]"]
    C["StructMethod [StructMethod.java]"]
    D["ControlFlowGraph [ControlFlowGraph.java]"]
    F["Statement [Statement.java]"]
    G["ExprProcessor [ExprProcessor.java]"]
    I["ClassWriter [ClassWriter.java]"]
```
*Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29](), [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:40]()*

---

## Variable and Type Terms

### LVT (Local Variable Table)
The metadata in a class file that stores original variable names and their ranges. Vineflower uses this if the `USE_DEBUG_VAR_NAMES` preference is enabled.
*   **Reference**: `IFernflowerPreferences.USE_DEBUG_VAR_NAMES` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:124]().

### VarVersionPair
An internal identifier for a variable consisting of its index and a version number. Versions are used during SSA (Static Single Assignment) construction to distinguish different assignments to the same local variable slot.
*   **Implementation**: `VarVersionPair` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionPair.java]() (referenced in [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:23]()).

### VarType
Represents the type of a variable or expression, including primitives, objects, and arrays.
*   **Implementation**: `VarType` [src/org/jetbrains/java/decompiler/struct/gen/VarType.java]()
*   **Special Types**: `VARTYPE_INT`, `VARTYPE_OBJECT`, `VARTYPE_NULL` [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:53-61]().

---

## Architecture and Context

### DecompilerContext
A thread-local container that holds the state for the current decompilation thread, including preferences, the current logger, and the pool of loaded classes.
*   **Implementation**: `DecompilerContext` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java]()
*   **Usage**: Accessed via `DecompilerContext.getOption()` or `DecompilerContext.getLogger()` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:102, 118]().

### Wrapper Classes
Classes that wrap `Struct` entities to add decompilation-specific state, such as the structured statement tree or variable processors.
*   **ClassWrapper**: Wraps `StructClass` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java]().
*   **MethodWrapper**: Wraps `StructMethod` and holds the `RootStatement` [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java]().

**Entity Relationship Diagram**
```mermaid
classDiagram
    class DecompilerContext {
        +getOption(key)
        +getLogger()
        +getStructContext()
    }
    class StructClass {
        +qualifiedName: String
        +methods: List~StructMethod~
    }
    class ClassNode {
        +type: Type
        +classStruct: StructClass
        +wrapper: ClassWrapper
    }
    class ClassWrapper {
        +classStruct: StructClass
        +methods: VBStyleCollection~MethodWrapper~
    }
    class MethodWrapper {
        +methodStruct: StructMethod
        +root: RootStatement
        +varproc: VarProcessor
    }

    ClassNode *-- StructClass : represents
    ClassNode *-- ClassWrapper : contains
    ClassWrapper *-- MethodWrapper : manages
    MethodWrapper *-- RootStatement : owns
```
*Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](), [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java]()*

---

## Specialized Terminology

### Condy (Constant Dynamic)
A feature introduced in Java 11 allowing for dynamic constant resolution via bootstrap methods.
*   **Reference**: `IFernflowerPreferences.DECOMPILE_COMPLEX_CONDYS` [test/org/jetbrains/java/decompiler/SingleClassesTest.java:143]().
*   **Implementation**: Handled in `InvocationExprent` with `InvocationType.CONSTANT_DYNAMIC` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:44, 117]().

### Resugaring
The process of turning "low-level" bytecode patterns back into "sweet" high-level Java syntax (e.g., turning a `StringBuilder` chain back into a `String` concatenation).
*   **Example**: `EnumProcessor` "resugars" the synthetic fields and methods of an enum class back into the `enum` keyword declaration [src/org/jetbrains/java/decompiler/main/ClassWriter.java:138]().

### Dominator / Post-Dominator
Graph theory concepts used to identify where control flow branches re-converge, essential for reconstructing `if-else` and loop structures.
*   **Implementation**: Managed by `DomHelper` and `FastExtendedPostdominanceHelper` (referenced in [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:15]()).

### SSA (Static Single Assignment)
An intermediate representation where every variable is assigned exactly once. Vineflower uses a sparse SSA form during variable analysis to track data flow and types.
*   **Implementation**: `SSAUConstructorSparseEx` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:15]().

---
**Sources:**
*   [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java]()
*   [src/org/jetbrains/java/decompiler/main/ClassWriter.java]()
*   [src/org/jetbrains/java/decompiler/main/DecompilerContext.java]()
*   [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java]()
*   [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java]()
*   [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java]()
*   [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java]()
*   [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java]()
*   [test/org/jetbrains/java/decompiler/SingleClassesTest.java]()