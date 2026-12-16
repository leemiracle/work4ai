<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 2 Getting Started · fetched 2026-11-16 -->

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

